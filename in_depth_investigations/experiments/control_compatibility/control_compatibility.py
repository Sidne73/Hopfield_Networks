"""Memory-manifold compatibility of parity-only phase-error feedback."""

from __future__ import annotations

from dataclasses import dataclass
from itertools import combinations

import numpy as np
from numpy.typing import NDArray


ComplexArray = NDArray[np.complex128]
RealArray = NDArray[np.float64]

N_QUBITS = 4
DIMENSION = 2**N_QUBITS
I2 = np.eye(2, dtype=np.complex128)
Z = np.array([[1.0, 0.0], [0.0, -1.0]], dtype=np.complex128)


@dataclass(frozen=True)
class CompatibilitySettings:
    dephasing_rate: float = 0.12
    cycle_time: float = 0.25
    total_time: float = 8.0


@dataclass(frozen=True)
class CompatibilityResult:
    times: RealArray
    ideal_basis_fidelity: RealArray
    uncontrolled_basis_fidelity: RealArray
    parity_basis_fidelity: RealArray
    oracle_basis_fidelity: RealArray
    ideal_superposition_fidelity: RealArray
    uncontrolled_superposition_fidelity: RealArray
    parity_superposition_fidelity: RealArray
    oracle_superposition_fidelity: RealArray
    parity_logical_coherence: RealArray
    final_pairwise_coherence_matrix: RealArray


def _kron_all(operators: list[ComplexArray]) -> ComplexArray:
    result = operators[0]
    for operator in operators[1:]:
        result = np.kron(result, operator)
    return result


def z_string(sites: tuple[int, ...]) -> ComplexArray:
    operators = [I2] * N_QUBITS
    for site in sites:
        operators[site] = Z
    return _kron_all(operators)


def cat_state(bit_pattern: int) -> ComplexArray:
    complement = bit_pattern ^ (DIMENSION - 1)
    state = np.zeros(DIMENSION, dtype=np.complex128)
    state[bit_pattern] = 1.0 / np.sqrt(2.0)
    state[complement] = 1.0 / np.sqrt(2.0)
    return state


def stored_memories() -> tuple[ComplexArray, ...]:
    """Four orthogonal complement-symmetric cat memories."""

    return tuple(cat_state(pattern) for pattern in (0b0000, 0b0011, 0b0101, 0b0110))


def coherent_memory_superposition(memories: tuple[ComplexArray, ...]) -> ComplexArray:
    state = sum(memories, start=np.zeros(DIMENSION, dtype=np.complex128))
    return state / np.linalg.norm(state)


def error_subsets() -> tuple[tuple[int, ...], ...]:
    subsets: list[tuple[int, ...]] = []
    for weight in range(N_QUBITS + 1):
        subsets.extend(combinations(range(N_QUBITS), weight))
    return tuple(subsets)


def phase_flip_probability(rate: float, duration: float) -> float:
    """Pauli-flip probability equivalent to exp(duration * rate D[Z])."""

    return float(0.5 * (1.0 - np.exp(-2.0 * rate * duration)))


def apply_cycle(
    rho: ComplexArray,
    settings: CompatibilitySettings,
    mode: str,
) -> ComplexArray:
    """Apply one exact dephasing cycle and the selected recovery rule.

    Modes are ``uncontrolled``, ``parity`` and ``oracle``. The oracle knows the
    complete error subset and is an upper bound rather than a proposed device.
    """

    if mode not in {"uncontrolled", "parity", "oracle"}:
        raise ValueError("mode must be uncontrolled, parity or oracle")
    probability = phase_flip_probability(
        settings.dephasing_rate, settings.cycle_time
    )
    output = np.zeros_like(rho)
    z_first = z_string((0,))

    for subset in error_subsets():
        weight = len(subset)
        branch_probability = probability**weight * (1.0 - probability) ** (
            N_QUBITS - weight
        )
        error = z_string(subset)
        recovery = np.eye(DIMENSION, dtype=np.complex128)
        if mode == "parity" and weight % 2 == 1:
            recovery = z_first
        elif mode == "oracle":
            recovery = error
        branch = recovery @ error
        output += branch_probability * branch @ rho @ branch.conj().T
    return output


