"""Plot correct-label, wrong-label, and leakage probabilities versus system size."""

from __future__ import annotations

import csv
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LogNorm
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
import numpy as np


HERE = Path(__file__).resolve().parent
SOURCE = (
    HERE.parent
    / "generic_two_memory_balanced_unbounded_temperature"
    / "results"
    / "poster_summary.csv"
)
RESULTS = HERE / "results"
FIGURES = HERE / "figures"
N_VALUES = (4, 6, 8, 10, 12)
SEPARATIONS = ("balanced",)
PROTOCOLS = ("baseline", "optimized")
Q_FOCUS = 0.20
COLORS = {
    "correct": "#0072B2",
    "wrong": "#D55E00",
    "leakage": "#7A7A7A",
    "optimized": "#6A3D9A",
    "baseline": "#5B5B5B",
}


def configure_style() -> None:
    plt.rcParams.update(
        {
            "figure.dpi": 140,
            "savefig.dpi": 320,
            "font.family": "serif",
            "font.serif": ["STIXGeneral", "DejaVu Serif"],
            "mathtext.fontset": "stix",
            "font.size": 12.5,
            "axes.titlesize": 14.5,
            "axes.labelsize": 13.5,
            "legend.fontsize": 10.5,
            "xtick.labelsize": 11.0,
            "ytick.labelsize": 11.0,
            "axes.grid": True,
            "grid.alpha": 0.18,
            "grid.linewidth": 0.7,
            "lines.linewidth": 2.4,
            "lines.markersize": 7.0,
            "axes.spines.top": False,
            "axes.spines.right": False,
        }
    )


