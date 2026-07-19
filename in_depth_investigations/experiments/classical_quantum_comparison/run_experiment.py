"""Generate all data and figures for the matched memory comparison."""

from __future__ import annotations

import csv
import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from model import (
    build_problem,
    classical_generator,
    classical_transition_matrix,
    glauber_rates,
    ideal_parity_feedback_fidelity,
    label_score_matrix,
    liouvillian,
    logical_coherence_factor_after_correction,
    pure_dephasing_fidelity,
    quantum_jump_operators,
    quantum_population_transition_matrix,
    recall_by_radius,
    target_confusion_matrix,
    transverse_hamiltonian,
)


HERE = Path(__file__).resolve().parent
DATA = HERE / "data"
FIGURES = HERE / "figures"


def quantum_transition(problem, rates, time, omega, dephasing_rate):
    hamiltonian = transverse_hamiltonian(problem, omega)
    jumps = quantum_jump_operators(problem, rates, dephasing_rate)
    generator = liouvillian(hamiltonian, jumps)
    return quantum_population_transition_matrix(generator, len(problem.states), time)


def save_recall_csv(records):
    path = DATA / "recall_by_radius.csv"
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=records[0].keys())
        writer.writeheader()
        writer.writerows(records)


def plot_recall(records, best_omega):
    fig, axes = plt.subplots(1, 2, figsize=(11.2, 4.3), sharex=True, sharey=True)
    styles = {
        "Classical Glauber": dict(color="#202020", marker="o", ls="-"),
        "Quantum, no coherent field": dict(color="#377eb8", marker="s", ls="--"),
        f"Quantum, best $\\Omega={best_omega:.2f}$": dict(color="#e41a1c", marker="^", ls="-"),
    }
    for axis, metric, title in zip(
        axes,
        ("label_recall", "exact_recall"),
        ("Decoded memory-label success", "Exact-attractor probability"),
    ):
        for model, style in styles.items():
            subset = [row for row in records if row["model"] == model]
            axis.plot(
                [row["radius"] for row in subset],
                [row[metric] for row in subset],
                label=model,
                **style,
            )
        axis.axvspan(-0.08, 1.08, color="#4daf4a", alpha=0.08, label="uniquely correctable" if metric == "label_recall" else None)
        axis.set_title(title)
        axis.set_xlabel("Exact number of flipped input spins $r$")
        axis.set_ylim(-0.02, 1.02)
        axis.grid(alpha=0.25)
    axes[0].set_ylabel("Mean success probability")
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="lower center", ncol=4, frameon=False)
    fig.suptitle("Matched six-spin recall at equal couplings, temperature, and time")
    fig.tight_layout(rect=(0, 0.12, 1, 0.95))
    fig.savefig(FIGURES / "matched-recall-by-radius.png", dpi=220)
    plt.close(fig)


def plot_control_scan(scan_records):
    fig, axes = plt.subplots(1, 2, figsize=(10.8, 4.2), sharex=True)
    for kappa, color in ((0.0, "#377eb8"), (0.05, "#e41a1c")):
        subset = [row for row in scan_records if row["dephasing_rate"] == kappa]
        label = rf"$\kappa_\phi={kappa:.2f}\gamma$"
        axes[0].plot(
            [row["omega"] for row in subset],
            [row["label_recall_r1"] for row in subset],
            marker="o",
            color=color,
            label=label,
        )
        axes[1].plot(
            [row["omega"] for row in subset],
            [row["label_recall_r2"] for row in subset],
            marker="o",
            color=color,
            label=label,
        )
    for axis, radius in zip(axes, (1, 2)):
        axis.axhline(
            scan_records[0][f"classical_label_r{radius}"],
            color="#202020",
            ls="--",
            label="classical Glauber" if radius == 1 else None,
        )
        axis.set_title(f"Corruption radius $r={radius}$")
        axis.set_xlabel(r"Transverse control $\Omega/\gamma$")
        axis.set_ylabel("Decoded label success")
        axis.grid(alpha=0.25)
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="lower center", ncol=3, frameon=False)
    fig.suptitle("A local coherent field is not a free retrieval advantage")
    fig.tight_layout(rect=(0, 0.13, 1, 0.94))
    fig.savefig(FIGURES / "transverse-control-scan.png", dpi=220)
    plt.close(fig)


