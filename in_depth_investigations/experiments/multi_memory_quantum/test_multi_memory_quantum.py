"""Regression and physics tests for the simultaneous-memory experiment."""

from dataclasses import replace

import numpy as np

from multi_memory_quantum import (
    MEMORIES,
    MEMORY_PROJECTOR,
    Settings,
    apply_parity_feedback,
    bit_flip_corruption,
    fidelity,
    hebbian_couplings,
    logical_coherence,
    memory_hamiltonian,
    memory_superposition,
    physicality_errors,
    projector,
    simulate_feedback,
    simulate_uncontrolled,
)


def test_two_memories_are_orthonormal() -> None:
    gram = np.asarray([[np.vdot(left, right) for right in MEMORIES] for left in MEMORIES])
    np.testing.assert_allclose(gram, np.eye(2), atol=1e-14)


def test_hebbian_matrix_has_expected_pair_structure() -> None:
    expected = np.zeros((4, 4))
    expected[0, 1] = expected[1, 0] = 0.5
    expected[2, 3] = expected[3, 2] = 0.5
    np.testing.assert_allclose(hebbian_couplings(), expected, atol=1e-14)


def test_shared_hamiltonian_has_exact_two_dimensional_ground_space() -> None:
    hamiltonian = memory_hamiltonian()
    eigenvalues = np.linalg.eigvalsh(hamiltonian)
    assert np.count_nonzero(np.isclose(eigenvalues, -3.0)) == 2
    for memory in MEMORIES:
        np.testing.assert_allclose(hamiltonian @ memory, -3.0 * memory, atol=1e-13)
    ground_projector = np.zeros_like(hamiltonian)
    _, eigenvectors = np.linalg.eigh(hamiltonian)
    ground_projector = eigenvectors[:, :2] @ eigenvectors[:, :2].conj().T
    np.testing.assert_allclose(ground_projector, MEMORY_PROJECTOR, atol=1e-12)


def test_feedback_is_trace_preserving_positive_and_fixes_each_memory() -> None:
    rng = np.random.default_rng(71)
    matrix = rng.normal(size=(16, 16)) + 1j * rng.normal(size=(16, 16))
    rho = matrix @ matrix.conj().T
    rho /= np.trace(rho)
    output = apply_parity_feedback(rho)
    np.testing.assert_allclose(np.trace(output), 1.0, atol=1e-13)
    assert np.linalg.eigvalsh(output).min() > -1e-13
    for ket in MEMORIES:
        np.testing.assert_allclose(apply_parity_feedback(projector(ket)), projector(ket), atol=1e-13)


def test_independent_bit_flip_channel_is_physical_and_symmetric() -> None:
    probability = 0.08
    values = []
    for ket in MEMORIES:
        corrupted = bit_flip_corruption(projector(ket), probability)
        np.testing.assert_allclose(np.trace(corrupted), 1.0, atol=1e-13)
        assert np.linalg.eigvalsh(corrupted).min() > -1e-13
        values.append(float(fidelity(corrupted[None, :, :], ket)[0]))
    np.testing.assert_allclose(values[0], values[1], atol=1e-14)


def test_feedback_improves_individual_retention_but_not_perfectly_coherence() -> None:
    settings = replace(Settings(), total_time=2.0, points_per_cycle=2)
    uncontrolled = simulate_uncontrolled(projector(MEMORIES[0]), settings, dephasing=True)
    controlled = simulate_feedback(projector(MEMORIES[0]), settings)
    assert fidelity(controlled.states, MEMORIES[0])[-1] > fidelity(uncontrolled.states, MEMORIES[0])[-1]

    logical_plus = memory_superposition()
    coherent = simulate_feedback(projector(logical_plus), settings)
    assert logical_coherence(coherent.states)[-1] < 0.99


def test_logical_coherence_obeys_the_predicted_uncorrected_decay() -> None:
    settings = replace(Settings(), total_time=2.0, points_per_cycle=2)
    logical_plus = projector(memory_superposition())
    reference = simulate_uncontrolled(logical_plus, settings, dephasing=False)
    controlled = simulate_feedback(logical_plus, settings)
    measured_ratio = (
        logical_coherence(controlled.states)[-1]
        / logical_coherence(reference.states)[-1]
    )
    predicted_ratio = np.exp(
        -4.0 * settings.dephasing_rate * settings.total_time
    )
    np.testing.assert_allclose(measured_ratio, predicted_ratio, rtol=2e-8)


def test_numerical_trajectories_remain_physical() -> None:
    settings = replace(Settings(), total_time=1.0, points_per_cycle=2)
    trajectory = simulate_feedback(projector(memory_superposition()), settings)
    assert max(physicality_errors(trajectory.states)) < 2e-11
