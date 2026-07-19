"""Exact reviewer diagnostics for the primary four-qubit memory model.

This module deliberately imports, rather than modifies, the validated model in
``../multi_memory_quantum``.  Density matrices use column vectorization.
"""

from __future__ import annotations

from dataclasses import asdict, replace
from functools import lru_cache
from itertools import product
from pathlib import Path
import sys

import numpy as np
from numpy.typing import NDArray
from scipy.linalg import eig, expm
from scipy.sparse.linalg import expm_multiply


HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / "multi_memory_quantum"
if str(SOURCE) not in sys.path:
    sys.path.insert(0, str(SOURCE))

from multi_memory_quantum import (  # noqa: E402
    DIMENSION,
    MEMORIES,
    MEMORY_LABELS,
    MEMORY_PROJECTOR,
    N_QUBITS,
    Settings,
    Z,
    apply_parity_feedback,
    build_generator,
    feedback_operators,
    liouvillian,
    memory_populations,
    memory_superposition,
    pauli_string,
    phase_dephasing_jumps,
    projector,
    single_site,
)


ComplexArray = NDArray[np.complex128]
RealArray = NDArray[np.float64]

# Standardized operational rule: read after one engineered relaxation time.
# It is fixed across the exhaustive enumeration, but was not chosen blind to
# the earlier exploratory trajectories.
READOUT_TIME = 1.0
DEFAULT_SETTINGS = Settings(total_time=READOUT_TIME, cycle_time=0.25, points_per_cycle=5)
DECODER_TOLERANCE = 1e-10
LOGICAL_V = np.column_stack(MEMORIES)
LOGICAL_PAULIS = (
    np.eye(2, dtype=np.complex128),
    np.array([[0, 1], [1, 0]], dtype=np.complex128),
    np.array([[0, -1j], [1j, 0]], dtype=np.complex128),
    np.array([[1, 0], [0, -1]], dtype=np.complex128),
)
LOGICAL_PAULI_LABELS = ("I", "X", "Y", "Z")


def vec(operator: ComplexArray) -> ComplexArray:
    return np.asarray(operator, dtype=np.complex128).reshape(-1, order="F")


def unvec(vector: ComplexArray, dimension: int = DIMENSION) -> ComplexArray:
    return np.asarray(vector, dtype=np.complex128).reshape((dimension, dimension), order="F")


def kraus_superoperator(kraus: tuple[ComplexArray, ...]) -> ComplexArray:
    """Return the column-vectorized superoperator for a Kraus map."""

    output = np.zeros((DIMENSION**2, DIMENSION**2), dtype=np.complex128)
    for operator in kraus:
        output += np.kron(operator.conjugate(), operator)
    return output


def feedback_superoperator(kind: str = "conditional", sham_probability: float = 0.0) -> ComplexArray:
    positive, negative, correction = feedback_operators()
    identity = np.eye(DIMENSION, dtype=np.complex128)
    if kind == "conditional":
        return kraus_superoperator((positive, correction @ negative))
    if kind == "measurement":
        return kraus_superoperator((positive, negative))
    if kind == "identity":
        return np.eye(DIMENSION**2, dtype=np.complex128)
    if kind == "sham":
        if not 0.0 <= sham_probability <= 1.0:
            raise ValueError("sham_probability must lie in [0,1]")
        return kraus_superoperator(
            (
                np.sqrt(1.0 - sham_probability) * identity,
                np.sqrt(sham_probability) * correction,
            )
        )
    raise ValueError(f"unknown feedback kind: {kind}")


@lru_cache(maxsize=32)
def interval_superoperator(settings: Settings, dephasing: bool = True) -> ComplexArray:
    return expm(build_generator(settings, dephasing).toarray() * settings.cycle_time)


def total_superoperator(
    settings: Settings,
    *,
    dephasing: bool = True,
    control: str = "identity",
    sham_probability: float = 0.0,
) -> ComplexArray:
    """Return the exact finite-time map, including any stroboscopic control."""

    ratio = settings.total_time / settings.cycle_time
    cycles = round(ratio)
    if not np.isclose(ratio, cycles):
        raise ValueError("total_time must be an integer multiple of cycle_time")
    segment = interval_superoperator(settings, dephasing)
    if control == "identity":
        return np.linalg.matrix_power(segment, cycles)
    one_cycle = feedback_superoperator(control, sham_probability) @ segment
    return np.linalg.matrix_power(one_cycle, cycles)


