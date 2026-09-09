"""Exact signature-class reduction of a multi-memory quantum Hopfield model.

The model is the no-ancilla continuation of ``generic_two_memory_scaling``.
It keeps the Hebbian Ising Hamiltonian, the global-X cat stabilizer, and local
Pauli Glauber/Davies population dynamics.  No mean-field closure is used.
"""

from __future__ import annotations

from dataclasses import dataclass
from itertools import product
from math import comb, prod
from typing import Sequence

import numpy as np
from numpy.typing import NDArray
from scipy.sparse import csc_matrix
from scipy.sparse.linalg import expm_multiply
from scipy.special import expit


IntArray = NDArray[np.int64]
RealArray = NDArray[np.float64]


@dataclass(frozen=True)
class PatternCodebook:
    """A set of distinct bipolar patterns, with cat complements identified."""

    patterns: IntArray
    seed: int | None = None

    def __post_init__(self) -> None:
        patterns = np.asarray(self.patterns, dtype=np.int8)
        if patterns.ndim != 2:
            raise ValueError("patterns must have shape (memory_count, n_qubits)")
        if patterns.shape[0] < 2 or patterns.shape[1] < 2:
            raise ValueError("at least two memories and two qubits are required")
        if not np.all(np.isin(patterns, (-1, 1))):
            raise ValueError("patterns must contain only -1 and +1")
        for left in range(patterns.shape[0]):
            for right in range(left):
                if np.array_equal(patterns[left], patterns[right]) or np.array_equal(
                    patterns[left], -patterns[right]
                ):
                    raise ValueError("memories must be distinct modulo global inversion")
        object.__setattr__(self, "patterns", patterns)

    @property
    def memory_count(self) -> int:
        return int(self.patterns.shape[0])

    @property
    def n_qubits(self) -> int:
        return int(self.patterns.shape[1])

    @property
    def gauged_patterns(self) -> IntArray:
        """Gauge memory zero to all +1 without changing Hebbian physics."""

        return (self.patterns * self.patterns[0][None, :]).astype(np.int8)

    @property
    def signatures(self) -> tuple[tuple[int, ...], ...]:
        gauged = self.gauged_patterns
        return tuple(tuple(int(value) for value in gauged[1:, site]) for site in range(self.n_qubits))

    @property
    def classes(self) -> tuple[IntArray, ...]:
        groups: dict[tuple[int, ...], list[int]] = {}
        for site, signature in enumerate(self.signatures):
            groups.setdefault(signature, []).append(site)
        return tuple(
            np.asarray(groups[signature], dtype=np.int64)
            for signature in sorted(groups)
        )

    @property
    def class_signatures(self) -> tuple[tuple[int, ...], ...]:
        return tuple(self.signatures[int(sites[0])] for sites in self.classes)

    @property
    def class_vectors(self) -> IntArray:
        """Canonical full pattern vectors (1, signature), one per class."""

        return np.asarray(
            [(1,) + signature for signature in self.class_signatures],
            dtype=np.int8,
        )

    @property
    def class_sizes(self) -> tuple[int, ...]:
        return tuple(int(sites.size) for sites in self.classes)

    @property
    def class_count(self) -> int:
        return len(self.classes)

    @property
    def lumped_dimension(self) -> int:
        return (2 ** self.class_count) * prod(self.class_sizes)

    @property
    def compression_ratio(self) -> float:
        return self.lumped_dimension / (2**self.n_qubits)

    def hebbian_weights(self) -> RealArray:
        weights = self.patterns.astype(float).T @ self.patterns.astype(float)
        weights /= self.n_qubits
        np.fill_diagonal(weights, 0.0)
        return weights

    def effective_distance(self, left: int, right: int) -> int:
        distance = int(np.count_nonzero(self.patterns[left] != self.patterns[right]))
        return min(distance, self.n_qubits - distance)


def random_codebook(
    n_qubits: int,
    memory_count: int,
    seed: int,
    minimum_effective_distance: int = 1,
) -> PatternCodebook:
    """Draw a reproducible random cat codebook with a distance constraint."""

    if memory_count > 2 ** (n_qubits - 1):
        raise ValueError("too many distinct cat memories")
    if not 1 <= minimum_effective_distance <= n_qubits // 2:
        raise ValueError("invalid minimum effective distance")
    rng = np.random.default_rng(seed)
    rows: list[IntArray] = []
    attempts = 0
    while len(rows) < memory_count:
        attempts += 1
        if attempts > 100_000:
            raise RuntimeError("could not satisfy the requested code distance")
        candidate = rng.choice(np.asarray([-1, 1], dtype=np.int8), size=n_qubits)
        valid = True
        for existing in rows:
            distance = int(np.count_nonzero(candidate != existing))
            if min(distance, n_qubits - distance) < minimum_effective_distance:
                valid = False
                break
        if valid:
            rows.append(candidate)
    return PatternCodebook(np.vstack(rows), seed=seed)


