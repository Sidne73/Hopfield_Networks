"""Physics and regression tests for the exact recovery analysis."""

import numpy as np

from optimal_system_recovery import (
    CODE_PROJECTOR,
    CODE_STATES,
    ENCODING_ISOMETRY,
    IDENTITY_PHYSICAL,
    LOGICAL_Z_OPERATORS,
    XXXX,
    ZZZZ,
    apply_parity_recovery,
    composed_kraus,
    cumulative_recovered_probabilities,
    dephasing_kraus,
    entanglement_fidelity_from_kraus,
    exact_optimal_entanglement_fidelity,
    kl_residual_by_error_product,
    logical_channel,
    oracle_corrected_channel,
    parity_recovery_kraus,
    phase_flip_probability,
    recovered_logical_probabilities,
)


def test_four_cats_form_the_four_dimensional_stabilizer_code() -> None:
    np.testing.assert_allclose(
        ENCODING_ISOMETRY.conj().T @ ENCODING_ISOMETRY, np.eye(4), atol=1e-14
    )
    assert np.linalg.matrix_rank(CODE_PROJECTOR) == 4
    for ket in CODE_STATES:
        np.testing.assert_allclose(XXXX @ ket, ket, atol=1e-14)
        np.testing.assert_allclose(ZZZZ @ ket, ket, atol=1e-14)


def test_parity_recovery_is_cptp_and_returns_noise_to_code() -> None:
    kraus = parity_recovery_kraus()
    completeness = sum(
        (operator.conj().T @ operator for operator in kraus),
        start=np.zeros((16, 16), dtype=np.complex128),
    )
    np.testing.assert_allclose(completeness, IDENTITY_PHYSICAL, atol=1e-14)
    rho = np.outer(CODE_STATES[2], CODE_STATES[2].conj())
    noisy = sum(
        (operator @ rho @ operator.conj().T for operator in dephasing_kraus(0.7, 0.12)),
        start=np.zeros_like(rho),
    )
    recovered = apply_parity_recovery(noisy)
    np.testing.assert_allclose(np.trace(CODE_PROJECTOR @ recovered), 1.0, atol=1e-13)


def test_analytic_optimum_matches_constructive_recovery_exactly() -> None:
    for time in (0.0, 0.25, 1.0, 8.0):
        q = float(phase_flip_probability(time, 0.12))
        direct = entanglement_fidelity_from_kraus(
            composed_kraus(parity_recovery_kraus(), dephasing_kraus(time, 0.12))
        )
        np.testing.assert_allclose(
            direct, exact_optimal_entanglement_fidelity(q), atol=2e-14
        )


def test_recovered_logical_channel_is_trace_preserving_pauli_channel() -> None:
    q = float(phase_flip_probability(1.3, 0.12))
    probabilities = recovered_logical_probabilities(q)
    np.testing.assert_allclose(probabilities.sum(), 1.0, atol=1e-14)
    rho = np.ones((4, 4), dtype=np.complex128) / 4.0
    output = logical_channel(rho, q, recovered=True)
    np.testing.assert_allclose(np.trace(output), 1.0, atol=1e-14)
    for operator in LOGICAL_Z_OPERATORS:
        np.testing.assert_allclose(operator.conj().T @ operator, np.eye(4), atol=1e-14)


def test_oracle_requires_branch_resolution_and_is_exact_identity() -> None:
    rng = np.random.default_rng(18)
    amplitudes = rng.normal(size=4) + 1j * rng.normal(size=4)
    amplitudes /= np.linalg.norm(amplitudes)
    ket = ENCODING_ISOMETRY @ amplitudes
    rho = np.outer(ket, ket.conj())
    corrected = oracle_corrected_channel(rho, 8.0, 0.12)
    np.testing.assert_allclose(corrected, rho, atol=2e-14)


def test_kl_residual_identifies_only_weight_two_logical_products() -> None:
    residual = kl_residual_by_error_product(1.0, 0.12)
    for mask, value in enumerate(residual):
        if mask.bit_count() == 2:
            assert value > 1e-8
        else:
            assert value < 1e-13


def test_feedback_cadence_does_not_change_cumulative_entanglement_fidelity() -> None:
    values = [
        cumulative_recovered_probabilities(8.0, cycle_time, 0.12)[0]
        for cycle_time in (8.0, 4.0, 2.0, 1.0, 0.5, 0.25, 0.125)
    ]
    np.testing.assert_allclose(values, values[0], atol=2e-14)


def test_dephasing_kraus_channel_is_tp() -> None:
    kraus = dephasing_kraus(3.7, 0.12)
    completeness = sum(
        (operator.conj().T @ operator for operator in kraus),
        start=np.zeros((16, 16), dtype=np.complex128),
    )
    np.testing.assert_allclose(completeness, IDENTITY_PHYSICAL, atol=2e-14)
