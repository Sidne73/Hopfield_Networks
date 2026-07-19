"""Exact recovery analysis for the four-cat [[4,2,2]] code.

The physical noise is independent Markovian Z dephasing.  The optimal
state-independent system-only recovery is obtained analytically by stabilizer
and logical-Pauli symmetry reduction.  No environment record is available to
that recovery.  An oracle channel is provided separately and explicitly takes
the hidden Kraus-branch label as external side information.
"""

from __future__ import annotations

from dataclasses import dataclass
from itertools import product
from typing import Iterable

import numpy as np
from numpy.typing import NDArray


ComplexArray = NDArray[np.complex128]
RealArray = NDArray[np.float64]

N_QUBITS = 4
PHYSICAL_DIMENSION = 2**N_QUBITS
LOGICAL_DIMENSION = 4

I2 = np.eye(2, dtype=np.complex128)
X = np.array([[0, 1], [1, 0]], dtype=np.complex128)
Z = np.array([[1, 0], [0, -1]], dtype=np.complex128)


@dataclass(frozen=True)
class RecoveryMetrics:
    time: RealArray
    phase_flip_probability: RealArray
    entanglement_fidelity_no_recovery: RealArray
    entanglement_fidelity_parity: RealArray
    entanglement_fidelity_optimal: RealArray
    entanglement_fidelity_oracle: RealArray
    average_fidelity_no_recovery: RealArray
    average_fidelity_parity: RealArray
    average_fidelity_optimal: RealArray
    average_fidelity_oracle: RealArray
    code_survival_no_recovery: RealArray
    code_survival_parity: RealArray
    code_survival_optimal: RealArray
    code_survival_oracle: RealArray
    logical_tp_defect_no_recovery: RealArray
    logical_tp_defect_parity: RealArray
    logical_tp_defect_optimal: RealArray
    logical_tp_defect_oracle: RealArray


def basis(index: int, dimension: int = PHYSICAL_DIMENSION) -> ComplexArray:
    ket = np.zeros(dimension, dtype=np.complex128)
    ket[index] = 1.0
    return ket


def cat_state(pattern: str) -> ComplexArray:
    if len(pattern) != N_QUBITS or any(bit not in "01" for bit in pattern):
        raise ValueError("pattern must be a four-character binary string")
    index = int(pattern, 2)
    return (basis(index) + basis(index ^ 0b1111)) / np.sqrt(2.0)


CODE_PATTERNS = ("0000", "0011", "0101", "0110")
CODE_STATES = tuple(cat_state(pattern) for pattern in CODE_PATTERNS)
ENCODING_ISOMETRY = np.column_stack(CODE_STATES)
CODE_PROJECTOR = ENCODING_ISOMETRY @ ENCODING_ISOMETRY.conj().T


def pauli_string(label: str) -> ComplexArray:
    if len(label) != N_QUBITS or any(character not in "IXZ" for character in label):
        raise ValueError("expected a four-character I/X/Z Pauli string")
    table = {"I": I2, "X": X, "Z": Z}
    result = table[label[0]]
    for character in label[1:]:
        result = np.kron(result, table[character])
    return result


XXXX = pauli_string("XXXX")
ZZZZ = pauli_string("ZZZZ")
IDENTITY_PHYSICAL = np.eye(PHYSICAL_DIMENSION, dtype=np.complex128)
P_PLUS = 0.5 * (IDENTITY_PHYSICAL + XXXX)
P_MINUS = 0.5 * (IDENTITY_PHYSICAL - XXXX)
Z1 = pauli_string("ZIII")


def z_error(mask: int) -> ComplexArray:
    if not 0 <= mask < 16:
        raise ValueError("mask must lie between 0 and 15")
    label = "".join(
        "Z" if mask & (1 << (N_QUBITS - 1 - site)) else "I"
        for site in range(N_QUBITS)
    )
    return pauli_string(label)


def mask_label(mask: int) -> str:
    sites = [str(site + 1) for site in range(N_QUBITS) if mask & (1 << (3 - site))]
    return "I" if not sites else "Z" + "".join(sites)


def phase_flip_probability(time: float | RealArray, dephasing_rate: float) -> float | RealArray:
    r"""Return q(t)=(1-exp(-2 gamma_phi t))/2 for L=sqrt(gamma_phi) Z."""

    if np.any(np.asarray(time) < 0) or dephasing_rate < 0:
        raise ValueError("time and dephasing_rate must be non-negative")
    return 0.5 * (1.0 - np.exp(-2.0 * dephasing_rate * np.asarray(time)))


def branch_probability(mask: int, q: float) -> float:
    weight = mask.bit_count()
    return float(q**weight * (1.0 - q) ** (N_QUBITS - weight))


def dephasing_kraus(time: float, dephasing_rate: float) -> tuple[ComplexArray, ...]:
    q = float(phase_flip_probability(time, dephasing_rate))
    return tuple(np.sqrt(branch_probability(mask, q)) * z_error(mask) for mask in range(16))


