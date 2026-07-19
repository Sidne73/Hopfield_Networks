"""Four-qubit quantum associative-memory simulation with a thermal bath.

Each available pure memory is defined as the unique common +1 eigenstate of
four independent, commuting Pauli stabilizers.  The memory Hamiltonian is the
negative sum of those stabilizers.  Local X, Y, and Z system-bath couplings are
then resolved into the Hamiltonian's Bohr frequencies to form a Davies-type
thermal Lindblad generator.

Unlike the first, computational-basis-only version of this project, this module
propagates the complete 16 x 16 density matrix.  It therefore retains and
correctly evolves coherences and entanglement.
"""

from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
from typing import Literal, Sequence

import numpy as np
from numpy.typing import NDArray
from scipy.linalg import eigh
from scipy.sparse import csr_matrix, eye, kron
from scipy.sparse.linalg import expm_multiply, spsolve


ComplexArray = NDArray[np.complex128]
RealArray = NDArray[np.float64]

N_QUBITS = 4
DIMENSION = 2**N_QUBITS

I2 = np.eye(2, dtype=np.complex128)
X = np.array([[0, 1], [1, 0]], dtype=np.complex128)
Y = np.array([[0, -1j], [1j, 0]], dtype=np.complex128)
Z = np.array([[1, 0], [0, -1]], dtype=np.complex128)
PAULI = {"I": I2, "X": X, "Y": Y, "Z": Z}


@dataclass(frozen=True)
class MemorySpec:
    """Definition of one selectable pure stored state."""

    key: str
    label: str
    ket_label: str
    description: str
    state: ComplexArray
    # Each pair means K_mu = sign * the indicated Pauli string.
    stabilizers: tuple[tuple[int, str], ...]


@dataclass(frozen=True)
class SimulationResult:
    """Numerical output used by the app, figure generator, and tests."""

    times: RealArray
    fidelities: RealArray
    # With ambient noise this is the nonequilibrium stationary-state fidelity.
    equilibrium_fidelity: float
    control_gibbs_fidelity: float
    energies: RealArray
    initial_density_matrices: tuple[ComplexArray, ...]
    stationary_density_matrix: ComplexArray
    memory: MemorySpec


def basis_vector(index: int, dimension: int = DIMENSION) -> ComplexArray:
    vector = np.zeros(dimension, dtype=np.complex128)
    vector[index] = 1.0
    return vector


def _normalized_sum(*indices: int) -> ComplexArray:
    vector = sum((basis_vector(index) for index in indices), start=np.zeros(DIMENSION, dtype=np.complex128))
    return vector / np.linalg.norm(vector)


def _linear_cluster_state() -> ComplexArray:
    """Return the +1 graph state on the chain 0--1--2--3."""

    amplitudes = np.empty(DIMENSION, dtype=np.complex128)
    for index in range(DIMENSION):
        bits = [(index >> shift) & 1 for shift in range(3, -1, -1)]
        phase = (-1) ** (bits[0] * bits[1] + bits[1] * bits[2] + bits[2] * bits[3])
        amplitudes[index] = phase / 4.0
    return amplitudes


