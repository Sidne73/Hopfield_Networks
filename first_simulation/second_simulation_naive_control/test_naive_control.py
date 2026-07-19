"""Focused numerical checks for the naive-control implementation."""

import numpy as np

from naive_control import (
    ControlSettings,
    build_control_problem,
    ensemble_average_initial_state,
    euler_objective_and_gradient,
    exact_trajectory,
)


def test_adjoint_gradient_matches_finite_difference():
    settings = ControlSettings(
        total_time=0.4,
        n_segments=2,
        substeps_per_segment=3,
    )
    base, generators, target = build_control_problem(settings)
    initial = ensemble_average_initial_state(count=3, seed=2)
    controls = np.array([[0.02, -0.01, 0.03], [-0.02, 0.04, 0.01]])
    objective, gradient, _ = euler_objective_and_gradient(
        controls, initial, base, generators, target, settings
    )
    assert np.isfinite(objective)

    epsilon = 1e-6
    for index in ((0, 0), (1, 2)):
        plus = controls.copy()
        minus = controls.copy()
        plus[index] += epsilon
        minus[index] -= epsilon
        objective_plus = euler_objective_and_gradient(
            plus, initial, base, generators, target, settings
        )[0]
        objective_minus = euler_objective_and_gradient(
            minus, initial, base, generators, target, settings
        )[0]
        finite_difference = (objective_plus - objective_minus) / (2 * epsilon)
        assert np.isclose(gradient[index], finite_difference, rtol=2e-3, atol=2e-5)


def test_zero_control_exact_trajectory_is_physical():
    settings = ControlSettings(total_time=0.5, n_segments=2)
    initial = ensemble_average_initial_state(count=4, seed=3)
    controls = np.zeros((settings.n_segments, 3))
    result = exact_trajectory(controls, initial, settings, points_per_segment=2)
    rho = result.final_density_vector.reshape((16, 16), order="F")
    assert np.isclose(np.trace(rho), 1.0)
    assert np.allclose(rho, rho.conj().T)
    assert np.linalg.eigvalsh(rho).min() > -1e-10
    assert np.all((result.fidelities >= 0.0) & (result.fidelities <= 1.0))


def test_site_dependent_problem_has_twelve_independent_channels():
    settings = ControlSettings(total_time=0.3, n_segments=2)
    _, generators, _ = build_control_problem(settings, site_dependent=True)
    assert len(generators) == 12
    controls = np.zeros((settings.n_segments, 12))
    initial = ensemble_average_initial_state(count=3, seed=4)
    result = exact_trajectory(
        controls,
        initial,
        settings,
        points_per_segment=2,
        site_dependent=True,
    )
    assert result.fidelities.shape == (5,)


def test_site_dependent_adjoint_gradient_matches_finite_difference():
    settings = ControlSettings(
        total_time=0.2,
        n_segments=2,
        substeps_per_segment=2,
    )
    base, generators, target = build_control_problem(
        settings, site_dependent=True
    )
    initial = ensemble_average_initial_state(count=3, seed=6)
    controls = np.zeros((2, 12))
    controls[0, 7] = 0.02
    _, gradient, _ = euler_objective_and_gradient(
        controls, initial, base, generators, target, settings
    )
    epsilon = 1e-6
    plus = controls.copy()
    minus = controls.copy()
    plus[0, 7] += epsilon
    minus[0, 7] -= epsilon
    objective_plus = euler_objective_and_gradient(
        plus, initial, base, generators, target, settings
    )[0]
    objective_minus = euler_objective_and_gradient(
        minus, initial, base, generators, target, settings
    )[0]
    finite_difference = (objective_plus - objective_minus) / (2 * epsilon)
    assert np.isclose(gradient[0, 7], finite_difference, rtol=2e-3, atol=2e-5)
