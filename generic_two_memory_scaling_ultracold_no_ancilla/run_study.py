"""Run the no-ancilla two-memory scaling study with T_min/Gamma = 1e-6.

This module deliberately imports the already regression-tested arbitrary-N
two-memory model.  All generated artifacts are written below this package, so
the earlier four-family study remains untouched.
"""

from __future__ import annotations

import csv
import json
from pathlib import Path
import time

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from generic_two_memory_scaling.model import (
    ControlSettings,
    RobustControlOptimizer,
)
from generic_two_memory_scaling.run_scaling_study import (
    N_VALUES,
    Q_VALUES,
    TRAIN_Q,
    TRAIN_RADIUS_FRACTIONS,
    build_problems,
    control_rows,
    distances_for_size,
    evaluation_tasks,
    metric_rows_for_trajectory,
    optimization_row,
    pattern_rows_for_all_sizes,
    training_tasks,
    write_csv,
)


HERE = Path(__file__).resolve().parent
RESULTS = HERE / "results"
FIGURES = HERE / "figures"
OLD_RESULTS = HERE.parent / "generic_two_memory_scaling" / "results"
FAMILY = "no_ancilla"
T_MIN = 1.0e-6
T_MAX = 1.50
COLORS = {
    4: "#3B0F70",
    6: "#2C728E",
    8: "#21918C",
    10: "#5EC962",
    12: "#FDE725",
}
SEPARATION_COLORS = {"low": "#D55E00", "balanced": "#0072B2"}


def settings() -> ControlSettings:
    """Return the previous study settings with only T_min changed."""

    return ControlSettings(temperature_bounds=(T_MIN, T_MAX))


def configure_poster_style() -> None:
    """Use large serif/mathtext typography that exports cleanly to posters."""

    plt.rcParams.update(
        {
            "figure.dpi": 140,
            "savefig.dpi": 320,
            "font.family": "serif",
            "font.serif": ["STIXGeneral", "DejaVu Serif"],
            "mathtext.fontset": "stix",
            "font.size": 13.0,
            "axes.titlesize": 15.0,
            "axes.labelsize": 14.0,
            "legend.fontsize": 11.0,
            "xtick.labelsize": 11.5,
            "ytick.labelsize": 11.5,
            "axes.grid": True,
            "grid.alpha": 0.20,
            "grid.linewidth": 0.7,
            "lines.linewidth": 2.3,
            "lines.markersize": 7.0,
            "axes.spines.top": False,
            "axes.spines.right": False,
        }
    )


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def matching(
    rows: list[dict[str, object]], **filters: object
) -> list[dict[str, object]]:
    return [
        row
        for row in rows
        if all(row.get(key) == value for key, value in filters.items())
    ]


def mean_value(
    rows: list[dict[str, object]], metric: str, **filters: object
) -> float:
    selected = matching(rows, **filters)
    if not selected:
        return float("nan")
    return float(np.mean([float(row[metric]) for row in selected]))


def dense_control_rows(control_data: list[dict[str, object]]) -> list[dict[str, object]]:
    rows: list[dict[str, object]] = []
    for n_qubits in N_VALUES:
        subset = [row for row in control_data if int(row["n_qubits"]) == n_qubits]
        times = np.asarray([float(row["time"]) for row in subset])
        temperature = np.asarray([float(row["T"]) for row in subset])
        coupling = np.asarray([float(row["K"]) for row in subset])
        dense_times = np.linspace(0.0, 16.0, 481)
        for time_value in dense_times:
            rows.append(
                {
                    "n_qubits": n_qubits,
                    "time": float(time_value),
                    "normalized_time": float(time_value / 16.0),
                    "T": float(np.interp(time_value, times, temperature)),
                    "K": float(np.interp(time_value, times, coupling)),
                }
            )
    return rows


