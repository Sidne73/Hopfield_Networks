"""Phenomenological break-even map for a five-transmon parity-feedback test.

This is a transparent design model, not a device prediction.  It propagates
the exact four-data-qubit density matrix under independent Markovian phase
noise, an imperfect assignment of the XXXX syndrome, dephasing during
feedback latency, and a small user-set depolarizing disturbance per cycle.

Outputs
-------
data/break_even_grid.csv
figures/break_even_map.png
"""

from __future__ import annotations

import argparse
import csv
from dataclasses import dataclass
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from numpy.typing import NDArray


ComplexArray = NDArray[np.complex128]
HERE = Path(__file__).resolve().parent
DATA = HERE / "data"
FIGURES = HERE / "figures"

N_QUBITS = 4
DIMENSION = 2**N_QUBITS
I2 = np.eye(2, dtype=np.complex128)
X = np.array([[0.0, 1.0], [1.0, 0.0]], dtype=np.complex128)
Z = np.array([[1.0, 0.0], [0.0, -1.0]], dtype=np.complex128)


@dataclass(frozen=True)
class Assumptions:
    """All times are in microseconds."""

    total_storage_time_us: float = 20.0
    single_qubit_tphi_us: float = 40.0
    parity_map_time_us: float = 0.436
    readout_time_us: float = 0.140
    per_cycle_data_depolarization: float = 0.002
    correction_error: float = 0.0005


def kron_all(operators: list[ComplexArray]) -> ComplexArray:
    result = operators[0]
    for operator in operators[1:]:
        result = np.kron(result, operator)
    return result


def pauli_on_site(operator: ComplexArray, site: int) -> ComplexArray:
    factors = [I2 for _ in range(N_QUBITS)]
    factors[site] = operator
    return kron_all(factors)


X4 = kron_all([X] * N_QUBITS)
IDENTITY = np.eye(DIMENSION, dtype=np.complex128)
P_PLUS = 0.5 * (IDENTITY + X4)
P_MINUS = 0.5 * (IDENTITY - X4)
Z_FIRST = pauli_on_site(Z, 0)


def basis(index: int) -> ComplexArray:
    state = np.zeros(DIMENSION, dtype=np.complex128)
    state[index] = 1.0
    return state


def cat_state(pattern: str) -> ComplexArray:
    index = int(pattern, 2)
    complement = index ^ (DIMENSION - 1)
    return (basis(index) + basis(complement)) / np.sqrt(2.0)


MEMORY_A = cat_state("0000")
MEMORY_B = cat_state("0011")
LOGICAL_PLUS = (MEMORY_A + MEMORY_B) / np.sqrt(2.0)


def projector(state: ComplexArray) -> ComplexArray:
    return np.outer(state, state.conj())


def fidelity(rho: ComplexArray, state: ComplexArray) -> float:
    return float(np.real(np.vdot(state, rho @ state)))


def logical_coherence(rho: ComplexArray) -> float:
    """Return 2 |<A|rho|B>|, normalized to one for LOGICAL_PLUS."""

    return float(2.0 * abs(np.vdot(MEMORY_A, rho @ MEMORY_B)))


def hamming_distance_matrix() -> NDArray[np.int64]:
    result = np.zeros((DIMENSION, DIMENSION), dtype=np.int64)
    for left in range(DIMENSION):
        for right in range(DIMENSION):
            result[left, right] = (left ^ right).bit_count()
    return result


HAMMING_DISTANCE = hamming_distance_matrix()


def dephase(
    rho: ComplexArray, duration_us: float, single_qubit_tphi_us: float
) -> ComplexArray:
    """Exact independent pure dephasing in the computational basis.

    ``single_qubit_tphi_us`` is defined so that a one-qubit off-diagonal
    element is multiplied by exp(-duration / Tphi).
    """

    if duration_us <= 0:
        return rho.copy()
    attenuation = np.exp(
        -HAMMING_DISTANCE * duration_us / single_qubit_tphi_us
    )
    return rho * attenuation


def apply_correction_with_error(
    rho: ComplexArray, correction_error: float
) -> ComplexArray:
    corrected = Z_FIRST @ rho @ Z_FIRST
    return (1.0 - correction_error) * corrected + correction_error * rho


