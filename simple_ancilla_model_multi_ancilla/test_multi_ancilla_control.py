"""Tests for the redundant-tag extension of the simple ancilla model."""

import numpy as np

from simple_ancilla_model_control.optimal_control import ControlSettings, trajectory_metrics
from simple_ancilla_model_multi_ancilla.multi_ancilla_control import (
    FAMILY_TITLES,
    MultiAncillaControlProblem,
    build_multi_ancilla_spec,
    correct_tag_indices,
    single_ancilla_parent_generator,
    single_ancilla_parent_noise,
)


def compact_settings() -> ControlSettings:
    return ControlSettings(
        total_time=4.0,
        n_knots=5,
        n_steps=64,
        temperature_bounds=(1.0e-5, 1.5),
        max_iterations=5,
    )


def test_one_ancilla_generators_and_noise_match_parent_models():
    settings = compact_settings()
    for family_key in FAMILY_TITLES:
        problem = MultiAncillaControlProblem(family_key, 1, settings)
        actual = problem.dense_generator(temperature=0.43, k=0.8, g=1.2)
        expected = single_ancilla_parent_generator(
            family_key, temperature=0.43, k=0.8, g=1.2
        )
        assert np.max(np.abs(actual - expected)) < 1.0e-13
        assert np.max(
            np.abs(problem.noise_population - single_ancilla_parent_noise(family_key))
        ) < 1.0e-15


def test_correct_tag_sector_always_has_sixteen_states():
    for count in range(1, 6):
        spec = build_multi_ancilla_spec("fully_protected_ancilla", count)
        support = correct_tag_indices(spec)
        assert support.size == 16
        assert np.unique(support).size == support.size


def test_multi_ancilla_adjoint_matches_finite_difference():
    settings = compact_settings()
    problem = MultiAncillaControlProblem("unprotected_noisy_ancilla", 2, settings)
    knots = problem.retrieval_freeze_knots(eta=0.6)
    _, gradient, _, _ = problem.objective_and_gradient(knots, eta=0.6)
    epsilon = 2.0e-6
    for row, column in ((0, 0), (2, 1), (4, 2)):
        plus = knots.copy()
        minus = knots.copy()
        plus[row, column] += epsilon
        minus[row, column] -= epsilon
        finite_difference = (
            problem.objective_and_gradient(plus, eta=0.6)[0]
            - problem.objective_and_gradient(minus, eta=0.6)[0]
        ) / (2.0 * epsilon)
        assert np.isclose(
            gradient[row, column], finite_difference, rtol=3.0e-4, atol=3.0e-6
        )


def test_high_accuracy_trajectory_conserves_probability():
    settings = compact_settings()
    for family_key in FAMILY_TITLES:
        problem = MultiAncillaControlProblem(family_key, 2, settings)
        trajectory = problem.simulate(problem.baseline_knots(), eta=0.7, n_times=41)
        metrics = trajectory_metrics(trajectory, settings.retention_fraction)
        assert metrics["maximum_probability_error"] < 3.0e-10
        assert metrics["minimum_population"] > -3.0e-10

