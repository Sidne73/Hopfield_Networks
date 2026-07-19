import numpy as np

from qhn_simulator import (
    DIMENSION,
    MEMORIES,
    ambient_jump_operators,
    ambient_reference_state,
    get_memory,
    gibbs_state,
    lindblad_rhs,
    liouvillian,
    memory_hamiltonian,
    pure_state_fidelity,
    random_density_matrices,
    simulate_fidelity,
    stationary_density_matrix,
    thermal_jump_operators,
)


def test_every_memory_is_normalized_and_stabilized():
    for memory in MEMORIES.values():
        assert np.isclose(np.vdot(memory.state, memory.state), 1.0)
        h_matrix = memory_hamiltonian(memory.key)
        assert np.allclose(h_matrix @ memory.state, -4.0 * memory.state)
        eigenvalues = np.linalg.eigvalsh(h_matrix)
        assert np.sum(np.isclose(eigenvalues, eigenvalues.min())) == 1


def test_coherent_memories_have_off_diagonal_density_matrix_elements():
    for key in ("cat_0011_1100", "ghz_plus", "linear_cluster"):
        state = get_memory(key).state
        rho = np.outer(state, state.conj())
        assert np.linalg.norm(rho - np.diag(np.diag(rho))) > 0.1


def test_random_density_matrices_are_physical():
    for kind in ("pure", "mixed"):
        for rho in random_density_matrices(4, kind=kind, seed=123):
            assert np.allclose(rho, rho.conj().T)
            assert np.isclose(np.trace(rho), 1.0)
            assert np.linalg.eigvalsh(rho).min() > -1e-12


def test_thermal_lindbladian_preserves_trace_and_hermiticity():
    h_matrix = memory_hamiltonian("cat_0011_1100")
    rho = random_density_matrices(1, kind="mixed", seed=9)[0]
    derivative = lindblad_rhs(rho, h_matrix, thermal_jump_operators(h_matrix, 1.2))
    assert np.isclose(np.trace(derivative), 0.0, atol=1e-11)
    assert np.allclose(derivative, derivative.conj().T, atol=1e-11)


def test_gibbs_state_is_stationary_for_every_memory():
    beta = 1.3
    for key in MEMORIES:
        h_matrix = memory_hamiltonian(key)
        gibbs = gibbs_state(h_matrix, beta)
        derivative = lindblad_rhs(
            gibbs, h_matrix, thermal_jump_operators(h_matrix, beta)
        )
        assert np.linalg.norm(derivative) < 1e-10


def test_infinite_temperature_equilibrium_fidelity_is_one_over_dimension():
    for key in MEMORIES:
        result = simulate_fidelity(
            0.0,
            memory_key=key,
            ambient_relaxation_rate=0.0,
            ambient_dephasing_rate=0.0,
            n_initial_states=1,
            n_times=3,
            t_max=0.1,
        )
        assert np.isclose(result.equilibrium_fidelity, 1 / DIMENSION)


def test_equilibrium_fidelity_matches_stabilizer_partition_function():
    beta = 1.7
    expected = (1.0 / (1.0 + np.exp(-2.0 * beta))) ** 4
    for key in MEMORIES:
        h_matrix = memory_hamiltonian(key)
        actual = pure_state_fidelity(gibbs_state(h_matrix, beta), get_memory(key).state)
        assert np.isclose(actual, expected)


def test_full_density_simulation_converges_toward_gibbs_fidelity():
    result = simulate_fidelity(
        2.0,
        memory_key="linear_cluster",
        ambient_relaxation_rate=0.0,
        ambient_dephasing_rate=0.0,
        n_initial_states=2,
        n_times=81,
        t_max=8.0,
    )
    assert result.fidelities.shape == (81, 2)
    assert np.all((result.fidelities >= 0.0) & (result.fidelities <= 1.0))
    assert np.max(np.abs(result.fidelities[-1] - result.equilibrium_fidelity)) < 0.03


def test_ambient_bath_alone_has_product_thermal_fixed_point():
    beta_ambient = 1.4
    jumps = ambient_jump_operators(
        beta_ambient, relaxation_rate=0.2, dephasing_rate=0.3
    )
    reference = ambient_reference_state(beta_ambient)
    derivative = lindblad_rhs(
        reference, np.zeros((DIMENSION, DIMENSION), dtype=complex), jumps
    )
    assert np.linalg.norm(derivative) < 1e-12


def test_computational_dephasing_destroys_cat_coherence():
    cat = get_memory("cat_0011_1100").state
    rho = np.outer(cat, cat.conj())
    jumps = ambient_jump_operators(
        beta_ambient=1.0, relaxation_rate=0.0, dephasing_rate=0.2
    )
    derivative = lindblad_rhs(
        rho, np.zeros((DIMENSION, DIMENSION), dtype=complex), jumps
    )
    assert np.real(derivative[0b0011, 0b1100]) < 0.0
    assert np.allclose(np.diag(derivative), 0.0)


def test_total_stationary_state_solves_combined_lindblad_equation():
    h_matrix = memory_hamiltonian("ghz_plus")
    jumps = thermal_jump_operators(h_matrix, beta=2.0) + ambient_jump_operators(
        beta_ambient=0.7, relaxation_rate=0.08, dephasing_rate=0.12
    )
    generator = liouvillian(h_matrix, jumps)
    stationary = stationary_density_matrix(generator)
    residual = generator @ stationary.reshape(-1, order="F")
    assert np.linalg.norm(residual) < 1e-10
    assert np.isclose(np.trace(stationary), 1.0)
    assert np.linalg.eigvalsh(stationary).min() > -1e-10


def test_ambient_dephasing_penalizes_coherent_memory_more_than_product_memory():
    settings = dict(
        beta=2.0,
        beta_ambient=1.0,
        ambient_relaxation_rate=0.0,
        ambient_dephasing_rate=0.15,
        n_initial_states=1,
        n_times=3,
        t_max=0.1,
    )
    product = simulate_fidelity(memory_key="product_0011", **settings)
    cat = simulate_fidelity(memory_key="cat_0011_1100", **settings)
    product_loss = product.control_gibbs_fidelity - product.equilibrium_fidelity
    cat_loss = cat.control_gibbs_fidelity - cat.equilibrium_fidelity
    assert cat_loss > product_loss + 0.1