def evolve(superoperator: ComplexArray, operator: ComplexArray) -> ComplexArray:
    return unvec(superoperator @ vec(operator))


def x_error(mask: int) -> ComplexArray:
    if not 0 <= mask < 2**N_QUBITS:
        raise ValueError("mask outside four-qubit range")
    label = "".join(
        "X" if mask & (1 << (N_QUBITS - 1 - site)) else "I"
        for site in range(N_QUBITS)
    )
    return pauli_string(label)


def memory_probabilities(rho: ComplexArray) -> RealArray:
    values = np.asarray([np.real(np.vdot(ket, rho @ ket)) for ket in MEMORIES])
    return np.asarray([values[0], values[1], 1.0 - values.sum()], dtype=float)


def decode(probabilities: RealArray, tolerance: float = DECODER_TOLERANCE) -> tuple[str, bool]:
    labels = ("A", "B", "outside")
    maximum = float(np.max(probabilities))
    winners = [labels[index] for index, value in enumerate(probabilities) if maximum - value <= tolerance]
    return (winners[0] if len(winners) == 1 else "tie:" + "/".join(winners), len(winners) > 1)


def exhaustive_basin(settings: Settings = DEFAULT_SETTINGS) -> tuple[list[dict], list[dict], dict]:
    """Enumerate every exact $X$-error subset for both stored labels."""

    passive = total_superoperator(settings, dephasing=True, control="identity")
    controlled = total_superoperator(settings, dephasing=True, control="conditional")
    maps = {"input": np.eye(DIMENSION**2), "passive": passive, "controlled": controlled}
    rows: list[dict] = []
    for target_index, (target_label, target_ket) in enumerate(zip(MEMORY_LABELS, MEMORIES)):
        target_state = projector(target_ket)
        for mask in range(2**N_QUBITS):
            error = x_error(mask)
            cue = error @ target_state @ error
            radius = mask.bit_count()
            for condition, channel in maps.items():
                rho = evolve(channel, cue)
                probabilities = memory_probabilities(rho)
                outcome, tied = decode(probabilities)
                rows.append(
                    {
                        "target": target_label,
                        "target_index": target_index,
                        "mask": format(mask, "04b"),
                        "radius": radius,
                        "condition": condition,
                        "p_A": float(probabilities[0]),
                        "p_B": float(probabilities[1]),
                        "p_outside": float(probabilities[2]),
                        "p_target": float(probabilities[target_index]),
                        "p_wrong": float(probabilities[1 - target_index]),
                        "decoder_outcome": outcome,
                        "decoder_tie": tied,
                        "decoder_correct": outcome == target_label,
                    }
                )

    summaries: list[dict] = []
    criteria: dict[str, dict] = {}
    for radius in range(N_QUBITS + 1):
        radius_rows = [row for row in rows if row["radius"] == radius]
        by_condition = {}
        for condition in maps:
            selected = [row for row in radius_rows if row["condition"] == condition]
            summary = {
                "radius": radius,
                "condition": condition,
                "cue_count": len(selected),
                "mean_target": float(np.mean([row["p_target"] for row in selected])),
                "min_target": float(np.min([row["p_target"] for row in selected])),
                "mean_wrong": float(np.mean([row["p_wrong"] for row in selected])),
                "mean_leakage": float(np.mean([row["p_outside"] for row in selected])),
                "decoder_success_rate": float(np.mean([row["decoder_correct"] for row in selected])),
                "tie_count": int(sum(row["decoder_tie"] for row in selected)),
            }
            summaries.append(summary)
            by_condition[condition] = summary
        delta_control = by_condition["controlled"]["mean_target"] - by_condition["passive"]["mean_target"]
        delta_retrieval = by_condition["controlled"]["mean_target"] - by_condition["input"]["mean_target"]
        # A radius is operationally recalled only if every cue is decoded as
        # its target and control improves both the passive and input baselines.
        passed = (
            by_condition["controlled"]["decoder_success_rate"] == 1.0
            and delta_control > 0.0
            and delta_retrieval > 0.0
        )
        criteria[str(radius)] = {
            "delta_control": float(delta_control),
            "delta_retrieval": float(delta_retrieval),
            "all_cues_decoded_correctly": by_condition["controlled"]["decoder_success_rate"] == 1.0,
            "operational_basin_pass": bool(passed),
        }

    confusion: dict[str, dict[str, list[list[float]]]] = {}
    for condition in maps:
        confusion[condition] = {}
        for radius in range(N_QUBITS + 1):
            matrix = np.zeros((2, 3), dtype=float)
            for target_index in range(2):
                selected = [
                    row for row in rows
                    if row["condition"] == condition
                    and row["radius"] == radius
                    and row["target_index"] == target_index
                ]
                matrix[target_index] = np.mean(
                    [[row["p_A"], row["p_B"], row["p_outside"]] for row in selected], axis=0
                )
            confusion[condition][str(radius)] = matrix.tolist()
    return rows, summaries, {"criterion": criteria, "confusion": confusion}


