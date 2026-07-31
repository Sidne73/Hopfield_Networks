"""Exact population-sector Lindblad model for tagged Hopfield cats.

The Hamiltonians are sums of commuting Pauli stabilizers.  For initial states
diagonal in their common eigenbasis, energy-resolved Pauli Davies jumps keep
the state diagonal.  The Lindblad equation therefore reduces exactly to a
continuous-time Markov equation on 16 states (four qubits) or 32 states (five
qubits).  Target-cat fidelity is one of these populations.
"""

from __future__ import annotations

from dataclasses import dataclass
from itertools import product
from typing import Iterable

import numpy as np
from numpy.typing import NDArray


RealArray = NDArray[np.float64]


@dataclass(frozen=True)
class ModelSpec:
    key: str
    title: str
    n_qubits: int
    basis_operators: tuple[str, ...]
    hamiltonian_operators: tuple[str, ...]
    bath_sites: tuple[int, ...]
    target_index: int
    noise_support: str


MODEL_SPECS = {
    "no_ancilla": ModelSpec(
        key="no_ancilla",
        title="No ancilla",
        n_qubits=4,
        basis_operators=("ZZII", "IIZZ", "XXXX", "ZIZI"),
        hamiltonian_operators=("ZZII", "IIZZ", "XXXX"),
        bath_sites=(0, 1, 2, 3),
        target_index=0,
        noise_support="all",
    ),
    "fully_protected_ancilla": ModelSpec(
        key="fully_protected_ancilla",
        title="Fully protected ancilla (always right)",
        n_qubits=5,
        basis_operators=("ZZIII", "IIZZI", "XXXXI", "ZIZIZ", "IIIIZ"),
        hamiltonian_operators=("ZZIII", "IIZZI", "XXXXI", "ZIZIZ"),
        bath_sites=(0, 1, 2, 3),
        target_index=0,
        noise_support="correct_tag",
    ),
    "protected_noisy_ancilla": ModelSpec(
        key="protected_noisy_ancilla",
        title="Protected ancilla (initially noisy)",
        n_qubits=5,
        basis_operators=("ZZIII", "IIZZI", "XXXXI", "ZIZIZ", "IIIIZ"),
        hamiltonian_operators=("ZZIII", "IIZZI", "XXXXI", "ZIZIZ"),
        bath_sites=(0, 1, 2, 3),
        target_index=0,
        noise_support="all",
    ),
    "unprotected_noisy_ancilla": ModelSpec(
        key="unprotected_noisy_ancilla",
        title="Unprotected ancilla (initially noisy and bath-coupled)",
        n_qubits=5,
        basis_operators=("ZZIII", "IIZZI", "XXXXI", "ZIZIZ", "IIIIZ"),
        hamiltonian_operators=("ZZIII", "IIZZI", "XXXXI", "ZIZIZ"),
        bath_sites=(0, 1, 2, 3, 4),
        target_index=0,
        noise_support="all",
    ),
}


def anticommutes(left: str, right: str) -> bool:
    """Return whether two I/X/Y/Z Pauli strings anticommute."""

    if len(left) != len(right):
        raise ValueError("Pauli strings must have equal length")
    parity = sum(a != "I" and b != "I" and a != b for a, b in zip(left, right))
    return bool(parity % 2)


def single_site_pauli(n_qubits: int, site: int, axis: str) -> str:
    label = ["I"] * n_qubits
    label[site] = axis
    return "".join(label)


def fermi_rate(delta_energy: float, beta: float, rate: float = 1.0) -> float:
    """Bounded detailed-balance rate used by the parent repository."""

    x = beta * delta_energy
    if x >= 0.0:
        small = np.exp(-x)
        return float(rate * small / (1.0 + small))
    small = np.exp(x)
    return float(rate / (1.0 + small))


def state_bits(index: int, count: int) -> tuple[int, ...]:
    return tuple((index >> bit) & 1 for bit in range(count))


def hamiltonian_coefficients(spec: ModelSpec, j: float, k: float, g: float) -> RealArray:
    if spec.n_qubits == 4:
        return np.asarray([j, j, k], dtype=float)
    return np.asarray([j, j, k, g], dtype=float)


def energies(spec: ModelSpec, j: float, k: float, g: float) -> RealArray:
    coefficients = hamiltonian_coefficients(spec, j, k, g)
    dimension = 2 ** spec.n_qubits
    values = np.empty(dimension, dtype=float)
    for index in range(dimension):
        bits = state_bits(index, len(spec.basis_operators))
        signs = 1.0 - 2.0 * np.asarray(bits[: len(coefficients)], dtype=float)
        values[index] = -float(coefficients @ signs)
    return values


def bath_paulis(spec: ModelSpec) -> tuple[str, ...]:
    return tuple(
        single_site_pauli(spec.n_qubits, site, axis)
        for site, axis in product(spec.bath_sites, "XYZ")
    )