def poster_summary_rows(metrics: list[dict[str, object]]) -> list[dict[str, object]]:
    """Aggregate memory-label symmetry while retaining every cue case."""

    grouped: dict[tuple[object, ...], list[dict[str, object]]] = {}
    keys = (
        "n_qubits",
        "separation_family",
        "hamming_distance",
        "effective_distance",
        "relative_distance",
        "protocol",
        "input_family",
        "noise_value",
        "noise_fraction",
    )
    for row in metrics:
        key = tuple(row[name] for name in keys)
        grouped.setdefault(key, []).append(row)
    numeric = (
        "initial_target_fidelity",
        "peak_target_fidelity",
        "peak_time",
        "final_target_fidelity",
        "hold_mean_target_fidelity",
        "time_average_target_fidelity",
        "retrieval_gain",
        "final_competing_fidelity",
        "final_memory_manifold_population",
    )
    output: list[dict[str, object]] = []
    for key, group in grouped.items():
        row = dict(zip(keys, key))
        row["memory_cases"] = len(group)
        for name in numeric:
            row[name] = float(np.mean([float(item[name]) for item in group]))
        output.append(row)
    output.sort(
        key=lambda row: (
            int(row["n_qubits"]),
            str(row["separation_family"]),
            str(row["input_family"]),
            float(row["noise_value"]),
            str(row["protocol"]),
        )
    )
    return output


def save_controls_figure(control_data: list[dict[str, object]]) -> None:
    figure, axes = plt.subplots(2, 1, figsize=(10.8, 8.2), sharex=True)
    for n_qubits in N_VALUES:
        subset = [row for row in control_data if int(row["n_qubits"]) == n_qubits]
        times = np.asarray([float(row["time"]) for row in subset])
        temperature = np.asarray([float(row["T"]) for row in subset])
        coupling = np.asarray([float(row["K"]) for row in subset])
        dense_time = np.linspace(0.0, 16.0, 401)
        color = COLORS[n_qubits]
        axes[0].semilogy(
            dense_time,
            np.interp(dense_time, times, temperature),
            color=color,
            label=rf"$N={n_qubits}$",
        )
        axes[0].scatter(times, temperature, color=color, edgecolor="white", zorder=3)
        axes[1].plot(dense_time, np.interp(dense_time, times, coupling), color=color)
        axes[1].scatter(times, coupling, color=color, edgecolor="white", zorder=3)
    axes[0].axhline(T_MIN, color="0.35", linestyle="--", linewidth=1.3)
    axes[0].text(
        15.8,
        1.45 * T_MIN,
        rf"$T_{{\min}}/\Gamma=10^{{-6}}$",
        ha="right",
        va="bottom",
        color="0.3",
    )
    axes[0].set_ylabel(r"Temperature $T/\Gamma$")
    axes[0].set_ylim(5.0e-7, T_MAX * 1.22)
    axes[0].set_title(r"(a) Optimized thermal schedule")
    axes[0].legend(ncol=5, loc="upper center", frameon=False)
    axes[1].set_ylabel(r"Parity coupling $K/\Gamma$")
    axes[1].set_xlabel(r"Dimensionless time $\Gamma t$")
    axes[1].set_ylim(0.15, 4.12)
    axes[1].set_title(r"(b) Optimized cat-parity protection")
    figure.suptitle(r"No-ancilla optimal controls for two stored memories", y=0.995)
    figure.tight_layout()
    figure.savefig(FIGURES / "poster_control_schedules.png", bbox_inches="tight")
    figure.savefig(FIGURES / "poster_control_schedules.pdf", bbox_inches="tight")
    plt.close(figure)


def _series(
    rows: list[dict[str, object]],
    metric: str,
    *,
    n_values: tuple[int, ...] = N_VALUES,
    **filters: object,
) -> np.ndarray:
    return np.asarray(
        [mean_value(rows, metric, n_qubits=n, **filters) for n in n_values],
        dtype=float,
    )