def label_mutual_information(confusion: ComplexArray) -> float:
    """Mutual information $I(M;Y)$ for uniform labels and three outcomes."""

    conditional = np.asarray(confusion, dtype=float)
    joint = 0.5 * conditional
    p_y = joint.sum(axis=0)
    information = 0.0
    for memory in range(2):
        for outcome in range(3):
            p = joint[memory, outcome]
            if p > 0 and p_y[outcome] > 0:
                information += p * np.log2(p / (0.5 * p_y[outcome]))
    return float(information)


def encoded_process_metrics(superoperator: ComplexArray) -> dict:
    """Analyze the physical channel on the encoded logical qubit."""

    choi_state = np.zeros((2 * DIMENSION, 2 * DIMENSION), dtype=np.complex128)
    for row, column in product(range(2), repeat=2):
        logical_matrix = np.zeros((2, 2), dtype=np.complex128)
        logical_matrix[row, column] = 1.0
        embedded = LOGICAL_V @ logical_matrix @ LOGICAL_V.conj().T
        output = evolve(superoperator, embedded)
        choi_state[
            row * DIMENSION : (row + 1) * DIMENSION,
            column * DIMENSION : (column + 1) * DIMENSION,
        ] = 0.5 * output
    phi = np.zeros(2 * DIMENSION, dtype=np.complex128)
    phi[:DIMENSION] = MEMORIES[0] / np.sqrt(2.0)
    phi[DIMENSION:] = MEMORIES[1] / np.sqrt(2.0)
    entanglement_fidelity = float(np.real(np.vdot(phi, choi_state @ phi)))
    code_projector_joint = np.kron(np.eye(2), MEMORY_PROJECTOR)
    survival = float(np.real(np.trace(code_projector_joint @ choi_state)))

    ptm = np.zeros((4, 4), dtype=float)
    for beta, input_pauli in enumerate(LOGICAL_PAULIS):
        physical_input = LOGICAL_V @ input_pauli @ LOGICAL_V.conj().T
        decoded = LOGICAL_V.conj().T @ evolve(superoperator, physical_input) @ LOGICAL_V
        for alpha, output_pauli in enumerate(LOGICAL_PAULIS):
            ptm[alpha, beta] = float(np.real(0.5 * np.trace(output_pauli @ decoded)))

    probes = {
        "zero": np.array([[1, 0], [0, 0]], dtype=np.complex128),
        "one": np.array([[0, 0], [0, 1]], dtype=np.complex128),
        "plus": 0.5 * np.array([[1, 1], [1, 1]], dtype=np.complex128),
        "plus_i": 0.5 * np.array([[1, -1j], [1j, 1]], dtype=np.complex128),
    }
    erasure = {}
    for name, logical_rho in probes.items():
        physical = LOGICAL_V @ logical_rho @ LOGICAL_V.conj().T
        output = evolve(superoperator, physical)
        erasure[name] = float(1.0 - np.real(np.trace(MEMORY_PROJECTOR @ output)))
    # The six Pauli eigenstates form a qubit state 2-design.  Their direct
    # average independently verifies the leaky-code fidelity identity.
    logical_states = (
        np.array([1.0, 0.0], dtype=np.complex128),
        np.array([0.0, 1.0], dtype=np.complex128),
        np.array([1.0, 1.0], dtype=np.complex128) / np.sqrt(2.0),
        np.array([1.0, -1.0], dtype=np.complex128) / np.sqrt(2.0),
        np.array([1.0, 1.0j], dtype=np.complex128) / np.sqrt(2.0),
        np.array([1.0, -1.0j], dtype=np.complex128) / np.sqrt(2.0),
    )
    direct_fidelities = []
    for logical_ket in logical_states:
        physical_ket = LOGICAL_V @ logical_ket
        output = evolve(superoperator, projector(physical_ket))
        direct_fidelities.append(float(np.real(np.vdot(physical_ket, output @ physical_ket))))
    # For the trace-decreasing decoded block E'=V^dagger N(V . V^dagger)V,
    # F_avg=(d F_e+s)/(d+1), where d=2 and s is mean code survival.
    average_fidelity = float((2.0 * entanglement_fidelity + survival) / 3.0)
    direct_average = float(np.mean(direct_fidelities))
    return {
        "entanglement_fidelity": entanglement_fidelity,
        "average_fidelity_unconditioned": average_fidelity,
        "average_fidelity_six_state_design": direct_average,
        "average_fidelity_formula_residual": float(abs(average_fidelity - direct_average)),
        "choi_trace": float(np.real(np.trace(choi_state))),
        "choi_min_eigenvalue": float(np.linalg.eigvalsh(0.5 * (choi_state + choi_state.conj().T)).min()),
        "code_survival_bell_average": survival,
        "leakage_bell_average": float(1.0 - survival),
        "pauli_transfer_matrix": ptm.tolist(),
        "pauli_order": list(LOGICAL_PAULI_LABELS),
        "probe_erasure_probabilities": erasure,
    }


