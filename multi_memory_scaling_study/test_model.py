"""Exactness and physicality tests for the multi-memory reduction."""

from __future__ import annotations

import numpy as np
from scipy.special import expit

from generic_two_memory_scaling.model import (
    ControlSettings,
    LumpedTwoMemoryProblem,
    PatternPair,
)
from multi_memory_scaling_study.model import (
    MultiMemoryLumpedProblem,
    PatternCodebook,
    random_codebook,
)


def test_gauge_and_signature_classes_preserve_hebbian_matrix():
    codebook = random_codebook(7, 4, seed=110, minimum_effective_distance=2)
    assert np.all(codebook.gauged_patterns[0] == 1)
    original = codebook.hebbian_weights()
    gauged = codebook.gauged_patterns.astype(float)
    gauged_weights = gauged.T @ gauged / codebook.n_qubits
    np.fill_diagonal(gauged_weights, 0.0)
    gauge = codebook.patterns[0]
    np.testing.assert_allclose(gauged_weights, gauge[:, None] * original * gauge[None, :])
    assert codebook.class_count <= min(codebook.n_qubits, 2 ** (codebook.memory_count - 1))


def test_degeneracies_recover_the_full_cat_hilbert_dimension():
    for n_qubits, memory_count in ((5, 3), (7, 4), (8, 5)):
        problem = MultiMemoryLumpedProblem(
            random_codebook(n_qubits, memory_count, 200 + n_qubits + memory_count)
        )
        assert int(problem.degeneracies.sum()) == 2**n_qubits
        assert problem.dimension == 2 ** problem.class_count * np.prod(problem.class_sizes)


def test_two_memory_problem_has_the_previous_exact_dimension_and_generator():
    first = np.asarray([1, -1, 1, -1, 1, 1], dtype=np.int8)
    second = np.asarray([1, 1, -1, -1, 1, -1], dtype=np.int8)
    codebook = PatternCodebook(np.vstack((first, second)))
    current = MultiMemoryLumpedProblem(codebook)
    previous = LumpedTwoMemoryProblem(
        PatternPair(first, second),
        "no_ancilla",
        ControlSettings(n_steps=24, n_knots=4),
    )
    assert current.dimension == previous.dimension
    np.testing.assert_allclose(
        np.sort(current.energy(1.1)),
        np.sort(previous.energy(0.7, 1.1)),
        atol=2e-14,
    )
    np.testing.assert_allclose(
        np.sort(np.linalg.eigvals(current.generator(0.7, 1.1).toarray()).real),
        np.sort(np.linalg.eigvals(previous.dense_generator([0.7, 1.1])).real),
        atol=2e-11,
    )


def _parent_column_aggregated_by_macro(
    problem: MultiMemoryLumpedProblem,
    spins: np.ndarray,
    parity: int,
    temperature: float,
    k_value: float,
) -> np.ndarray:
    """One exact microscopic cat-basis column, summed into macrostates."""

    source = problem.macrostate_from_gauged_spins(spins, parity)
    energies = problem.energy(k_value)
    column = np.zeros(problem.dimension)

    def add(destination_spins: np.ndarray, destination_parity: int) -> None:
        destination = problem.macrostate_from_gauged_spins(
            destination_spins, destination_parity
        )
        rate = float(expit(-(energies[destination] - energies[source]) / temperature))
        column[destination] += rate
        column[source] -= rate

    for site in range(problem.n_qubits):
        flipped = spins.copy()
        flipped[site] *= -1
        add(flipped, parity)  # X
        add(flipped, parity ^ 1)  # Y
        add(spins, parity ^ 1)  # Z
    return column


def test_three_memory_lumping_matches_every_microscopic_parent_column():
    codebook = PatternCodebook(
        np.asarray(
            [
                [1, 1, 1, 1, 1],
                [1, 1, -1, -1, 1],
                [1, -1, 1, -1, -1],
            ],
            dtype=np.int8,
        )
    )
    problem = MultiMemoryLumpedProblem(codebook)
    reduced = problem.generator(0.63, 1.27).toarray()
    reference_site = int(problem.class_sites[0][0])
    other_sites = [site for site in range(problem.n_qubits) if site != reference_site]
    for mask in range(2 ** (problem.n_qubits - 1)):
        spins = np.ones(problem.n_qubits, dtype=np.int8)
        for position, site in enumerate(other_sites):
            if mask & (1 << position):
                spins[site] = -1
        for parity in (0, 1):
            macro = problem.macrostate_from_gauged_spins(spins, parity)
            parent_column = _parent_column_aggregated_by_macro(
                problem, spins, parity, 0.63, 1.27
            )
            np.testing.assert_allclose(parent_column, reduced[:, macro], atol=3e-14)


def test_energy_matches_direct_hebbian_hamiltonian():
    codebook = random_codebook(6, 4, seed=341)
    problem = MultiMemoryLumpedProblem(codebook)
    weights = codebook.hebbian_weights()
    rng = np.random.default_rng(991)
    for _ in range(20):
        original_spins = rng.choice(np.asarray([-1, 1], dtype=np.int8), size=6)
        gauged_spins = original_spins * codebook.patterns[0]
        index = problem.macrostate_from_gauged_spins(gauged_spins, parity=0)
        direct = -problem.ising_scale * sum(
            weights[i, j] * original_spins[i] * original_spins[j]
            for i in range(6)
            for j in range(i + 1, 6)
        )
        np.testing.assert_allclose(problem.energy_ising[index], direct, atol=2e-14)


def test_generator_is_stochastic_and_obeys_degeneracy_weighted_balance():
    problem = MultiMemoryLumpedProblem(random_codebook(7, 4, seed=441))
    generator = problem.generator(0.72, 1.3).toarray()
    assert np.max(np.abs(generator.sum(axis=0))) < 2e-12
    off_diagonal = generator.copy()
    np.fill_diagonal(off_diagonal, 0.0)
    assert off_diagonal.min() >= 0.0
    energy = problem.energy(1.3)
    equilibrium = problem.degeneracies * np.exp(-(energy - energy.min()) / 0.72)
    equilibrium /= equilibrium.sum()
    assert np.max(np.abs(generator @ equilibrium)) < 3e-12


def test_independent_flip_cues_are_exact_and_normalized():
    problem = MultiMemoryLumpedProblem(random_codebook(8, 5, seed=551, minimum_effective_distance=2))
    q = 0.17
    expected = (1.0 - q) ** problem.n_qubits + q**problem.n_qubits
    for memory in range(problem.memory_count):
        cue = problem.independent_flip_cue(memory, q)
        assert np.isclose(cue.sum(), 1.0)
        assert cue.min() >= 0.0
        assert np.isclose(cue[problem.target_index(memory)], expected)


def test_even_memory_count_has_no_generic_class_count_reduction():
    # The upper bound doubles whenever p increases by one, regardless of parity.
    for memory_count in range(2, 7):
        n_qubits = 2 ** (memory_count - 1)
        signatures = np.asarray(
            [
                [1 if (site >> bit) & 1 else -1 for site in range(n_qubits)]
                for bit in range(memory_count - 1)
            ],
            dtype=np.int8,
        )
        patterns = np.vstack((np.ones(n_qubits, dtype=np.int8), signatures))
        codebook = PatternCodebook(patterns)
        assert codebook.class_count == 2 ** (memory_count - 1)