def feedback_cycle(
    rho: ComplexArray,
    parity_fidelity: float,
    latency_us: float,
    assumptions: Assumptions,
) -> ComplexArray:
    """One projective XXXX check followed by delayed conditional Z1.

    The parity map and readout precede the idealized projective syndrome
    capture.  ``parity_fidelity`` is the probability that the reported sign
    equals the projective sign.  Phase noise during post-capture latency is
    not known to that syndrome.  A small global depolarizing channel is a
    deliberately simple proxy for unmodeled data disturbance.
    """

    premeasurement_time = (
        assumptions.parity_map_time_us + assumptions.readout_time_us
    )
    before_measurement = dephase(
        rho, premeasurement_time, assumptions.single_qubit_tphi_us
    )
    output = np.zeros_like(rho)
    for true_positive, syndrome_projector in (
        (True, P_PLUS),
        (False, P_MINUS),
    ):
        block = syndrome_projector @ before_measurement @ syndrome_projector
        block = dephase(block, latency_us, assumptions.single_qubit_tphi_us)
        for report_correct, report_probability in (
            (True, parity_fidelity),
            (False, 1.0 - parity_fidelity),
        ):
            reported_positive = true_positive if report_correct else not true_positive
            branch = block
            if not reported_positive:
                branch = apply_correction_with_error(
                    branch, assumptions.correction_error
                )
            output += report_probability * branch

    disturbance = assumptions.per_cycle_data_depolarization
    if disturbance:
        output = (
            (1.0 - disturbance) * output
            + disturbance * np.trace(output) * IDENTITY / DIMENSION
        )
    return 0.5 * (output + output.conj().T)


