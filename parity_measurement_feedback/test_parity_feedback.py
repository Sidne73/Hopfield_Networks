import numpy as np

from parity_feedback import (
    FeedbackSettings,
    apply_measurement_feedback,
    compare,
)
from qhn_simulator import DIMENSION, get_memory


def _cat_error_state():
    state = np.zeros(DIMENSION, dtype=complex)
    state[0b0011] = 1.0 / np.sqrt(2.0)
    state[0b1100] = -1.0 / np.sqrt(2.0)
    return state


def test_feedback_channel_maps_phase_error_to_target():
    error = _cat_error_state()
    target = get_memory("cat_0011_1100").state
    corrected = apply_measurement_feedback(np.outer(error, error.conj()))
    assert np.isclose(np.real(np.vdot(target, corrected @ target)), 1.0)


def test_feedback_channel_is_trace_preserving_and_positive():
    rng = np.random.default_rng(7)
    matrix = rng.normal(size=(DIMENSION, DIMENSION)) + 1j * rng.normal(
        size=(DIMENSION, DIMENSION)
    )
    rho = matrix @ matrix.conj().T
    rho /= np.trace(rho)
    corrected = apply_measurement_feedback(rho)
    assert np.isclose(np.trace(corrected), 1.0)
    assert np.linalg.eigvalsh(corrected).min() > -1e-12


def test_feedback_improves_noisy_fidelity():
    result = compare(
        FeedbackSettings(initial_state_count=8, points_per_cycle=2)
    )
    assert result.controlled_final_fidelity > result.uncontrolled_final_fidelity
    assert result.controlled_time_average > result.uncontrolled_time_average