def save_independent_scaling_figure(rows: list[dict[str, object]]) -> None:
    figure, axes = plt.subplots(2, 2, figsize=(12.0, 8.2), sharex=True, sharey=True)
    for row_index, q_value in enumerate((0.10, 0.20)):
        for column_index, separation in enumerate(("low", "balanced")):
            axis = axes[row_index, column_index]
            initial = _series(
                rows,
                "initial_target_fidelity",
                separation_family=separation,
                input_family="independent_q",
                noise_value=q_value,
                protocol="optimized",
            )
            baseline = _series(
                rows,
                "final_target_fidelity",
                separation_family=separation,
                input_family="independent_q",
                noise_value=q_value,
                protocol="baseline",
            )
            optimized = _series(
                rows,
                "final_target_fidelity",
                separation_family=separation,
                input_family="independent_q",
                noise_value=q_value,
                protocol="optimized",
            )
            axis.plot(N_VALUES, initial, color="0.45", linestyle=":", marker="x", label=r"Input $F(0)$")
            axis.plot(N_VALUES, baseline, color="#E69F00", linestyle="--", marker="s", label="Constant control")
            axis.plot(N_VALUES, optimized, color="#0072B2", marker="o", label="Optimized control")
            axis.set_title(
                rf"{separation.capitalize()} separation, $q={q_value:.2f}$"
            )
            axis.set_ylim(-0.02, 1.03)
            axis.set_xticks(N_VALUES)
            if row_index == 1:
                axis.set_xlabel(r"Data qubits $N$")
            if column_index == 0:
                axis.set_ylabel(r"Target fidelity $F(t_f)$")
    handles, labels = axes[0, 0].get_legend_handles_labels()
    figure.legend(handles, labels, ncol=3, loc="upper center", frameon=False, bbox_to_anchor=(0.5, 1.01))
    figure.suptitle(r"Associative retrieval under independent local bit flips", y=1.07)
    figure.tight_layout()
    figure.savefig(FIGURES / "poster_independent_noise_scaling.png", bbox_inches="tight")
    figure.savefig(FIGURES / "poster_independent_noise_scaling.pdf", bbox_inches="tight")
    plt.close(figure)


def selected_radius(n_qubits: int, separation: str) -> int:
    distance = dict(distances_for_size(n_qubits))[separation]
    return max(1, int(round(0.40 * distance)))


def save_exact_radius_figure(rows: list[dict[str, object]]) -> None:
    figure, axes = plt.subplots(1, 2, figsize=(11.5, 4.7), sharey=True)
    for axis, separation in zip(axes, ("low", "balanced")):
        baseline = []
        optimized = []
        radii = []
        for n_qubits in N_VALUES:
            radius = selected_radius(n_qubits, separation)
            radii.append(radius)
            baseline.append(
                mean_value(
                    rows,
                    "final_target_fidelity",
                    n_qubits=n_qubits,
                    separation_family=separation,
                    input_family="exact_r",
                    noise_value=float(radius),
                    protocol="baseline",
                )
            )
            optimized.append(
                mean_value(
                    rows,
                    "final_target_fidelity",
                    n_qubits=n_qubits,
                    separation_family=separation,
                    input_family="exact_r",
                    noise_value=float(radius),
                    protocol="optimized",
                )
            )
        axis.plot(N_VALUES, baseline, color="#E69F00", linestyle="--", marker="s", label="Constant control")
        axis.plot(N_VALUES, optimized, color="#0072B2", marker="o", label="Optimized control")
        for n_qubits, value, radius in zip(N_VALUES, optimized, radii):
            axis.annotate(rf"$r={radius}$", (n_qubits, value), xytext=(0, 8), textcoords="offset points", ha="center", fontsize=10)
        axis.set_title(rf"{separation.capitalize()} separation")
        axis.set_xlabel(r"Data qubits $N$")
        axis.set_xticks(N_VALUES)
        axis.set_ylim(-0.02, 1.05)
    axes[0].set_ylabel(r"Target fidelity $F(t_f)$")
    axes[0].legend(frameon=False, loc="lower right")
    figure.suptitle(r"Retrieval from an exact Hamming shell, $r\simeq0.4d_{\mathrm{eff}}$")
    figure.tight_layout()
    figure.savefig(FIGURES / "poster_exact_radius_scaling.png", bbox_inches="tight")
    figure.savefig(FIGURES / "poster_exact_radius_scaling.pdf", bbox_inches="tight")
    plt.close(figure)


