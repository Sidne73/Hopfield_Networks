"""Reproduce every primary four-qubit reviewer diagnostic and figure."""

from __future__ import annotations

import csv
import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from diagnostics import (
    DEFAULT_SETTINGS,
    LOGICAL_PAULI_LABELS,
    READOUT_TIME,
    control_ablations,
    exhaustive_basin,
    full_process_bundle,
    isolated_dephasing_validation,
    label_mutual_information,
    liouvillian_spectrum,
    one_cycle_validation,
    phase_resolved_diagnostics,
    propagation_crosscheck,
)


HERE = Path(__file__).resolve().parent
DATA = HERE / "data"
FIGURES = HERE / "figures"
COLORS = {"input": "#777777", "passive": "#D55E00", "controlled": "#0072B2"}


def write_csv(path: Path, rows: list[dict]) -> None:
    if not rows:
        return
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def confusion_gain_table(bundle: dict) -> list[dict]:
    rows = []
    confusion = bundle["confusion"]
    for radius in range(5):
        for condition in ("input", "passive", "controlled"):
            matrix = np.asarray(confusion[condition][str(radius)], dtype=float)
            rows.append(
                {
                    "radius": radius,
                    "condition": condition,
                    "Q_A_given_A": matrix[0, 0],
                    "Q_B_given_A": matrix[0, 1],
                    "Q_out_given_A": matrix[0, 2],
                    "Q_A_given_B": matrix[1, 0],
                    "Q_B_given_B": matrix[1, 1],
                    "Q_out_given_B": matrix[1, 2],
                    "label_mutual_information_bits": label_mutual_information(matrix),
                }
            )
        passive = np.asarray(confusion["passive"][str(radius)], dtype=float)
        controlled = np.asarray(confusion["controlled"][str(radius)], dtype=float)
        target_gain = 0.5 * ((controlled[0, 0] - passive[0, 0]) + (controlled[1, 1] - passive[1, 1]))
        wrong_reduction = -0.5 * ((controlled[0, 1] - passive[0, 1]) + (controlled[1, 0] - passive[1, 0]))
        leakage_reduction = -0.5 * ((controlled[0, 2] - passive[0, 2]) + (controlled[1, 2] - passive[1, 2]))
        rows.append(
            {
                "radius": radius,
                "condition": "controlled_minus_passive_decomposition",
                "Q_A_given_A": target_gain,
                "Q_B_given_A": wrong_reduction,
                "Q_out_given_A": leakage_reduction,
                "Q_A_given_B": "",
                "Q_B_given_B": "",
                "Q_out_given_B": "",
                "label_mutual_information_bits": "",
            }
        )
    return rows


def plot_basin(summaries: list[dict], criterion: dict) -> None:
    figure, axes = plt.subplots(1, 2, figsize=(11.2, 4.25), constrained_layout=True)
    radii = np.arange(5)
    for condition in ("input", "passive", "controlled"):
        selected = [row for row in summaries if row["condition"] == condition]
        axes[0].plot(
            radii,
            [row["mean_target"] for row in selected],
            "o-",
            color=COLORS[condition],
            linewidth=2.1,
            label=condition.replace("_", " ").title(),
        )
        if condition == "controlled":
            axes[0].fill_between(
                radii,
                [row["min_target"] for row in selected],
                [row["mean_target"] for row in selected],
                color=COLORS[condition],
                alpha=0.16,
                label="Controlled minimum-to-mean",
            )
    delta_control = [criterion[str(radius)]["delta_control"] for radius in radii]
    delta_retrieval = [criterion[str(radius)]["delta_retrieval"] for radius in radii]
    axes[1].bar(radii - 0.18, delta_control, width=0.36, color="#0072B2", label=r"$\Delta_{\rm control}$")
    axes[1].bar(radii + 0.18, delta_retrieval, width=0.36, color="#E69F00", label=r"$\Delta_{\rm retrieval}$")
    axes[1].axhline(0.0, color="black", linewidth=0.9)
    axes[0].set(ylabel="Mean target population", ylim=(0, 1.02))
    axes[1].set(ylabel="Population difference")
    for axis in axes:
        axis.set(xlabel="Exact number of physical $X$ errors", xticks=radii)
        axis.grid(alpha=0.22, axis="y")
        axis.legend(fontsize=9)
    axes[0].set_title(rf"All exact cues at standardized $t\Gamma_{{\rm ret}}={READOUT_TIME:g}$")
    axes[1].set_title("Control gain and genuine retrieval gain")
    figure.savefig(FIGURES / "exact_basin_and_gains.png", dpi=230)
    plt.close(figure)