def apply_partially_resolved_cycle(
    rho: ComplexArray,
    settings: CompatibilitySettings,
    resolution_probability: float,
) -> ComplexArray:
    """Interpolate between parity recovery and branch-aware reversal.

    ``resolution_probability`` is the probability that an external record
    reveals the complete simulated phase-error subset. For the four-cat
    ``[[4,2,2]]`` manifold this information cannot be extracted by a
    post-noise system-only syndrome: all single-Z errors occupy the same
    syndrome space. Otherwise the controller obtains only parity.
    """

    if not 0.0 <= resolution_probability <= 1.0:
        raise ValueError("resolution_probability must lie in [0, 1]")
    parity_output = apply_cycle(rho, settings, "parity")
    oracle_output = apply_cycle(rho, settings, "oracle")
    return (
        (1.0 - resolution_probability) * parity_output
        + resolution_probability * oracle_output
    )


def _state_fidelity(rho: ComplexArray, state: ComplexArray) -> float:
    return float(np.real(np.vdot(state, rho @ state)))


def _mean_basis_fidelity(
    states: list[ComplexArray], memories: tuple[ComplexArray, ...]
) -> float:
    return float(
        np.mean(
            [_state_fidelity(rho, memory) for rho, memory in zip(states, memories)]
        )
    )


def _logical_coherence(
    rho: ComplexArray, memories: tuple[ComplexArray, ...]
) -> float:
    total = 0.0
    count = 0
    for left in range(len(memories)):
        for right in range(left + 1, len(memories)):
            total += abs(np.vdot(memories[left], rho @ memories[right]))
            count += 1
    initial_pair_coherence = 1.0 / len(memories)
    return float(total / (count * initial_pair_coherence))


def pairwise_coherence_matrix(
    rho: ComplexArray, memories: tuple[ComplexArray, ...]
) -> RealArray:
    count = len(memories)
    matrix = np.zeros((count, count), dtype=np.float64)
    normalization = 1.0 / count
    for left in range(count):
        for right in range(count):
            matrix[left, right] = (
                abs(np.vdot(memories[left], rho @ memories[right])) / normalization
            )
    return matrix


def simulate(
    settings: CompatibilitySettings = CompatibilitySettings(),
) -> CompatibilityResult:
    ratio = settings.total_time / settings.cycle_time
    cycle_count = round(ratio)
    if not np.isclose(ratio, cycle_count):
        raise ValueError("total_time must be an integer multiple of cycle_time")

    memories = stored_memories()
    superposition = coherent_memory_superposition(memories)
    basis_initial = [np.outer(state, state.conj()) for state in memories]
    superposition_initial = np.outer(superposition, superposition.conj())
    basis_states = {
        mode: [rho.copy() for rho in basis_initial]
        for mode in ("uncontrolled", "parity", "oracle")
    }
    superposition_states = {
        mode: superposition_initial.copy()
        for mode in ("uncontrolled", "parity", "oracle")
    }

    times = np.linspace(0.0, settings.total_time, cycle_count + 1)
    basis_history = {
        mode: [_mean_basis_fidelity(basis_states[mode], memories)]
        for mode in basis_states
    }
    superposition_history = {
        mode: [_state_fidelity(superposition_states[mode], superposition)]
        for mode in superposition_states
    }
    coherence_history = [_logical_coherence(superposition_states["parity"], memories)]

    for _ in range(cycle_count):
        for mode in basis_states:
            basis_states[mode] = [
                apply_cycle(rho, settings, mode) for rho in basis_states[mode]
            ]
            superposition_states[mode] = apply_cycle(
                superposition_states[mode], settings, mode
            )
            basis_history[mode].append(
                _mean_basis_fidelity(basis_states[mode], memories)
            )
            superposition_history[mode].append(
                _state_fidelity(superposition_states[mode], superposition)
            )
        coherence_history.append(
            _logical_coherence(superposition_states["parity"], memories)
        )

    ones = np.ones_like(times)
    return CompatibilityResult(
        times=times,
        ideal_basis_fidelity=ones.copy(),
        uncontrolled_basis_fidelity=np.asarray(basis_history["uncontrolled"]),
        parity_basis_fidelity=np.asarray(basis_history["parity"]),
        oracle_basis_fidelity=np.asarray(basis_history["oracle"]),
        ideal_superposition_fidelity=ones.copy(),
        uncontrolled_superposition_fidelity=np.asarray(
            superposition_history["uncontrolled"]
        ),
        parity_superposition_fidelity=np.asarray(superposition_history["parity"]),
        oracle_superposition_fidelity=np.asarray(superposition_history["oracle"]),
        parity_logical_coherence=np.asarray(coherence_history),
        final_pairwise_coherence_matrix=pairwise_coherence_matrix(
            superposition_states["parity"], memories
        ),
    )
