import numpy as np

from lossy_ancilla import (
    ANCILLA_GROUND,
    AncillaSettings,
    build_joint_model,
    cat_phase_states,
    compare,
    correction_transition_operator,
    initial_joint_density_matrix,
    simulate,
)


def test_phase_error_state_is_orthogonal_and_correction_is_directional():
    target, error = cat_phase_states()
    transition = correction_transition_operator()
    assert np.isclose(np.vdot(target, error), 0.0)
    assert np.allclose(transition @ error, target)
    assert np.allclose(transition @ target, 0.0)


def test_joint_initial_state_is_physical():
    state = initial_joint_density_matrix(AncillaSettings(initial_state_count=4))
    assert np.isclose(np.trace(state), 1.0)
    assert np.allclose(state, state.conj().T)
    assert np.linalg.eigvalsh(state).min() > -1e-12


def test_joint_liouvillian_preserves_trace():
    settings = AncillaSettings(n_times=3, total_time=0.1)
    generator, _, _ = build_joint_model(settings, controlled=True)
    trace_row = np.eye(32, dtype=complex).reshape(-1, order="F").conj()
    assert np.linalg.norm(trace_row @ generator) < 1e-10


def test_zero_coupling_matches_uncontrolled_trajectory():
    settings = AncillaSettings(
        ancilla_coupling=0.0,
        n_times=7,
        total_time=0.3,
        initial_state_count=3,
    )
    initial = initial_joint_density_matrix(settings)
    uncontrolled = simulate(
        settings, controlled=False, initial_density_matrix=initial
    )
    nominally_controlled = simulate(
        settings, controlled=True, initial_density_matrix=initial
    )
    assert np.allclose(
        nominally_controlled.fidelities, uncontrolled.fidelities, atol=1e-12
    )


def test_isolated_error_state_is_autonomously_corrected():
    _, error = cat_phase_states()
    joint_error = np.kron(error, ANCILLA_GROUND)
    initial = np.outer(joint_error, joint_error.conj())
    settings = AncillaSettings(
        engineered_rate=0.0,
        dephasing_rate=0.0,
        total_time=4.0,
        n_times=41,
    )
    trajectory = simulate(
        settings, controlled=True, initial_density_matrix=initial
    )
    assert trajectory.fidelities[0] < 1e-12
    assert trajectory.fidelities[-1] > 0.999
    assert trajectory.ancilla_excited_populations[-1] < 1e-4


def test_lossy_ancilla_improves_reported_fidelity():
    settings = AncillaSettings(n_times=41, initial_state_count=8)
    result = compare(settings)
    assert result.controlled_final_fidelity > (
        result.uncontrolled_final_fidelity + 0.01
    )
    assert result.controlled_time_average > (
        result.uncontrolled_time_average + 0.005
    )
    assert 0.0 < result.peak_ancilla_excitation < 1.0