MEMORIES: dict[str, MemorySpec] = {
    "product_0011": MemorySpec(
        key="product_0011",
        label="Product memory |0011>",
        ket_label=r"|0011\rangle",
        description="The original two-up/two-down sigma-z pattern; it has no coherence or entanglement.",
        state=basis_vector(0b0011),
        stabilizers=((+1, "ZIII"), (+1, "IZII"), (-1, "IIZI"), (-1, "IIIZ")),
    ),
    "cat_0011_1100": MemorySpec(
        key="cat_0011_1100",
        label="Coherent cat memory (|0011> + |1100>)/sqrt(2)",
        ket_label=r"(|0011\rangle+|1100\rangle)/\sqrt{2}",
        description="A coherent superposition of the original pattern and its global inverse; genuinely four-partite entangled.",
        state=_normalized_sum(0b0011, 0b1100),
        stabilizers=((+1, "ZZII"), (-1, "IZZI"), (+1, "IIZZ"), (+1, "XXXX")),
    ),
    "ghz_plus": MemorySpec(
        key="ghz_plus",
        label="GHZ+ memory (|0000> + |1111>)/sqrt(2)",
        ket_label=r"(|0000\rangle+|1111\rangle)/\sqrt{2}",
        description="The canonical four-qubit GHZ state with long-range coherence.",
        state=_normalized_sum(0b0000, 0b1111),
        stabilizers=((+1, "ZZII"), (+1, "IZZI"), (+1, "IIZZ"), (+1, "XXXX")),
    ),
    "linear_cluster": MemorySpec(
        key="linear_cluster",
        label="Four-qubit linear cluster state",
        ket_label=r"|C_4\rangle",
        description="A graph state on a four-site chain, with distributed multipartite entanglement.",
        state=_linear_cluster_state(),
        stabilizers=((+1, "XZII"), (+1, "ZXZI"), (+1, "IZXZ"), (+1, "IIZX")),
    ),
}


def memory_keys() -> tuple[str, ...]:
    return tuple(MEMORIES)


def get_memory(key: str) -> MemorySpec:
    try:
        return MEMORIES[key]
    except KeyError as error:
        raise ValueError(f"Unknown memory {key!r}; choose one of {memory_keys()}.") from error


def pauli_string(label: str) -> ComplexArray:
    """Construct a tensor-product Pauli operator such as ``XZII``."""

    if len(label) != N_QUBITS or any(character not in PAULI for character in label):
        raise ValueError(f"Expected a {N_QUBITS}-character I/X/Y/Z Pauli string.")
    operator = PAULI[label[0]]
    for character in label[1:]:
        operator = np.kron(operator, PAULI[character])
    return operator


def memory_hamiltonian(memory_key: str, coupling: float = 1.0) -> ComplexArray:
    r"""Return H = -J sum_mu K_mu for the selected stabilizer memory."""

    if coupling <= 0:
        raise ValueError("coupling must be positive")
    memory = get_memory(memory_key)
    h_matrix = np.zeros((DIMENSION, DIMENSION), dtype=np.complex128)
    for sign, label in memory.stabilizers:
        h_matrix -= coupling * sign * pauli_string(label)
    return h_matrix


def local_bath_couplings() -> tuple[ComplexArray, ...]:
    """Return X_i, Y_i, and Z_i for every site i."""

    couplings: list[ComplexArray] = []
    for site in range(N_QUBITS):
        for axis in "XYZ":
            label = ["I"] * N_QUBITS
            label[site] = axis
            couplings.append(pauli_string("".join(label)))
    return tuple(couplings)


def _single_site_operator(operator: ComplexArray, site: int) -> ComplexArray:
    factors = [I2] * N_QUBITS
    factors[site] = operator
    result = factors[0]
    for factor in factors[1:]:
        result = np.kron(result, factor)
    return result


def _thermal_rate(delta_energy: float, beta: float, gamma: float) -> float:
    """Bounded rate gamma/(1+exp(beta*delta_E)), evaluated stably."""

    x = beta * delta_energy
    if x >= 0.0:
        exponential = np.exp(-x)
        return float(gamma * exponential / (1.0 + exponential))
    exponential = np.exp(x)
    return float(gamma / (1.0 + exponential))


def _spectral_projectors(
    h_matrix: ComplexArray, tolerance: float = 1e-9
) -> tuple[tuple[float, ComplexArray], ...]:
    """Group degenerate eigenspaces and return their orthogonal projectors."""

    eigenvalues, eigenvectors = eigh(h_matrix)
    groups: list[list[int]] = []
    for index, value in enumerate(eigenvalues):
        if not groups or abs(value - eigenvalues[groups[-1][0]]) > tolerance:
            groups.append([index])
        else:
            groups[-1].append(index)
    projectors: list[tuple[float, ComplexArray]] = []
    for group in groups:
        vectors = eigenvectors[:, group]
        projectors.append((float(np.mean(eigenvalues[group])), vectors @ vectors.conj().T))
    return tuple(projectors)


