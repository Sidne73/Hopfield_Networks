"""Numerical and analytic checks for the smooth ancilla-control problem."""

import numpy as np

from simple_ancilla_model.model import MODEL_SPECS, solve_model
from simple_ancilla_model_control.optimal_control import (
    ControlProblem,
    ControlSettings,
    trajectory_metrics,
)


def compact_settings() -> ControlSettings:
    return ControlSettings(
        total_time=4.0,
        n_knots=5,
        n_steps=64,
        max_iterations=8,
    )


def test_all_models_have_the_expected_active_controls_and_normalized_inputs():
    settings = compact_settings()
    for key, spec in MODEL_SPECS.items():
        problem = ControlProblem(key, settings)
        expected = ("T", "K") if spec.n_qubits == 4 else ("T", "K", "g")
        assert problem.control_names == expected
        for eta in (0.0, 0.3, 1.0):
            population = problem.initial_population(eta)
            assert np.isclose(population.sum(), 1.0)
            assert np.all(population >= 0.0)


def test_discrete_adjoint_gradient_matches_centered_finite_differences():
    settings = compact_settings()
    problem = ControlProblem("unprotected_noisy_ancilla", settings)
    knots = problem.retrieval_freeze_knots(eta=0.65)
    objective, gradient, _, _ = problem.objective_and_gradient(knots, eta=0.65)
    assert np.isfinite(objective)

    epsilon = 2.0e-6
    probes = ((0, 0), (2, 1), (4, 2))
    for row, column in probes:
        plus = knots.copy()
        minus = knots.copy()
        plus[row, column] += epsilon
        minus[row, column] -= epsilon
        finite_difference = (
            problem.objective_and_gradient(plus, eta=0.65)[0]
            - problem.objective_and_gradient(minus, eta=0.65)[0]
        ) / (2.0 * epsilon)
        assert np.isclose(
            gradient[row, column], finite_difference, rtol=2.0e-4, atol=2.0e-6
        )


def test_constant_control_matches_parent_spectral_solution():
    settings = compact_settings()
    for key in MODEL_SPECS:
        problem = ControlProblem(key, settings)
        trajectory = problem.simulate(problem.baseline_knots(), eta=0.55, n_times=41)
        parent = solve_model(key, j=1.0, k=1.0, g=1.0, beta=2.0)
        expected = parent.fidelity(trajectory.times, eta=0.55)
        assert np.max(np.abs(trajectory.fidelities - expected)) < 2.0e-9
        metrics = trajectory_metrics(trajectory, settings.retention_fraction)
        assert metrics["maximum_probability_error"] < 2.0e-10
        assert metrics["minimum_population"] > -2.0e-10


def test_optimizer_respects_every_control_bound():
    settings = compact_settings()
    problem = ControlProblem("fully_protected_ancilla", settings)
    result = problem.optimize(eta=0.75)
    for column, (lower, upper) in enumerate(problem.bounds):
        assert np.all(result.knots[:, column] >= lower - 1.0e-12)
        assert np.all(result.knots[:, column] <= upper + 1.0e-12)
    assert result.objective >= max(result.initial_objectives) - 1.0e-9

