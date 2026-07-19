"""Direct coherent XXXX control for the four-qubit cat memory."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import sys

import numpy as np
from numpy.typing import NDArray
from scipy.sparse.linalg import expm_multiply


PROJECT_ROOT = Path(__file__).resolve().parents[1]
FIRST_SIMULATION = PROJECT_ROOT / "first_simulation"
if str(FIRST_SIMULATION) not in sys.path:
    sys.path.insert(0, str(FIRST_SIMULATION))

from qhn_simulator import (  # noqa: E402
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
class NonlocalSettings:
    beta_control: float = 2.0
    engineered_rate: float = 1.0
    dephasing_rate: float = 0.12
    control_strength: float = 2.0
    total_time: float = 8.0
    n_times: int = 161
    initial_state_count: int = 24
    initial_seed: int = 17


@dataclass(frozen=True)
class Trajectory:
    times: RealArray
    fidelities: RealArray


@dataclass(frozen=True)
class NonlocalComparison:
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
    maximum_trajectory_difference: float


def ensemble_average_initial_state(
    count: int = 24, seed: int = 17
) -> ComplexArray:
    states = random_density_matrices(count, kind="pure", seed=seed)
    return sum(states, start=np.zeros_like(states[0])) / count


def build_generator(
    settings: NonlocalSettings,
    *,
    dephasing: bool,
    controlled: bool,
):
    """Keep bath operators fixed while adding the external XXXX Hamiltonian."""

    memory_hamiltonian_matrix = memory_hamiltonian("cat_0011_1100")
    total_hamiltonian = memory_hamiltonian_matrix.copy()
    if controlled:
        total_hamiltonian -= settings.control_strength * pauli_string("XXXX")

    jumps = thermal_jump_operators(
        memory_hamiltonian_matrix,
        settings.beta_control,
        settings.engineered_rate,
    )
    if dephasing:
        jumps += ambient_jump_operators(
            beta_ambient=0.0,
            relaxation_rate=0.0,
            dephasing_rate=settings.dephasing_rate,
        )
    return liouvillian(total_hamiltonian, jumps)


def simulate(
    settings: NonlocalSettings,
    initial_state: ComplexArray,
    *,
    dephasing: bool,
    controlled: bool,
) -> Trajectory:
    generator = build_generator(
        settings, dephasing=dephasing, controlled=controlled
    )
    times = np.linspace(0.0, settings.total_time, settings.n_times)
    vectors = expm_multiply(
        generator,
        initial_state.reshape(-1, order="F"),
        start=0.0,
        stop=settings.total_time,
        num=settings.n_times,
        endpoint=True,
        traceA=generator.diagonal().sum(),
    )
    target = get_memory("cat_0011_1100").state
    target_vector = np.outer(target, target.conj()).reshape(-1, order="F")
    fidelities = np.real(vectors @ target_vector.conj())
    return Trajectory(times=times, fidelities=np.clip(fidelities, 0.0, 1.0))


def _time_average(trajectory: Trajectory, total_time: float) -> float:
    return float(np.trapz(trajectory.fidelities, trajectory.times) / total_time)


def compare(
    settings: NonlocalSettings = NonlocalSettings(),
) -> NonlocalComparison:
    initial = ensemble_average_initial_state(
        settings.initial_state_count, settings.initial_seed
    )
    ideal = simulate(
        settings, initial, dephasing=False, controlled=False
    )
    noisy_uncontrolled = simulate(
        settings, initial, dephasing=True, controlled=False
    )
    noisy_controlled = simulate(
        settings, initial, dephasing=True, controlled=True
    )
    ideal_average = _time_average(ideal, settings.total_time)
    uncontrolled_average = _time_average(noisy_uncontrolled, settings.total_time)
    controlled_average = _time_average(noisy_controlled, settings.total_time)
    difference = noisy_controlled.fidelities - noisy_uncontrolled.fidelities
    return NonlocalComparison(
        ideal=ideal,
        noisy_uncontrolled=noisy_uncontrolled,
        noisy_controlled=noisy_controlled,
        initial_fidelity=float(ideal.fidelities[0]),
        ideal_final_fidelity=float(ideal.fidelities[-1]),
        uncontrolled_final_fidelity=float(noisy_uncontrolled.fidelities[-1]),
        controlled_final_fidelity=float(noisy_controlled.fidelities[-1]),
        final_gain=float(difference[-1]),
        ideal_time_average=ideal_average,
        uncontrolled_time_average=uncontrolled_average,
        controlled_time_average=controlled_average,
        time_average_gain=controlled_average - uncontrolled_average,
        maximum_trajectory_difference=float(np.max(np.abs(difference))),
    )