def plot_confusion(bundle: dict, radius: int = 1) -> None:
    figure, axes = plt.subplots(1, 3, figsize=(10.9, 3.55), constrained_layout=True)
    for axis, condition in zip(axes, ("input", "passive", "controlled")):
        matrix = np.asarray(bundle["confusion"][condition][str(radius)])
        image = axis.imshow(matrix, vmin=0, vmax=1, cmap="Blues", aspect="auto")
        axis.set(
            title=condition.replace("_", " ").title(),
            xticks=range(3),
            xticklabels=["decode A", "decode B", "outside"],
            yticks=range(2),
            yticklabels=["target A", "target B"],
        )
        for row in range(2):
            for column in range(3):
                value = matrix[row, column]
                axis.text(column, row, f"{value:.3f}", ha="center", va="center", color="white" if value > 0.52 else "black")
    figure.colorbar(image, ax=axes, shrink=0.8, label="Mean output probability")
    figure.suptitle(rf"Full decoder matrices for all radius-{radius} cues")
    figure.savefig(FIGURES / f"confusion_radius_{radius}.png", dpi=230)
    plt.close(figure)


def plot_process(process: dict) -> None:
    figure, axes = plt.subplots(1, 2, figsize=(9.5, 4.1), constrained_layout=True)
    for axis, condition in zip(axes, ("passive", "controlled")):
        ptm = np.asarray(process[condition]["pauli_transfer_matrix"])
        image = axis.imshow(ptm, vmin=-1, vmax=1, cmap="RdBu_r")
        axis.set(
            title=(condition.title() + "\n" + rf"$F_e={process[condition]['entanglement_fidelity']:.3f}$, leakage $={process[condition]['leakage_bell_average']:.3f}$"),
            xticks=range(4),
            xticklabels=LOGICAL_PAULI_LABELS,
            yticks=range(4),
            yticklabels=LOGICAL_PAULI_LABELS,
            xlabel="Input logical Pauli",
            ylabel="Output code-block Pauli",
        )
        for row in range(4):
            for column in range(4):
                value = ptm[row, column]
                axis.text(column, row, f"{value:.2f}", ha="center", va="center", fontsize=9)
    figure.colorbar(image, ax=axes, shrink=0.82, label="Subnormalized PTM element")
    figure.suptitle(r"Encoded process at $t\Gamma_{\rm ret}=8$: label protection is not coherence protection")
    figure.savefig(FIGURES / "encoded_process_ptm.png", dpi=230)
    plt.close(figure)


def plot_phase(boundary: list[dict], random_rows: list[dict]) -> None:
    times = [row["time"] for row in boundary]
    figure, axes = plt.subplots(1, 2, figsize=(11.0, 4.2), constrained_layout=True)
    axes[0].plot(times, [row["fidelity_pre"] for row in boundary], "o-", markersize=3, color="#D55E00", label="Immediately before correction")
    axes[0].plot(times, [row["fidelity_post"] for row in boundary], "o-", markersize=3, color="#0072B2", label="Immediately after correction")
    axes[0].plot(times, [row["fidelity_cycle_average"] for row in boundary], "-", color="#009E73", label="Cycle average")
    axes[0].set(xlabel=r"Boundary time $t\Gamma_{\rm ret}$", ylabel="Memory-A retention fidelity", ylim=(0, 1.02))
    axes[0].legend(fontsize=8)
    axes[0].grid(alpha=0.22)
    phases = np.asarray([row["phase"] for row in random_rows])
    fidelities = np.asarray([row["fidelity"] for row in random_rows])
    axes[1].scatter(phases, fidelities, s=17, alpha=0.62, color="#6A3D9A", label="Random observation phase")
    axes[1].axhline(fidelities.mean(), color="black", linestyle="--", label=f"Mean = {fidelities.mean():.3f}")
    axes[1].set(xlabel=r"Phase within final feedback cycle $\delta t\Gamma_{\rm ret}$", ylabel="Retention fidelity", ylim=(0, 1.02))
    axes[1].legend(fontsize=8)
    axes[1].grid(alpha=0.22)
    figure.suptitle("Synchronization bias: report pre-, post-, averaged, and random-phase readouts")
    figure.savefig(FIGURES / "phase_resolved_readout.png", dpi=230)
    plt.close(figure)


def plot_ablations(rows: list[dict]) -> None:
    selected = [row for row in rows if row["probe"] == "retention_A"]
    conditions = [row["condition"] for row in selected]
    target = np.asarray([row["target_fidelity"] for row in selected], dtype=float)
    wrong = np.asarray([row["wrong_label"] for row in selected], dtype=float)
    leakage = np.asarray([row["leakage"] for row in selected], dtype=float)
    figure, axis = plt.subplots(figsize=(8.0, 4.5), constrained_layout=True)
    x = np.arange(len(conditions))
    axis.bar(x, target, color="#0072B2", label="Target A")
    axis.bar(x, wrong, bottom=target, color="#E69F00", label="Wrong label B")
    axis.bar(x, leakage, bottom=target + wrong, color="#999999", label="Outside code")
    axis.set(
        title=r"Syndrome information—not measurement alone or a matched sham—produces the gain",
        ylabel=r"Population at $t\Gamma_{\rm ret}=8$",
        xticks=x,
        xticklabels=[item.replace("_", "\n") for item in conditions],
        ylim=(0, 1.02),
    )
    axis.legend(ncols=3, fontsize=9)
    axis.grid(alpha=0.2, axis="y")
    figure.savefig(FIGURES / "control_ablations.png", dpi=230)
    plt.close(figure)


