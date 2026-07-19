import numpy as np

from two_body_control import (
    TwoBodySettings,
    compare,
    pair_control_hamiltonian,
)
from qhn_simulator import get_memory


def test_pair_control_is_hermitian():
    control = pair_control_hamiltonian(0.1)
    assert np.allclose(control, control.conj().T)


def test_pair_control_has_no_direct_target_expectation():
    target = get_memory("cat_0011_1100").state
    control = pair_control_hamiltonian(0.1)
    assert np.isclose(np.vdot(target, control @ target), 0.0)


def test_pair_control_changes_noisy_trajectory():
    result = compare(TwoBodySettings(initial_state_count=8, n_times=41))
    assert max(abs(result.maximum_gain), abs(result.minimum_gain)) > 1e-5
