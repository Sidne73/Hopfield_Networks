"""Exact four-qubit, two-memory open-system experiment.

The model intentionally uses one Hamiltonian and one bath for both memories.
It therefore tests simultaneous storage rather than running two target-specific
state-preparation simulations.  Density matrices are column-vectorized.
"""

from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
from itertools import product
from typing import Iterable, Sequence

import numpy as np
from numpy.typing import NDArray
from scipy.linalg import eigh
from scipy.sparse import csr_matrix, eye, kron
from scipy.sparse.linalg import expm_multiply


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
class Settings:
    """Dimensionless experiment settings; the engineered rate sets the clock."""

    beta: float = 4.0
    engineered_rate: float = 1.0
    ising_scale: float = 2.0
    coherence_strength: float = 1.0
    dephasing_rate: float = 0.12
    total_time: float = 8.0
    cycle_time: float = 0.25
    points_per_cycle: int = 5
    bit_flip_probability: float = 0.08


@dataclass(frozen=True)
class Trajectory:
    times: RealArray
    states: ComplexArray


def basis(index: int) -> ComplexArray:
    ket = np.zeros(DIMENSION, dtype=np.complex128)
    ket[index] = 1.0
    return ket


def cat_state(pattern: str) -> ComplexArray:
    """Return (|x> + |bitwise-complement(x)>)/sqrt(2)."""

    if len(pattern) != N_QUBITS or any(bit not in "01" for bit in pattern):
        raise ValueError("pattern must be a four-character binary string")
    index = int(pattern, 2)
    complement = index ^ (DIMENSION - 1)
    return (basis(index) + basis(complement)) / np.sqrt(2.0)


MEMORY_PATTERNS = ("0000", "0011")
MEMORY_LABELS = ("A", "B")
MEMORIES = tuple(cat_state(pattern) for pattern in MEMORY_PATTERNS)


def projector(ket: ComplexArray) -> ComplexArray:
    return np.outer(ket, ket.conj())


MEMORY_PROJECTOR = sum(
    (projector(ket) for ket in MEMORIES),
    start=np.zeros((DIMENSION, DIMENSION), dtype=np.complex128),
)


def pauli_string(label: str) -> ComplexArray:
    if len(label) != N_QUBITS or any(character not in PAULI for character in label):
        raise ValueError("expected a four-character I/X/Y/Z Pauli string")
    result = PAULI[label[0]]
    for character in label[1:]:
        result = np.kron(result, PAULI[character])
    return result


def single_site(operator: ComplexArray, site: int) -> ComplexArray:
    factors = [I2] * N_QUBITS
    factors[site] = operator
    result = factors[0]
    for factor in factors[1:]:
        result = np.kron(result, factor)
    return result


def spin_pattern(binary_pattern: str) -> RealArray:
    """Map computational bits to Ising spins: 0 -> +1 and 1 -> -1."""

    return np.asarray([1.0 if bit == "0" else -1.0 for bit in binary_pattern])


def hebbian_couplings(patterns: Sequence[str] = MEMORY_PATTERNS) -> RealArray:
    """Return J_ij = N^{-1} sum_mu xi_i^mu xi_j^mu with zero diagonal."""

    spins = np.asarray([spin_pattern(pattern) for pattern in patterns])
    couplings = spins.T @ spins / N_QUBITS
    np.fill_diagonal(couplings, 0.0)
    return couplings


def memory_hamiltonian(
    ising_scale: float = 2.0, coherence_strength: float = 1.0
) -> ComplexArray:
    r"""Construct the one shared Hebbian-Ising plus XXXX Hamiltonian.

    With the chosen memories the Hebbian matrix has J_12=J_34=1/2 and
    all cross-pair entries zero.  ising_scale=2 gives
    H = -(Z1 Z2 + Z3 Z4) - coherence_strength X1 X2 X3 X4.
    """

    if ising_scale <= 0 or coherence_strength <= 0:
        raise ValueError("Hamiltonian strengths must be positive")
    couplings = hebbian_couplings()
    hamiltonian = np.zeros((DIMENSION, DIMENSION), dtype=np.complex128)
    for left in range(N_QUBITS):
        for right in range(left + 1, N_QUBITS):
            label = ["I"] * N_QUBITS
            label[left] = "Z"
            label[right] = "Z"
            hamiltonian -= ising_scale * couplings[left, right] * pauli_string(
                "".join(label)
            )
    hamiltonian -= coherence_strength * pauli_string("XXXX")
    return hamiltonian


def _spectral_projectors(
    hamiltonian: ComplexArray, tolerance: float = 1e-9
) -> tuple[tuple[float, ComplexArray], ...]:
    eigenvalues, eigenvectors = eigh(hamiltonian)
    groups: list[list[int]] = []
    for index, value in enumerate(eigenvalues):
        if not groups or abs(value - eigenvalues[groups[-1][0]]) > tolerance:
            groups.append([index])
        else:
            groups[-1].append(index)
    return tuple(
        (
            float(np.mean(eigenvalues[group])),
            eigenvectors[:, group] @ eigenvectors[:, group].conj().T,
        )
        for group in groups
    )