def thermal_jump_operators(
    h_matrix: ComplexArray,
    beta: float,
    gamma: float = 1.0,
    tolerance: float = 1e-10,
) -> tuple[ComplexArray, ...]:
    r"""Construct energy-resolved jumps from local Pauli bath couplings.

    For local S and energy change Delta, first form

        A_S(Delta) = sum_(e_f-e_i=Delta) Pi_(e_f) S Pi_(e_i),

    then return L_S(Delta) = sqrt(r_beta(Delta)) A_S(Delta), with
    r_beta(Delta)=gamma/(1+exp(beta Delta)).  Forward and reverse rates obey
    r_beta(Delta)/r_beta(-Delta)=exp(-beta Delta).
    """

    if beta < 0:
        raise ValueError("beta must be non-negative")
    if gamma <= 0:
        raise ValueError("gamma must be positive")

    eigenspaces = _spectral_projectors(h_matrix)
    jumps: list[ComplexArray] = []
    for system_operator in local_bath_couplings():
        frequency_components: dict[float, ComplexArray] = {}
        for final_energy, final_projector in eigenspaces:
            for initial_energy, initial_projector in eigenspaces:
                delta = float(np.round(final_energy - initial_energy, 10))
                component = final_projector @ system_operator @ initial_projector
                frequency_components.setdefault(
                    delta, np.zeros_like(h_matrix, dtype=np.complex128)
                )
                frequency_components[delta] += component
        for delta, component in frequency_components.items():
            if np.linalg.norm(component) > tolerance:
                jumps.append(np.sqrt(_thermal_rate(delta, beta, gamma)) * component)
    return tuple(jumps)


def ambient_jump_operators(
    beta_ambient: float,
    relaxation_rate: float = 0.05,
    dephasing_rate: float = 0.05,
    gap: float = 1.0,
) -> tuple[ComplexArray, ...]:
    r"""Return computational-basis ambient-noise jump operators.

    The ambient bath contains two physically distinct channels:

    * thermal T1 processes |1> -> |0> and |0> -> |1>, whose rate ratio is
      exp(-beta_ambient * gap);
    * temperature-independent pure Z dephasing.

    Pure dephasing exchanges no energy, so assigning it a temperature would not
    be meaningful without specifying a microscopic zero-frequency spectrum.
    """

    if beta_ambient < 0:
        raise ValueError("beta_ambient must be non-negative")
    if relaxation_rate < 0 or dephasing_rate < 0:
        raise ValueError("ambient rates must be non-negative")
    if gap <= 0:
        raise ValueError("gap must be positive")

    sigma_down = np.array([[0, 1], [0, 0]], dtype=np.complex128)
    sigma_up = sigma_down.conj().T
    downhill = _thermal_rate(-gap, beta_ambient, relaxation_rate)
    uphill = _thermal_rate(+gap, beta_ambient, relaxation_rate)

    jumps: list[ComplexArray] = []
    for site in range(N_QUBITS):
        if relaxation_rate > 0:
            jumps.append(np.sqrt(downhill) * _single_site_operator(sigma_down, site))
            jumps.append(np.sqrt(uphill) * _single_site_operator(sigma_up, site))
        if dephasing_rate > 0:
            jumps.append(
                np.sqrt(dephasing_rate) * _single_site_operator(Z, site)
            )
    return tuple(jumps)