def apply_kraus(rho: ComplexArray, kraus: Iterable[ComplexArray]) -> ComplexArray:
    return sum(
        (operator @ rho @ operator.conj().T for operator in kraus),
        start=np.zeros_like(rho),
    )


def parity_recovery_kraus() -> tuple[ComplexArray, ComplexArray]:
    """Kraus operators for P+ rho P+ + Z1 P- rho P- Z1."""

    return P_PLUS, Z1 @ P_MINUS


def apply_parity_recovery(rho: ComplexArray) -> ComplexArray:
    return apply_kraus(rho, parity_recovery_kraus())


def oracle_corrected_channel(
    rho: ComplexArray, time: float, dephasing_rate: float
) -> ComplexArray:
    r"""Correct each Kraus branch using its external environment label.

    This is deliberately not a system-only channel constructed from rho after
    the branch record has been discarded.  The caller supplies the branch
    decomposition, and branch mask S is corrected by Z_S.
    """

    output = np.zeros_like(rho)
    for mask, kraus in enumerate(dephasing_kraus(time, dephasing_rate)):
        corrupted = kraus @ rho @ kraus.conj().T
        correction = z_error(mask)
        output += correction @ corrupted @ correction
    return output


def error_class_probabilities(q: float) -> tuple[float, float, float]:
    r"""Return a0, a1, a2 for complementary Z-error classes.

    a0 is the even identity/stabilizer class {I, ZZZZ}; a1 is any one
    odd class {Z_i, complementary weight-three error}; and a2 is any one
    nontrivial even class made of complementary weight-two errors.
    """

    if not 0 <= q <= 0.5 + 1e-15:
        raise ValueError("the Markovian phase-flip probability must lie in [0,1/2]")
    a0 = (1.0 - q) ** 4 + q**4
    a1 = q * (1.0 - q) ** 3 + q**3 * (1.0 - q)
    a2 = 2.0 * q**2 * (1.0 - q) ** 2
    return float(a0), float(a1), float(a2)


def recovered_logical_probabilities(q: float) -> RealArray:
    r"""Logical [I, Z_L1, Z_L2, Z_L1 Z_L2] probabilities after fixed-Z1 recovery."""

    a0, a1, a2 = error_class_probabilities(q)
    return np.asarray([a0 + a1, a2 + a1, a2 + a1, a2 + a1])


def unrecovered_code_block_probabilities(q: float) -> RealArray:
    """Subnormalized logical probabilities after projecting the noisy state into the code."""

    a0, _, a2 = error_class_probabilities(q)
    return np.asarray([a0, a2, a2, a2])


LOGICAL_Z_OPERATORS = (
    np.eye(LOGICAL_DIMENSION, dtype=np.complex128),
    np.diag([1, 1, -1, -1]).astype(np.complex128),
    np.diag([1, -1, 1, -1]).astype(np.complex128),
    np.diag([1, -1, -1, 1]).astype(np.complex128),
)


def logical_channel(rho_logical: ComplexArray, q: float, *, recovered: bool) -> ComplexArray:
    probabilities = (
        recovered_logical_probabilities(q)
        if recovered
        else unrecovered_code_block_probabilities(q)
    )
    return sum(
        (
            probability * operator @ rho_logical @ operator
            for probability, operator in zip(probabilities, LOGICAL_Z_OPERATORS)
        ),
        start=np.zeros_like(rho_logical),
    )


def entanglement_fidelity_from_kraus(kraus: Iterable[ComplexArray]) -> float:
    r"""F_e relative to the identity encoding for a logical maximally mixed input."""

    total = 0.0
    for operator in kraus:
        logical_block = ENCODING_ISOMETRY.conj().T @ operator @ ENCODING_ISOMETRY
        total += abs(np.trace(logical_block)) ** 2
    return float(np.real(total) / LOGICAL_DIMENSION**2)


def composed_kraus(
    outer: Iterable[ComplexArray], inner: Iterable[ComplexArray]
) -> tuple[ComplexArray, ...]:
    return tuple(left @ right for left, right in product(tuple(outer), tuple(inner)))


def exact_optimal_entanglement_fidelity(q: float) -> float:
    r"""Exact system-only optimum from the symmetry-reduced recovery problem.

    In the even syndrome the identity class a0 is most likely for q<=1/2.
    In the odd syndrome all four logical classes have equal mass a1, so no
    system-only recovery can select the hidden physical branch.  Logical-Pauli
    twirling reduces any candidate recovery to a Pauli recovery without changing
    its entanglement fidelity, giving the upper bound max_even + max_odd=a0+a1.
    Fixed-Z1 parity recovery attains the bound.
    """

    a0, a1, _ = error_class_probabilities(q)
    return a0 + a1


