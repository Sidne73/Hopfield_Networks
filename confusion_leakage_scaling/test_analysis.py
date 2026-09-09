"""Checks for the confusion/leakage state decomposition."""

from __future__ import annotations

import numpy as np

from confusion_leakage_scaling.run_analysis import N_VALUES, read_source, stage_rows


def test_probability_partition_and_expected_grid() -> None:
    rows = read_source()
    assert len(rows) == len(N_VALUES) * 1 * 2 * 8
    assert {row["separation_family"] for row in rows} == {"balanced"}
    assert {row["protocol"] for row in rows} == {"baseline", "optimized"}
    for row in rows:
        assert float(row["Q_correct"]) >= -1.0e-12
        assert float(row["Q_wrong"]) >= -1.0e-12
        assert float(row["Q_leakage"]) >= -1.0e-12
        assert float(row["initial_Q_correct"]) >= -1.0e-12
        assert float(row["initial_Q_wrong"]) >= -1.0e-12
        assert float(row["initial_Q_leakage"]) >= -1.0e-12
        np.testing.assert_allclose(
            float(row["initial_Q_correct"])
            + float(row["initial_Q_wrong"])
            + float(row["initial_Q_leakage"]),
            1.0,
            atol=5.0e-15,
        )
        assert float(row["initial_target_consistency_error"]) < 5.0e-15
        np.testing.assert_allclose(float(row["partition_sum"]), 1.0, atol=5.0e-15)
        assert float(row["manifold_consistency_error"]) < 5.0e-15


def test_long_format_contains_initial_and_both_final_protocols() -> None:
    stages = stage_rows(read_source())
    assert len(stages) == len(N_VALUES) * 1 * 8 * 3
    assert {row["stage"] for row in stages} == {
        "initial",
        "baseline_final",
        "optimized_final",
    }
    for row in stages:
        np.testing.assert_allclose(
            float(row["Q_correct"])
            + float(row["Q_wrong"])
            + float(row["Q_leakage"]),
            1.0,
            atol=5.0e-15,
        )