def ambient_reference_state(beta_ambient: float, gap: float = 1.0) -> ComplexArray:
    r"""Return the product Gibbs state preferred by ambient T1 noise alone."""

    if beta_ambient < 0:
        raise ValueError("beta_ambient must be non-negative")
    excited_weight = np.exp(-beta_ambient * gap)
    one_qubit = np.diag([1.0, excited_weight]).astype(np.complex128)
    one_qubit /= np.trace(one_qubit)
    state = one_qubit
    for _ in range(N_QUBITS - 1):
        state = np.kron(state, one_qubit)
    return state


def lindblad_rhs(
    rho: ComplexArray, h_matrix: ComplexArray, jumps: Sequence[ComplexArray]
) -> ComplexArray:
    """Evaluate -i[H,rho] plus the Lindblad dissipator."""

    derivative = -1j * (h_matrix @ rho - rho @ h_matrix)
    for jump in jumps:
        jump_dagger = jump.conj().T
        loss = jump_dagger @ jump
        derivative += jump @ rho @ jump_dagger - 0.5 * (loss @ rho + rho @ loss)
    return derivative


def liouvillian(h_matrix: ComplexArray, jumps: Sequence[ComplexArray]) -> csr_matrix:
    """Return the sparse superoperator acting on column-vectorized rho."""

    dimension = h_matrix.shape[0]
    identity = eye(dimension, dtype=np.complex128, format="csr")
    h_sparse = csr_matrix(h_matrix)
    generator = -1j * (kron(identity, h_sparse) - kron(h_sparse.T, identity))
    for jump in jumps:
        jump_sparse = csr_matrix(jump)
        loss = jump_sparse.getH() @ jump_sparse
        generator += kron(jump_sparse.conjugate(), jump_sparse)
        generator -= 0.5 * kron(identity, loss)
        generator -= 0.5 * kron(loss.T, identity)
    return generator.tocsr()


def stationary_density_matrix(
    generator: csr_matrix, dimension: int = DIMENSION
) -> ComplexArray:
    r"""Solve L vec(rho_ss)=0 together with Tr(rho_ss)=1."""

    trace_row = np.zeros(dimension**2, dtype=np.complex128)
    trace_row[:: dimension + 1] = 1.0
    constrained = generator.tolil(copy=True)
    constrained[0, :] = trace_row
    right_hand_side = np.zeros(dimension**2, dtype=np.complex128)
    right_hand_side[0] = 1.0
    vector = spsolve(constrained.tocsc(), right_hand_side)
    rho = vector.reshape((dimension, dimension), order="F")
    rho = 0.5 * (rho + rho.conj().T)
    rho /= np.trace(rho)
    return rho.astype(np.complex128)


def random_density_matrices(
    count: int,
    dimension: int = DIMENSION,
    kind: Literal["pure", "mixed"] = "pure",
    seed: int = 7,
) -> tuple[ComplexArray, ...]:
    """Generate Haar-random pure states or Ginibre random density matrices."""

    if count < 1:
        raise ValueError("count must be at least one")
    rng = np.random.default_rng(seed)
    states: list[ComplexArray] = []
    for _ in range(count):
        if kind == "pure":
            vector = rng.normal(size=dimension) + 1j * rng.normal(size=dimension)
            vector /= np.linalg.norm(vector)
            rho = np.outer(vector, vector.conj())
        elif kind == "mixed":
            matrix = rng.normal(size=(dimension, dimension)) + 1j * rng.normal(
                size=(dimension, dimension)
            )
            rho = matrix @ matrix.conj().T
            rho /= np.trace(rho)
        else:
            raise ValueError("kind must be 'pure' or 'mixed'")
        states.append(rho.astype(np.complex128))
    return tuple(states)


def gibbs_state(h_matrix: ComplexArray, beta: float) -> ComplexArray:
    """Return exp(-beta H)/Tr[exp(-beta H)] using an eigenbasis evaluation."""

    eigenvalues, eigenvectors = eigh(h_matrix)
    shifted = eigenvalues - eigenvalues.min()
    weights = np.exp(-beta * shifted)
    return (eigenvectors * weights[None, :]) @ eigenvectors.conj().T / weights.sum()


