"""Independent generator and robustness utilities for the peer-review audit.

The production model is imported read-only from ``multi_memory_quantum``.  This
module adds sector-resolved Davies generators, channel diagnostics, and an exact
logical recovery calculation without changing the original experiment.
"""

from __future__ import annotations

from dataclasses import dataclass
from itertools import product
from pathlib import Path
import sys
from typing import Iterable, Mapping, Sequence

import numpy as np
from numpy.typing import NDArray
from scipy.linalg import eigh, expm
from scipy.sparse import csr_matrix
from scipy.sparse.linalg import expm_multiply


HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / "multi_memory_quantum"
if str(SOURCE) not in sys.path:
    sys.path.insert(0, str(SOURCE))

import multi_memory_quantum as mm  # noqa: E402


ComplexArray = NDArray[np.complex128]
RealArray = NDArray[np.float64]


@dataclass(frozen=True)
class JumpRecord:
    site: int
    axis: str
    delta_energy: float
    bare_component_norm: float
    rate: float
    jump: ComplexArray


def hebb_hamiltonian() -> ComplexArray:
    """The unassisted Hebbian term for the parameters used in the paper."""

    return mm.memory_hamiltonian(ising_scale=2.0, coherence_strength=1.0) + mm.pauli_string("XXXX")


def stabilizer_hamiltonian() -> ComplexArray:
    """Return the signed stabilizer term, so H(lambda)=H_Hebb+lambda H_stab."""

    return -mm.pauli_string("XXXX")


def hamiltonian_lambda(lambda_stab: float, transverse_field: float = 0.0) -> ComplexArray:
    if lambda_stab < 0:
        raise ValueError("lambda_stab must be non-negative")
    hamiltonian = hebb_hamiltonian() + lambda_stab * stabilizer_hamiltonian()
    if transverse_field:
        hamiltonian -= transverse_field * sum(
            (mm.single_site(mm.X, site) for site in range(mm.N_QUBITS)),
            start=np.zeros_like(hamiltonian),
        )
    return hamiltonian


def spectral_projectors(
    hamiltonian: ComplexArray, tolerance: float = 1e-9
) -> tuple[tuple[float, ComplexArray], ...]:
    values, vectors = eigh(hamiltonian)
    groups: list[list[int]] = []
    for index, value in enumerate(values):
        if not groups or abs(value - values[groups[-1][0]]) > tolerance:
            groups.append([index])
        else:
            groups[-1].append(index)
    return tuple(
        (
            float(np.mean(values[group])),
            vectors[:, group] @ vectors[:, group].conj().T,
        )
        for group in groups
    )


def fermi_rate(delta_energy: float, beta: float, sector_rate: float) -> float:
    """G(Delta)=Gamma/(1+exp(beta Delta)), evaluated stably."""

    if sector_rate < 0:
        raise ValueError("sector rates must be non-negative")
    if sector_rate == 0:
        return 0.0
    return mm.fermi_rate(delta_energy, beta, sector_rate)


def sector_jump_records(
    hamiltonian: ComplexArray,
    beta: float,
    sector_rates: Mapping[str, float],
    *,
    tolerance: float = 1e-9,
) -> tuple[JumpRecord, ...]:
    """Resolve local X/Y/Z couplings and retain their sector metadata."""

    eigenspaces = spectral_projectors(hamiltonian, tolerance=tolerance)
    records: list[JumpRecord] = []
    axes = {"X": mm.X, "Y": mm.Y, "Z": mm.Z}
    for site, axis_name in product(range(mm.N_QUBITS), axes):
        sector_rate = float(sector_rates.get(axis_name, 0.0))
        if sector_rate == 0:
            continue
        coupling = mm.single_site(axes[axis_name], site)
        components: dict[float, ComplexArray] = {}
        for final_energy, final_projector in eigenspaces:
            for initial_energy, initial_projector in eigenspaces:
                delta = float(np.round(final_energy - initial_energy, 10))
                component = final_projector @ coupling @ initial_projector
                components.setdefault(delta, np.zeros_like(hamiltonian))
                components[delta] += component
        for delta, component in sorted(components.items()):
            norm = float(np.linalg.norm(component))
            if norm <= 1e-10:
                continue
            rate = fermi_rate(delta, beta, sector_rate)
            records.append(
                JumpRecord(site, axis_name, delta, norm, rate, np.sqrt(rate) * component)
            )
    return tuple(records)


