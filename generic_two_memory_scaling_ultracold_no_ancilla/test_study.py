"""Regression checks for the isolated ultralow-temperature rerun."""

from __future__ import annotations

import csv
from pathlib import Path

import numpy as np

from generic_two_memory_scaling.model import RobustControlOptimizer
from generic_two_memory_scaling.run_scaling_study import build_problems, training_tasks
from generic_two_memory_scaling_ultracold_no_ancilla.run_study import (
    FAMILY,
    N_VALUES,
    T_MIN,
    dense_control_rows,
    settings,
)


ROOT = Path(__file__).resolve().parent


def test_only_temperature_bound_changed() -> None:
    current = settings()
    assert current.temperature_bounds == (1.0e-6, 1.50)
    assert current.k_bounds == (0.25, 4.0)
    assert current.total_time == 16.0
    assert current.n_knots == 7
    assert current.n_steps == 480
    assert current.max_iterations == 20


def test_optimizer_and_problem_are_no_ancilla_only() -> None:
    current = settings()
    built = build_problems(4, FAMILY, current)
    assert all(not problem.has_ancilla for _, _, problem in built)
    optimizer = RobustControlOptimizer(
        tuple((problem, training_tasks(problem)) for _, _, problem in built)
    )
    assert optimizer.bounds == (current.temperature_bounds, current.k_bounds)
    assert optimizer.baseline_knots().shape == (7, 2)


def test_ultralow_generator_is_finite_and_stochastic() -> None:
    problem = build_problems(8, FAMILY, settings())[-1][2]
    generator = problem.dense_generator((T_MIN, 3.0))
    assert np.all(np.isfinite(generator))
    assert np.max(np.abs(generator.sum(axis=0))) < 1.0e-12
    off_diagonal = generator.copy()
    np.fill_diagonal(off_diagonal, 0.0)
    assert off_diagonal.min() >= 0.0


def test_generated_outputs_if_present() -> None:
    controls_path = ROOT / "results" / "control_schedules.csv"
    metrics_path = ROOT / "results" / "metrics.csv"
    if not controls_path.exists() or not metrics_path.exists():
        return
    with controls_path.open(newline="", encoding="utf-8") as handle:
        controls = list(csv.DictReader(handle))
    with metrics_path.open(newline="", encoding="utf-8") as handle:
        metrics = list(csv.DictReader(handle))
    assert len(controls) == len(N_VALUES) * 7
    assert {int(row["n_qubits"]) for row in controls} == set(N_VALUES)
    assert all(T_MIN <= float(row["T"]) <= 1.50 for row in controls)
    assert all(0.25 <= float(row["K"]) <= 4.0 for row in controls)
    assert len(dense_control_rows(controls)) == len(N_VALUES) * 481
    assert len(metrics) == 520
    assert {row["model"] for row in metrics} == {FAMILY}
    assert max(float(row["maximum_probability_error"]) for row in metrics) < 1.0e-10
    assert min(float(row["minimum_population"]) for row in metrics) >= -1.0e-10


def test_generated_analytic_controls_if_present() -> None:
    parameters_path = ROOT / "results" / "analytic_fit_parameters.csv"
    validation_path = ROOT / "results" / "analytic_dynamic_validation.csv"
    if not parameters_path.exists() or not validation_path.exists():
        return
    with parameters_path.open(newline="", encoding="utf-8") as handle:
        parameters = list(csv.DictReader(handle))
    with validation_path.open(newline="", encoding="utf-8") as handle:
        validation = list(csv.DictReader(handle))
    assert len(parameters) == len(N_VALUES) * 2
    assert {(int(row["n_qubits"]), row["control"]) for row in parameters} == {
        (n_qubits, control)
        for n_qubits in N_VALUES
        for control in ("T", "K")
    }
    assert len(validation) == 40
    assert max(
        abs(float(row["terminal_difference_analytic_minus_source"]))
        for row in validation
    ) < 1.0e-4
    assert max(
        float(row["analytic_maximum_normalization_error"])
        for row in validation
    ) < 1.0e-10
    assert min(float(row["analytic_minimum_population"]) for row in validation) >= -1.0e-10
