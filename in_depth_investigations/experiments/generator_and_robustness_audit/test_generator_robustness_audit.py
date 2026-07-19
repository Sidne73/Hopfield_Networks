"""Regression and physicality tests for the generator/robustness audit."""

from __future__ import annotations

import numpy as np
from scipy.linalg import expm

import audit_model as audit


mm = audit.mm


def test_spectrum_and_degeneracies() -> None:
    spaces = audit.spectral_projectors(audit.hamiltonian_lambda(1.0))
    assert [round(energy) for energy, _ in spaces] == [-3, -1, 1, 3]
    assert [round(np.trace(projector).real) for _, projector in spaces] == [2, 6, 6, 2]


def test_rate_detailed_balance_and_zero_frequency() -> None:
    for delta in (0.5, 2.0, 4.0):
        ratio = audit.fermi_rate(delta, 4.0, 1.0) / audit.fermi_rate(-delta, 4.0, 1.0)
        assert np.isclose(ratio, np.exp(-4.0 * delta))
    assert audit.fermi_rate(0.0, 4.0, 1.0) == 0.5


def test_gibbs_state_is_stationary() -> None:
    hamiltonian = audit.hamiltonian_lambda(1.0)
    generator, _ = audit.sector_liouvillian(
        hamiltonian, 4.0, {"X": 1.0, "Y": 1.0, "Z": 1.0}
    )
    gibbs = mm.gibbs_state(hamiltonian, 4.0)
    assert np.linalg.norm(generator @ gibbs.reshape(-1, order="F")) < 1e-10


def test_generators_do_not_commute() -> None:
    hamiltonian = audit.hamiltonian_lambda(1.0)
    retrieval, _ = audit.sector_liouvillian(
        hamiltonian, 4.0, {"X": 1.0, "Y": 1.0, "Z": 1.0}
    )
    phase = mm.liouvillian(np.zeros_like(hamiltonian), mm.phase_dephasing_jumps(0.12))
    commutator = retrieval @ phase - phase @ retrieval
    assert np.linalg.norm(commutator.toarray()) > 1e-6


def test_strang_beats_first_order_at_small_step() -> None:
    hamiltonian = audit.hamiltonian_lambda(1.0)
    retrieval, _ = audit.sector_liouvillian(
        hamiltonian, 4.0, {"X": 1.0, "Y": 1.0, "Z": 1.0}
    )
    phase = mm.liouvillian(np.zeros_like(hamiltonian), mm.phase_dephasing_jumps(0.12))
    retrieval = retrieval.toarray()
    phase = phase.toarray()
    step = 0.05
    exact = expm((retrieval + phase) * step)
    lie = expm(phase * step) @ expm(retrieval * step)
    strang = expm(phase * step / 2) @ expm(retrieval * step) @ expm(phase * step / 2)
    assert np.linalg.norm(strang - exact) < np.linalg.norm(lie - exact)


def test_feedback_cycle_is_cptp() -> None:
    hamiltonian = audit.hamiltonian_lambda(1.0)
    generator, _ = audit.sector_liouvillian(
        hamiltonian,
        4.0,
        {"X": 1.0, "Y": 1.0, "Z": 1.0},
        external_dephasing=[0.12] * 4,
    )
    cycle = audit.superoperator_feedback() @ expm(generator.toarray() * 0.25)
    diagnostics = audit.choi_diagnostics(cycle, mm.DIMENSION)
    assert diagnostics["trace_preservation_error"] < 1e-10
    assert diagnostics["choi_minimum_eigenvalue"] > -1e-10


def test_logical_recovery_channels_are_cptp() -> None:
    channel, diagnostics = audit.encoded_phase_recovery_channel(
        [0.03, 0.04, 0.20, 0.18], [], [0.0] * 4, 0.25, 0b0010
    )
    assert channel.shape == (4, 4)
    assert diagnostics["logical_tp_error_from_kraus"] < 1e-12
    assert diagnostics["choi_minimum_eigenvalue"] > -1e-12
    assert abs(diagnostics["average_code_leakage"]) < 1e-12


def test_dephasing_xor_distribution_is_normalized() -> None:
    distribution = audit.pauli_error_distribution(
        [(0b1000, 0.1), (0b0100, 0.2), (0b1010, 0.05)], 0.25
    )
    assert np.all(distribution >= 0)
    assert np.isclose(distribution.sum(), 1.0)


def test_symmetry_preserving_couplings_commute_with_logical_z() -> None:
    logical_z = mm.pauli_string("ZIZI")
    for _, coupling in audit.symmetry_preserving_couplings():
        assert np.linalg.norm(coupling @ logical_z - logical_z @ coupling) < 1e-12


def test_dense_and_sparse_propagation_agree() -> None:
    hamiltonian = audit.hamiltonian_lambda(1.0)
    generator, _ = audit.sector_liouvillian(
        hamiltonian, 4.0, {"X": 1.0, "Y": 1.0, "Z": 1.0}
    )
    vector = mm.projector(mm.MEMORIES[0]).reshape(-1, order="F")
    dense = expm(generator.toarray() * 0.1) @ vector
    from scipy.sparse.linalg import expm_multiply

    sparse = expm_multiply(generator * 0.1, vector)
    assert np.linalg.norm(dense - sparse) < 1e-10


def test_rebuilt_transverse_generator_has_its_own_gibbs_state() -> None:
    hamiltonian = audit.hamiltonian_lambda(1.0, transverse_field=0.05)
    generator, _ = audit.sector_liouvillian(
        hamiltonian, 4.0, {"X": 1.0, "Y": 1.0, "Z": 1.0}
    )
    gibbs = mm.gibbs_state(hamiltonian, 4.0).reshape(-1, order="F")
    assert np.linalg.norm(generator @ gibbs) < 1e-10