def transition_generator(
    spec: ModelSpec,
    *,
    j: float,
    k: float,
    g: float,
    beta: float,
    rate: float = 1.0,
) -> tuple[RealArray, RealArray]:
    """Build Q for dp/dt=Qp from energy-resolved local Pauli jumps."""

    if min(j, k, beta, rate) <= 0.0 or (spec.n_qubits == 5 and g <= 0.0):
        raise ValueError("j, k, g, beta, and rate must be positive")
    values = energies(spec, j, k, g)
    dimension = values.size
    generator = np.zeros((dimension, dimension), dtype=float)
    for pauli in bath_paulis(spec):
        mask = 0
        for bit, basis_operator in enumerate(spec.basis_operators):
            if anticommutes(pauli, basis_operator):
                mask |= 1 << bit
        if mask == 0:
            continue
        for initial in range(dimension):
            final = initial ^ mask
            rate_value = fermi_rate(values[final] - values[initial], beta, rate)
            generator[final, initial] += rate_value
            generator[initial, initial] -= rate_value
    return generator, values


def gibbs_probabilities(values: RealArray, beta: float) -> RealArray:
    shifted = values - values.min()
    weights = np.exp(-beta * shifted)
    return weights / weights.sum()


def endpoint_populations(spec: ModelSpec) -> tuple[RealArray, RealArray]:
    """Return the perfect target and ensemble-mean random-noise endpoints."""

    dimension = 2 ** spec.n_qubits
    target = np.zeros(dimension, dtype=float)
    target[spec.target_index] = 1.0
    if spec.noise_support == "all":
        noise = np.full(dimension, 1.0 / dimension, dtype=float)
    elif spec.noise_support == "correct_tag":
        # The last basis bit is Z5.  Bit 0 is the correct |0> tag sector.
        indices = [index for index in range(dimension) if ((index >> 4) & 1) == 0]
        noise = np.zeros(dimension, dtype=float)
        noise[indices] = 1.0 / len(indices)
    else:
        raise ValueError(f"unknown noise support {spec.noise_support}")
    return target, noise


@dataclass(frozen=True)
class SpectralSolution:
    eigenvalues: RealArray
    target_coefficients: RealArray
    noise_coefficients: RealArray
    spectral_gap: float
    fastest_rate: float

    def coefficients(self, eta: float) -> RealArray:
        return (1.0 - eta) * self.target_coefficients + eta * self.noise_coefficients

    def fidelity(self, times: RealArray, eta: float) -> RealArray:
        coefficients = self.coefficients(eta)
        exponentials = np.exp(np.outer(np.asarray(times, dtype=float), self.eigenvalues))
        return np.real_if_close(exponentials @ coefficients).astype(float)

    def derivative(self, times: RealArray, eta: float) -> RealArray:
        coefficients = self.coefficients(eta) * self.eigenvalues
        exponentials = np.exp(np.outer(np.asarray(times, dtype=float), self.eigenvalues))
        return np.real_if_close(exponentials @ coefficients).astype(float)

    def equilibrium_fidelity(self, eta: float) -> float:
        zero = np.abs(self.eigenvalues) < 1e-11
        return float(self.coefficients(eta)[zero].sum())


def spectral_solution(
    generator: RealArray,
    values: RealArray,
    beta: float,
    target_index: int,
    target_population: RealArray,
    noise_population: RealArray,
) -> SpectralSolution:
    """Diagonalize a reversible Markov generator in a symmetric basis."""

    stationary = gibbs_probabilities(values, beta)
    sqrt_stationary = np.sqrt(stationary)
    symmetric = (
        generator * sqrt_stationary[np.newaxis, :]
    ) / sqrt_stationary[:, np.newaxis]
    symmetric = 0.5 * (symmetric + symmetric.T)
    eigenvalues, eigenvectors = np.linalg.eigh(symmetric)
    eigenvalues[np.abs(eigenvalues) < 1e-12] = 0.0

    def target_coefficients(initial: RealArray) -> RealArray:
        transformed = initial / sqrt_stationary
        projections = eigenvectors.T @ transformed
        return sqrt_stationary[target_index] * eigenvectors[target_index, :] * projections

    negative = -eigenvalues[eigenvalues < -1e-11]
    gap = float(negative.min()) if negative.size else np.inf
    fastest = float(negative.max()) if negative.size else 1.0
    return SpectralSolution(
        eigenvalues=eigenvalues,
        target_coefficients=target_coefficients(target_population),
        noise_coefficients=target_coefficients(noise_population),
        spectral_gap=gap,
        fastest_rate=fastest,
    )


def adaptive_times(solution: SpectralSolution, points: int = 520) -> RealArray:
    start = max(1e-7, 1e-5 / solution.fastest_rate)
    stop = max(20.0, 16.0 / solution.spectral_gap)
    return np.concatenate(([0.0], np.geomspace(start, stop, points)))