def fermi_rate(delta_energy: float, beta: float, rate: float) -> float:
    """Bounded detailed-balance rate r(Delta)/r(-Delta)=exp(-beta Delta)."""

    x = beta * delta_energy
    if x >= 0:
        small = np.exp(-x)
        return float(rate * small / (1.0 + small))
    small = np.exp(x)
    return float(rate / (1.0 + small))


def engineered_jump_operators(
    hamiltonian: ComplexArray, beta: float, rate: float
) -> tuple[ComplexArray, ...]:
    """Resolve the same local X/Y/Z bath couplings against the shared H."""

    if beta < 0 or rate <= 0:
        raise ValueError("beta must be non-negative and rate must be positive")
    eigenspaces = _spectral_projectors(hamiltonian)
    jumps: list[ComplexArray] = []
    for site, axis in product(range(N_QUBITS), (X, Y, Z)):
        coupling = single_site(axis, site)
        components: dict[float, ComplexArray] = {}
        for final_energy, final_projector in eigenspaces:
            for initial_energy, initial_projector in eigenspaces:
                delta = float(np.round(final_energy - initial_energy, 10))
                component = final_projector @ coupling @ initial_projector
                if delta not in components:
                    components[delta] = np.zeros_like(hamiltonian)
                components[delta] += component
        for delta, component in components.items():
            if np.linalg.norm(component) > 1e-10:
                jumps.append(np.sqrt(fermi_rate(delta, beta, rate)) * component)
    return tuple(jumps)


def phase_dephasing_jumps(rate: float) -> tuple[ComplexArray, ...]:
    if rate < 0:
        raise ValueError("dephasing rate must be non-negative")
    if rate == 0:
        return ()
    return tuple(np.sqrt(rate) * single_site(Z, site) for site in range(N_QUBITS))


def liouvillian(
    hamiltonian: ComplexArray, jumps: Iterable[ComplexArray]
) -> csr_matrix:
    dimension = hamiltonian.shape[0]
    identity = eye(dimension, dtype=np.complex128, format="csr")
    h_sparse = csr_matrix(hamiltonian)
    generator = -1j * (kron(identity, h_sparse) - kron(h_sparse.T, identity))
    for jump in jumps:
        jump_sparse = csr_matrix(jump)
        loss = jump_sparse.getH() @ jump_sparse
        generator += kron(jump_sparse.conjugate(), jump_sparse)
        generator -= 0.5 * kron(identity, loss)
        generator -= 0.5 * kron(loss.T, identity)
    return generator.tocsr()


@lru_cache(maxsize=32)
def build_generator(settings: Settings, dephasing: bool) -> csr_matrix:
    hamiltonian = memory_hamiltonian(
        settings.ising_scale, settings.coherence_strength
    )
    jumps = engineered_jump_operators(
        hamiltonian, settings.beta, settings.engineered_rate
    )
    if dephasing:
        jumps += phase_dephasing_jumps(settings.dephasing_rate)
    return liouvillian(hamiltonian, jumps)


def feedback_operators() -> tuple[ComplexArray, ComplexArray, ComplexArray]:
    """Return P_+, P_-, and memory-independent conditional Z_1."""

    stabilizer = pauli_string("XXXX")
    identity = np.eye(DIMENSION, dtype=np.complex128)
    return 0.5 * (identity + stabilizer), 0.5 * (identity - stabilizer), pauli_string(
        "ZIII"
    )


def apply_parity_feedback(rho: ComplexArray) -> ComplexArray:
    r"""Apply E_fb(rho)=P+ rho P+ + Z1 P- rho P- Z1."""

    positive, negative, correction = feedback_operators()
    corrected_negative = correction @ negative
    output = positive @ rho @ positive
    output += corrected_negative @ rho @ corrected_negative.conj().T
    return 0.5 * (output + output.conj().T)


def bit_flip_corruption(rho: ComplexArray, probability: float) -> ComplexArray:
    """Apply independent classical X errors to all four physical qubits."""

    if not 0 <= probability <= 1:
        raise ValueError("probability must lie in [0, 1]")
    output = np.zeros_like(rho)
    for mask in range(DIMENSION):
        weight = probability ** mask.bit_count()
        weight *= (1.0 - probability) ** (N_QUBITS - mask.bit_count())
        label = "".join("X" if mask & (1 << (N_QUBITS - 1 - site)) else "I" for site in range(N_QUBITS))
        error = pauli_string(label)
        output += weight * error @ rho @ error
    return output


def _state_stack_to_density_matrices(vectors: ComplexArray) -> ComplexArray:
    return vectors.reshape((-1, DIMENSION, DIMENSION), order="F")