def physical_choi_validation(superoperator: ComplexArray) -> dict:
    """Construct the unnormalized Choi matrix and test complete positivity/TP."""

    dimension = DIMENSION
    choi = np.zeros((dimension**2, dimension**2), dtype=np.complex128)
    trace_blocks = np.zeros((dimension, dimension), dtype=np.complex128)
    for row, column in product(range(dimension), repeat=2):
        matrix_unit = np.zeros((dimension, dimension), dtype=np.complex128)
        matrix_unit[row, column] = 1.0
        output = evolve(superoperator, matrix_unit)
        choi[
            row * dimension : (row + 1) * dimension,
            column * dimension : (column + 1) * dimension,
        ] = output
        trace_blocks[row, column] = np.trace(output)
    hermitian = 0.5 * (choi + choi.conj().T)
    return {
        "choi_min_eigenvalue": float(np.linalg.eigvalsh(hermitian).min()),
        "trace_preservation_frobenius_error": float(np.linalg.norm(trace_blocks - np.eye(dimension))),
        "choi_hermiticity_error": float(np.linalg.norm(choi - choi.conj().T)),
    }


def isolated_dephasing_validation(settings: Settings | None = None) -> dict:
    if settings is None:
        settings = Settings(total_time=8.0, cycle_time=0.25, dephasing_rate=0.12)
    zero_hamiltonian = np.zeros((DIMENSION, DIMENSION), dtype=np.complex128)
    generator = liouvillian(zero_hamiltonian, phase_dephasing_jumps(settings.dephasing_rate)).toarray()
    segment = expm(generator * settings.cycle_time)
    cycles = round(settings.total_time / settings.cycle_time)
    controlled = np.linalg.matrix_power(feedback_superoperator("conditional") @ segment, cycles)
    metrics = encoded_process_metrics(controlled)
    analytic = 0.5 * (1.0 + np.exp(-4.0 * settings.dephasing_rate * settings.total_time))
    return {
        "settings": asdict(settings),
        "numerical_entanglement_fidelity": metrics["entanglement_fidelity"],
        "analytic_entanglement_fidelity": float(analytic),
        "absolute_error": float(abs(metrics["entanglement_fidelity"] - analytic)),
    }


def propagation_crosscheck(settings: Settings = DEFAULT_SETTINGS) -> dict:
    generator = build_generator(settings, True)
    rng = np.random.default_rng(318_2026)
    amplitude = rng.normal(size=(DIMENSION, DIMENSION)) + 1j * rng.normal(size=(DIMENSION, DIMENSION))
    rho = amplitude @ amplitude.conj().T
    rho /= np.trace(rho)
    dense = expm(generator.toarray() * settings.total_time) @ vec(rho)
    krylov = expm_multiply(generator * settings.total_time, vec(rho))
    return {
        "dense_vs_krylov_vector_2norm": float(np.linalg.norm(dense - krylov)),
        "dense_trace_error": float(abs(np.trace(unvec(dense)) - 1.0)),
        "krylov_trace_error": float(abs(np.trace(unvec(krylov)) - 1.0)),
    }


