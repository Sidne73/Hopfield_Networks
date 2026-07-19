"""Regression and independent numerical tests for the reviewer diagnostics."""

from collections import Counter

import numpy as np

from diagnostics import (
    DEFAULT_SETTINGS,
    exhaustive_basin,
    full_process_bundle,
    isolated_dephasing_validation,
    one_cycle_validation,
    phase_resolved_diagnostics,
    propagation_crosscheck,
)


def test_exhaustive_enumeration_has_every_mask_for_both_targets_and_conditions() -> None:
    rows, _, _ = exhaustive_basin()
    assert len(rows) == 2 * 16 * 3
    for target in ("A", "B"):
        masks = {row["mask"] for row in rows if row["target"] == target}
        assert masks == {format(mask, "04b") for mask in range(16)}
    controlled_a = [row for row in rows if row["target"] == "A" and row["condition"] == "controlled"]
    assert Counter(row["radius"] for row in controlled_a) == {0: 1, 1: 4, 2: 6, 3: 4, 4: 1}


def test_isolated_two_memory_formula_matches_machine_precision() -> None:
    validation = isolated_dephasing_validation()
    assert validation["absolute_error"] < 1e-12
    assert np.isclose(validation["numerical_entanglement_fidelity"], 0.510746800672545, atol=1e-12)


def test_dense_and_krylov_propagators_agree() -> None:
    validation = propagation_crosscheck(DEFAULT_SETTINGS)
    assert validation["dense_vs_krylov_vector_2norm"] < 1e-11
    assert validation["dense_trace_error"] < 1e-12
    assert validation["krylov_trace_error"] < 1e-12


def test_one_cycle_map_is_cptp() -> None:
    validation = one_cycle_validation()
    assert validation["choi_min_eigenvalue"] > -1e-11
    assert validation["trace_preservation_frobenius_error"] < 1e-11
    assert validation["choi_hermiticity_error"] < 1e-11


def test_process_metrics_are_physical_and_control_reduces_leakage() -> None:
    bundle = full_process_bundle()
    for condition in ("passive", "controlled"):
        metrics = bundle[condition]
        assert 0.0 <= metrics["entanglement_fidelity"] <= 1.0
        assert 0.0 <= metrics["average_fidelity_unconditioned"] <= 1.0
        assert metrics["average_fidelity_formula_residual"] < 1e-12
        assert abs(metrics["choi_trace"] - 1.0) < 1e-11
        assert metrics["choi_min_eigenvalue"] > -1e-11
    assert bundle["controlled"]["leakage_bell_average"] < bundle["passive"]["leakage_bell_average"]
    # The small X/Y transfer entries expose the unresolved coherence loss.
    assert bundle["controlled"]["pauli_transfer_matrix"][1][1] < 0.03
    assert bundle["controlled"]["pauli_transfer_matrix"][2][2] < 0.03


def test_complex_conditional_coherence_is_preserved_and_matches_symmetric_magnitude() -> None:
    boundary, random_rows, _ = phase_resolved_diagnostics()
    final = boundary[-1]
    conditional_complex = final["conditional_chi_post_real"] + 1j * final["conditional_chi_post_imag"]
    assert np.isclose(abs(conditional_complex), final["conditional_coherence_post"], atol=1e-12)
    assert "conditional_chi_real" in random_rows[0]
    assert "conditional_chi_imag" in random_rows[0]
