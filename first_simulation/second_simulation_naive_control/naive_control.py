"""Naive piecewise-constant Hamiltonian control for the four-qubit cat memory.

The engineered retrieval bath from the first simulation is retained, while the
ambient bath contains only computational-basis dephasing.  The control is

    H_ext(t) = Omega_x(t) sum_q X_q
             + Omega_y(t) sum_q Y_q
             + Omega_z(t) sum_q Z_q,

so every qubit sees the same field.  A projected adjoint-gradient algorithm
minimizes the negative trajectory fidelity plus small amplitude and smoothness
penalties.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import sys

import numpy as np
from numpy.typing import NDArray
from scipy.sparse import csr_matrix, eye, kron
from scipy.sparse.linalg import expm_multiply


PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from qhn_simulator import (  # noqa: E402
    DIMENSION,
    I2,
    X,
    Y,
    Z,
    ambient_jump_operators,
    get_memory,
    liouvillian,
    memory_hamiltonian,
    random_density_matrices,
    thermal_jump_operators,
)


ComplexArray = NDArray[np.complex128]
RealArray = NDArray[np.float64]


@dataclass(frozen=True)
class ControlSettings:
    beta_control: float = 2.0
    gamma: float = 1.0
    dephasing_rate: float = 0.12
    total_time: float = 8.0
    n_segments: int = 24
    substeps_per_segment: int = 16
    final_weight: float = 0.90
    trajectory_weight: float = 0.10
    amplitude_penalty: float = 2.0e-4
    smoothness_penalty: float = 1.0e-3
    max_amplitude: float = 2.0


@dataclass(frozen=True)
class OptimizationResult:
    controls: RealArray
    loss_history: RealArray
    objective_history: RealArray
    gradient_norm_history: RealArray


@dataclass(frozen=True)
class TrajectoryResult:
    times: RealArray
    fidelities: RealArray
    final_density_vector: ComplexArray


def _global_pauli(single_qubit_pauli: ComplexArray) -> ComplexArray:
    """Return sum_q sigma_q with the same Pauli operator on every qubit."""

    result = np.zeros((DIMENSION, DIMENSION), dtype=np.complex128)
    for site in range(4):
        factors = [I2] * 4
        factors[site] = single_qubit_pauli
        term = factors[0]
        for factor in factors[1:]:
            term = np.kron(term, factor)
        result += term
    return result


def _local_pauli(single_qubit_pauli: ComplexArray, site: int) -> ComplexArray:
    """Return a Pauli operator acting on one selected site."""

    factors = [I2] * 4
    factors[site] = single_qubit_pauli
    result = factors[0]
    for factor in factors[1:]:
        result = np.kron(result, factor)
    return result


def hamiltonian_superoperator(h_matrix: ComplexArray) -> csr_matrix:
    """Return -i[H, .] in column-vectorization convention."""

    identity = eye(h_matrix.shape[0], dtype=np.complex128, format="csr")
    h_sparse = csr_matrix(h_matrix)
    return (-1j * (kron(identity, h_sparse) - kron(h_sparse.T, identity))).tocsr()


def build_control_problem(
    settings: ControlSettings,
    *,
    site_dependent: bool = False,
) -> tuple[csr_matrix, tuple[csr_matrix, ...], ComplexArray]:
    """Construct the uncontrolled Liouvillian, control generators, and target."""

    memory = get_memory("cat_0011_1100")
    h_memory = memory_hamiltonian(memory.key)
    engineered = thermal_jump_operators(
        h_memory, settings.beta_control, settings.gamma
    )
    pure_dephasing = ambient_jump_operators(
        beta_ambient=0.0,
        relaxation_rate=0.0,
        dephasing_rate=settings.dephasing_rate,
    )
    base_generator = liouvillian(h_memory, engineered + pure_dephasing)
    if site_dependent:
        controls = tuple(
            hamiltonian_superoperator(_local_pauli(pauli, site))
            for site in range(4)
            for pauli in (X, Y, Z)
        )
    else:
        controls = tuple(
            hamiltonian_superoperator(_global_pauli(pauli))
            for pauli in (X, Y, Z)
        )
    target_projector = np.outer(memory.state, memory.state.conj())
    target_vector = target_projector.reshape(-1, order="F")
    return base_generator, controls, target_vector


def ensemble_average_initial_state(count: int = 24, seed: int = 17) -> ComplexArray:
    """Average a fixed ensemble of Haar-random pure initial density matrices."""

    states = random_density_matrices(count, kind="pure", seed=seed)
    mean_density = sum(states, start=np.zeros_like(states[0])) / count
    return mean_density.reshape(-1, order="F")


def _regularization_and_gradient(
    controls: RealArray, settings: ControlSettings
) -> tuple[float, RealArray]:
    """Return penalties subtracted from the fidelity objective."""

    amplitude_scale = controls.size
    amplitude_cost = settings.amplitude_penalty * np.sum(controls**2) / amplitude_scale
    amplitude_gradient = (
        2.0 * settings.amplitude_penalty * controls / amplitude_scale
    )

    differences = np.diff(controls, axis=0)
    smooth_scale = max(differences.size, 1)
    smooth_cost = (
        settings.smoothness_penalty * np.sum(differences**2) / smooth_scale
    )
    smooth_gradient = np.zeros_like(controls)
    if len(controls) > 1:
        coefficient = 2.0 * settings.smoothness_penalty / smooth_scale
        smooth_gradient[:-1] += coefficient * (controls[:-1] - controls[1:])
        smooth_gradient[1:] += coefficient * (controls[1:] - controls[:-1])
    return amplitude_cost + smooth_cost, amplitude_gradient + smooth_gradient


def euler_objective_and_gradient(
    controls: RealArray,
    initial_vector: ComplexArray,
    base_generator: csr_matrix,
    control_generators: tuple[csr_matrix, ...],
    target_vector: ComplexArray,
    settings: ControlSettings,
    *,
    base_adjoint: csr_matrix | None = None,
    control_adjoints: tuple[csr_matrix, ...] | None = None,
) -> tuple[float, RealArray, float]:
    """Evaluate the discretized objective and its adjoint gradient.

    The forward model uses small explicit-Euler substeps only during
    optimization.  Final reported curves are recomputed with matrix
    exponentials, so they do not inherit this approximation.
    """

    n_fine_steps = settings.n_segments * settings.substeps_per_segment
    dt = settings.total_time / n_fine_steps
    if base_adjoint is None:
        base_adjoint = base_generator.getH().tocsr()
    if control_adjoints is None:
        control_adjoints = tuple(
            generator.getH().tocsr() for generator in control_generators
        )
    states = np.empty(
        (n_fine_steps + 1, initial_vector.size), dtype=np.complex128
    )
    states[0] = initial_vector

    for fine_index in range(n_fine_steps):
        segment = fine_index // settings.substeps_per_segment
        derivative = base_generator @ states[fine_index]
        for channel, control_generator in enumerate(control_generators):
            derivative += (
                controls[segment, channel]
                * (control_generator @ states[fine_index])
            )
        states[fine_index + 1] = states[fine_index] + dt * derivative

    fidelities = np.real(states @ target_vector.conj())
    running_weight = settings.trajectory_weight / n_fine_steps
    fidelity_objective = (
        settings.final_weight * fidelities[-1]
        + running_weight * np.sum(fidelities[1:])
    )
    regularization, regularization_gradient = _regularization_and_gradient(
        controls, settings
    )
    objective = float(fidelity_objective - regularization)

    gradient = np.zeros_like(controls)
    costate = (
        settings.final_weight + running_weight
    ) * target_vector.copy()

    for fine_index in range(n_fine_steps - 1, -1, -1):
        segment = fine_index // settings.substeps_per_segment
        for channel, control_generator in enumerate(control_generators):
            action = control_generator @ states[fine_index]
            gradient[segment, channel] += dt * np.real(np.vdot(costate, action))

        previous_costate = costate + dt * (base_adjoint @ costate)
        for channel, control_adjoint in enumerate(control_adjoints):
            previous_costate += (
                dt
                * controls[segment, channel]
                * (control_adjoint @ costate)
            )
        if fine_index > 0:
            previous_costate += running_weight * target_vector
        costate = previous_costate

    gradient -= regularization_gradient
    return objective, gradient, float(fidelities[-1])


def optimize_controls(
    settings: ControlSettings,
    *,
    iterations: int = 220,
    learning_rate: float = 20.0,
    seed: int = 5,
    initial_vector: ComplexArray | None = None,
    site_dependent: bool = False,
    initial_scale: float = 0.03,
    initial_controls: RealArray | None = None,
) -> OptimizationResult:
    """Projected gradient descent on loss = -objective.

    By default a small randomized field avoids symmetry-related zero gradients;
    callers may instead supply a warm start. The step size decays as
    1/sqrt(iteration), and fields are clipped to the requested amplitude bound
    after every update.
    """

    base, control_generators, target = build_control_problem(
        settings, site_dependent=site_dependent
    )
    base_adjoint = base.getH().tocsr()
    control_adjoints = tuple(
        generator.getH().tocsr() for generator in control_generators
    )
    if initial_vector is None:
        initial_vector = ensemble_average_initial_state()
    rng = np.random.default_rng(seed)
    expected_shape = (settings.n_segments, len(control_generators))
    if initial_controls is None:
        controls = rng.normal(scale=initial_scale, size=expected_shape)
    else:
        controls = np.asarray(initial_controls, dtype=np.float64).copy()
        if controls.shape != expected_shape:
            raise ValueError(
                f"initial_controls must have shape {expected_shape}, "
                f"not {controls.shape}"
            )

    loss_history = []
    objective_history = []
    gradient_norm_history = []
    best_controls = controls.copy()
    best_objective = -np.inf

    for iteration in range(iterations):
        objective, gradient, _ = euler_objective_and_gradient(
            controls,
            initial_vector,
            base,
            control_generators,
            target,
            settings,
            base_adjoint=base_adjoint,
            control_adjoints=control_adjoints,
        )
        gradient_norm = float(np.linalg.norm(gradient))
        loss_history.append(-objective)
        objective_history.append(objective)
        gradient_norm_history.append(gradient_norm)
        if objective > best_objective:
            best_objective = objective
            best_controls = controls.copy()

        step = learning_rate / np.sqrt(iteration + 1.0)
        controls = np.clip(
            controls + step * gradient,
            -settings.max_amplitude,
            settings.max_amplitude,
        )

    final_objective, _, _ = euler_objective_and_gradient(
        controls,
        initial_vector,
        base,
        control_generators,
        target,
        settings,
        base_adjoint=base_adjoint,
        control_adjoints=control_adjoints,
    )
    if final_objective > best_objective:
        best_controls = controls.copy()

    return OptimizationResult(
        controls=best_controls,
        loss_history=np.asarray(loss_history),
        objective_history=np.asarray(objective_history),
        gradient_norm_history=np.asarray(gradient_norm_history),
    )


def exact_trajectory(
    controls: RealArray,
    initial_vector: ComplexArray,
    settings: ControlSettings,
    points_per_segment: int = 8,
    *,
    site_dependent: bool = False,
) -> TrajectoryResult:
    """Propagate piecewise-constant controls with matrix exponentials."""

    base, control_generators, target = build_control_problem(
        settings, site_dependent=site_dependent
    )
    segment_duration = settings.total_time / settings.n_segments
    current = initial_vector
    times = [0.0]
    fidelities = [float(np.real(np.vdot(target, current)))]

    for segment in range(settings.n_segments):
        generator = base.copy()
        for channel, control_generator in enumerate(control_generators):
            generator += controls[segment, channel] * control_generator
        segment_states = expm_multiply(
            generator,
            current,
            start=0.0,
            stop=segment_duration,
            num=points_per_segment + 1,
            endpoint=True,
            traceA=generator.diagonal().sum(),
        )
        for point in range(1, points_per_segment + 1):
            times.append(
                segment * segment_duration
                + point * segment_duration / points_per_segment
            )
            fidelities.append(
                float(np.real(np.vdot(target, segment_states[point])))
            )
        current = segment_states[-1]

    return TrajectoryResult(
        times=np.asarray(times),
        fidelities=np.clip(np.asarray(fidelities), 0.0, 1.0),
        final_density_vector=current,
    )