def read_source() -> list[dict[str, object]]:
    with SOURCE.open(newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    converted: list[dict[str, object]] = []
    for row in rows:
        if row["input_family"] != "independent_q":
            continue
        n_qubits = int(row["n_qubits"])
        distance = int(row["hamming_distance"])
        q_value = float(row["noise_value"])
        initial_correct = (1.0 - q_value) ** n_qubits + q_value**n_qubits
        initial_wrong = (
            q_value**distance * (1.0 - q_value) ** (n_qubits - distance)
            + q_value ** (n_qubits - distance) * (1.0 - q_value) ** distance
        )
        initial_leakage = 1.0 - initial_correct - initial_wrong
        correct = float(row["final_target_fidelity"])
        wrong = float(row["final_competing_fidelity"])
        manifold = float(row["final_memory_manifold_population"])
        leakage = 1.0 - manifold
        converted.append(
            {
                "n_qubits": n_qubits,
                "separation_family": row["separation_family"],
                "hamming_distance": distance,
                "relative_distance": float(row["relative_distance"]),
                "protocol": row["protocol"],
                "input_family": row["input_family"],
                "bit_flip_probability": q_value,
                "memory_cases": int(row["memory_cases"]),
                "initial_Q_correct": initial_correct,
                "initial_Q_wrong": initial_wrong,
                "initial_Q_leakage": initial_leakage,
                "initial_target_consistency_error": abs(
                    initial_correct - float(row["initial_target_fidelity"])
                ),
                "Q_correct": correct,
                "Q_wrong": wrong,
                "Q_leakage": leakage,
                "memory_manifold_population": manifold,
                "manifold_consistency_error": abs(correct + wrong - manifold),
                "partition_sum": correct + wrong + leakage,
            }
        )
    return converted


def stage_rows(rows: list[dict[str, object]]) -> list[dict[str, object]]:
    """Return one long-format initial/baseline/optimized probability table."""

    result: list[dict[str, object]] = []
    optimized_rows = [row for row in rows if row["protocol"] == "optimized"]
    for optimized in optimized_rows:
        common = {
            "n_qubits": optimized["n_qubits"],
            "separation_family": optimized["separation_family"],
            "hamming_distance": optimized["hamming_distance"],
            "relative_distance": optimized["relative_distance"],
            "input_family": optimized["input_family"],
            "bit_flip_probability": optimized["bit_flip_probability"],
            "memory_cases": optimized["memory_cases"],
        }
        result.append(
            {
                **common,
                "stage": "initial",
                "Q_correct": optimized["initial_Q_correct"],
                "Q_wrong": optimized["initial_Q_wrong"],
                "Q_leakage": optimized["initial_Q_leakage"],
            }
        )
        baseline = select(
            rows,
            n_qubits=optimized["n_qubits"],
            separation_family=optimized["separation_family"],
            protocol="baseline",
            bit_flip_probability=optimized["bit_flip_probability"],
        )[0]
        for stage, source in (("baseline_final", baseline), ("optimized_final", optimized)):
            result.append(
                {
                    **common,
                    "stage": stage,
                    "Q_correct": source["Q_correct"],
                    "Q_wrong": source["Q_wrong"],
                    "Q_leakage": source["Q_leakage"],
                }
            )
    return result


def write_csv(path: Path, rows: list[dict[str, object]]) -> None:
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def select(rows: list[dict[str, object]], **filters: object) -> list[dict[str, object]]:
    return [
        row
        for row in rows
        if all(row[key] == value for key, value in filters.items())
    ]


def series(
    rows: list[dict[str, object]],
    metric: str,
    *,
    separation: str,
    protocol: str,
    q_value: float = Q_FOCUS,
) -> np.ndarray:
    selected = select(
        rows,
        separation_family=separation,
        protocol=protocol,
        bit_flip_probability=q_value,
    )
    selected.sort(key=lambda row: int(row["n_qubits"]))
    return np.asarray([float(row[metric]) for row in selected])


def initial_series(
    rows: list[dict[str, object]],
    metric: str,
    *,
    separation: str,
    q_value: float = Q_FOCUS,
) -> np.ndarray:
    selected = select(
        rows,
        separation_family=separation,
        protocol="optimized",
        bit_flip_probability=q_value,
    )
    selected.sort(key=lambda row: int(row["n_qubits"]))
    return np.asarray([float(row[f"initial_{metric}"]) for row in selected])


def save_partition_figure(rows: list[dict[str, object]]) -> None:
    configure_style()
    figure, axes_grid = plt.subplots(
        1, len(SEPARATIONS), figsize=(7.4, 5.4), sharey=True, squeeze=False
    )
    axes = axes_grid[0]
    x = np.arange(len(N_VALUES), dtype=float)
    width = 0.35
    components = (
        ("Q_correct", COLORS["correct"], r"Correct label $Q_{\mu|\mu}$"),
        ("Q_wrong", COLORS["wrong"], r"Wrong label $Q_{\nu\ne\mu|\mu}$"),
        ("Q_leakage", COLORS["leakage"], r"Leakage $Q_{\perp|\mu}$"),
    )
    for axis, separation in zip(axes, SEPARATIONS):
        for protocol, offset in (("baseline", -width / 2), ("optimized", width / 2)):
            bottom = np.zeros(len(N_VALUES))
            for metric, color, _ in components:
                values = np.maximum(
                    series(
                        rows,
                        metric,
                        separation=separation,
                        protocol=protocol,
                    ),
                    0.0,
                )
                bars = axis.bar(
                    x + offset,
                    values,
                    width,
                    bottom=bottom,
                    color=color,
                    alpha=0.62 if protocol == "baseline" else 0.96,
                    edgecolor="white",
                    linewidth=0.7,
                    hatch="///" if protocol == "baseline" else None,
                )
                for bar, value, base in zip(bars, values, bottom):
                    if value >= 0.075:
                        axis.text(
                            bar.get_x() + bar.get_width() / 2,
                            base + value / 2,
                            f"{value:.2f}",
                            ha="center",
                            va="center",
                            fontsize=9.0,
                            color="white" if protocol == "optimized" else "0.18",
                        )
                bottom += values
        axis.set_xticks(x, [str(value) for value in N_VALUES])
        axis.set_xlabel(r"Data qubits $N$")
        axis.set_ylim(0.0, 1.025)
        axis.set_title(
            r"Balanced separation, $d=N/2$"
            if separation == "balanced"
            else r"Low separation, $d\simeq N/4$"
        )
    axes[0].set_ylabel(r"Final-state probability")
    component_handles = [
        Patch(facecolor=color, edgecolor="none", label=label)
        for _, color, label in components
    ]
    protocol_handles = [
        Patch(
            facecolor="0.72",
            edgecolor="white",
            hatch="///",
            label="Baseline",
        ),
        Patch(facecolor="0.35", edgecolor="white", label="Optimized"),
    ]
    figure.legend(
        handles=component_handles + protocol_handles,
        ncol=5,
        loc="lower center",
        frameon=False,
        bbox_to_anchor=(0.5, -0.025),
    )
    figure.suptitle(
        r"Probability decomposition at independent corruption $q=0.20$",
        y=0.995,
    )
    figure.tight_layout(rect=(0.0, 0.09, 1.0, 0.94))
    figure.savefig(FIGURES / "q_partition_vs_n_q020.png", bbox_inches="tight")
    figure.savefig(FIGURES / "q_partition_vs_n_q020.pdf", bbox_inches="tight")
    plt.close(figure)


def save_initial_final_partition_figure(rows: list[dict[str, object]]) -> None:
    configure_style()
    figure, axes_grid = plt.subplots(
        1, len(SEPARATIONS), figsize=(8.2, 5.6), sharey=True, squeeze=False
    )
    axes = axes_grid[0]
    x = np.arange(len(N_VALUES), dtype=float)
    width = 0.245
    components = (
        ("Q_correct", COLORS["correct"], r"Correct label $Q_{\mu|\mu}$"),
        ("Q_wrong", COLORS["wrong"], r"Wrong label $Q_{\nu\ne\mu|\mu}$"),
        ("Q_leakage", COLORS["leakage"], r"Leakage $Q_{\perp|\mu}$"),
    )
    stages = (
        ("initial", -width, "xx", 0.76),
        ("baseline", 0.0, "///", 0.58),
        ("optimized", width, None, 0.98),
    )
    for axis, separation in zip(axes, SEPARATIONS):
        for stage, offset, hatch, alpha in stages:
            bottom = np.zeros(len(N_VALUES))
            for metric, color, _ in components:
                values = (
                    initial_series(rows, metric, separation=separation)
                    if stage == "initial"
                    else series(
                        rows,
                        metric,
                        separation=separation,
                        protocol=stage,
                    )
                )
                values = np.maximum(values, 0.0)
                bars = axis.bar(
                    x + offset,
                    values,
                    width,
                    bottom=bottom,
                    color=color,
                    alpha=alpha,
                    edgecolor="white",
                    linewidth=0.6,
                    hatch=hatch,
                )
                for bar, value, base in zip(bars, values, bottom):
                    if value >= 0.105:
                        axis.text(
                            bar.get_x() + bar.get_width() / 2,
                            base + value / 2,
                            f"{value:.2f}",
                            ha="center",
                            va="center",
                            fontsize=7.8,
                            color="white" if stage == "optimized" else "0.16",
                        )
                bottom += values
        axis.set_xticks(x, [str(value) for value in N_VALUES])
        axis.set_xlabel(r"Data qubits $N$")
        axis.set_ylim(0.0, 1.025)
        axis.set_title(
            r"Balanced separation, $d=N/2$"
            if separation == "balanced"
            else r"Low separation, $d\simeq N/4$"
        )
    axes[0].set_ylabel(r"State probability")
    component_handles = [
        Patch(facecolor=color, edgecolor="none", label=label)
        for _, color, label in components
    ]
    stage_handles = [
        Patch(facecolor="0.68", edgecolor="white", hatch="xx", label="Initial"),
        Patch(
            facecolor="0.68", edgecolor="white", hatch="///", label="Baseline final"
        ),
        Patch(facecolor="0.35", edgecolor="white", label="Optimized final"),
    ]
    figure.legend(
        handles=component_handles + stage_handles,
        ncol=6,
        loc="lower center",
        frameon=False,
        bbox_to_anchor=(0.5, -0.02),
    )
    figure.suptitle(
        r"Initial-to-final probability flow at independent corruption $q=0.20$",
        y=0.995,
    )
    figure.tight_layout(rect=(0.0, 0.09, 1.0, 0.94))
    figure.savefig(
        FIGURES / "q_partition_initial_baseline_optimized_q020.png",
        bbox_inches="tight",
    )
    figure.savefig(
        FIGURES / "q_partition_initial_baseline_optimized_q020.pdf",
        bbox_inches="tight",
    )
    plt.close(figure)


def save_initial_components_figure(rows: list[dict[str, object]]) -> None:
    configure_style()
    figure, axes_grid = plt.subplots(
        1, len(SEPARATIONS), figsize=(7.2, 4.9), sharey=True, squeeze=False
    )
    axes = axes_grid[0]
    components = (
        ("Q_correct", COLORS["correct"], "o", r"Correct $Q_{\mu|\mu}(0)$"),
        ("Q_wrong", COLORS["wrong"], "s", r"Wrong $Q_{\nu\ne\mu|\mu}(0)$"),
        ("Q_leakage", COLORS["leakage"], "D", r"Leakage $Q_{\perp|\mu}(0)$"),
    )
    for axis, separation in zip(axes, SEPARATIONS):
        for metric, color, marker, label in components:
            axis.plot(
                N_VALUES,
                initial_series(rows, metric, separation=separation),
                color=color,
                marker=marker,
                label=label,
            )
        axis.set_xticks(N_VALUES)
        axis.set_xlabel(r"Data qubits $N$")
        axis.set_ylim(0.0, 1.0)
        axis.set_title(
            r"Balanced separation, $d=N/2$"
            if separation == "balanced"
            else r"Low separation, $d\simeq N/4$"
        )
    axes[0].set_ylabel(r"Initial-state probability")
    axes[0].legend(frameon=False, loc="center right")
    figure.suptitle(
        r"Initial corrupted-state decomposition at $q=0.20$",
        y=0.995,
    )
    figure.tight_layout(rect=(0.0, 0.0, 1.0, 0.94))
    figure.savefig(FIGURES / "q_initial_components_vs_n_q020.png", bbox_inches="tight")
    figure.savefig(FIGURES / "q_initial_components_vs_n_q020.pdf", bbox_inches="tight")
    plt.close(figure)


def save_components_figure(rows: list[dict[str, object]]) -> None:
    configure_style()
    figure, axes = plt.subplots(
        2,
        len(SEPARATIONS),
        figsize=(7.2, 8.4),
        sharex="col",
        squeeze=False,
        constrained_layout=False,
    )
    protocol_styles = {
        "baseline": {"linestyle": "--", "alpha": 0.72},
        "optimized": {"linestyle": "-", "alpha": 1.0},
    }
    for column, separation in enumerate(SEPARATIONS):
        for protocol in PROTOCOLS:
            style = protocol_styles[protocol]
            for metric, color, marker in (
                ("Q_correct", COLORS["correct"], "o"),
                ("Q_wrong", COLORS["wrong"], "s"),
            ):
                axes[0, column].plot(
                    N_VALUES,
                    series(
                        rows,
                        metric,
                        separation=separation,
                        protocol=protocol,
                    ),
                    color=color,
                    marker=marker,
                    markerfacecolor=("white" if protocol == "baseline" else color),
                    linestyle=style["linestyle"],
                    alpha=style["alpha"],
                )
            leakage = np.maximum(
                series(
                    rows,
                    "Q_leakage",
                    separation=separation,
                    protocol=protocol,
                ),
                1.0e-16,
            )
            axes[1, column].semilogy(
                N_VALUES,
                leakage,
                color=COLORS[protocol],
                marker="D" if protocol == "optimized" else "^",
                markerfacecolor=(
                    COLORS[protocol] if protocol == "optimized" else "white"
                ),
                linestyle=style["linestyle"],
                label=protocol.capitalize(),
            )
        axes[0, column].set_ylim(0.0, 1.0)
        axes[0, column].set_title(
            r"Balanced separation, $d=N/2$"
            if separation == "balanced"
            else r"Low separation, $d\simeq N/4$"
        )
        axes[1, column].set_xlabel(r"Data qubits $N$")
        axes[1, column].set_xticks(N_VALUES)
        axes[1, column].set_ylim(1.0e-16, 4.0e-1)
        axes[1, column].legend(frameon=False, loc="best")
    axes[0, 0].set_ylabel(r"Label probability")
    axes[1, 0].set_ylabel(r"Leakage $Q_{\perp|\mu}$")
    axes[0, 0].legend(
        handles=[
            Line2D(
                [0],
                [0],
                color=COLORS["correct"],
                marker="o",
                label=r"Correct $Q_{\mu|\mu}$",
            ),
            Line2D(
                [0],
                [0],
                color=COLORS["wrong"],
                marker="s",
                label=r"Wrong $Q_{\nu\ne\mu|\mu}$",
            ),
            Line2D([0], [0], color="0.35", linestyle="--", label="Baseline"),
            Line2D([0], [0], color="0.35", linestyle="-", label="Optimized"),
        ],
        frameon=False,
        ncol=2,
        loc="best",
    )
    figure.suptitle(
        r"Label mixing and leakage at independent corruption $q=0.20$",
        y=0.995,
    )
    figure.tight_layout(rect=(0.0, 0.0, 1.0, 0.95))
    figure.savefig(FIGURES / "q_components_vs_n_q020.png", bbox_inches="tight")
    figure.savefig(FIGURES / "q_components_vs_n_q020.pdf", bbox_inches="tight")
    plt.close(figure)


def save_noise_maps(rows: list[dict[str, object]]) -> None:
    configure_style()
    q_values = sorted(
        {
            float(row["bit_flip_probability"])
            for row in rows
            if row["protocol"] == "optimized"
        }
    )
    figure, axes = plt.subplots(
        len(SEPARATIONS),
        3,
        figsize=(15.0, 4.7),
        squeeze=False,
        constrained_layout=True,
    )
    metrics = (
        ("Q_correct", r"Correct label $Q_{\mu|\mu}$", "YlGn", None),
        ("Q_wrong", r"Wrong label $Q_{\nu\ne\mu|\mu}$", "OrRd", None),
        ("Q_leakage", r"Leakage $Q_{\perp|\mu}$", "magma", "log"),
    )
    for row_index, separation in enumerate(SEPARATIONS):
        for column, (metric, title, color_map, scale) in enumerate(metrics):
            matrix = np.asarray(
                [
                    series(
                        rows,
                        metric,
                        separation=separation,
                        protocol="optimized",
                        q_value=q_value,
                    )
                    for q_value in q_values
                ]
            )
            plot_matrix = np.maximum(matrix, 1.0e-16) if scale == "log" else matrix
            norm = (
                LogNorm(
                    vmin=max(1.0e-16, float(np.min(plot_matrix))),
                    vmax=float(np.max(plot_matrix)),
                )
                if scale == "log"
                else None
            )
            image = axes[row_index, column].imshow(
                plot_matrix,
                aspect="auto",
                origin="lower",
                cmap=color_map,
                vmin=0.0 if scale is None else None,
                vmax=1.0 if scale is None else None,
                norm=norm,
            )
            for q_index in range(len(q_values)):
                for n_index in range(len(N_VALUES)):
                    value = matrix[q_index, n_index]
                    label = f"{value:.2f}" if scale is None else f"{value:.0e}"
                    axes[row_index, column].text(
                        n_index,
                        q_index,
                        label,
                        ha="center",
                        va="center",
                        fontsize=7.4,
                        color=(
                            "black"
                            if (
                                (scale is None and value < 0.62)
                                or (
                                    scale == "log"
                                    and norm is not None
                                    and float(norm(value)) > 0.62
                                )
                            )
                            else "white"
                        ),
                    )
            axes[row_index, column].set_xticks(range(len(N_VALUES)), N_VALUES)
            axes[row_index, column].set_yticks(
                range(len(q_values)), [f"{value:.2f}" for value in q_values]
            )
            axes[row_index, column].set_xlabel(r"Data qubits $N$")
            if column == 0:
                axes[row_index, column].set_ylabel(r"Bit-flip probability $q$")
            if row_index == 0:
                axes[row_index, column].set_title(title)
            colorbar = figure.colorbar(image, ax=axes[row_index, column], shrink=0.88)
            colorbar.set_label("Probability")
    figure.suptitle(
        r"Optimized final-state decomposition across cue noise",
        y=1.06,
    )
    figure.savefig(FIGURES / "q_components_noise_maps.png", bbox_inches="tight")
    figure.savefig(FIGURES / "q_components_noise_maps.pdf", bbox_inches="tight")
    plt.close(figure)


def save_initial_noise_maps(rows: list[dict[str, object]]) -> None:
    configure_style()
    q_values = sorted(
        {
            float(row["bit_flip_probability"])
            for row in rows
            if row["protocol"] == "optimized"
        }
    )
    figure, axes = plt.subplots(
        len(SEPARATIONS),
        3,
        figsize=(15.0, 4.7),
        squeeze=False,
        constrained_layout=True,
    )
    metrics = (
        ("Q_correct", r"Correct label $Q_{\mu|\mu}(0)$", "YlGn"),
        ("Q_wrong", r"Wrong label $Q_{\nu\ne\mu|\mu}(0)$", "OrRd"),
        ("Q_leakage", r"Leakage $Q_{\perp|\mu}(0)$", "Greys"),
    )
    for row_index, separation in enumerate(SEPARATIONS):
        for column, (metric, title, color_map) in enumerate(metrics):
            matrix = np.asarray(
                [
                    initial_series(
                        rows,
                        metric,
                        separation=separation,
                        q_value=q_value,
                    )
                    for q_value in q_values
                ]
            )
            image = axes[row_index, column].imshow(
                matrix,
                aspect="auto",
                origin="lower",
                cmap=color_map,
                vmin=0.0,
                vmax=1.0,
            )
            for q_index in range(len(q_values)):
                for n_index in range(len(N_VALUES)):
                    value = matrix[q_index, n_index]
                    axes[row_index, column].text(
                        n_index,
                        q_index,
                        f"{value:.2f}",
                        ha="center",
                        va="center",
                        fontsize=7.5,
                        color="white" if value > 0.64 else "black",
                    )
            axes[row_index, column].set_xticks(range(len(N_VALUES)), N_VALUES)
            axes[row_index, column].set_yticks(
                range(len(q_values)), [f"{value:.2f}" for value in q_values]
            )
            axes[row_index, column].set_xlabel(r"Data qubits $N$")
            if column == 0:
                axes[row_index, column].set_ylabel(r"Bit-flip probability $q$")
            if row_index == 0:
                axes[row_index, column].set_title(title)
            colorbar = figure.colorbar(image, ax=axes[row_index, column], shrink=0.88)
            colorbar.set_label("Probability")
    figure.suptitle(r"Initial corrupted-state decomposition across cue noise", y=1.06)
    figure.savefig(FIGURES / "q_initial_components_noise_maps.png", bbox_inches="tight")
    figure.savefig(FIGURES / "q_initial_components_noise_maps.pdf", bbox_inches="tight")
    plt.close(figure)


def write_report(rows: list[dict[str, object]], audit: dict[str, object]) -> None:
    def endpoint(
        separation: str,
        metric: str,
        n_qubits: int,
        protocol: str = "optimized",
    ) -> float:
        chosen = select(
            rows,
            separation_family=separation,
            protocol=protocol,
            bit_flip_probability=Q_FOCUS,
            n_qubits=n_qubits,
        )
        return float(chosen[0][metric])

    lines = [
        "# Confusion matrix and leakage versus system size",
        "",
        "## Construction",
        "",
        "For the two orthogonal stored-memory labels, the final target probability is identified with the correct-label term, the probability of the other stored memory is the wrong-label term, and the missing memory-manifold population is leakage:",
        "",
        "$$",
        "Q_{\\mu|\\mu}=F_{\\mathrm{target}},\\qquad Q_{\\nu\\ne\\mu|\\mu}=F_{\\mathrm{competing}},\\qquad Q_{\\perp|\\mu}=1-P_{\\mathcal M}.",
        "$$",
        "",
        "Because there are two memories, there is only one wrong-label contribution. Hence",
        "",
        "$$",
        "Q_{\\mu|\\mu}+Q_{\\nu\\ne\\mu|\\mu}+Q_{\\perp|\\mu}=1.",
        "$$",
        "",
        "The source is the current poster dataset, `generic_two_memory_balanced_unbounded_temperature/results/poster_summary.csv`. It contains only balanced memory pairs with $d_{\\mathrm{eff}}=N/2$. Temperature is constrained to be positive but has no imposed upper bound, while the cat-parity coupling remains bounded. Values are averaged over the two exactly symmetric input labels $\\mu=0,1$.",
        "",
        "## What the baseline means",
        "",
        "The baseline final state is **not** constructed by inserting the final temperature into a Boltzmann distribution. The baseline uses constant controls $T(t)=0.5\\Gamma$ and $K(t)=1.0\\Gamma$ for the full interval $0\\leq t\\leq16/\\Gamma$, starts from the same corrupted cue as the optimized protocol, and numerically integrates the open-system master equation to $t_f$. The transition rates contain the thermal factor $[1+\\exp(\\Delta E/T)]^{-1}$, but the reported final state is a finite-time dynamical state and is not assumed to have reached thermal equilibrium. Because the baseline temperature is constant, there is also no distinct final-temperature quench.",
        "",
        "## Initial corrupted states",
        "",
        "The stored label includes a pattern and its global complement. For independent bit flips with probability $q$ and inter-memory Hamming distance $d$, the initial components are",
        "",
        "$$",
        "Q_{\\mu|\\mu}(0)=(1-q)^N+q^N,",
        "$$",
        "",
        "$$",
        "Q_{\\nu\\ne\\mu|\\mu}(0)=q^d(1-q)^{N-d}+q^{N-d}(1-q)^d,",
        "$$",
        "",
        "$$",
        "Q_{\\perp|\\mu}(0)=1-Q_{\\mu|\\mu}(0)-Q_{\\nu\\ne\\mu|\\mu}(0).",
        "$$",
        "",
        "At fixed per-qubit corruption, the probability of remaining exactly in either two-state cat-memory subspace decreases rapidly with $N$. At $q=0.20$, initial correct-label probability falls from "
        f"{endpoint('balanced', 'initial_Q_correct', 4):.4f} at $N=4$ to "
        f"{endpoint('balanced', 'initial_Q_correct', 12):.4f} at $N=12$; balanced-separation initial leakage rises from "
        f"{endpoint('balanced', 'initial_Q_leakage', 4):.4f} to {endpoint('balanced', 'initial_Q_leakage', 12):.4f}.",
        "",
        "![Initial components](figures/q_initial_components_vs_n_q020.png)",
        "",
        "![Initial noise maps](figures/q_initial_components_noise_maps.png)",
        "",
        "The next figure places the initial state, baseline final state, and optimized final state next to one another. It shows that the optimized dynamics transfers nearly all of the initially leaked population into the two-memory manifold; the remaining error is predominantly wrong-label population.",
        "",
        "![Initial and final partitions](figures/q_partition_initial_baseline_optimized_q020.png)",
        "",
        "## Fixed-noise decomposition",
        "",
        "The primary figures use independent bit flips with $q=0.20$.",
        "",
        "![Probability partition](figures/q_partition_vs_n_q020.png)",
        "",
        "![Components and leakage](figures/q_components_vs_n_q020.png)",
        "",
        "For balanced separation, optimized correct-label probability rises from "
        f"{endpoint('balanced', 'Q_correct', 4):.4f} at $N=4$ to "
        f"{endpoint('balanced', 'Q_correct', 12):.4f} at $N=12$, while wrong-label probability falls from "
        f"{endpoint('balanced', 'Q_wrong', 4):.4f} to {endpoint('balanced', 'Q_wrong', 12):.4f}.",
        "",
        "After optimization, leakage ranges from approximately $10^{-12}$ to $10^{-8}$ over the fixed-noise size sweep. Thus almost all residual failure is label mixing inside the two-memory manifold, rather than probability escaping that manifold. Baseline leakage is much larger: it decreases from about "
        f"{endpoint('balanced', 'Q_leakage', 4, protocol='baseline'):.3f} at $N=4$ to {endpoint('balanced', 'Q_leakage', 12, protocol='baseline'):.3f} at $N=12$.",
        "",
        "## Full noise sweep",
        "",
        "The heat maps repeat the decomposition for every simulated independent-flip probability. Leakage uses a logarithmic color scale because it is many orders of magnitude smaller than the label probabilities after optimization.",
        "",
        "![Noise maps](figures/q_components_noise_maps.png)",
        "",
        "## Numerical audit",
        "",
        f"Rows exported: {audit['rows']}. Maximum discrepancy between $Q_{{\\mu|\\mu}}+Q_{{\\nu\\ne\\mu|\\mu}}$ and the stored memory-manifold population: ${audit['maximum_manifold_consistency_error']:.3e}$. Maximum partition-sum error: ${audit['maximum_partition_error']:.3e}$.",
        "",
        f"The analytic initial-state formula agrees with the initial target fidelities stored by the simulator to ${audit['maximum_initial_target_consistency_error']:.3e}$.",
        "",
        "`results/q_components.csv` contains the initial and final components in wide form. `results/q_stage_components.csv` contains initial, baseline-final, and optimized-final probabilities in long form.",
    ]
    (HERE / "CONFUSION_LEAKAGE_REPORT.md").write_text(
        "\n".join(lines) + "\n", encoding="utf-8"
    )


def main() -> None:
    RESULTS.mkdir(exist_ok=True)
    FIGURES.mkdir(exist_ok=True)
    rows = read_source()
    write_csv(RESULTS / "q_components.csv", rows)
    stages = stage_rows(rows)
    write_csv(RESULTS / "q_stage_components.csv", stages)
    audit = {
        "source": str(SOURCE),
        "rows": len(rows),
        "n_values": list(N_VALUES),
        "separations": list(SEPARATIONS),
        "protocols": list(PROTOCOLS),
        "focus_bit_flip_probability": Q_FOCUS,
        "maximum_manifold_consistency_error": max(
            float(row["manifold_consistency_error"]) for row in rows
        ),
        "maximum_partition_error": max(
            abs(float(row["partition_sum"]) - 1.0) for row in rows
        ),
        "maximum_initial_target_consistency_error": max(
            float(row["initial_target_consistency_error"]) for row in rows
        ),
        "stage_rows": len(stages),
        "minimum_raw_leakage": min(float(row["Q_leakage"]) for row in rows),
        "maximum_raw_leakage": max(float(row["Q_leakage"]) for row in rows),
    }
    (RESULTS / "audit.json").write_text(
        json.dumps(audit, indent=2), encoding="utf-8"
    )
    save_partition_figure(rows)
    save_initial_final_partition_figure(rows)
    save_initial_components_figure(rows)
    save_components_figure(rows)
    save_noise_maps(rows)
    save_initial_noise_maps(rows)
    write_report(rows, audit)
    print(json.dumps(audit, indent=2), flush=True)


if __name__ == "__main__":
    main()
