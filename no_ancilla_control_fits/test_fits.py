from __future__ import annotations

import csv
import json
from pathlib import Path

import numpy as np

from no_ancilla_control_fits.fit_controls import (
    BOUNDS,
    N_VALUES,
    RESULTS,
    SOURCE,
    evaluate_family,
    fit_all,
    read_source,
)


def test_source_contains_seven_knots_for_each_size() -> None:
    source = read_source()
    assert set(source) == set(N_VALUES)
    for schedule in source.values():
        assert len(schedule["time"]) == 7
        assert np.all(np.diff(schedule["time"]) > 0.0)


def test_formula_definitions() -> None:
    s = np.asarray([0.0, 0.5, 1.0])
    assert np.allclose(evaluate_family("constant", s, [2.0], (0.0, 4.0)), 2.0)
    assert np.allclose(evaluate_family("affine", s, [1.0, 2.0], (0.0, 4.0)), [1.0, 2.0, 3.0])
    assert np.allclose(evaluate_family("clipped_affine", s, [-1.0, 6.0], (0.0, 4.0)), [0.0, 2.0, 4.0])
    assert np.allclose(evaluate_family("floor_exponential", 0.0, [0.3, 2.0], (0.15, 1.5)), 0.45)


def test_selected_curves_are_bounded() -> None:
    source = read_source()
    _, selected = fit_all(source)
    dense = np.linspace(0.0, 1.0, 2001)
    for (n_qubits, control), fit in selected.items():
        assert n_qubits in N_VALUES
        values = evaluate_family(fit.family, dense, fit.parameters, BOUNDS[control])
        assert np.min(values) >= BOUNDS[control][0] - 1.0e-10
        assert np.max(values) <= BOUNDS[control][1] + 1.0e-10


def test_generated_validation_is_physical() -> None:
    path = RESULTS / "dynamic_validation.csv"
    assert path.exists(), "run fit_controls before the generated-result tests"
    with path.open(newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    assert len(rows) == 40
    assert max(float(row["analytic_maximum_normalization_error"]) for row in rows) < 1.0e-10
    assert min(float(row["analytic_minimum_population"]) for row in rows) > -1.0e-10


def test_summary_matches_generated_validation() -> None:
    summary = json.loads((RESULTS / "summary.json").read_text(encoding="utf-8"))
    assert summary["validation_cases"] == 40
    assert set(map(int, summary["selected_families"])) == set(N_VALUES)
    assert summary["maximum_normalization_error"] < 1.0e-10
