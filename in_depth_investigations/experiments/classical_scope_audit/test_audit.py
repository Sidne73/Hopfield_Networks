import json
from pathlib import Path

import numpy as np

import run_audit


HERE = Path(__file__).resolve().parent


def test_decoder_columns_are_bounded():
    problem = run_audit.build_problem()
    for convention in ("fractional", "failure", "lowest_index"):
        scores = run_audit.decoder_scores(problem, convention)
        assert np.all(scores >= 0.0)
        assert np.all(scores.sum(axis=0) <= 1.0 + 1e-15)


def test_fractional_and_deterministic_preserve_unit_decoder_mass():
    problem = run_audit.build_problem()
    for convention in ("fractional", "lowest_index"):
        scores = run_audit.decoder_scores(problem, convention)
        np.testing.assert_allclose(scores.sum(axis=0), 1.0, atol=1e-15)


def test_reported_coupling_matrix_is_symmetric_and_hollow():
    run_audit.main()
    summary = json.loads((HERE / "data" / "summary.json").read_text(encoding="utf-8"))
    weights = np.asarray(summary["hebbian_coupling_matrix"])
    np.testing.assert_allclose(weights, weights.T, atol=1e-15)
    np.testing.assert_allclose(np.diag(weights), 0.0, atol=1e-15)