def phase_resolved_diagnostics(settings: Settings | None = None) -> tuple[list[dict], list[dict], dict]:
    """Return pre/post boundary, cycle-average, and random-phase observables."""

    if settings is None:
        settings = Settings(total_time=8.0, cycle_time=0.25, points_per_cycle=20)
    generator = build_generator(settings, True)
    feedback = feedback_superoperator("conditional")
    cycles = round(settings.total_time / settings.cycle_time)
    sample_count = max(4, settings.points_per_cycle)
    post_a = vec(projector(MEMORIES[0]))
    post_plus = vec(projector(memory_superposition()))
    boundary_rows: list[dict] = []
    starts_a: list[ComplexArray] = []
    starts_plus: list[ComplexArray] = []
    for cycle in range(1, cycles + 1):
        starts_a.append(post_a.copy())
        starts_plus.append(post_plus.copy())
        segment_a = expm_multiply(
            generator,
            post_a,
            start=0.0,
            stop=settings.cycle_time,
            num=sample_count + 1,
            endpoint=True,
            traceA=generator.diagonal().sum(),
        )
        segment_plus = expm_multiply(
            generator,
            post_plus,
            start=0.0,
            stop=settings.cycle_time,
            num=sample_count + 1,
            endpoint=True,
            traceA=generator.diagonal().sum(),
        )
        pre_a = segment_a[-1]
        pre_plus = segment_plus[-1]
        post_a = feedback @ pre_a
        post_plus = feedback @ pre_plus
        fidelities = [float(np.real(np.vdot(MEMORIES[0], unvec(item) @ MEMORIES[0]))) for item in segment_a]
        coherences = [np.vdot(MEMORIES[0], unvec(item) @ MEMORIES[1]) for item in segment_plus]
        conditional_coherences = []
        for item, chi in zip(segment_plus, coherences):
            probabilities = memory_probabilities(unvec(item))
            conditional_coherences.append(2.0 * abs(chi) / max(probabilities[:2].sum(), 1e-15))
        times = np.linspace(0.0, settings.cycle_time, sample_count + 1)
        pre_chi = np.vdot(MEMORIES[0], unvec(pre_plus) @ MEMORIES[1])
        post_chi = np.vdot(MEMORIES[0], unvec(post_plus) @ MEMORIES[1])
        pre_probs = memory_probabilities(unvec(pre_plus))
        post_probs = memory_probabilities(unvec(post_plus))
        conditional_chi_pre = pre_chi / np.sqrt(max(pre_probs[0] * pre_probs[1], 1e-30))
        conditional_chi_post = post_chi / np.sqrt(max(post_probs[0] * post_probs[1], 1e-30))
        boundary_rows.append(
            {
                "cycle": cycle,
                "time": cycle * settings.cycle_time,
                "fidelity_pre": float(np.real(np.vdot(MEMORIES[0], unvec(pre_a) @ MEMORIES[0]))),
                "fidelity_post": float(np.real(np.vdot(MEMORIES[0], unvec(post_a) @ MEMORIES[0]))),
                "fidelity_cycle_average": float(np.trapz(fidelities, times) / settings.cycle_time),
                "chi_pre_real": float(np.real(pre_chi)),
                "chi_pre_imag": float(np.imag(pre_chi)),
                "chi_post_real": float(np.real(post_chi)),
                "chi_post_imag": float(np.imag(post_chi)),
                "conditional_chi_pre_real": float(np.real(conditional_chi_pre)),
                "conditional_chi_pre_imag": float(np.imag(conditional_chi_pre)),
                "conditional_chi_post_real": float(np.real(conditional_chi_post)),
                "conditional_chi_post_imag": float(np.imag(conditional_chi_post)),
                "conditional_coherence_pre": float(2.0 * abs(pre_chi) / max(pre_probs[:2].sum(), 1e-15)),
                "conditional_coherence_post": float(2.0 * abs(post_chi) / max(post_probs[:2].sum(), 1e-15)),
                "coherence_cycle_average": float(np.trapz(2.0 * np.abs(coherences), times) / settings.cycle_time),
                "conditional_coherence_cycle_average": float(np.trapz(conditional_coherences, times) / settings.cycle_time),
            }
        )

    rng = np.random.default_rng(1_104_729)
    random_rows: list[dict] = []
    # Randomize only the observation phase in the final cycle.  Sampling the
    # cycle index as well would mix the transient approach with synchronization
    # bias and would therefore answer a different question.
    cycle_index = cycles - 1
    for sample in range(128):
        phase = float(rng.random() * settings.cycle_time)
        state_a = expm_multiply(generator * phase, starts_a[cycle_index])
        state_plus = expm_multiply(generator * phase, starts_plus[cycle_index])
        rho_a = unvec(state_a)
        rho_plus = unvec(state_plus)
        chi = np.vdot(MEMORIES[0], rho_plus @ MEMORIES[1])
        probs = memory_probabilities(rho_plus)
        conditional_chi = chi / np.sqrt(max(probs[0] * probs[1], 1e-30))
        random_rows.append(
            {
                "sample": sample,
                "cycle": cycle_index + 1,
                "phase": phase,
                "time": cycle_index * settings.cycle_time + phase,
                "fidelity": float(np.real(np.vdot(MEMORIES[0], rho_a @ MEMORIES[0]))),
                "chi_real": float(np.real(chi)),
                "chi_imag": float(np.imag(chi)),
                "conditional_chi_real": float(np.real(conditional_chi)),
                "conditional_chi_imag": float(np.imag(conditional_chi)),
                "conditional_coherence": float(2.0 * abs(chi) / max(probs[:2].sum(), 1e-15)),
            }
        )
    summary = {
        "settings": asdict(settings),
        "final_boundary": boundary_rows[-1],
        "random_phase_mean_fidelity": float(np.mean([row["fidelity"] for row in random_rows])),
        "random_phase_standard_error": float(np.std([row["fidelity"] for row in random_rows], ddof=1) / np.sqrt(len(random_rows))),
        "random_phase_mean_conditional_coherence": float(np.mean([row["conditional_coherence"] for row in random_rows])),
    }
    return boundary_rows, random_rows, summary


