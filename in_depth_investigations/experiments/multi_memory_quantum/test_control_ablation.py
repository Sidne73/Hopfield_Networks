"""Focused tests for the four-way controller-backaction ablation."""

from dataclasses import replace

import numpy as np

from multi_memory_quantum import (
    MEMORIES,
    Settings,
    bit_flip_corruption,
    fidelity,
    physicality_errors,
    projector,
    run_four_conditions,
    run_three_conditions,
    simulate_feedback,
)


EXPECTED_KEYS = {
    "no_phase_no_feedback",
    "no_phase_with_feedback",
    "phase_no_feedback",
    "phase_with_feedback",
}


def test_four_way_ablation_has_common_timing_and_physical_states() -> None:
    settings = replace(Settings(), total_time=1.0, points_per_cycle=2)
    runs = run_four_conditions(projector(MEMORIES[0]), settings)
    assert set(runs) == EXPECTED_KEYS
    reference_times = runs["no_phase_no_feedback"].times
    for trajectory in runs.values():
        np.testing.assert_allclose(trajectory.times, reference_times)
        assert max(physicality_errors(trajectory.states)) < 2e-11


def test_default_feedback_path_is_unchanged() -> None:
    settings = replace(Settings(), total_time=0.5, points_per_cycle=2)
    initial = projector(MEMORIES[0])
    default = simulate_feedback(initial, settings)
    explicit = simulate_feedback(initial, settings, dephasing=True)
    np.testing.assert_allclose(default.times, explicit.times, atol=0.0)
    np.testing.assert_allclose(default.states, explicit.states, atol=0.0)


def test_original_three_conditions_equal_corresponding_four_way_arms() -> None:
    settings = replace(Settings(), total_time=0.5, points_per_cycle=2)
    initial = projector(MEMORIES[1])
    old = run_three_conditions(initial, settings)
    new = run_four_conditions(initial, settings)
    mapping = {
        "ideal": "no_phase_no_feedback",
        "noisy_uncontrolled": "phase_no_feedback",
        "noisy_controlled": "phase_with_feedback",
    }
    for old_key, new_key in mapping.items():
        np.testing.assert_allclose(old[old_key].states, new[new_key].states, atol=0.0)


def test_feedback_gain_is_symmetric_for_retention_and_recall() -> None:
    settings = replace(Settings(), total_time=2.0, points_per_cycle=2)
    for task in ("retention", "recall"):
        gains = []
        for ket in MEMORIES:
            initial = projector(ket)
            if task == "recall":
                initial = bit_flip_corruption(initial, settings.bit_flip_probability)
            runs = run_four_conditions(initial, settings)
            uncontrolled = fidelity(runs["phase_no_feedback"].states, ket)[-1]
            controlled = fidelity(runs["phase_with_feedback"].states, ket)[-1]
            gains.append(float(controlled - uncontrolled))
        assert gains[0] > 0
        np.testing.assert_allclose(gains[0], gains[1], atol=2e-13)