def pure_state_fidelity(rho: ComplexArray, target: ComplexArray) -> float:
    r"""Return F(rho, |psi>) = <psi|rho|psi>."""

    return float(np.real(target.conj() @ rho @ target))


@lru_cache(maxsize=64)
def _cached_dynamics(
    memory_key: str,
    beta: float,
    coupling: float,
    gamma: float,
    beta_ambient: float,
    ambient_relaxation_rate: float,
    ambient_dephasing_rate: float,
    ambient_gap: float,
):
    h_matrix = memory_hamiltonian(memory_key, coupling)
    engineered_jumps = thermal_jump_operators(h_matrix, beta, gamma)
    ambient_jumps = ambient_jump_operators(
        beta_ambient,
        ambient_relaxation_rate,
        ambient_dephasing_rate,
        ambient_gap,
    )
    return h_matrix, liouvillian(h_matrix, engineered_jumps + ambient_jumps)


def simulate_fidelity(
    beta: float,
    *,
    memory_key: str = "product_0011",
    coupling: float = 1.0,
    gamma: float = 1.0,
    beta_ambient: float = 1.0,
    ambient_relaxation_rate: float = 0.05,
    ambient_dephasing_rate: float = 0.05,
    ambient_gap: float = 1.0,
    t_max: float = 8.0,
    n_times: int = 161,
    n_initial_states: int = 8,
    initial_kind: Literal["pure", "mixed"] = "pure",
    seed: int = 7,
) -> SimulationResult:
    """Propagate full density matrices and return target fidelities over time."""

    if beta < 0:
        raise ValueError("beta must be non-negative")
    if t_max <= 0:
        raise ValueError("t_max must be positive")
    if n_times < 2:
        raise ValueError("n_times must be at least two")

    memory = get_memory(memory_key)
    h_matrix, generator = _cached_dynamics(
        memory_key,
        beta,
        coupling,
        gamma,
        beta_ambient,
        ambient_relaxation_rate,
        ambient_dephasing_rate,
        ambient_gap,
    )
    initial_states = random_density_matrices(
        n_initial_states, kind=initial_kind, seed=seed
    )
    initial_vectors = np.column_stack(
        [rho.reshape(-1, order="F") for rho in initial_states]
    )
    times = np.linspace(0.0, t_max, n_times)
    evolved = expm_multiply(
        generator,
        initial_vectors,
        start=0.0,
        stop=t_max,
        num=n_times,
        endpoint=True,
        traceA=generator.diagonal().sum(),
    )

    target_projector_vector = np.outer(memory.state, memory.state.conj()).reshape(
        -1, order="F"
    )
    fidelities = np.einsum(
        "i,tij->tj", target_projector_vector.conj(), evolved, optimize=True
    ).real
    control_gibbs = gibbs_state(h_matrix, beta)
    stationary_state = stationary_density_matrix(generator)
    energies = np.linalg.eigvalsh(h_matrix).real
    return SimulationResult(
        times=times,
        fidelities=np.clip(fidelities, 0.0, 1.0),
        equilibrium_fidelity=pure_state_fidelity(stationary_state, memory.state),
        control_gibbs_fidelity=pure_state_fidelity(control_gibbs, memory.state),
        energies=energies,
        initial_density_matrices=initial_states,
        stationary_density_matrix=stationary_state,
        memory=memory,
    )


if __name__ == "__main__":
    for key in memory_keys():
        result = simulate_fidelity(2.0, memory_key=key, n_initial_states=2)
        print(
            f"{result.memory.label}: F_ss={result.equilibrium_fidelity:.6f}, "
            f"F_control={result.control_gibbs_fidelity:.6f}, "
            f"mean F(t_max)={result.fidelities[-1].mean():.6f}"
        )
