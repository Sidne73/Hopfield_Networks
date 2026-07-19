"""Stroboscopic XXXX-parity measurement and feedback for the cat memory."""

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
    pauli_string,
    random_density_matrices,
    thermal_jump_operators,
)


ComplexArray = NDArray[np.complex128]
RealArray = NDArray[np.float64]


@dataclass(frozen=True)
class FeedbackSettings:
    beta_control: float = 2.0
    engineered_rate: float = 1.0
    dephasing_rate: float = 0.12
    total_time: float = 8.0
    cycle_time: float = 0.25
    points_per_cycle: int = 5
    initial_state_count: int = 24
    initial_seed: int = 17


@dataclass(frozen=True)
class Trajectory:
    times: RealArray
    fidelities: RealArray


@dataclass(frozen=True)
class FeedbackComparison:
    ideal: Trajectory
    noisy_uncontrolled: Trajectory
    noisy_controlled: Trajectory
    initial_fidelity: float
    ideal_final_fidelity: float
    uncontrolled_final_fidelity: float
    controlled_final_fidelity: float
    final_gain: float
    ideal_time_average: float
    uncontrolled_time_average: float
    controlled_time_average: float
    time_average_gain: float


def ensemble_average_initial_state(
    count: int = 24, seed: int = 17
) -> ComplexArray:
    states = random_density_matrices(count, kind="pure", seed=seed)
    return sum(states, start=np.zeros_like(states[0])) / count


def feedback_operators() -> tuple[ComplexArray, ComplexArray, ComplexArray]:
    """Return P_+, P_-, and the conditional Z correction."""

    stabilizer = pauli_string("XXXX")
    identity = np.eye(DIMENSION, dtype=np.complex128)
    positive = 0.5 * (identity + stabilizer)
    negative = 0.5 * (identity - stabilizer)
    correction = pauli_string("ZIII")
    return positive, negative, correction


def apply_measurement_feedback(rho: ComplexArray) -> ComplexArray:
    r"""Apply E(rho)=P+ rho P+ + Z1 P- rho P- Z1."""

    positive, negative, correction = feedback_operators()
    corrected_negative = correction @ negative
    return (
        positive @ rho @ positive
        + corrected_negative @ rho @ corrected_negative.conj().T
    )


def build_generator(
    settings: FeedbackSettings, *, dephasing: bool
) -> csr_matrix:
    hamiltonian = memory_hamiltonian("cat_0011_1100")
    jumps = thermal_jump_operators(
        hamiltonian, settings.beta_control, settings.engineered_rate
    )
    if dephasing:
        jumps += ambient_jump_operators(
            beta_ambient=0.0,
            relaxation_rate=0.0,
            dephasing_rate=settings.dephasing_rate,
        )
    return liouvillian(hamiltonian, jumps)


def _fidelity(rho: ComplexArray) -> float:
    target = get_memory("cat_0011_1100").state
    return float(np.real(np.vdot(target, rho @ target)))


def simulate_uncontrolled(
    settings: FeedbackSettings,
    initial_state: ComplexArray,
    *,
    dephasing: bool,
) -> Trajectory:
    generator = build_generator(settings, dephasing=dephasing)
    cycle_count = round(settings.total_time / settings.cycle_time)
    point_count = cycle_count * settings.points_per_cycle + 1
    times = np.linspace(0.0, settings.total_time, point_count)
    vectors = expm_multiply(
        generator,
        initial_state.reshape(-1, order="F"),
        start=0.0,
        stop=settings.total_time,
        num=point_count,
        endpoint=True,
        traceA=generator.diagonal().sum(),
    )
    target = get_memory("cat_0011_1100").state
    target_vector = np.outer(target, target.conj()).reshape(-1, order="F")
    fidelities = np.real(vectors @ target_vector.conj())
    return Trajectory(times=times, fidelities=np.clip(fidelities, 0.0, 1.0))


def simulate_feedback(
    settings: FeedbackSettings,
    initial_state: ComplexArray,
) -> Trajectory:
    """Evolve continuously and apply ideal feedback at every cycle boundary."""

    ratio = settings.total_time / settings.cycle_time
    cycle_count = round(ratio)
    if not np.isclose(ratio, cycle_count):
        raise ValueError("total_time must be an integer multiple of cycle_time")
    generator = build_generator(settings, dephasing=True)
    current = initial_state.reshape(-1, order="F")
    times = [0.0]
    fidelities = [_fidelity(initial_state)]

    for cycle in range(cycle_count):
        segment = expm_multiply(
            generator,
            current,
            start=0.0,
            stop=settings.cycle_time,
            num=settings.points_per_cycle + 1,
            endpoint=True,
            traceA=generator.diagonal().sum(),
        )
        for point in range(1, settings.points_per_cycle + 1):
            time = (
                cycle * settings.cycle_time
                + point * settings.cycle_time / settings.points_per_cycle
            )
            rho = segment[point].reshape((DIMENSION, DIMENSION), order="F")
            if point == settings.points_per_cycle:
                rho = apply_measurement_feedback(rho)
                current = rho.reshape(-1, order="F")
            times.append(time)
            fidelities.append(_fidelity(rho))

    return Trajectory(
        times=np.asarray(times),
        fidelities=np.clip(np.asarray(fidelities), 0.0, 1.0),
    )


def _time_average(trajectory: Trajectory, total_time: float) -> float:
    return float(np.trapz(trajectory.fidelities, trajectory.times) / total_time)


def compare(
    settings: FeedbackSettings = FeedbackSettings(),
) -> FeedbackComparison:
    initial = ensemble_average_initial_state(
        settings.initial_state_count, settings.initial_seed
    )
    ideal = simulate_uncontrolled(
        settings, initial, dephasing=False
    )
    noisy_uncontrolled = simulate_uncontrolled(
        settings, initial, dephasing=True
    )
    noisy_controlled = simulate_feedback(settings, initial)
    ideal_average = _time_average(ideal, settings.total_time)
    uncontrolled_average = _time_average(noisy_uncontrolled, settings.total_time)
    controlled_average = _time_average(noisy_controlled, settings.total_time)
    return FeedbackComparison(
        ideal=ideal,
        noisy_uncontrolled=noisy_uncontrolled,
        noisy_controlled=noisy_controlled,
        initial_fidelity=float(ideal.fidelities[0]),
        ideal_final_fidelity=float(ideal.fidelities[-1]),
        uncontrolled_final_fidelity=float(noisy_uncontrolled.fidelities[-1]),
        controlled_final_fidelity=float(noisy_controlled.fidelities[-1]),
        final_gain=float(
            noisy_controlled.fidelities[-1]
            - noisy_uncontrolled.fidelities[-1]
        ),
        ideal_time_average=ideal_average,
        uncontrolled_time_average=uncontrolled_average,
        controlled_time_average=controlled_average,
        time_average_gain=controlled_average - uncontrolled_average,
    )

