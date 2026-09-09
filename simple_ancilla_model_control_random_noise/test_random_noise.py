"""Checks for random density matrices and their control-model mapping."""

import numpy as np
import pytest

from simple_ancilla_model_control.optimal_control import ControlProblem, ControlSettings
from simple_ancilla_model_control_random_noise.random_noise import (
    density_diagnostics,
    generate_realizations,
    noise_population_for_model,
    wishart_density_matrix,
)


def test_wishart_density_matrix_is_reproducible_and_physical():
    first = wishart_density_matrix(16, 1234)
    second = wishart_density_matrix(16, 1234)
    assert np.array_equal(first, second)
    diagnostics = density_diagnostics(first)
    assert diagnostics["hermiticity_error"] < 1.0e-14
    assert diagnostics["trace_imag_abs"] < 1.0e-14
    assert np.isclose(diagnostics["trace_real"], 1.0)
    assert diagnostics["minimum_eigenvalue"] > -1.0e-14
    assert 1.0 / 16.0 < diagnostics["purity"] < 1.0
    assert diagnostics["maximum_off_diagonal_abs"] > 0.0


def test_random_noise_respects_each_model_support():
    realization = generate_realizations((101,), (201,))[0]
    for model_key, expected_dimension in (
        ("no_ancilla", 16),
        ("fully_protected_ancilla", 32),
        ("protected_noisy_ancilla", 32),
        ("unprotected_noisy_ancilla", 32),
    ):
        population = noise_population_for_model(model_key, realization)
        assert population.shape == (expected_dimension,)
        assert np.isclose(population.sum(), 1.0)
        assert np.all(population >= 0.0)
    protected = noise_population_for_model("fully_protected_ancilla", realization)
    assert np.all(protected[16:] == 0.0)


def test_control_problem_accepts_custom_noise_and_rejects_invalid_inputs():
    settings = ControlSettings(total_time=2.0, n_knots=5, n_steps=32)
    realization = generate_realizations((301,), (401,))[0]
    noise = noise_population_for_model("no_ancilla", realization)
    problem = ControlProblem("no_ancilla", settings, noise_population=noise)
    assert np.allclose(problem.initial_population(1.0), noise)
    assert np.allclose(problem.initial_population(0.0), problem.target_population)
    with pytest.raises(ValueError):
        ControlProblem("no_ancilla", settings, noise_population=np.ones(15) / 15.0)
    invalid = noise.copy()
    invalid[0] = -0.1
    with pytest.raises(ValueError):
        ControlProblem("no_ancilla", settings, noise_population=invalid)
