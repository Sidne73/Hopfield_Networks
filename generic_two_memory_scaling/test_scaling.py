"""Regression, physicality, and gradient tests for the scaling model."""

from __future__ import annotations

import numpy as np

from generic_two_memory_scaling.model import (
    ControlSettings,
    LumpedTwoMemoryProblem,
    PatternPair,
    RobustControlOptimizer,
    random_pattern_pair,
)
from simple_ancilla_model.model import MODEL_SPECS, transition_generator


def canonical_four_qubit_pair() -> PatternPair:
    return PatternPair(
        np.asarray([1, 1, 1, 1]),
        np.asarray([1, 1, -1, -1]),
    )


def state_order(problem: LumpedTwoMemoryProblem) -> np.ndarray:
    """Map lumped N=4 singleton macrostates to the parent syndrome index."""

    indices = []
    for state in problem.states:
        value = sum(bit << position for position, bit in enumerate(state))
        indices.append(value)
    return np.asarray(indices, dtype=int)


def test_pattern_generated_hebbian_matrix_matches_existing_four_qubit_model():
    weights = canonical_four_qubit_pair().hebbian_weights()
    expected = np.zeros((4, 4))
    expected[0, 1] = expected[1, 0] = 0.5
    expected[2, 3] = expected[3, 2] = 0.5
    np.testing.assert_allclose(weights, expected, atol=1e-14)


def test_lumped_degeneracies_recover_full_hilbert_dimension():
    settings = ControlSettings(n_steps=32, n_knots=5)
    for n_qubits in (4, 6, 8, 12):
        patterns = random_pattern_pair(n_qubits, n_qubits // 2, 100 + n_qubits)
        for family in (
            "no_ancilla",
            "fully_protected_ancilla",
            "protected_noisy_ancilla",
            "unprotected_noisy_ancilla",
        ):
            problem = LumpedTwoMemoryProblem(patterns, family, settings)
            expected = 2 ** (n_qubits + (family != "no_ancilla"))
            assert int(problem.degeneracies.sum()) == expected


def test_n4_generators_exactly_match_parent_stabilizer_models():
    settings = ControlSettings(n_steps=32, n_knots=5)
    pair = canonical_four_qubit_pair()
    control = np.asarray([0.5, 1.0, 1.0])
    for family in MODEL_SPECS:
        problem = LumpedTwoMemoryProblem(pair, family, settings)
        reduced = problem.dense_generator(control[: len(problem.control_names)])
        parent = transition_generator(
            MODEL_SPECS[family], j=1.0, k=1.0, g=1.0, beta=2.0
        )[0]
        order = state_order(problem)
        np.testing.assert_allclose(reduced, parent[np.ix_(order, order)], atol=2e-14)


def test_generators_conserve_probability_and_obey_detailed_balance():
    settings = ControlSettings(n_steps=32, n_knots=5)
    pair = random_pattern_pair(8, 3, 421)
    for family in (
        "no_ancilla",
        "fully_protected_ancilla",
        "unprotected_noisy_ancilla",
    ):
        problem = LumpedTwoMemoryProblem(pair, family, settings)
        generator = problem.dense_generator(
            [0.7, 1.3, 0.8] if problem.has_ancilla else [0.7, 1.3]
        )
        assert np.max(np.abs(generator.sum(axis=0))) < 1e-12
        off_diagonal = generator.copy()
        np.fill_diagonal(off_diagonal, 0.0)
        assert off_diagonal.min() >= 0.0
        energy = problem.energy(0.7, 1.3, 0.8)
        equilibrium = problem.degeneracies * np.exp(-(energy - energy.min()) / 0.7)
        equilibrium /= equilibrium.sum()
        assert np.max(np.abs(generator @ equilibrium)) < 2e-12


def test_local_cue_ensembles_are_normalized_and_have_expected_fidelity():
    settings = ControlSettings(n_steps=32, n_knots=5)
    pair = random_pattern_pair(8, 4, 511)
    q = 0.13
    for family in (
        "no_ancilla",
        "fully_protected_ancilla",
        "protected_noisy_ancilla",
        "unprotected_noisy_ancilla",
    ):
        problem = LumpedTwoMemoryProblem(pair, family, settings)
        for memory in (0, 1):
            task = problem.independent_bit_flip_task(memory, q)
            assert np.isclose(task.initial.sum(), 1.0)
            assert np.all(task.initial >= 0.0)
            expected = (1.0 - q) ** 8 + q**8
            assert np.isclose(task.initial @ task.data_target, expected)
            exact = problem.exact_radius_task(memory, 0)
            assert np.isclose(exact.initial @ exact.data_target, 1.0)
            if family == "fully_protected_ancilla":
                assert np.isclose(exact.initial @ exact.joint_target, 1.0)
            elif family != "no_ancilla":
                assert np.isclose(exact.initial @ exact.joint_target, 0.5)


def test_robust_control_gradient_matches_finite_difference():
    settings = ControlSettings(
        total_time=1.0,
        n_steps=24,
        n_knots=4,
        max_iterations=2,
    )
    pair = random_pattern_pair(4, 2, 612)
    problem = LumpedTwoMemoryProblem(pair, "unprotected_noisy_ancilla", settings)
    tasks = (
        problem.independent_bit_flip_task(0, 0.12),
        problem.exact_radius_task(1, 1),
    )
    optimizer = RobustControlOptimizer(((problem, tasks),))
    knots = optimizer.baseline_knots()
    knots[:, 0] += np.linspace(-0.05, 0.08, settings.n_knots)
    knots[:, 1] += np.linspace(0.10, -0.08, settings.n_knots)
    knots[:, 2] += np.linspace(-0.07, 0.05, settings.n_knots)
    _, analytic, _, _ = optimizer.objective_and_gradient(knots)
    epsilon = 2e-6
    for row, column in ((0, 0), (1, 1), (3, 2)):
        plus = knots.copy()
        minus = knots.copy()
        plus[row, column] += epsilon
        minus[row, column] -= epsilon
        numerical = (
            optimizer.objective_and_gradient(plus)[0]
            - optimizer.objective_and_gradient(minus)[0]
        ) / (2.0 * epsilon)
        np.testing.assert_allclose(analytic[row, column], numerical, rtol=2e-4, atol=2e-6)


def test_default_grid_objective_is_finite():
    settings = ControlSettings()
    problems = []
    for distance in (1, 2):
        pair = random_pattern_pair(4, distance, 700 + distance)
        problem = LumpedTwoMemoryProblem(pair, "no_ancilla", settings)
        tasks = (
            problem.independent_bit_flip_task(0, 0.10),
            problem.independent_bit_flip_task(0, 0.20),
            problem.exact_radius_task(0, 1),
        )
        problems.append((problem, tasks))
    optimizer = RobustControlOptimizer(problems)
    objective, gradient, fidelity, regularization = optimizer.objective_and_gradient(
        optimizer.baseline_knots()
    )
    assert np.isfinite(objective)
    assert np.isfinite(fidelity)
    assert np.isfinite(regularization)
    assert np.all(np.isfinite(gradient))
    epsilon = 2e-6
    plus = optimizer.baseline_knots()
    minus = optimizer.baseline_knots()
    plus[2, 1] += epsilon
    minus[2, 1] -= epsilon
    numerical = (
        optimizer.objective_and_gradient(plus)[0]
        - optimizer.objective_and_gradient(minus)[0]
    ) / (2.0 * epsilon)
    np.testing.assert_allclose(gradient[2, 1], numerical, rtol=4e-4, atol=3e-6)