def control_ablations(settings: Settings | None = None) -> tuple[list[dict], dict]:
    if settings is None:
        settings = Settings(total_time=8.0, cycle_time=0.25)
    generator = build_generator(settings, True)
    segment = expm(generator.toarray() * settings.cycle_time)
    feedback = feedback_superoperator("conditional")
    positive, negative, _ = feedback_operators()
    current = vec(projector(MEMORIES[0]))
    negative_rates = []
    for _ in range(round(settings.total_time / settings.cycle_time)):
        pre = unvec(segment @ current)
        negative_rates.append(float(np.real(np.trace(negative @ pre))))
        current = feedback @ vec(pre)
    sham_probability = float(np.mean(negative_rates))

    channels = {
        "passive": total_superoperator(settings, dephasing=True, control="identity"),
        "measurement_only": total_superoperator(settings, dephasing=True, control="measurement"),
        "conditional_correction": total_superoperator(settings, dephasing=True, control="conditional"),
        "syndrome_independent_sham": total_superoperator(
            settings, dephasing=True, control="sham", sham_probability=sham_probability
        ),
    }
    rows: list[dict] = []
    plus = projector(memory_superposition())
    for condition, channel in channels.items():
        for target_index, (label, ket) in enumerate(zip(MEMORY_LABELS, MEMORIES)):
            output = evolve(channel, projector(ket))
            probs = memory_probabilities(output)
            rows.append(
                {
                    "condition": condition,
                    "probe": f"retention_{label}",
                    "target_fidelity": float(probs[target_index]),
                    "wrong_label": float(probs[1 - target_index]),
                    "leakage": float(probs[2]),
                    "chi_real": "",
                    "chi_imag": "",
                    "conditional_chi_real": "",
                    "conditional_chi_imag": "",
                    "conditional_coherence": "",
                }
            )
        plus_output = evolve(channel, plus)
        plus_probs = memory_probabilities(plus_output)
        chi = np.vdot(MEMORIES[0], plus_output @ MEMORIES[1])
        conditional_chi = chi / np.sqrt(max(plus_probs[0] * plus_probs[1], 1e-30))
        rows.append(
            {
                "condition": condition,
                "probe": "logical_plus",
                "target_fidelity": "",
                "wrong_label": "",
                "leakage": float(plus_probs[2]),
                "chi_real": float(np.real(chi)),
                "chi_imag": float(np.imag(chi)),
                "conditional_chi_real": float(np.real(conditional_chi)),
                "conditional_chi_imag": float(np.imag(conditional_chi)),
                "conditional_coherence": float(2.0 * abs(chi) / max(plus_probs[:2].sum(), 1e-15)),
            }
        )
    return rows, {
        "settings": asdict(settings),
        "sham_probability_per_cycle": sham_probability,
        "conditional_mean_negative_syndrome_probability": sham_probability,
        "conditions": list(channels),
    }