def save_n4_figure(rows: list[dict[str, object]]) -> None:
    figure, axes = plt.subplots(2, 2, figsize=(11.5, 8.0), sharey=True)
    for column, separation in enumerate(("low", "balanced")):
        for protocol, color, style, marker, label in (
            ("baseline", "#E69F00", "--", "s", "Constant control"),
            ("optimized", "#0072B2", "-", "o", "Optimized control"),
        ):
            q = np.asarray(Q_VALUES)
            values = [
                mean_value(
                    rows,
                    "final_target_fidelity",
                    n_qubits=4,
                    separation_family=separation,
                    input_family="independent_q",
                    noise_value=float(value),
                    protocol=protocol,
                )
                for value in q
            ]
            axes[0, column].plot(q, values, color=color, linestyle=style, marker=marker, label=label)
            radii = np.arange(3)
            exact_values = [
                mean_value(
                    rows,
                    "final_target_fidelity",
                    n_qubits=4,
                    separation_family=separation,
                    input_family="exact_r",
                    noise_value=float(radius),
                    protocol=protocol,
                )
                for radius in radii
            ]
            axes[1, column].plot(radii, exact_values, color=color, linestyle=style, marker=marker, label=label)
        initial_q = np.asarray([(1.0 - value) ** 4 + value**4 for value in Q_VALUES])
        axes[0, column].plot(Q_VALUES, initial_q, color="0.45", linestyle=":", marker="x", label=r"Input $F(0)$")
        axes[0, column].set_title(rf"{separation.capitalize()} separation")
        axes[0, column].set_xlabel(r"Independent flip probability $q$")
        axes[1, column].set_xlabel(r"Exact error radius $r$")
        axes[1, column].set_xticks((0, 1, 2))
        axes[0, column].set_ylim(-0.02, 1.03)
    axes[0, 0].set_ylabel(r"Target fidelity $F(t_f)$")
    axes[1, 0].set_ylabel(r"Target fidelity $F(t_f)$")
    handles, labels = axes[0, 0].get_legend_handles_labels()
    figure.legend(handles, labels, ncol=3, loc="upper center", frameon=False, bbox_to_anchor=(0.5, 1.01))
    figure.suptitle(r"Four-qubit retrieval benchmark: two memories, no ancilla", y=1.07)
    figure.tight_layout()
    figure.savefig(FIGURES / "poster_n4_retrieval.png", bbox_inches="tight")
    figure.savefig(FIGURES / "poster_n4_retrieval.pdf", bbox_inches="tight")
    plt.close(figure)


def save_fidelity_heatmap(rows: list[dict[str, object]]) -> None:
    q_values = np.asarray(Q_VALUES)
    figure, axes = plt.subplots(1, 2, figsize=(11.2, 4.8), sharey=True)
    for axis, separation in zip(axes, ("low", "balanced")):
        matrix = np.asarray(
            [
                [
                    mean_value(
                        rows,
                        "final_target_fidelity",
                        n_qubits=n_qubits,
                        separation_family=separation,
                        input_family="independent_q",
                        noise_value=float(q_value),
                        protocol="optimized",
                    )
                    for q_value in q_values
                ]
                for n_qubits in N_VALUES
            ]
        ).T
        image = axis.imshow(matrix, origin="lower", aspect="auto", vmin=0.0, vmax=1.0, cmap="viridis")
        axis.set_xticks(np.arange(len(N_VALUES)), [rf"${n}$" for n in N_VALUES])
        axis.set_yticks(np.arange(len(q_values)), [rf"${q:.2f}$" for q in q_values])
        axis.set_xlabel(r"Data qubits $N$")
        axis.set_title(rf"{separation.capitalize()} separation")
        for q_index in range(len(q_values)):
            for n_index in range(len(N_VALUES)):
                value = matrix[q_index, n_index]
                axis.text(n_index, q_index, f"{value:.2f}", ha="center", va="center", color="white" if value < 0.58 else "black", fontsize=9)
    axes[0].set_ylabel(r"Independent flip probability $q$")
    colorbar = figure.colorbar(image, ax=axes, fraction=0.035, pad=0.035)
    colorbar.set_label(r"Optimized final fidelity $F(t_f)$")
    figure.suptitle(r"Noise-tolerance map for the optimized no-ancilla protocol")
    figure.subplots_adjust(left=0.08, right=0.90, bottom=0.14, top=0.84, wspace=0.12)
    figure.savefig(FIGURES / "poster_fidelity_heatmap.png", bbox_inches="tight")
    figure.savefig(FIGURES / "poster_fidelity_heatmap.pdf", bbox_inches="tight")
    plt.close(figure)


def _old_mean(
    rows: list[dict[str, str]], metric: str, n_qubits: int, separation: str
) -> float:
    values = [
        float(row[metric])
        for row in rows
        if row["model"] == FAMILY
        and row["protocol"] == "optimized"
        and int(row["n_qubits"]) == n_qubits
        and row["separation_family"] == separation
        and row["input_family"] == "independent_q"
        and np.isclose(float(row["noise_value"]), 0.20)
    ]
    return float(np.mean(values))