def plot_confusions(classical_confusion, quantum_confusion, names, displayed_omega):
    fig, axes = plt.subplots(1, 2, figsize=(9.3, 4.1))
    for axis, matrix, title in zip(
        axes,
        (classical_confusion, quantum_confusion),
        ("Classical Glauber", rf"Quantum, $\Omega={displayed_omega:.2f}\gamma$"),
    ):
        image = axis.imshow(matrix, vmin=0, vmax=1, cmap="viridis")
        for row in range(matrix.shape[0]):
            for column in range(matrix.shape[1]):
                axis.text(column, row, f"{matrix[row, column]:.2f}", ha="center", va="center", color="white" if matrix[row, column] < 0.55 else "black", fontsize=8)
        axis.set_xticks(range(len(names)), names, rotation=35, ha="right")
        axis.set_yticks(range(len(names)), names)
        axis.set_xlabel("Input memory")
        axis.set_ylabel("Decoded output memory")
        axis.set_title(title)
    fig.suptitle("Memory-label confusion from uncorrupted inputs")
    fig.subplots_adjust(left=0.08, right=0.88, bottom=0.2, top=0.83, wspace=0.38)
    color_axis = fig.add_axes((0.91, 0.18, 0.018, 0.65))
    fig.colorbar(image, cax=color_axis, label="Probability")
    fig.savefig(FIGURES / "memory-confusion-matrices.png", dpi=220)
    plt.close(fig)


def plot_coherence(problem, dephasing_rate, cycle_time):
    times = np.linspace(0, 6, 301)
    no_control = pure_dephasing_fidelity(len(problem.states[0]), dephasing_rate, times)
    feedback = ideal_parity_feedback_fidelity(
        len(problem.states[0]), dephasing_rate, times, cycle_time
    )
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.2))
    axes[0].plot(times, no_control, color="#777777", lw=2, label="no feedback")
    axes[0].plot(times, feedback, color="#4daf4a", lw=2, label="perfect parity feedback")
    axes[0].set_xlabel(r"Time $\gamma t$")
    axes[0].set_ylabel("Individual cat-state fidelity")
    axes[0].set_ylim(0.45, 1.02)
    axes[0].set_title("Each stored cat can be restored")
    axes[0].grid(alpha=0.25)
    axes[0].legend(frameon=False)

    signs = [
        logical_coherence_factor_after_correction(problem, 0, site)
        for site in range(problem.targets.shape[1])
    ]
    colors = ["#4daf4a" if sign > 0 else "#e41a1c" for sign in signs]
    axes[1].bar(np.arange(1, 7), signs, color=colors)
    axes[1].axhline(0, color="black", lw=0.8)
    axes[1].set_xticks(np.arange(1, 7))
    axes[1].set_xlabel("Actual phase-error site $i$")
    axes[1].set_ylabel("Logical coherence factor")
    axes[1].set_ylim(-1.2, 1.2)
    axes[1].set_title(r"Fixed $Z_1$ recovery can flip inter-memory phase")
    axes[1].grid(axis="y", alpha=0.25)
    fig.suptitle("Population recall does not certify a quantum associative memory")
    fig.tight_layout(rect=(0, 0, 1, 0.94))
    fig.savefig(FIGURES / "quantum-coherence-stress-test.png", dpi=220)
    plt.close(fig)


