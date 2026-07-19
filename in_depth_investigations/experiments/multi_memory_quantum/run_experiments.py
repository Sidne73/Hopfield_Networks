"""Generate all data, publication-style figures, and summary tables."""

from __future__ import annotations

import csv
import json
from dataclasses import asdict, replace
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from multi_memory_quantum import (
    MEMORIES,
    MEMORY_LABELS,
    MEMORY_PATTERNS,
    MEMORY_PROJECTOR,
    Settings,
    bit_flip_corruption,
    fidelity,
    gibbs_state,
    logical_coherence,
    memory_hamiltonian,
    memory_populations,
    memory_superposition,
    physicality_errors,
    projector,
    run_three_conditions,
    simulate_feedback,
    simulate_uncontrolled,
    time_average,
)


HERE = Path(__file__).resolve().parent
FIGURES = HERE / "figures"
DATA = HERE / "data"
CONDITION_LABELS = {
    "ideal": "No phase dephasing",
    "noisy_uncontrolled": "Dephasing, no feedback",
    "noisy_controlled": "Dephasing + parity feedback",
}
COLORS = {
    "ideal": "#009E73",
    "noisy_uncontrolled": "0.38",
    "noisy_controlled": "#0072B2",
}


def save_trajectory_csv(path: Path, trajectories, observable) -> None:
    keys = tuple(trajectories)
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["time"] + list(keys))
        for row_index, time in enumerate(trajectories[keys[0]].times):
            writer.writerow(
                [f"{time:.10g}"]
                + [f"{observable(trajectories[key].states)[row_index]:.12g}" for key in keys]
            )