def recovery_metrics(
    times: RealArray, dephasing_rate: float = 0.12
) -> RecoveryMetrics:
    times = np.asarray(times, dtype=float)
    q_values = np.asarray(phase_flip_probability(times, dephasing_rate))
    no_fe = np.empty_like(times)
    parity_fe = np.empty_like(times)
    no_survival = np.empty_like(times)
    for index, q in enumerate(q_values):
        a0, _, a2 = error_class_probabilities(float(q))
        no_fe[index] = a0
        parity_fe[index] = exact_optimal_entanglement_fidelity(float(q))
        no_survival[index] = a0 + 3.0 * a2
    ones = np.ones_like(times)
    parity_survival = ones.copy()
    no_average = (
        LOGICAL_DIMENSION * no_fe + no_survival
    ) / (LOGICAL_DIMENSION + 1.0)
    parity_average = (
        LOGICAL_DIMENSION * parity_fe + 1.0
    ) / (LOGICAL_DIMENSION + 1.0)
    return RecoveryMetrics(
        time=times,
        phase_flip_probability=q_values,
        entanglement_fidelity_no_recovery=no_fe,
        entanglement_fidelity_parity=parity_fe,
        entanglement_fidelity_optimal=parity_fe.copy(),
        entanglement_fidelity_oracle=ones.copy(),
        average_fidelity_no_recovery=no_average,
        average_fidelity_parity=parity_average,
        average_fidelity_optimal=parity_average.copy(),
        average_fidelity_oracle=ones.copy(),
        code_survival_no_recovery=no_survival,
        code_survival_parity=parity_survival,
        code_survival_optimal=parity_survival.copy(),
        code_survival_oracle=parity_survival.copy(),
        logical_tp_defect_no_recovery=1.0 - no_survival,
        logical_tp_defect_parity=np.zeros_like(times),
        logical_tp_defect_optimal=np.zeros_like(times),
        logical_tp_defect_oracle=np.zeros_like(times),
    )


def kl_residual_matrix(time: float, dephasing_rate: float = 0.12) -> RealArray:
    r"""Weighted Knill-Laflamme residual for all 16x16 Kraus pairs.

    R_ab = ||P K_a^dagger K_b P - c_ab P||_F / sqrt(d), with
    c_ab = Tr(P K_a^dagger K_b P)/d.
    """

    kraus = dephasing_kraus(time, dephasing_rate)
    residuals = np.zeros((16, 16), dtype=float)
    for left, right in product(range(16), repeat=2):
        block = CODE_PROJECTOR @ kraus[left].conj().T @ kraus[right] @ CODE_PROJECTOR
        scalar = np.trace(block) / LOGICAL_DIMENSION
        residual = block - scalar * CODE_PROJECTOR
        residuals[left, right] = np.linalg.norm(residual, "fro") / np.sqrt(
            LOGICAL_DIMENSION
        )
    return residuals


def kl_residual_by_error_product(
    time: float, dephasing_rate: float = 0.12
) -> RealArray:
    r"""Aggregate squared KL residuals by product mask a xor b."""

    pair_residuals = kl_residual_matrix(time, dephasing_rate)
    aggregated = np.zeros(16, dtype=float)
    for difference in range(16):
        aggregated[difference] = np.sqrt(
            sum(pair_residuals[left, left ^ difference] ** 2 for left in range(16))
        )
    return aggregated


def cumulative_recovered_probabilities(
    total_time: float, cycle_time: float, dephasing_rate: float = 0.12
) -> RealArray:
    """Compose the recovered four-element logical Pauli distribution cycle by cycle."""

    ratio = total_time / cycle_time
    cycle_count = round(ratio)
    if not np.isclose(ratio, cycle_count):
        raise ValueError("total_time must be an integer multiple of cycle_time")
    q = float(phase_flip_probability(cycle_time, dephasing_rate))
    one_cycle = recovered_logical_probabilities(q)
    distribution = np.asarray([1.0, 0.0, 0.0, 0.0])
    # Logical Z Paulis form Z_2 x Z_2; multiplication is bitwise xor.
    for _ in range(cycle_count):
        updated = np.zeros(4)
        for left, right in product(range(4), repeat=2):
            updated[left ^ right] += distribution[left] * one_cycle[right]
        distribution = updated
    return distribution


def numerical_channel_diagnostics(
    time: float, dephasing_rate: float = 0.12
) -> dict[str, float]:
    noise = dephasing_kraus(time, dephasing_rate)
    recovery = parity_recovery_kraus()
    recovered = composed_kraus(recovery, noise)
    noise_completeness = sum(
        (operator.conj().T @ operator for operator in noise),
        start=np.zeros((16, 16), dtype=np.complex128),
    )
    recovery_completeness = sum(
        (operator.conj().T @ operator for operator in recovery),
        start=np.zeros((16, 16), dtype=np.complex128),
    )
    q = float(phase_flip_probability(time, dephasing_rate))
    return {
        "noise_tp_error": float(np.linalg.norm(noise_completeness - IDENTITY_PHYSICAL)),
        "recovery_tp_error": float(np.linalg.norm(recovery_completeness - IDENTITY_PHYSICAL)),
        "parity_entanglement_fidelity_direct": entanglement_fidelity_from_kraus(recovered),
        "parity_entanglement_fidelity_formula": exact_optimal_entanglement_fidelity(q),
        "optimality_gap": float(
            exact_optimal_entanglement_fidelity(q)
            - entanglement_fidelity_from_kraus(recovered)
        ),
    }