def main():
    DATA.mkdir(parents=True, exist_ok=True)
    FIGURES.mkdir(parents=True, exist_ok=True)
    problem = build_problem()
    beta = 3.0
    attempt_rate = 1.0
    retrieval_time = 4.0
    dephasing_rate = 0.05
    rates = glauber_rates(problem, beta, attempt_rate)

    classical_g = classical_generator(problem, rates)
    classical_t = classical_transition_matrix(classical_g, retrieval_time)
    classical_recall = recall_by_radius(problem, classical_t)

    omega_values = (0.0, 0.05, 0.10, 0.20, 0.35, 0.50)
    scan_records = []
    quantum_results = {}
    for kappa in (0.0, dephasing_rate):
        for omega in omega_values:
            transition = quantum_transition(
                problem, rates, retrieval_time, omega, kappa
            )
            recall = recall_by_radius(problem, transition)
            quantum_results[(kappa, omega)] = (transition, recall)
            scan_records.append(
                {
                    "omega": omega,
                    "dephasing_rate": kappa,
                    "label_recall_r1": float(recall["label"][1]),
                    "label_recall_r2": float(recall["label"][2]),
                    "exact_recall_r1": float(recall["exact"][1]),
                    "classical_label_r1": float(classical_recall["label"][1]),
                    "classical_label_r2": float(classical_recall["label"][2]),
                }
            )

    # Select a single deployable field by the primary metric: mean label recall
    # over the uniquely correctable radii r=0 and r=1, under dephasing.  Zero is
    # included, so the optimized control family cannot underperform by design.
    best_omega = max(
        omega_values,
        key=lambda omega: float(
            np.mean(quantum_results[(dephasing_rate, omega)][1]["label"][:2])
        ),
    )
    quantum_zero_t, quantum_zero_recall = quantum_results[(dephasing_rate, 0.0)]
    quantum_best_t, quantum_best_recall = quantum_results[(dephasing_rate, best_omega)]

    records = []
    model_results = (
        ("Classical Glauber", classical_recall),
        ("Quantum, no coherent field", quantum_zero_recall),
        (f"Quantum, best $\\Omega={best_omega:.2f}$", quantum_best_recall),
    )
    for model_name, recall in model_results:
        for radius in range(problem.targets.shape[1] + 1):
            per_target = recall["label_per_target"][:, radius]
            records.append(
                {
                    "model": model_name,
                    "radius": radius,
                    "cue_count": int(recall["cue_counts"][radius]),
                    "label_recall": float(recall["label"][radius]),
                    "exact_recall": float(recall["exact"][radius]),
                    "min_target_label_recall": float(per_target.min()),
                    "max_target_label_recall": float(per_target.max()),
                    "target_std": float(per_target.std(ddof=0)),
                }
            )
    save_recall_csv(records)
    with (DATA / "transverse_control_scan.csv").open(
        "w", newline="", encoding="utf-8"
    ) as handle:
        writer = csv.DictWriter(handle, fieldnames=scan_records[0].keys())
        writer.writeheader()
        writer.writerows(scan_records)

    target_names = ("A", "B", "-A", "-B")
    classical_confusion = target_confusion_matrix(problem, classical_t)
    # The optimizer selects Omega=0 in this benchmark.  To make the mechanism
    # visible, the confusion figure contrasts the classical channel with a
    # representative nonzero field from the predeclared scan.
    displayed_omega = 0.20
    displayed_transition = quantum_results[(dephasing_rate, displayed_omega)][0]
    quantum_confusion = target_confusion_matrix(problem, displayed_transition)
    np.savetxt(DATA / "classical_confusion.csv", classical_confusion, delimiter=",")
    np.savetxt(DATA / "quantum_confusion.csv", quantum_confusion, delimiter=",")

    zero_population_discrepancy = float(
        np.max(np.abs(classical_t - quantum_results[(0.0, 0.0)][0]))
    )
    summary = {
        "n_spins": 6,
        "n_operational_memories": 4,
        "beta": beta,
        "attempt_rate": attempt_rate,
        "retrieval_time": retrieval_time,
        "dephasing_rate": dephasing_rate,
        "omega_scan": list(omega_values),
        "best_omega": best_omega,
        "classical_label_recall_r0": float(classical_recall["label"][0]),
        "classical_label_recall_r1": float(classical_recall["label"][1]),
        "classical_label_recall_r2": float(classical_recall["label"][2]),
        "quantum_best_label_recall_r0": float(quantum_best_recall["label"][0]),
        "quantum_best_label_recall_r1": float(quantum_best_recall["label"][1]),
        "quantum_best_label_recall_r2": float(quantum_best_recall["label"][2]),
        "classical_uncorrupted_label_mixing": float(
            1.0 - np.mean(np.diag(classical_confusion))
        ),
        "displayed_nonzero_omega": displayed_omega,
        "nonzero_control_uncorrupted_label_mixing": float(
            1.0 - np.mean(np.diag(quantum_confusion))
        ),
        "matched_zero_control_max_population_error": zero_population_discrepancy,
        "minimum_target_distance": int(
            np.min(
                np.where(
                    np.eye(len(problem.targets), dtype=bool),
                    99,
                    np.count_nonzero(
                        problem.targets[:, None, :] != problem.targets[None, :, :],
                        axis=2,
                    ),
                )
            )
        ),
        "correctable_radius": 1,
        "parity_feedback_cycle_time": 0.25,
        "phase_error_sites_preserving_inter_memory_coherence": int(
            sum(
                logical_coherence_factor_after_correction(problem, 0, site) > 0
                for site in range(6)
            )
        ),
    }
    with (DATA / "summary.json").open("w", encoding="utf-8") as handle:
        json.dump(summary, handle, indent=2)

    plot_recall(records, best_omega)
    plot_control_scan(scan_records)
    plot_confusions(
        classical_confusion, quantum_confusion, target_names, displayed_omega
    )
    plot_coherence(problem, dephasing_rate, cycle_time=0.25)
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