def interpolate_crossing(times: RealArray, values: RealArray, threshold: float) -> float:
    """First downward crossing of threshold, using log-time interpolation."""

    hits = np.flatnonzero(values <= threshold)
    if not hits.size:
        return float("nan")
    right = int(hits[0])
    if right == 0:
        return float(times[0])
    left = right - 1
    y0, y1 = values[left], values[right]
    if np.isclose(y0, y1):
        return float(times[right])
    fraction = float((threshold - y0) / (y1 - y0))
    if times[left] > 0.0:
        return float(np.exp(np.log(times[left]) + fraction * (np.log(times[right]) - np.log(times[left]))))
    return float(times[left] + fraction * (times[right] - times[left]))


def classify_trajectory(solution: SpectralSolution, eta: float) -> dict[str, float | int | str]:
    times = adaptive_times(solution)
    fidelity = solution.fidelity(times, eta)
    initial = float(fidelity[0])
    equilibrium = solution.equilibrium_fidelity(eta)
    peak_index = int(np.argmax(fidelity))
    peak = float(fidelity[peak_index])
    peak_time = float(times[peak_index])
    tolerance = 2e-7

    if peak > max(initial, equilibrium) + tolerance and 0 < peak_index < len(times) - 1:
        regime = 3
        regime_name = "increase_then_decrease"
    elif equilibrium > initial + tolerance:
        regime = 2
        regime_name = "monotonic_increase"
        peak = equilibrium
        peak_time = float("inf")
    else:
        regime = 1
        regime_name = "monotonic_decrease"
        peak = initial
        peak_time = 0.0

    peak_to_1e = float("nan")
    thermalization_5pct = float("nan")
    if regime == 3:
        post_times = times[peak_index:]
        post_values = fidelity[peak_index:]
        amplitude = peak - equilibrium
        one_e_threshold = equilibrium + amplitude / np.e
        crossing = interpolate_crossing(post_times, post_values, one_e_threshold)
        peak_to_1e = crossing - peak_time if np.isfinite(crossing) else float("nan")
        thermal_threshold = equilibrium + 0.05 * amplitude
        thermalization_5pct = interpolate_crossing(post_times, post_values, thermal_threshold)

    derivative = solution.derivative(times, eta)
    significant_signs = np.sign(derivative[np.abs(derivative) > 1e-9])
    compressed_signs = significant_signs[
        np.concatenate(([True], significant_signs[1:] != significant_signs[:-1]))
    ] if significant_signs.size else significant_signs
    sign_changes = max(0, int(compressed_signs.size) - 1)
    if regime == 1:
        strict_requested_shape = bool(np.all(derivative <= 1e-9))
    elif regime == 2:
        strict_requested_shape = bool(np.all(derivative >= -1e-9))
    else:
        strict_requested_shape = bool(
            compressed_signs.size <= 2
            and compressed_signs.size > 0
            and compressed_signs[0] > 0
            and compressed_signs[-1] < 0
        )
    return {
        "regime": regime,
        "regime_name": regime_name,
        "initial_fidelity": initial,
        "equilibrium_fidelity": equilibrium,
        "peak_fidelity": peak,
        "peak_time": peak_time,
        "peak_to_1e_time": peak_to_1e,
        "thermalization_time_5pct": thermalization_5pct,
        "spectral_gap": solution.spectral_gap,
        "derivative_sign_changes": sign_changes,
        "strict_requested_shape": strict_requested_shape,
    }


def solve_model(
    model_key: str,
    *,
    j: float,
    k: float,
    g: float,
    beta: float,
) -> SpectralSolution:
    spec = MODEL_SPECS[model_key]
    generator, values = transition_generator(spec, j=j, k=k, g=g, beta=beta)
    target, noise = endpoint_populations(spec)
    return spectral_solution(generator, values, beta, spec.target_index, target, noise)


def bit_flip_cue_population(probability: float) -> RealArray:
    """Independent X-error cue used to validate against the parent study."""

    spec = MODEL_SPECS["no_ancilla"]
    population = np.zeros(16, dtype=float)
    for error_axes in product(("I", "X"), repeat=4):
        weight = 1.0
        for axis in error_axes:
            weight *= probability if axis == "X" else 1.0 - probability
        pauli = "".join(error_axes)
        mask = 0
        for bit, basis_operator in enumerate(spec.basis_operators):
            if anticommutes(pauli, basis_operator):
                mask |= 1 << bit
        population[mask] += weight
    return population


def propagate_custom_population(
    spec: ModelSpec,
    initial: RealArray,
    *,
    j: float,
    k: float,
    g: float,
    beta: float,
    times: Iterable[float],
) -> RealArray:
    generator, values = transition_generator(spec, j=j, k=k, g=g, beta=beta)
    zeros = np.zeros_like(initial)
    solution = spectral_solution(generator, values, beta, spec.target_index, initial, zeros)
    return solution.fidelity(np.asarray(tuple(times), dtype=float), eta=0.0)