class MultiMemoryLumpedProblem:
    """Exact cat-basis Markov reduction for an arbitrary pattern codebook."""

    def __init__(self, codebook: PatternCodebook, ising_scale: float = 2.0) -> None:
        if ising_scale <= 0:
            raise ValueError("ising_scale must be positive")
        self.codebook = codebook
        self.ising_scale = float(ising_scale)
        self.class_sites = codebook.classes
        self.class_sizes = codebook.class_sizes
        self.class_vectors = codebook.class_vectors.astype(float)
        self.class_count = codebook.class_count
        self.n_qubits = codebook.n_qubits
        self.memory_count = codebook.memory_count
        self.orientation_count = 2 ** (self.class_count - 1)

        self.states = tuple(
            (*weights, orientation, parity)
            for weights in product(*(range(size) for size in self.class_sizes))
            for orientation in range(self.orientation_count)
            for parity in range(2)
        )
        self.state_to_index = {state: index for index, state in enumerate(self.states)}
        self.dimension = len(self.states)
        if self.dimension != codebook.lumped_dimension:
            raise RuntimeError("inconsistent lumped dimension")
        self.degeneracies = np.asarray(
            [prod(comb(size - 1, state[c]) for c, size in enumerate(self.class_sizes)) for state in self.states],
            dtype=float,
        )
        if int(round(self.degeneracies.sum())) != 2**self.n_qubits:
            raise RuntimeError("macrostate degeneracies do not recover Hilbert dimension")

        self.energy_ising, self.energy_k = self._energy_components()
        self.initial_indices, self.final_indices, self.multiplicities = self._transition_graph()
        self.delta_ising = self.energy_ising[self.final_indices] - self.energy_ising[self.initial_indices]
        self.delta_k = self.energy_k[self.final_indices] - self.energy_k[self.initial_indices]

    def _orientation_signs(self, mask: int) -> RealArray:
        signs = np.ones(self.class_count, dtype=float)
        for class_index in range(1, self.class_count):
            if mask & (1 << (class_index - 1)):
                signs[class_index] = -1.0
        return signs

    def _energy_components(self) -> tuple[RealArray, RealArray]:
        ising = np.empty(self.dimension, dtype=float)
        k_part = np.empty(self.dimension, dtype=float)
        p = self.memory_count
        for index, state in enumerate(self.states):
            weights = np.asarray(state[: self.class_count], dtype=float)
            signs = self._orientation_signs(state[-2])
            class_magnetizations = signs * (np.asarray(self.class_sizes) - 2.0 * weights)
            overlaps = class_magnetizations @ self.class_vectors
            ising[index] = -self.ising_scale / (2.0 * self.n_qubits) * (
                float(overlaps @ overlaps) - p * self.n_qubits
            )
            k_part[index] = -(1.0 - 2.0 * state[-1])
        return ising, k_part

    def energy(self, k_value: float) -> RealArray:
        return self.energy_ising + float(k_value) * self.energy_k

    def _replace(
        self,
        state: tuple[int, ...],
        class_index: int | None = None,
        weight: int | None = None,
        orientation: int | None = None,
        parity: int | None = None,
    ) -> tuple[int, ...]:
        values = list(state)
        if class_index is not None and weight is not None:
            values[class_index] = weight
        if orientation is not None:
            values[-2] = orientation
        if parity is not None:
            values[-1] = parity
        return tuple(values)

    def _transition_graph(self) -> tuple[IntArray, IntArray, RealArray]:
        initial: list[int] = []
        final: list[int] = []
        multiplicity: list[float] = []
        all_orientation_bits = self.orientation_count - 1

        def add(source: int, destination: tuple[int, ...], count: int) -> None:
            if count <= 0:
                return
            initial.append(source)
            final.append(self.state_to_index[destination])
            multiplicity.append(float(count))

        for source, state in enumerate(self.states):
            orientation = state[-2]
            parity = state[-1]
            for class_index, size in enumerate(self.class_sizes):
                weight = state[class_index]
                if class_index == 0:
                    flipped_orientation = orientation ^ all_orientation_bits
                else:
                    flipped_orientation = orientation ^ (1 << (class_index - 1))
                root = self._replace(
                    state,
                    class_index=class_index,
                    weight=size - 1 - weight,
                    orientation=flipped_orientation,
                )
                add(source, root, 1)  # local X on the class root
                add(source, self._replace(root, parity=parity ^ 1), 1)  # local Y

                if weight < size - 1:
                    raised = self._replace(state, class_index=class_index, weight=weight + 1)
                    count = size - 1 - weight
                    add(source, raised, count)
                    add(source, self._replace(raised, parity=parity ^ 1), count)
                if weight > 0:
                    lowered = self._replace(state, class_index=class_index, weight=weight - 1)
                    add(source, lowered, weight)
                    add(source, self._replace(lowered, parity=parity ^ 1), weight)

            # All N local Z operators change only the global-X cat parity.
            add(source, self._replace(state, parity=parity ^ 1), self.n_qubits)

        return (
            np.asarray(initial, dtype=np.int64),
            np.asarray(final, dtype=np.int64),
            np.asarray(multiplicity, dtype=float),
        )

    def rates(self, temperature: float, k_value: float) -> RealArray:
        if temperature <= 0:
            raise ValueError("temperature must be positive")
        delta = self.delta_ising + float(k_value) * self.delta_k
        return expit(-delta / float(temperature)) * self.multiplicities

    def generator(self, temperature: float, k_value: float) -> csc_matrix:
        rates = self.rates(temperature, k_value)
        rows = np.concatenate((self.final_indices, self.initial_indices))
        columns = np.concatenate((self.initial_indices, self.initial_indices))
        values = np.concatenate((rates, -rates))
        return csc_matrix((values, (rows, columns)), shape=(self.dimension, self.dimension))

    def macrostate_from_gauged_spins(self, spins: Sequence[int], parity: int = 0) -> int:
        spins_array = np.asarray(spins, dtype=np.int8)
        if spins_array.shape != (self.n_qubits,) or not np.all(np.isin(spins_array, (-1, 1))):
            raise ValueError("spins must be a bipolar N-vector")
        roots = np.asarray([spins_array[int(sites[0])] for sites in self.class_sites], dtype=np.int8)
        global_root = int(roots[0])
        weights: list[int] = []
        orientation = 0
        for class_index, sites in enumerate(self.class_sites):
            root = int(roots[class_index])
            weights.append(int(np.count_nonzero(spins_array[sites[1:]] != root)))
            if class_index and root * global_root == -1:
                orientation |= 1 << (class_index - 1)
        return self.state_to_index[tuple((*weights, orientation, int(parity)))]

    def target_index(self, memory: int) -> int:
        if not 0 <= memory < self.memory_count:
            raise ValueError("invalid memory index")
        return self.macrostate_from_gauged_spins(self.codebook.gauged_patterns[memory], parity=0)

    def target_vector(self, memory: int) -> RealArray:
        target = np.zeros(self.dimension, dtype=float)
        target[self.target_index(memory)] = 1.0
        return target

    def independent_flip_cue(self, memory: int, probability: float) -> RealArray:
        """Exact incoherent X-error ensemble around a stored cat state."""

        if not 0.0 <= probability <= 1.0:
            raise ValueError("probability must lie in [0,1]")
        target = self.codebook.gauged_patterns[memory]
        population = np.zeros(self.dimension, dtype=float)
        for mask in range(2**self.n_qubits):
            errors = np.asarray([(mask >> site) & 1 for site in range(self.n_qubits)], dtype=np.int8)
            radius = int(errors.sum())
            weight = probability**radius * (1.0 - probability) ** (self.n_qubits - radius)
            spins = target * (1 - 2 * errors)
            population[self.macrostate_from_gauged_spins(spins, parity=0)] += weight
        population /= population.sum()
        return population

    def propagate_constant(
        self,
        initial: RealArray,
        temperature: float,
        k_value: float,
        total_time: float,
    ) -> RealArray:
        if total_time < 0:
            raise ValueError("total_time must be nonnegative")
        initial = np.asarray(initial, dtype=float)
        if initial.ndim not in (1, 2) or initial.shape[0] != self.dimension:
            raise ValueError("initial population has the wrong shape")
        scaled_generator = self.generator(temperature, k_value) * total_time
        return np.asarray(
            expm_multiply(
                scaled_generator,
                initial,
                traceA=float(scaled_generator.diagonal().sum()),
            )
        )

    def single_flip_gaps(self, memory: int, k_value: float = 0.0) -> RealArray:
        """Energy costs of local X errors from one stored parity-even cat."""

        source = self.target_index(memory)
        source_state = self.states[source]
        gaps: list[float] = []
        source_energy = self.energy(k_value)[source]
        for site in range(self.n_qubits):
            spins = self.codebook.gauged_patterns[memory].copy()
            spins[site] *= -1
            destination = self.macrostate_from_gauged_spins(spins, parity=0)
            gaps.append(float(self.energy(k_value)[destination] - source_energy))
        return np.asarray(gaps)


def expected_random_class_count(n_qubits: int, memory_count: int) -> float:
    """Expected occupied signatures for independent random patterns."""

    bins = 2 ** (memory_count - 1)
    return bins * (1.0 - (1.0 - 1.0 / bins) ** n_qubits)