def controlled_storage(
    initial_state: ComplexArray,
    parity_fidelity: float,
    latency_us: float,
    assumptions: Assumptions,
) -> tuple[ComplexArray, int, float]:
    cycle_time = (
        assumptions.parity_map_time_us
        + assumptions.readout_time_us
        + latency_us
    )
    cycle_count = int(assumptions.total_storage_time_us // cycle_time)
    rho = projector(initial_state)
    for _ in range(cycle_count):
        rho = feedback_cycle(rho, parity_fidelity, latency_us, assumptions)
    residual_time = assumptions.total_storage_time_us - cycle_count * cycle_time
    rho = dephase(rho, residual_time, assumptions.single_qubit_tphi_us)
    return rho, cycle_count, cycle_time


def uncontrolled_storage(
    initial_state: ComplexArray, assumptions: Assumptions
) -> ComplexArray:
    return dephase(
        projector(initial_state),
        assumptions.total_storage_time_us,
        assumptions.single_qubit_tphi_us,
    )


def evaluate_point(
    parity_fidelity: float, latency_us: float, assumptions: Assumptions
) -> dict[str, float | int]:
    controlled_a, cycles, cycle_time = controlled_storage(
        MEMORY_A, parity_fidelity, latency_us, assumptions
    )
    controlled_b, _, _ = controlled_storage(
        MEMORY_B, parity_fidelity, latency_us, assumptions
    )
    controlled_plus, _, _ = controlled_storage(
        LOGICAL_PLUS, parity_fidelity, latency_us, assumptions
    )

    uncontrolled_a = uncontrolled_storage(MEMORY_A, assumptions)
    uncontrolled_b = uncontrolled_storage(MEMORY_B, assumptions)
    uncontrolled_plus = uncontrolled_storage(LOGICAL_PLUS, assumptions)

    label_controlled = 0.5 * (
        fidelity(controlled_a, MEMORY_A) + fidelity(controlled_b, MEMORY_B)
    )
    label_uncontrolled = 0.5 * (
        fidelity(uncontrolled_a, MEMORY_A)
        + fidelity(uncontrolled_b, MEMORY_B)
    )
    superposition_controlled = fidelity(controlled_plus, LOGICAL_PLUS)
    superposition_uncontrolled = fidelity(uncontrolled_plus, LOGICAL_PLUS)
    coherence_controlled = logical_coherence(controlled_plus)
    coherence_uncontrolled = logical_coherence(uncontrolled_plus)

    return {
        "parity_fidelity": parity_fidelity,
        "post_measurement_latency_us": latency_us,
        "cycle_time_us": cycle_time,
        "cycle_count": cycles,
        "label_fidelity_controlled": label_controlled,
        "label_fidelity_uncontrolled": label_uncontrolled,
        "label_gain": label_controlled - label_uncontrolled,
        "superposition_fidelity_controlled": superposition_controlled,
        "superposition_fidelity_uncontrolled": superposition_uncontrolled,
        "superposition_gain": (
            superposition_controlled - superposition_uncontrolled
        ),
        "logical_coherence_controlled": coherence_controlled,
        "logical_coherence_uncontrolled": coherence_uncontrolled,
        "logical_coherence_gain": coherence_controlled - coherence_uncontrolled,
        "label_break_even": int(label_controlled > label_uncontrolled),
        "joint_break_even": int(
            label_controlled > label_uncontrolled
            and coherence_controlled > coherence_uncontrolled + 1e-10
        ),
    }


def plot_grid(
    fidelities: NDArray[np.float64],
    latencies: NDArray[np.float64],
    rows: list[dict[str, float | int]],
    assumptions: Assumptions,
) -> None:
    label_gain = np.asarray([row["label_gain"] for row in rows], dtype=float)
    label_gain = label_gain.reshape(len(latencies), len(fidelities))
    coherence_gain = np.asarray(
        [row["logical_coherence_gain"] for row in rows], dtype=float
    ).reshape(len(latencies), len(fidelities))

    figure, axes = plt.subplots(
        1, 2, figsize=(11.5, 4.6), constrained_layout=True, sharex=True, sharey=True
    )
    extent = [fidelities[0], fidelities[-1], latencies[0], latencies[-1]]
    fields = (
        (label_gain, "Individual-memory fidelity gain"),
        (coherence_gain, "Inter-memory coherence gain"),
    )
    for axis, (field, title) in zip(axes, fields):
        scale = max(0.02, float(np.max(np.abs(field))))
        image = axis.imshow(
            field,
            origin="lower",
            extent=extent,
            aspect="auto",
            cmap="RdBu_r",
            vmin=-scale,
            vmax=scale,
        )
        if float(field.min()) <= 0.0 <= float(field.max()):
            axis.contour(
                fidelities,
                latencies,
                field,
                levels=[0.0],
                colors="black",
                linewidths=1.2,
            )
        elif float(field.min()) > 0.0:
            axis.text(
                0.805,
                1.90,
                "label break-even across displayed grid",
                fontsize=8.5,
                color="black",
                bbox={"facecolor": "white", "alpha": 0.75, "edgecolor": "none"},
            )
        else:
            axis.text(
                0.805,
                1.90,
                "no coherence break-even in displayed grid",
                fontsize=8.5,
                color="black",
                bbox={"facecolor": "white", "alpha": 0.75, "edgecolor": "none"},
            )
        axis.scatter(
            [0.90, 0.90],
            [0.50, 1.00],
            marker="x",
            s=65,
            linewidths=2,
            color="black",
        )
        axis.annotate(
            "cross-paper\nstress points",
            xy=(0.90, 1.00),
            xytext=(0.925, 1.12),
            fontsize=8,
            arrowprops={"arrowstyle": "->", "linewidth": 0.8},
        )
        axis.set(
            title=title,
            xlabel="Effective weight-four parity fidelity",
            ylabel="Post-measurement latency (microseconds)",
        )
        figure.colorbar(image, ax=axis, label="controlled minus uncontrolled")
    figure.suptitle(
        "Phenomenological five-transmon break-even map\n"
        + rf"$T={assumptions.total_storage_time_us:g}\,\mu s$, "
        + rf"$T_\phi={assumptions.single_qubit_tphi_us:g}\,\mu s$, "
        + rf"$p_{{\rm depol}}={assumptions.per_cycle_data_depolarization:g}$ per cycle"
    )
    figure.savefig(FIGURES / "break_even_map.png", dpi=220)
    plt.close(figure)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--total-time-us", type=float, default=20.0)
    parser.add_argument("--tphi-us", type=float, default=40.0)
    parser.add_argument("--map-time-us", type=float, default=0.436)
    parser.add_argument("--readout-time-us", type=float, default=0.140)
    parser.add_argument("--cycle-depolarization", type=float, default=0.002)
    parser.add_argument("--correction-error", type=float, default=0.0005)
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    assumptions = Assumptions(
        total_storage_time_us=args.total_time_us,
        single_qubit_tphi_us=args.tphi_us,
        parity_map_time_us=args.map_time_us,
        readout_time_us=args.readout_time_us,
        per_cycle_data_depolarization=args.cycle_depolarization,
        correction_error=args.correction_error,
    )
    DATA.mkdir(parents=True, exist_ok=True)
    FIGURES.mkdir(parents=True, exist_ok=True)

    fidelities = np.linspace(0.80, 1.00, 41)
    latencies = np.linspace(0.00, 2.00, 41)
    rows = [
        evaluate_point(float(fidelity_value), float(latency), assumptions)
        for latency in latencies
        for fidelity_value in fidelities
    ]

    csv_path = DATA / "break_even_grid.csv"
    with csv_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    plot_grid(fidelities, latencies, rows, assumptions)

    for fidelity_value, latency in ((0.90, 0.50), (0.90, 1.00), (0.95, 0.50)):
        result = evaluate_point(fidelity_value, latency, assumptions)
        print(
            f"Fp={fidelity_value:.2f}, latency={latency:.2f} us: "
            f"label gain={result['label_gain']:+.4f}, "
            f"coherence gain={result['logical_coherence_gain']:+.4f}, "
            f"cycles={result['cycle_count']}"
        )


if __name__ == "__main__":
    main()
