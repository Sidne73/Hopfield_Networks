"""Exact lossy-ancilla control for the four-qubit coherent cat memory.

The four-qubit system is enlarged by one damped two-level ancilla.  A
resonant exchange converts the phase-error cat state into the target cat state
while exciting the ancilla.  Ancilla relaxation then removes the entropy and
makes the otherwise reversible exchange an autonomous correction process.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import sys

import numpy as np
from numpy.typing import NDArray
from scipy.sparse import csr_matrix
from scipy.sparse.linalg import expm_multiply


PROJECT_ROOT = Path(__file__).resolve().parents[1]
FIRST_SIMULATION = PROJECT_ROOT / "first_simulation"
if str(FIRST_SIMULATION) not in sys.path:
    sys.path.insert(0, str(FIRST_SIMULATION))

from qhn_simulator import (  # noqa: E402
    DIMENSION,
    ambient_jump_operators,
    get_memory,
    liouvillian,
    memory_hamiltonian,
    random_density_matrices,
    thermal_jump_operators,
)


ComplexArray = NDArray[np.complex128]
RealArray = NDArray[np.float64]

ANCILLA_DIMENSION = 2
TOTAL_DIMENSION = DIMENSION * ANCILLA_DIMENSION
I_ANCILLA = np.eye(ANCILLA_DIMENSION, dtype=np.complex128)
ANCILLA_GROUND = np.array([1.0, 0.0], dtype=np.complex128)
ANCILLA_EXCITED = np.array([0.0, 1.0], dtype=np.complex128)
SIGMA_DOWN = np.outer(ANCILLA_GROUND, ANCILLA_EXCITED.conj())
SIGMA_UP = SIGMA_DOWN.conj().T
EXCITED_PROJECTOR = np.outer(ANCILLA_EXCITED, ANCILLA_EXCITED.conj())


@dataclass(frozen=True)
class AncillaSettings:
    """Physical and numerical parameters in units of the retrieval rate."""

    beta_control: float = 2.0
    engineered_rate: float = 1.0
    dephasing_rate: float = 0.12
    ancilla_coupling: float = 2.0
    ancilla_decay_rate: float = 8.0
    ancilla_frequency: float = 2.0
    total_time: float = 8.0
    n_times: int = 161
    initial_state_count: int = 24
    initial_seed: int = 17


@dataclass(frozen=True)
class AncillaTrajectory:
    """System fidelity and ancilla excitation along an exact trajectory."""

    times: RealArray
    fidelities: RealArray
    ancilla_excited_populations: RealArray
    final_density_matrix: ComplexArray


@dataclass(frozen=True)
class ComparisonResult:
    """Paired trajectories and summary metrics for one parameter set."""

    uncontrolled: AncillaTrajectory
    controlled: AncillaTrajectory
    initial_fidelity: float
    uncontrolled_final_fidelity: float
    controlled_final_fidelity: float
    final_fidelity_gain: float
    uncontrolled_time_average: float
    controlled_time_average: float
    time_average_gain: float
    peak_ancilla_excitation: float


def cat_phase_states() -> tuple[ComplexArray, ComplexArray]:
    """Return the target cat state and its orthogonal phase-error partner."""

    target = get_memory("cat_0011_1100").state
    error = np.zeros(DIMENSION, dtype=np.complex128)
    error[0b0011] = 1.0 / np.sqrt(2.0)
    error[0b1100] = -1.0 / np.sqrt(2.0)
    return target, error


def ensemble_average_initial_system_state(
    count: int = 24, seed: int = 17
) -> ComplexArray:
    """Average a reproducible ensemble of Haar-random pure system states."""

    states = random_density_matrices(count, kind="pure", seed=seed)
    return sum(states, start=np.zeros_like(states[0])) / count


def initial_joint_density_matrix(settings: AncillaSettings) -> ComplexArray:
    """Return the mean system input tensored with a ground-state ancilla."""

    system_state = ensemble_average_initial_system_state(
        settings.initial_state_count, settings.initial_seed
    )
    ancilla_ground = np.outer(ANCILLA_GROUND, ANCILLA_GROUND.conj())
    return np.kron(system_state, ancilla_ground)


def correction_transition_operator() -> ComplexArray:
    r"""Return tau_- = |C_+><C_-| on the four-qubit system."""

    target, error = cat_phase_states()
    return np.outer(target, error.conj())


def build_joint_model(
    settings: AncillaSettings,
    *,
    controlled: bool,
) -> tuple[csr_matrix, ComplexArray, ComplexArray]:
    """Construct the exact joint Liouvillian and two measurement projectors."""

    if settings.engineered_rate < 0.0:
        raise ValueError("engineered_rate must be non-negative")
    if settings.dephasing_rate < 0.0:
        raise ValueError("dephasing_rate must be non-negative")
    if settings.ancilla_coupling < 0.0:
        raise ValueError("ancilla_coupling must be non-negative")
    if settings.ancilla_decay_rate <= 0.0:
        raise ValueError("ancilla_decay_rate must be positive")
    if settings.ancilla_frequency <= 0.0:
        raise ValueError("ancilla_frequency must be positive")

    system_hamiltonian = memory_hamiltonian("cat_0011_1100")
    joint_hamiltonian = np.kron(system_hamiltonian, I_ANCILLA)
    joint_hamiltonian += settings.ancilla_frequency * np.kron(
        np.eye(DIMENSION, dtype=np.complex128), EXCITED_PROJECTOR
    )

    if controlled and settings.ancilla_coupling > 0.0:
        tau_minus = correction_transition_operator()
        exchange = np.kron(tau_minus, SIGMA_UP)
        joint_hamiltonian += settings.ancilla_coupling * (
            exchange + exchange.conj().T
        )

    system_jumps: tuple[ComplexArray, ...] = ()
    if settings.engineered_rate > 0.0:
        system_jumps += thermal_jump_operators(
            system_hamiltonian,
            settings.beta_control,
            settings.engineered_rate,
        )
    if settings.dephasing_rate > 0.0:
        system_jumps += ambient_jump_operators(
            beta_ambient=0.0,
            relaxation_rate=0.0,
            dephasing_rate=settings.dephasing_rate,
        )

    joint_jumps = [np.kron(jump, I_ANCILLA) for jump in system_jumps]
    joint_jumps.append(
        np.sqrt(settings.ancilla_decay_rate)
        * np.kron(np.eye(DIMENSION, dtype=np.complex128), SIGMA_DOWN)
    )

    target, _ = cat_phase_states()
    target_projector = np.kron(
        np.outer(target, target.conj()), I_ANCILLA
    )
    ancilla_excited_projector = np.kron(
        np.eye(DIMENSION, dtype=np.complex128), EXCITED_PROJECTOR
    )
    return (
        liouvillian(joint_hamiltonian, tuple(joint_jumps)),
        target_projector,
        ancilla_excited_projector,
    )


def simulate(
    settings: AncillaSettings,
    *,
    controlled: bool,
    initial_density_matrix: ComplexArray | None = None,
) -> AncillaTrajectory:
    """Propagate the full system-plus-ancilla density matrix exactly."""

    generator, target_projector, excited_projector = build_joint_model(
        settings, controlled=controlled
    )
    if initial_density_matrix is None:
        initial_density_matrix = initial_joint_density_matrix(settings)
    if initial_density_matrix.shape != (TOTAL_DIMENSION, TOTAL_DIMENSION):
        raise ValueError(
            "initial_density_matrix must have shape "
            f"{(TOTAL_DIMENSION, TOTAL_DIMENSION)}"
        )

    initial_vector = initial_density_matrix.reshape(-1, order="F")
    times = np.linspace(0.0, settings.total_time, settings.n_times)
    vectors = expm_multiply(
        generator,
        initial_vector,
        start=0.0,
        stop=settings.total_time,
        num=settings.n_times,
        endpoint=True,
        traceA=generator.diagonal().sum(),
    )
    target_vector = target_projector.reshape(-1, order="F")
    excited_vector = excited_projector.reshape(-1, order="F")
    fidelities = np.real(vectors @ target_vector.conj())
    excited_populations = np.real(vectors @ excited_vector.conj())
    final_density = vectors[-1].reshape(
        (TOTAL_DIMENSION, TOTAL_DIMENSION), order="F"
    )
    return AncillaTrajectory(
        times=times,
        fidelities=np.clip(fidelities, 0.0, 1.0),
        ancilla_excited_populations=np.clip(excited_populations, 0.0, 1.0),
        final_density_matrix=final_density,
    )


def compare(settings: AncillaSettings = AncillaSettings()) -> ComparisonResult:
    """Run the paired comparison and calculate the reported metrics."""

    initial = initial_joint_density_matrix(settings)
    uncontrolled = simulate(
        settings, controlled=False, initial_density_matrix=initial
    )
    controlled = simulate(
        settings, controlled=True, initial_density_matrix=initial
    )
    uncontrolled_average = float(
        np.trapz(uncontrolled.fidelities, uncontrolled.times)
        / settings.total_time
    )
    controlled_average = float(
        np.trapz(controlled.fidelities, controlled.times)
        / settings.total_time
    )
    return ComparisonResult(
        uncontrolled=uncontrolled,
        controlled=controlled,
        initial_fidelity=float(uncontrolled.fidelities[0]),
        uncontrolled_final_fidelity=float(uncontrolled.fidelities[-1]),
        controlled_final_fidelity=float(controlled.fidelities[-1]),
        final_fidelity_gain=float(
            controlled.fidelities[-1] - uncontrolled.fidelities[-1]
        ),
        uncontrolled_time_average=uncontrolled_average,
        controlled_time_average=controlled_average,
        time_average_gain=controlled_average - uncontrolled_average,
        peak_ancilla_excitation=float(
            np.max(controlled.ancilla_excited_populations)
        ),
    )