def plot_spectrum(full_rows: list[dict], retrieval_rows: list[dict]) -> None:
    figure, axes = plt.subplots(1, 2, figsize=(11.0, 4.35), constrained_layout=True)
    for axis, rows, title in zip(
        axes,
        (retrieval_rows, full_rows),
        (r"Retrieval-only $\mathcal{L}_{\rm ret}$", r"Full noisy $\mathcal{L}_{\rm ret}+\mathcal{L}_\phi$"),
    ):
        real = np.asarray([row["real"] for row in rows])
        imag = np.asarray([row["imag"] for row in rows])
        size = 35 + 350 * np.asarray([row["label_contrast_mode_contribution_abs"] for row in rows])
        axis.scatter(real, imag, s=size, color="#0072B2", alpha=0.75)
        axis.axvline(0.0, color="black", linewidth=0.8)
        axis.set(title=title, xlabel=r"$\operatorname{Re}\lambda/\Gamma_{\rm ret}$", ylabel=r"$\operatorname{Im}\lambda/\Gamma_{\rm ret}$")
        axis.grid(alpha=0.22)
    figure.suptitle("Leading Liouvillian modes; marker area tracks label-contrast contribution")
    figure.savefig(FIGURES / "liouvillian_leading_spectrum.png", dpi=230)
    plt.close(figure)


def main() -> None:
    DATA.mkdir(parents=True, exist_ok=True)
    FIGURES.mkdir(parents=True, exist_ok=True)

    basin_rows, basin_summary, basin_bundle = exhaustive_basin(DEFAULT_SETTINGS)
    q_rows = confusion_gain_table(basin_bundle)
    process = full_process_bundle()
    boundary, random_phase, phase_summary = phase_resolved_diagnostics()
    ablation_rows, ablation_summary = control_ablations()
    spectrum_rows, spectrum_summary = liouvillian_spectrum(dephasing=True)
    retrieval_spectrum_rows, retrieval_spectrum_summary = liouvillian_spectrum(dephasing=False)
    validation = {
        "isolated_dephasing": isolated_dephasing_validation(),
        "independent_propagation": propagation_crosscheck(),
        "one_cycle_choi": one_cycle_validation(),
    }

    write_csv(DATA / "basin_exhaustive.csv", basin_rows)
    write_csv(DATA / "basin_by_exact_radius.csv", basin_summary)
    write_csv(DATA / "confusion_and_gain_decomposition.csv", q_rows)
    write_csv(DATA / "phase_resolved_boundaries.csv", boundary)
    write_csv(DATA / "random_phase_final_cycle.csv", random_phase)
    write_csv(DATA / "control_ablations.csv", ablation_rows)
    write_csv(DATA / "liouvillian_leading_spectrum.csv", spectrum_rows)
    write_csv(DATA / "liouvillian_retrieval_only_spectrum.csv", retrieval_spectrum_rows)
    for condition in ("passive", "controlled"):
        ptm_rows = []
        matrix = process[condition]["pauli_transfer_matrix"]
        for output_index, output_label in enumerate(LOGICAL_PAULI_LABELS):
            for input_index, input_label in enumerate(LOGICAL_PAULI_LABELS):
                ptm_rows.append({"output_pauli": output_label, "input_pauli": input_label, "value": matrix[output_index][input_index]})
        write_csv(DATA / f"ptm_{condition}.csv", ptm_rows)

    summary = {
        "standardized_readout": {
            "time_t_Gamma_ret": READOUT_TIME,
            "rule": "fixed post-hoc early readout across exhaustive enumeration; not optimized per cue or condition and not claimed as outcome-blind preregistration",
        },
        "basin": basin_bundle,
        "encoded_process": process,
        "phase_resolved": phase_summary,
        "control_ablations": ablation_summary,
        "liouvillian_spectrum": spectrum_summary,
        "liouvillian_retrieval_only_spectrum": retrieval_spectrum_summary,
        "validation": validation,
    }
    with (DATA / "summary.json").open("w", encoding="utf-8") as handle:
        json.dump(summary, handle, indent=2)

    plot_basin(basin_summary, basin_bundle["criterion"])
    plot_confusion(basin_bundle, radius=1)
    plot_process(process)
    plot_phase(boundary, random_phase)
    plot_ablations(ablation_rows)
    plot_spectrum(spectrum_rows, retrieval_spectrum_rows)
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
