import numpy as np

from coherent_nonlocal import NonlocalSettings, compare
from qhn_simulator import get_memory, memory_hamiltonian, pauli_string


def test_xxxx_control_commutes_with_memory_hamiltonian():
    hamiltonian = memory_hamiltonian("cat_0011_1100")
    stabilizer = pauli_string("XXXX")
    assert np.allclose(hamiltonian @ stabilizer, stabilizer @ hamiltonian)


def test_target_is_an_eigenstate_of_control():
    target = get_memory("cat_0011_1100").state
    assert np.allclose(pauli_string("XXXX") @ target, target)


def test_direct_control_does_not_recover_markovian_dephasing():
    result = compare(NonlocalSettings(initial_state_count=8, n_times=41))
    assert result.maximum_trajectory_difference < 1e-10
    assert result.ideal_final_fidelity > result.controlled_final_fidelity + 0.05