def save_bound_comparison_figure(rows: list[dict[str, object]]) -> None:
    old_path = OLD_RESULTS / "metrics.csv"
    if not old_path.exists():
        return
    old = read_csv(old_path)
    figure, axes = plt.subplots(1, 2, figsize=(11.3, 4.5), sharey=True)
    for axis, separation in zip(axes, ("low", "balanced")):
        old_values = [_old_mean(old, "final_target_fidelity", n, separation) for n in N_VALUES]
        new_values = [
            mean_value(
                rows,
                "final_target_fidelity",
                n_qubits=n,
                separation_family=separation,
                input_family="independent_q",
                noise_value=0.20,
                protocol="optimized",
            )
            for n in N_VALUES
        ]
        axis.plot(N_VALUES, old_values, color="#CC79A7", linestyle="--", marker="s", label=r"Previous $T_{\min}/\Gamma=0.15$")
        axis.plot(N_VALUES, new_values, color="#0072B2", marker="o", label=r"New $T_{\min}/\Gamma=10^{-6}$")
        axis.set_title(rf"{separation.capitalize()} separation")
        axis.set_xlabel(r"Data qubits $N$")
        axis.set_xticks(N_VALUES)
        axis.set_ylim(0.35, 1.02)
    axes[0].set_ylabel(r"Optimized fidelity $F(t_f)$ at $q=0.20$")
    axes[0].legend(frameon=False, loc="lower right")
    figure.suptitle(r"Effect of the accessible temperature floor")
    figure.tight_layout()
    figure.savefig(FIGURES / "poster_temperature_bound_comparison.png", bbox_inches="tight")
    figure.savefig(FIGURES / "poster_temperature_bound_comparison.pdf", bbox_inches="tight")
    plt.close(figure)


def maximum_training_objective_gap(
    metrics: list[dict[str, object]],
    optimizations: list[dict[str, object]],
) -> float:
    """Compare the adjoint-grid training objective with DOP853 summaries."""

    gaps = []
    for n_qubits in N_VALUES:
        values = []
        for separation, distance in distances_for_size(n_qubits):
            radii = sorted(
                {
                    max(1, int(round(fraction * distance)))
                    for fraction in TRAIN_RADIUS_FRACTIONS
                }
            )
            task_filters = [
                ("independent_q", float(value)) for value in TRAIN_Q
            ] + [("exact_r", float(radius)) for radius in radii]
            for input_family, noise_value in task_filters:
                final = mean_value(
                    metrics,
                    "final_target_fidelity",
                    n_qubits=n_qubits,
                    separation_family=separation,
                    protocol="optimized",
                    memory=0,
                    input_family=input_family,
                    noise_value=noise_value,
                )
                hold = mean_value(
                    metrics,
                    "hold_mean_target_fidelity",
                    n_qubits=n_qubits,
                    separation_family=separation,
                    protocol="optimized",
                    memory=0,
                    input_family=input_family,
                    noise_value=noise_value,
                )
                average = mean_value(
                    metrics,
                    "time_average_target_fidelity",
                    n_qubits=n_qubits,
                    separation_family=separation,
                    protocol="optimized",
                    memory=0,
                    input_family=input_family,
                    noise_value=noise_value,
                )
                values.append(0.55 * final + 0.35 * hold + 0.10 * average)
        dop853_value = float(np.mean(values))
        discrete_value = float(
            next(
                row["fidelity_objective"]
                for row in optimizations
                if int(row["n_qubits"]) == n_qubits
            )
        )
        gaps.append(abs(dop853_value - discrete_value))
    return max(gaps)