def simulate_uncontrolled(
    initial_state: ComplexArray,
    settings: Settings,
    *,
    dephasing: bool,
) -> Trajectory:
    generator = build_generator(settings, dephasing)
    cycle_count = round(settings.total_time / settings.cycle_time)
    point_count = cycle_count * settings.points_per_cycle + 1
    times = np.linspace(0.0, settings.total_time, point_count)
    vectors = expm_multiply(
        generator,
        initial_state.reshape(-1, order="F"),
        start=0.0,
        stop=settings.total_time,
        num=point_count,
        endpoint=True,
        traceA=generator.diagonal().sum(),
    )
    return Trajectory(times, _state_stack_to_density_matrices(vectors))


def simulate_feedback(
    initial_state: ComplexArray,
    settings: Settings,
    *,
    dephasing: bool = True,
) -> Trajectory:
    """Propagate exactly between ideal, stroboscopic feedback operations.

    ``dephasing=True`` preserves the behavior used by every pre-existing
    experiment.  The explicit switch permits the controller-on/no-added-noise
    arm needed to diagnose feedback backaction.
    """

    ratio = settings.total_time / settings.cycle_time
    cycle_count = round(ratio)
    if not np.isclose(ratio, cycle_count):
        raise ValueError("total_time must be an integer multiple of cycle_time")
    generator = build_generator(settings, dephasing)
    current = initial_state.reshape(-1, order="F")
    times = [0.0]
    states = [initial_state.copy()]
    for cycle in range(cycle_count):
        segment = expm_multiply(
            generator,
            current,
            start=0.0,
            stop=settings.cycle_time,
            num=settings.points_per_cycle + 1,
            endpoint=True,
            traceA=generator.diagonal().sum(),
        )
        for point in range(1, settings.points_per_cycle + 1):
            rho = segment[point].reshape((DIMENSION, DIMENSION), order="F")
            if point == settings.points_per_cycle:
                rho = apply_parity_feedback(rho)
                current = rho.reshape(-1, order="F")
            times.append(
                cycle * settings.cycle_time
                + point * settings.cycle_time / settings.points_per_cycle
            )
            states.append(rho)
    return Trajectory(np.asarray(times), np.asarray(states))


def fidelity(states: ComplexArray, ket: ComplexArray) -> RealArray:
    return np.real(np.einsum("i,tij,j->t", ket.conj(), states, ket, optimize=True))


def memory_populations(states: ComplexArray) -> RealArray:
    """Return columns [F_A, F_B, 1-F_A-F_B]."""

    values = np.column_stack([fidelity(states, ket) for ket in MEMORIES])
    leakage = 1.0 - values.sum(axis=1)
    return np.column_stack((values, leakage))


def logical_coherence(states: ComplexArray) -> RealArray:
    r"""Return C_AB=2 |<C_A|rho|C_B>|, equal to one for a balanced superposition."""

    element = np.einsum(
        "i,tij,j->t", MEMORIES[0].conj(), states, MEMORIES[1], optimize=True
    )
    return 2.0 * np.abs(element)


def memory_superposition(relative_phase: float = 0.0) -> ComplexArray:
    return (MEMORIES[0] + np.exp(1j * relative_phase) * MEMORIES[1]) / np.sqrt(2)


def run_three_conditions(
    initial_state: ComplexArray, settings: Settings
) -> dict[str, Trajectory]:
    return {
        "ideal": simulate_uncontrolled(initial_state, settings, dephasing=False),
        "noisy_uncontrolled": simulate_uncontrolled(
            initial_state, settings, dephasing=True
        ),
        "noisy_controlled": simulate_feedback(initial_state, settings),
    }


def run_four_conditions(
    initial_state: ComplexArray, settings: Settings
) -> dict[str, Trajectory]:
    """Return the complete noise-by-feedback factorial ablation.

    The original three-condition helper is intentionally left unchanged so
    existing outputs retain their names and numerical behavior.
    """

    return {
        "no_phase_no_feedback": simulate_uncontrolled(
            initial_state, settings, dephasing=False
        ),
        "no_phase_with_feedback": simulate_feedback(
            initial_state, settings, dephasing=False
        ),
        "phase_no_feedback": simulate_uncontrolled(
            initial_state, settings, dephasing=True
        ),
        "phase_with_feedback": simulate_feedback(
            initial_state, settings, dephasing=True
        ),
    }


def gibbs_state(hamiltonian: ComplexArray, beta: float) -> ComplexArray:
    eigenvalues, eigenvectors = eigh(hamiltonian)
    weights = np.exp(-beta * (eigenvalues - eigenvalues.min()))
    return (eigenvectors * weights[None, :]) @ eigenvectors.conj().T / weights.sum()


def time_average(times: RealArray, values: RealArray) -> float:
    return float(np.trapz(values, times) / (times[-1] - times[0]))


def physicality_errors(states: ComplexArray) -> tuple[float, float, float]:
    """Return max trace, Hermiticity, and negative-eigenvalue errors."""

    trace_error = max(abs(np.trace(rho) - 1.0) for rho in states)
    hermiticity_error = max(np.linalg.norm(rho - rho.conj().T) for rho in states)
    minimum_eigenvalue = min(np.linalg.eigvalsh(0.5 * (rho + rho.conj().T)).min() for rho in states)
    return float(trace_error), float(hermiticity_error), float(max(0.0, -minimum_eigenvalue))
