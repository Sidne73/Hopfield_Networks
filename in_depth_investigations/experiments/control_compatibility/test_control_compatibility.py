import numpy as np

from control_compatibility import (
    CompatibilitySettings,
    apply_cycle,
    apply_partially_resolved_cycle,
    coherent_memory_superposition,
    simulate,
    stored_memories,
)


def test_stored_cat_memories_are_orthonormal():
    memories = stored_memories()
    gram = np.array([[np.vdot(left, right) for right in memories] for left in memories])
    assert np.allclose(gram, np.eye(len(memories)))


def test_every_cycle_map_preserves_trace_and_positivity():
    memories = stored_memories()
    state = coherent_memory_superposition(memories)
    rho = np.outer(state, state.conj())
    for mode in ("uncontrolled", "parity", "oracle"):
        output = apply_cycle(rho, CompatibilitySettings(), mode)
        assert np.isclose(np.trace(output), 1.0)
        assert np.linalg.eigvalsh(output).min() > -1e-12


def test_parity_feedback_preserves_basis_but_not_all_coherence():
    result = simulate(CompatibilitySettings(total_time=2.0))
    assert result.parity_basis_fidelity[-1] > 1.0 - 1e-12
    assert result.parity_superposition_fidelity[-1] < 0.95
    assert result.oracle_superposition_fidelity[-1] > 1.0 - 1e-12


def test_uncontrolled_dephasing_damages_individual_cat_memories():
    result = simulate(CompatibilitySettings(total_time=2.0))
    assert result.uncontrolled_basis_fidelity[-1] < 0.7


def test_partial_resolution_interpolates_between_recoveries():
    memories = stored_memories()
    state = coherent_memory_superposition(memories)
    rho = np.outer(state, state.conj())
    settings = CompatibilitySettings()
    parity = apply_cycle(rho, settings, "parity")
    oracle = apply_cycle(rho, settings, "oracle")
    middle = apply_partially_resolved_cycle(rho, settings, 0.25)
    assert np.allclose(middle, 0.75 * parity + 0.25 * oracle)