def write_report(
    metrics: list[dict[str, object]],
    optimizations: list[dict[str, object]],
    control_data: list[dict[str, object]],
    runtime: float,
) -> None:
    max_norm = max(float(row["maximum_probability_error"]) for row in metrics)
    min_population = min(float(row["minimum_population"]) for row in metrics)
    max_objective_gap = maximum_training_objective_gap(metrics, optimizations)
    final_q20 = {
        separation: [
            mean_value(
                metrics,
                "final_target_fidelity",
                n_qubits=n,
                separation_family=separation,
                input_family="independent_q",
                noise_value=0.20,
                protocol="optimized",
            )
            for n in N_VALUES
        ]
        for separation in ("low", "balanced")
    }
    lines = [
        "# Ultralow-temperature no-ancilla two-memory scaling",
        "",
        "## Executive summary",
        "",
        "This rerun keeps the arbitrary-pattern two-memory Hamiltonian, cue ensembles, robust objective, optimization budget, two separation families, and independent DOP853 validation of the preceding scaling study. The only physical control change is",
        "",
        "$$",
        "10^{-6}\\leq T(t)/\\Gamma\\leq1.50,",
        "$$",
        "",
        "and only the memory-blind no-ancilla model is simulated.",
        "",
        f"The study contains {len(optimizations)} optimized schedules and {len(metrics)} validated memory/cue/protocol cases. Runtime: {runtime:.1f} s.",
        "",
        f"For $q=0.20$, optimized low-separation fidelity changes from {final_q20['low'][0]:.4f} at $N=4$ to {final_q20['low'][-1]:.4f} at $N=12$; balanced-separation fidelity changes from {final_q20['balanced'][0]:.4f} to {final_q20['balanced'][-1]:.4f}.",
        "",
        "![Temperature-bound comparison](figures/poster_temperature_bound_comparison.png)",
        "",
        "## Model held fixed",
        "",
        "For two bipolar patterns $\\boldsymbol\\xi^0,\\boldsymbol\\xi^1$,",
        "",
        "$$",
        "J_{ij}=\\frac{J_0}{N}\\left(\\xi_i^0\\xi_j^0+\\xi_i^1\\xi_j^1\\right),\\qquad H(t)=-\\sum_{i<j}J_{ij}Z_iZ_j-K(t)X^{\\otimes N}.",
        "$$",
        "",
        "The local $X$, $Y$, and $Z$ bath channels use",
        "",
        "$$",
        "w(\\Delta E,T)=\\frac{1}{1+\\exp(\\Delta E/T)}.",
        "$$",
        "",
        "At $T/\\Gamma=10^{-6}$ this is numerically evaluated as a stable logistic function and approaches downhill-only relaxation, with half-rate transitions at exact degeneracy.",
        "",
        "The robust cost is 55% terminal fidelity, 35% last-quarter retention, and 10% whole-trajectory fidelity, minus normalized slope and curvature penalties. One seven-knot schedule is trained jointly over both separations and both cue families for each $N$.",
        "",
        "## Poster-ready results",
        "",
        "![Four-qubit benchmark](figures/poster_n4_retrieval.png)",
        "",
        "![Independent-noise scaling](figures/poster_independent_noise_scaling.png)",
        "",
        "![Exact-radius scaling](figures/poster_exact_radius_scaling.png)",
        "",
        "![Optimized controls](figures/poster_control_schedules.png)",
        "",
        "![Fidelity heat map](figures/poster_fidelity_heatmap.png)",
        "",
        "## Numerical audit",
        "",
        f"Maximum probability-normalization error: ${max_norm:.3e}$. Minimum validated population: ${min_population:.3e}$, a negligible integrator-level undershoot. The largest difference between the discrete-adjoint training fidelity objective and the independently reconstructed DOP853 objective was ${max_objective_gap:.2e}$.",
        "",
        "The full memory-resolved values are stored in `results/metrics.csv`; `results/poster_summary.csv` averages only the two exactly symmetric target labels. The optimized knot controls and dense piecewise-linear schedules are stored separately.",
        "",
        "## Reproduction",
        "",
        "From the repository root, with the project scientific dependencies available:",
        "",
        "```powershell",
        "python -m generic_two_memory_scaling_ultracold_no_ancilla.run_study",
        "```",
    ]
    (HERE / "ULTRACOLD_SCALING_REPORT.md").write_text(
        "\n".join(lines) + "\n", encoding="utf-8"
    )