def sector_liouvillian(
    hamiltonian: ComplexArray,
    beta: float,
    sector_rates: Mapping[str, float],
    *,
    external_dephasing: Sequence[float] | None = None,
    tolerance: float = 1e-9,
) -> tuple[csr_matrix, tuple[JumpRecord, ...]]:
    records = sector_jump_records(
        hamiltonian, beta, sector_rates, tolerance=tolerance
    )
    jumps: list[ComplexArray] = [record.jump for record in records]
    if external_dephasing is not None:
        if len(external_dephasing) != mm.N_QUBITS:
            raise ValueError("one dephasing rate is required per qubit")
        jumps.extend(
            np.sqrt(rate) * mm.single_site(mm.Z, site)
            for site, rate in enumerate(external_dephasing)
            if rate > 0
        )
    return mm.liouvillian(hamiltonian, jumps), records


def propagate(
    generator: csr_matrix | ComplexArray,
    rho: ComplexArray,
    times: RealArray,
) -> ComplexArray:
    if len(times) < 2 or not np.isclose(times[0], 0.0):
        raise ValueError("times must start at zero and contain at least two values")
    vectors = expm_multiply(
        generator,
        rho.reshape(-1, order="F"),
        start=float(times[0]),
        stop=float(times[-1]),
        num=len(times),
        endpoint=True,
        traceA=generator.diagonal().sum(),
    )
    return vectors.reshape((-1, mm.DIMENSION, mm.DIMENSION), order="F")


def label_projector(memory_index: int) -> ComplexArray:
    pattern = mm.MEMORY_PATTERNS[memory_index]
    index = int(pattern, 2)
    complement = index ^ (mm.DIMENSION - 1)
    return mm.projector(mm.basis(index)) + mm.projector(mm.basis(complement))


def expectation(states: ComplexArray, operator: ComplexArray) -> RealArray:
    return np.real(np.einsum("tij,ji->t", states, operator, optimize=True))


def superoperator_feedback(correction: ComplexArray | None = None) -> ComplexArray:
    positive, negative, fixed = mm.feedback_operators()
    correction = fixed if correction is None else correction
    negative_kraus = correction @ negative
    return np.kron(positive.conj(), positive) + np.kron(
        negative_kraus.conj(), negative_kraus
    )


def trace_preservation_error(superoperator: ComplexArray, dimension: int) -> float:
    vec_identity = np.eye(dimension, dtype=np.complex128).reshape(-1, order="F")
    return float(np.linalg.norm(vec_identity.conj() @ superoperator - vec_identity.conj()))


def choi_matrix(superoperator: ComplexArray, dimension: int) -> ComplexArray:
    """Return the unnormalized Choi matrix with input tensor output ordering."""

    choi = np.zeros((dimension * dimension, dimension * dimension), dtype=np.complex128)
    for row in range(dimension):
        for column in range(dimension):
            matrix_unit = np.zeros((dimension, dimension), dtype=np.complex128)
            matrix_unit[row, column] = 1.0
            output = (superoperator @ matrix_unit.reshape(-1, order="F")).reshape(
                (dimension, dimension), order="F"
            )
            choi += np.kron(matrix_unit, output)
    return 0.5 * (choi + choi.conj().T)


def choi_diagnostics(superoperator: ComplexArray, dimension: int) -> dict[str, float]:
    choi = choi_matrix(superoperator, dimension)
    return {
        "trace_preservation_error": trace_preservation_error(superoperator, dimension),
        "choi_minimum_eigenvalue": float(np.linalg.eigvalsh(choi).min()),
        "choi_trace": float(np.trace(choi).real),
    }


def z_string(mask: int) -> ComplexArray:
    label = "".join(
        "Z" if mask & (1 << (mm.N_QUBITS - 1 - site)) else "I"
        for site in range(mm.N_QUBITS)
    )
    return mm.pauli_string(label)


def pauli_error_distribution(
    jump_masks_and_rates: Sequence[tuple[int, float]], duration: float
) -> RealArray:
    """Exact XOR convolution for commuting Hermitian Pauli-jump channels."""

    distribution = np.zeros(2**mm.N_QUBITS, dtype=float)
    distribution[0] = 1.0
    for mask, rate in jump_masks_and_rates:
        probability = 0.5 * (1.0 - np.exp(-2.0 * rate * duration))
        updated = (1.0 - probability) * distribution
        for prior_mask, weight in enumerate(distribution):
            updated[prior_mask ^ mask] += probability * weight
        distribution = updated
    return distribution


