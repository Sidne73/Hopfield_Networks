"""Regression checks for balanced unbounded-temperature scaling."""

from __future__ import annotations

import csv
import json
from pathlib import Path

import numpy as np

from generic_two_memory_balanced_unbounded_temperature.optimizer import (
    T_MIN,
    UnboundedTemperatureOptimizer,
)
from generic_two_memory_balanced_unbounded_temperature.run_study import (
    N_VALUES,
    RESULTS,
    STYLES,
    balanced_problem,
    settings,
)
from generic_two_memory_scaling.run_scaling_study import training_tasks


ROOT = Path(__file__).resolve().parent


def test_temperature_is_positive_and_has_no_upper_bound() -> None:
    study_settings = settings()
    assert study_settings.temperature_bounds[0] == T_MIN
    assert np.isinf(study_settings.temperature_bounds[1])
    _, problem = balanced_problem(4, study_settings)
    optimizer = UnboundedTemperatureOptimizer(((problem, training_tasks(problem)),))
    test_knots = np.column_stack((np.linspace(0.1, 100.0, 7), np.linspace(0.25, 4.0, 7)))
    recovered = optimizer.decode(optimizer.encode(test_knots))
    np.testing.assert_allclose(recovered, test_knots, rtol=2.0e-13, atol=2.0e-13)
    assert optimizer.hot_start_knots()[:, 0].max() > 1.5


def test_only_balanced_pattern_geometry_is_built() -> None:
    for n_qubits in N_VALUES:
        pair, problem = balanced_problem(n_qubits, settings())
        assert pair.distance == n_qubits // 2
        assert pair.effective_distance == n_qubits // 2
        assert problem.patterns.agreement_count == n_qubits // 2
        assert problem.patterns.disagreement_count == n_qubits // 2


def test_unbounded_temperature_generator_is_finite() -> None:
    _, problem = balanced_problem(8, settings())
    for temperature in (T_MIN, 0.1, 1.5, 10.0, 100.0):
        generator = problem.dense_generator((temperature, 3.0))
        assert np.all(np.isfinite(generator))
        assert np.max(np.abs(generator.sum(axis=0))) < 1.0e-12


def test_five_control_styles_are_visually_distinct() -> None:
    assert set(STYLES) == set(N_VALUES)
    assert len({style["marker"] for style in STYLES.values()}) == len(N_VALUES)
    assert len({str(style["linestyle"]) for style in STYLES.values()}) == len(N_VALUES)


def test_generated_simulation_outputs_if_present() -> None:
    metrics_path = RESULTS / "metrics.csv"
    controls_path = RESULTS / "control_schedules.csv"
    metadata_path = RESULTS / "metadata.json"
    if not metrics_path.exists() or not controls_path.exists() or not metadata_path.exists():
        return
    with metrics_path.open(newline="", encoding="utf-8") as handle:
        metrics = list(csv.DictReader(handle))
    with controls_path.open(newline="", encoding="utf-8") as handle:
        controls = list(csv.DictReader(handle))
    metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
    assert len(metrics) == 260
    assert {row["separation_family"] for row in metrics} == {"balanced"}
    assert {row["model"] for row in metrics} == {"no_ancilla"}
    assert len(controls) == 35
    assert all(float(row["T"]) >= T_MIN for row in controls)
    assert all(0.25 <= float(row["K"]) <= 4.0 for row in controls)
    assert metadata["temperature_upper_bound"] is None
    assert max(float(row["maximum_probability_error"]) for row in metrics) < 1.0e-10
    assert min(float(row["minimum_population"]) for row in metrics) >= -1.0e-10


def test_generated_analytic_outputs_if_present() -> None:
    coefficients_path = RESULTS / "analytic_piecewise_coefficients.csv"
    validation_path = RESULTS / "analytic_dynamic_validation.csv"
    if not coefficients_path.exists() or not validation_path.exists():
        return
    with coefficients_path.open(newline="", encoding="utf-8") as handle:
        coefficients = list(csv.DictReader(handle))
    with validation_path.open(newline="", encoding="utf-8") as handle:
        validation = list(csv.DictReader(handle))
    assert len(coefficients) == len(N_VALUES) * 2 * 6
    assert len(validation) == len(N_VALUES) * 2 * 2
    assert max(
        abs(float(row["terminal_difference_cubic_minus_linear"]))
        for row in validation
    ) < 5.0e-3
    assert max(
        float(row["cubic_maximum_normalization_error"]) for row in validation
    ) < 1.0e-10
    assert min(float(row["cubic_minimum_population"]) for row in validation) >= -1.0e-10