def main() -> None:
    FIGURES.mkdir(parents=True, exist_ok=True)
    DATA.mkdir(parents=True, exist_ok=True)
    settings = Settings()
    summary: dict[str, object] = {"settings": asdict(settings)}

    # Retention starts exactly inside each stored cat state.
    retention = {}
    recall = {}
    for label, ket in zip(MEMORY_LABELS, MEMORIES):
        retention[label] = run_three_conditions(projector(ket), settings)
        corrupted = bit_flip_corruption(
            projector(ket), settings.bit_flip_probability
        )
        recall[label] = run_three_conditions(corrupted, settings)

    # One figure shows that the same protocol is symmetric between memories.
    figure, axes = plt.subplots(1, 2, figsize=(11.0, 4.25), sharey=True, constrained_layout=True)
    for axis, label, pattern, ket in zip(axes, MEMORY_LABELS, MEMORY_PATTERNS, MEMORIES):
        for condition, trajectory in retention[label].items():
            axis.plot(
                trajectory.times,
                fidelity(trajectory.states, ket),
                color=COLORS[condition],
                linewidth=2.1,
                label=CONDITION_LABELS[condition],
            )
        axis.set(
            title=rf"Memory {label}" + "\n" + rf"$(|{pattern}\rangle+|{''.join('1' if x == '0' else '0' for x in pattern)}\rangle)/\sqrt{{2}}$",
            xlabel=r"Time $t\gamma$",
            xlim=(0, settings.total_time),
            ylim=(0, 1.01),
        )
        axis.grid(alpha=0.22)
    axes[0].set_ylabel(r"Retention fidelity $F_\mu(t)$")
    axes[1].legend(loc="lower left", fontsize=9)
    figure.savefig(FIGURES / "two-memory-retention.png", dpi=220)
    plt.close(figure)

    # Recall from an independent physical bit-flip channel.
    figure, axes = plt.subplots(1, 2, figsize=(11.0, 4.25), sharey=True, constrained_layout=True)
    for axis, label, ket in zip(axes, MEMORY_LABELS, MEMORIES):
        for condition, trajectory in recall[label].items():
            axis.plot(
                trajectory.times,
                fidelity(trajectory.states, ket),
                color=COLORS[condition],
                linewidth=2.1,
                label=CONDITION_LABELS[condition],
            )
        axis.set(
            title=rf"Memory {label}, bit-flip probability $p_X={settings.bit_flip_probability:g}$",
            xlabel=r"Time $t\gamma$",
            xlim=(0, settings.total_time),
            ylim=(0, 1.01),
        )
        axis.grid(alpha=0.22)
    axes[0].set_ylabel(r"Recall fidelity $F_\mu(t)$")
    axes[1].legend(loc="lower left", fontsize=9)
    figure.savefig(FIGURES / "two-memory-recall.png", dpi=220)
    plt.close(figure)

    # Logical coherence is a stricter test than storing either classical label.
    superposition = memory_superposition()
    coherence_runs = run_three_conditions(projector(superposition), settings)
    figure, axes = plt.subplots(1, 2, figsize=(11.0, 4.25), constrained_layout=True)
    for condition, trajectory in coherence_runs.items():
        axes[0].plot(
            trajectory.times,
            logical_coherence(trajectory.states),
            color=COLORS[condition],
            linewidth=2.1,
            label=CONDITION_LABELS[condition],
        )
        axes[1].plot(
            trajectory.times,
            fidelity(trajectory.states, superposition),
            color=COLORS[condition],
            linewidth=2.1,
            label=CONDITION_LABELS[condition],
        )
    axes[0].set(title="Coherence magnitude", ylabel=r"$C_{AB}=2|\langle C_A|\rho|C_B\rangle|$")
    axes[1].set(title="Logical-superposition fidelity", ylabel=r"$F_{+_L}$")
    for axis in axes:
        axis.set(xlabel=r"Time $t\gamma$", xlim=(0, settings.total_time), ylim=(0, 1.01))
        axis.grid(alpha=0.22)
    axes[1].legend(loc="upper right", fontsize=9)
    figure.savefig(FIGURES / "inter-memory-coherence.png", dpi=220)
    plt.close(figure)

    # The engineered bath cools into the two-dimensional memory manifold but
    # does not conserve its label.  A long-time run makes this slow mixing
    # visible and distinguishes it from fast stabilizer recovery.
    long_settings = replace(
        settings, total_time=1500.0, cycle_time=5.0, points_per_cycle=1
    )
    label_mixing = simulate_uncontrolled(
        projector(MEMORIES[0]), long_settings, dephasing=False
    )
    mixing_populations = memory_populations(label_mixing.states)
    label_contrast = mixing_populations[:, 0] - mixing_populations[:, 1]
    fit_mask = (label_mixing.times >= 50.0) & (label_contrast > 0.05)
    mixing_rate = float(
        -np.polyfit(
            label_mixing.times[fit_mask], np.log(label_contrast[fit_mask]), 1
        )[0]
    )
    figure, axis = plt.subplots(figsize=(6.9, 4.45), constrained_layout=True)
    axis.plot(label_mixing.times, mixing_populations[:, 0], color="#0072B2", linewidth=2.1, label=r"Correct label $C_A$")
    axis.plot(label_mixing.times, mixing_populations[:, 1], color="#D55E00", linewidth=2.1, label=r"Wrong label $C_B$")
    axis.plot(label_mixing.times, mixing_populations[:, :2].sum(axis=1), color="#009E73", linewidth=2.1, linestyle="--", label="Total memory-manifold population")
    axis.axhline(0.5 * float(np.real(np.trace(MEMORY_PROJECTOR @ gibbs_state(memory_hamiltonian(settings.ising_scale, settings.coherence_strength), settings.beta)))), color="0.5", linewidth=1.0, linestyle=":")
    axis.set(
        title="The common thermal bath slowly mixes memory labels",
        xlabel=r"Time $t\gamma$",
        ylabel="Population",
        xlim=(0, long_settings.total_time),
        ylim=(0, 1.01),
    )
    axis.grid(alpha=0.22)
    axis.legend(fontsize=9)
    figure.savefig(FIGURES / "bath-induced-label-mixing.png", dpi=220)
    plt.close(figure)
    with (DATA / "bath_induced_label_mixing.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["time", "correct_memory_A", "wrong_memory_B", "outside_memory_manifold", "label_contrast"])
        for time, populations, contrast in zip(label_mixing.times, mixing_populations, label_contrast):
            writer.writerow([time, *populations, contrast])

    # Confusion matrices: target population, wrong-memory population, leakage.
    matrices = {}
    for condition in CONDITION_LABELS:
        matrix = np.zeros((2, 3))
        for row, label in enumerate(MEMORY_LABELS):
            matrix[row] = memory_populations(recall[label][condition].states)[-1]
        matrices[condition] = matrix
    figure, axes = plt.subplots(1, 3, figsize=(11.2, 3.55), constrained_layout=True)
    for axis, condition in zip(axes, CONDITION_LABELS):
        image = axis.imshow(matrices[condition], vmin=0, vmax=1, cmap="Blues", aspect="auto")
        axis.set(
            title=CONDITION_LABELS[condition].replace(", ", "\n"),
            xticks=range(3),
            xticklabels=[r"$C_A$", r"$C_B$", "outside"],
            yticks=range(2),
            yticklabels=[r"input $C_A$", r"input $C_B$"],
        )
        for row in range(2):
            for column in range(3):
                value = matrices[condition][row, column]
                axis.text(column, row, f"{value:.3f}", ha="center", va="center", color="white" if value > 0.52 else "black")
    figure.colorbar(image, ax=axes, shrink=0.82, label=rf"Population at $t\gamma={settings.total_time:g}$")
    figure.savefig(FIGURES / "recall-confusion-matrices.png", dpi=220)
    plt.close(figure)

    # Basin proxy: vary independent bit-flip probability and retain the best
    # fidelity reached during the fixed observation window.
    probabilities = np.linspace(0.0, 0.5, 11)
    basin_rows = []
    basin_curves = {condition: [] for condition in CONDITION_LABELS}
    for probability in probabilities:
        condition_values = {condition: [] for condition in CONDITION_LABELS}
        for ket in MEMORIES:
            corrupted = bit_flip_corruption(projector(ket), float(probability))
            runs = run_three_conditions(corrupted, settings)
            for condition, trajectory in runs.items():
                values = fidelity(trajectory.states, ket)
                condition_values[condition].append(float(values.max()))
        for condition in CONDITION_LABELS:
            mean_best = float(np.mean(condition_values[condition]))
            basin_curves[condition].append(mean_best)
            basin_rows.append((probability, condition, mean_best))
    figure, axis = plt.subplots(figsize=(6.7, 4.45), constrained_layout=True)
    for condition in CONDITION_LABELS:
        axis.plot(probabilities, basin_curves[condition], marker="o", linewidth=2.0, color=COLORS[condition], label=CONDITION_LABELS[condition])
    axis.set(
        title="Finite-time recall basin proxy",
        xlabel=r"Independent bit-flip probability $p_X$",
        ylabel=r"Best mean target fidelity over $0\leq t\gamma\leq8$",
        xlim=(0, 0.5),
        ylim=(0, 1.01),
    )
    axis.grid(alpha=0.22)
    axis.legend(fontsize=9)
    figure.savefig(FIGURES / "recall-basin-sweep.png", dpi=220)
    plt.close(figure)

    # Feedback-frequency sweep reveals the classical/coherent trade-off.
    cycle_times = np.asarray([0.0625, 0.125, 0.25, 0.5, 1.0])
    frequency_rows = []
    mean_retention = []
    coherence_final = []
    for cycle_time in cycle_times:
        sweep_settings = replace(settings, cycle_time=float(cycle_time), points_per_cycle=1)
        final_fidelities = []
        for ket in MEMORIES:
            trajectory = simulate_feedback(projector(ket), sweep_settings)
            final_fidelities.append(float(fidelity(trajectory.states, ket)[-1]))
        superposition_trajectory = simulate_feedback(projector(superposition), sweep_settings)
        coherence_value = float(logical_coherence(superposition_trajectory.states)[-1])
        mean_value = float(np.mean(final_fidelities))
        mean_retention.append(mean_value)
        coherence_final.append(coherence_value)
        frequency_rows.append((cycle_time, mean_value, coherence_value))
    figure, axis = plt.subplots(figsize=(6.7, 4.45), constrained_layout=True)
    axis.semilogx(cycle_times, mean_retention, "o-", color="#0072B2", linewidth=2.0, label="Mean individual-memory fidelity")
    axis.semilogx(cycle_times, coherence_final, "s-", color="#D55E00", linewidth=2.0, label="Inter-memory coherence")
    axis.set(
        title="Feedback cadence exposes a protection trade-off",
        xlabel=r"Parity-feedback cycle $\tau_{\rm fb}\gamma$",
        ylabel=rf"Final metric at $t\gamma={settings.total_time:g}$",
        ylim=(0, 1.01),
    )
    axis.grid(alpha=0.22, which="both")
    axis.legend(fontsize=9)
    figure.savefig(FIGURES / "feedback-cadence-tradeoff.png", dpi=220)
    plt.close(figure)

    # Numerical summaries and raw trajectories.
    retention_summary = {}
    recall_summary = {}
    for label, ket in zip(MEMORY_LABELS, MEMORIES):
        retention_summary[label] = {}
        recall_summary[label] = {}
        for family, runs, destination in (
            ("retention", retention[label], retention_summary[label]),
            ("recall", recall[label], recall_summary[label]),
        ):
            for condition, trajectory in runs.items():
                values = fidelity(trajectory.states, ket)
                populations = memory_populations(trajectory.states)
                destination[condition] = {
                    "initial_fidelity": float(values[0]),
                    "final_fidelity": float(values[-1]),
                    "maximum_fidelity": float(values.max()),
                    "time_of_maximum": float(trajectory.times[np.argmax(values)]),
                    "time_average_fidelity": time_average(trajectory.times, values),
                    "final_wrong_memory_population": float(populations[-1, 1 if label == "A" else 0]),
                    "final_outside_memory_population": float(populations[-1, 2]),
                    "physicality_errors": physicality_errors(trajectory.states),
                }
                save_trajectory_csv(DATA / f"{family}_{label}_{condition}.csv", {condition: trajectory}, lambda states, ket=ket: fidelity(states, ket))

    coherence_summary = {}
    for condition, trajectory in coherence_runs.items():
        coherence_values = logical_coherence(trajectory.states)
        superposition_fidelity = fidelity(trajectory.states, superposition)
        coherence_summary[condition] = {
            "final_logical_coherence": float(coherence_values[-1]),
            "time_average_logical_coherence": time_average(trajectory.times, coherence_values),
            "final_superposition_fidelity": float(superposition_fidelity[-1]),
            "time_average_superposition_fidelity": time_average(trajectory.times, superposition_fidelity),
        }
    save_trajectory_csv(DATA / "logical_coherence.csv", coherence_runs, logical_coherence)

    hamiltonian = memory_hamiltonian(settings.ising_scale, settings.coherence_strength)
    eigenvalues = np.linalg.eigvalsh(hamiltonian)
    gibbs = gibbs_state(hamiltonian, settings.beta)
    summary.update(
        {
            "hamiltonian": {
                "eigenvalues": eigenvalues.tolist(),
                "ground_degeneracy": int(np.count_nonzero(np.isclose(eigenvalues, eigenvalues.min()))),
                "ground_energy": float(eigenvalues.min()),
                "gap": float(np.unique(np.round(eigenvalues, 10))[1] - eigenvalues.min()),
                "gibbs_memory_manifold_population": float(np.real(np.trace(MEMORY_PROJECTOR @ gibbs))),
                "gibbs_per_memory_fidelity": [float(np.real(np.vdot(ket, gibbs @ ket))) for ket in MEMORIES],
            },
            "retention": retention_summary,
            "recall": recall_summary,
            "coherence": coherence_summary,
            "confusion_matrices": {key: value.tolist() for key, value in matrices.items()},
            "feedback_cadence_sweep": [
                {"cycle_time": float(row[0]), "mean_individual_fidelity": float(row[1]), "logical_coherence": float(row[2])}
                for row in frequency_rows
            ],
            "bath_induced_label_mixing": {
                "fitted_contrast_decay_rate": mixing_rate,
                "fitted_contrast_decay_time": 1.0 / mixing_rate,
                "final_time": float(label_mixing.times[-1]),
                "final_correct_memory_population": float(mixing_populations[-1, 0]),
                "final_wrong_memory_population": float(mixing_populations[-1, 1]),
                "final_memory_manifold_population": float(mixing_populations[-1, :2].sum()),
            },
        }
    )
    with (DATA / "summary.json").open("w", encoding="utf-8") as handle:
        json.dump(summary, handle, indent=2)
    with (DATA / "basin_sweep.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["bit_flip_probability", "condition", "mean_best_fidelity"])
        writer.writerows(basin_rows)
    with (DATA / "feedback_cadence_sweep.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["cycle_time", "mean_individual_fidelity", "logical_coherence"])
        writer.writerows(frequency_rows)

    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