def encoded_phase_recovery_channel(
    local_rates: Sequence[float],
    correlated_rates: Sequence[tuple[int, float]],
    drift_coefficients: Sequence[float],
    duration: float,
    correction_mask: int,
) -> tuple[ComplexArray, dict[str, float]]:
    """Return the primary two-memory logical channel after parity recovery."""

    if correction_mask.bit_count() % 2 != 1:
        raise ValueError("the negative-syndrome correction must have odd Z parity")
    jump_rates = [
        (1 << (mm.N_QUBITS - 1 - site), float(rate))
        for site, rate in enumerate(local_rates)
    ] + list(correlated_rates)
    distribution = pauli_error_distribution(jump_rates, duration)
    drift_hamiltonian = sum(
        (
            float(coefficient) * mm.single_site(mm.Z, site)
            for site, coefficient in enumerate(drift_coefficients)
        ),
        start=np.zeros((mm.DIMENSION, mm.DIMENSION), dtype=np.complex128),
    )
    unitary = expm(-1j * duration * drift_hamiltonian)
    positive, negative, _ = mm.feedback_operators()
    correction = z_string(correction_mask)
    recovery_kraus = (positive, correction @ negative)
    encoding = np.column_stack(mm.MEMORIES)
    logical_kraus: list[ComplexArray] = []
    leakage_accumulator = np.zeros((2, 2), dtype=np.complex128)
    for error_mask, probability in enumerate(distribution):
        if probability <= 1e-16:
            continue
        physical_error = np.sqrt(probability) * z_string(error_mask) @ unitary
        for recovery in recovery_kraus:
            mapped = recovery @ physical_error @ encoding
            logical = encoding.conj().T @ mapped
            logical_kraus.append(logical)
            leakage_accumulator += mapped.conj().T @ mapped - logical.conj().T @ logical
    logical_superoperator = sum(
        (np.kron(kraus.conj(), kraus) for kraus in logical_kraus),
        start=np.zeros((4, 4), dtype=np.complex128),
    )
    completeness = sum(
        (kraus.conj().T @ kraus for kraus in logical_kraus),
        start=np.zeros((2, 2), dtype=np.complex128),
    )
    diagnostics = choi_diagnostics(logical_superoperator, 2)
    diagnostics.update(
        {
            "logical_tp_error_from_kraus": float(np.linalg.norm(completeness - np.eye(2))),
            "average_code_leakage": float(np.trace(leakage_accumulator).real / 2.0),
            "entanglement_fidelity_one_cycle": float(np.trace(logical_superoperator).real / 4.0),
        }
    )
    return logical_superoperator, diagnostics


def entanglement_fidelity(superoperator: ComplexArray, cycles: int = 1) -> float:
    channel = np.linalg.matrix_power(superoperator, cycles)
    dimension = round(np.sqrt(channel.shape[0]))
    return float(np.trace(channel).real / dimension**2)


def average_gate_fidelity(entanglement_fidelity_value: float, dimension: int = 2) -> float:
    return float((dimension * entanglement_fidelity_value + 1.0) / (dimension + 1.0))


def canonical_cat_eigenbasis(lambda_stab: float = 1.0) -> tuple[dict[str, object], ...]:
    """Canonical eigenbasis independent of arbitrary rotations within degeneracies."""

    hamiltonian = hamiltonian_lambda(lambda_stab)
    states: list[dict[str, object]] = []
    for index in range(mm.DIMENSION):
        complement = index ^ (mm.DIMENSION - 1)
        if index > complement:
            continue
        for sign, sign_label in ((1.0, "+"), (-1.0, "-")):
            ket = (mm.basis(index) + sign * mm.basis(complement)) / np.sqrt(2.0)
            energy = float(np.real(np.vdot(ket, hamiltonian @ ket)))
            states.append(
                {
                    "label": f"C_{index:04b}^{sign_label}",
                    "index": index,
                    "sign": sign_label,
                    "energy": energy,
                    "ket": ket,
                }
            )
    return tuple(sorted(states, key=lambda row: (float(row["energy"]), str(row["label"]))))


def symmetry_preserving_couplings() -> tuple[tuple[str, ComplexArray], ...]:
    """Low-weight couplings commuting with logical Z_L=Z1 Z3."""

    labels = ("ZIII", "IZII", "IIZI", "IIIZ", "XIXI", "IXIX", "YIYI", "IYIY")
    return tuple((label, mm.pauli_string(label)) for label in labels)


def resolved_coupling_jumps(
    hamiltonian: ComplexArray,
    beta: float,
    rate: float,
    couplings: Iterable[tuple[str, ComplexArray]],
) -> tuple[ComplexArray, ...]:
    eigenspaces = spectral_projectors(hamiltonian)
    jumps: list[ComplexArray] = []
    for _, coupling in couplings:
        components: dict[float, ComplexArray] = {}
        for final_energy, final_projector in eigenspaces:
            for initial_energy, initial_projector in eigenspaces:
                delta = float(np.round(final_energy - initial_energy, 10))
                component = final_projector @ coupling @ initial_projector
                components.setdefault(delta, np.zeros_like(hamiltonian))
                components[delta] += component
        for delta, component in components.items():
            if np.linalg.norm(component) > 1e-10:
                jumps.append(np.sqrt(fermi_rate(delta, beta, rate)) * component)
    return tuple(jumps)