def liouvillian_spectrum(
    settings: Settings | None = None,
    retained_modes: int = 16,
    *,
    dephasing: bool = True,
) -> tuple[list[dict], dict]:
    if settings is None:
        settings = Settings(total_time=8.0)
    generator = build_generator(settings, dephasing).toarray()
    eigenvalues, right = eig(generator)
    order = np.argsort(eigenvalues.real)[::-1]
    eigenvalues = eigenvalues[order]
    right = right[:, order]
    stationary_index = int(np.argmin(np.abs(eigenvalues)))
    stationary = unvec(right[:, stationary_index])
    stationary = stationary / np.trace(stationary)
    stationary = 0.5 * (stationary + stationary.conj().T)
    initial_difference = vec(projector(MEMORIES[0]) - stationary)
    coefficients = np.linalg.solve(right, initial_difference)
    observable = vec(projector(MEMORIES[0]).T)
    label_contrast_operator = projector(MEMORIES[0]) - projector(MEMORIES[1])
    label_contrast_observable = vec(label_contrast_operator.T)
    label_contrast_norm = np.linalg.norm(label_contrast_operator)
    rows = []
    for rank in range(min(retained_modes, len(eigenvalues))):
        value = eigenvalues[rank]
        contribution = coefficients[rank] * (observable @ right[:, rank])
        contrast_contribution = coefficients[rank] * (label_contrast_observable @ right[:, rank])
        right_mode = unvec(right[:, rank])
        contrast_overlap = abs(np.trace(label_contrast_operator.conj().T @ right_mode))
        contrast_overlap /= label_contrast_norm * np.linalg.norm(right_mode)
        rows.append(
            {
                "rank": rank,
                "real": float(value.real),
                "imag": float(value.imag),
                "decay_time": "" if value.real >= -1e-12 else float(-1.0 / value.real),
                "target_A_mode_contribution_real": float(contribution.real),
                "target_A_mode_contribution_imag": float(contribution.imag),
                "target_A_mode_contribution_abs": float(abs(contribution)),
                "label_contrast_right_mode_hs_overlap_abs": float(contrast_overlap),
                "label_contrast_mode_contribution_real": float(contrast_contribution.real),
                "label_contrast_mode_contribution_imag": float(contrast_contribution.imag),
                "label_contrast_mode_contribution_abs": float(abs(contrast_contribution)),
            }
        )
    nonzero = [value for value in eigenvalues if value.real < -1e-9]
    return rows, {
        "settings": asdict(settings),
        "generator": "retrieval_plus_phase_dephasing" if dephasing else "retrieval_only",
        "stationary_eigenvalue_abs": float(abs(eigenvalues[stationary_index])),
        "stationary_trace_error": float(abs(np.trace(stationary) - 1.0)),
        "stationary_min_eigenvalue": float(np.linalg.eigvalsh(stationary).min()),
        "spectral_gap_real_part": float(-max(value.real for value in nonzero)),
        "zero_eigenvalue_count_tolerance_1e-9": int(np.count_nonzero(np.abs(eigenvalues) < 1e-9)),
    }


def one_cycle_validation(settings: Settings = DEFAULT_SETTINGS) -> dict:
    one_cycle = feedback_superoperator("conditional") @ interval_superoperator(settings, True)
    return physical_choi_validation(one_cycle)


def full_process_bundle(settings: Settings | None = None) -> dict:
    if settings is None:
        settings = Settings(total_time=8.0, cycle_time=0.25)
    return {
        "settings": asdict(settings),
        "passive": encoded_process_metrics(total_superoperator(settings, dephasing=True, control="identity")),
        "controlled": encoded_process_metrics(total_superoperator(settings, dephasing=True, control="conditional")),
    }