def main() -> None:
    configure_poster_style()
    RESULTS.mkdir(exist_ok=True)
    FIGURES.mkdir(exist_ok=True)
    study_settings = settings()
    write_csv(RESULTS / "patterns.csv", pattern_rows_for_all_sizes())

    metrics: list[dict[str, object]] = []
    optimizations: list[dict[str, object]] = []
    control_data: list[dict[str, object]] = []
    previous_knots: np.ndarray | None = None
    started_all = time.perf_counter()

    for n_qubits in N_VALUES:
        built = build_problems(n_qubits, FAMILY, study_settings)
        grouped_tasks = tuple((problem, training_tasks(problem)) for _, _, problem in built)
        optimizer = RobustControlOptimizer(grouped_tasks)
        started = time.perf_counter()
        inherited = () if previous_knots is None else (previous_knots,)
        optimized = optimizer.optimize(additional_starts=inherited)
        elapsed = time.perf_counter() - started
        previous_knots = optimized.knots.copy()
        optimizations.append(
            optimization_row(
                n_qubits,
                FAMILY,
                optimized,
                elapsed,
                optimizer.task_count,
            )
        )
        control_data.extend(
            control_rows(n_qubits, FAMILY, built[-1][2], optimized.knots)
        )

        for separation, pair, problem in built:
            tasks = evaluation_tasks(problem)
            for protocol, knots in (
                ("baseline", optimizer.baseline_knots()),
                ("optimized", optimized.knots),
            ):
                trajectory = problem.simulate_batch(knots, tasks)
                metrics.extend(
                    metric_rows_for_trajectory(
                        n_qubits=n_qubits,
                        separation=separation,
                        pair=pair,
                        family=FAMILY,
                        protocol=protocol,
                        problem=problem,
                        tasks=tasks,
                        trajectory=trajectory,
                    )
                )

        write_csv(RESULTS / "metrics.partial.csv", metrics)
        write_csv(RESULTS / "optimization_summary.partial.csv", optimizations)
        write_csv(RESULTS / "control_schedules.partial.csv", control_data)
        print(
            f"no_ancilla N={n_qubits:2d} objective={optimized.objective:.6f} "
            f"runtime={elapsed:.1f}s",
            flush=True,
        )

    runtime = time.perf_counter() - started_all
    summary = poster_summary_rows(metrics)
    dense_controls = dense_control_rows(control_data)
    write_csv(RESULTS / "metrics.csv", metrics)
    write_csv(RESULTS / "poster_summary.csv", summary)
    write_csv(RESULTS / "optimization_summary.csv", optimizations)
    write_csv(RESULTS / "control_schedules.csv", control_data)
    write_csv(RESULTS / "dense_control_schedules.csv", dense_controls)
    for name in (
        "metrics.partial.csv",
        "optimization_summary.partial.csv",
        "control_schedules.partial.csv",
    ):
        path = RESULTS / name
        if path.exists():
            path.unlink()

    save_controls_figure(control_data)
    save_n4_figure(metrics)
    save_independent_scaling_figure(metrics)
    save_exact_radius_figure(metrics)
    save_fidelity_heatmap(metrics)
    save_bound_comparison_figure(metrics)
    write_report(metrics, optimizations, control_data, runtime)

    metadata = {
        "study": "two-memory no-ancilla scaling with ultralow temperature floor",
        "n_values": N_VALUES,
        "family": FAMILY,
        "temperature_bounds": study_settings.temperature_bounds,
        "K_bounds": study_settings.k_bounds,
        "bath_rate_Gamma": 1.0,
        "total_time": study_settings.total_time,
        "n_knots": study_settings.n_knots,
        "adjoint_steps": study_settings.n_steps,
        "max_iterations": study_settings.max_iterations,
        "q_values": Q_VALUES,
        "separation_families": {"low": "round(N/4)", "balanced": "N/2"},
        "optimizer": "fixed-budget projected Adam with exact discrete-adjoint gradient",
        "validation": "DOP853, rtol=2e-10, atol=2e-12",
        "metric_rows": len(metrics),
        "poster_summary_rows": len(summary),
        "control_knot_rows": len(control_data),
        "dense_control_rows": len(dense_controls),
        "runtime_seconds": runtime,
        "maximum_normalization_error": max(float(row["maximum_probability_error"]) for row in metrics),
        "minimum_population": min(float(row["minimum_population"]) for row in metrics),
        "maximum_discrete_vs_dop853_training_objective_gap": maximum_training_objective_gap(metrics, optimizations),
    }
    (RESULTS / "metadata.json").write_text(
        json.dumps(metadata, indent=2), encoding="utf-8"
    )
    print(
        f"Generated {len(optimizations)} optimizations, {len(metrics)} detailed "
        f"metrics, {len(control_data)} control knots, and "
        f"{len(list(FIGURES.glob('*.png')))} poster PNGs in {runtime:.1f}s.",
        flush=True,
    )


if __name__ == "__main__":
    main()
