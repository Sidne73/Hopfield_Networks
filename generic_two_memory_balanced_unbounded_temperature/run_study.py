"""Balanced two-memory scaling with no temperature upper bound."""

from __future__ import annotations

import csv
import json
from pathlib import Path
import time

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from generic_two_memory_balanced_unbounded_temperature.optimizer import (
    T_MIN,
    T_REFERENCE_SCALE,
    UnboundedTemperatureOptimizer,
)
from generic_two_memory_scaling.model import (
    ControlSettings,
    LumpedTwoMemoryProblem,
    random_pattern_pair,
)
from generic_two_memory_scaling.run_scaling_study import (
    N_VALUES,
    Q_VALUES,
    TRAIN_Q,
    TRAIN_RADIUS_FRACTIONS,
    control_rows,
    evaluation_tasks,
    metric_rows_for_trajectory,
    optimization_row,
    pattern_seed,
    training_tasks,
    write_csv,
)
from generic_two_memory_scaling_ultracold_no_ancilla.run_study import (
    configure_poster_style,
    dense_control_rows,
    poster_summary_rows,
)


HERE = Path(__file__).resolve().parent
RESULTS = HERE / "results"
FIGURES = HERE / "figures"
BOUNDED_SOURCE = (
    HERE.parent
    / "generic_two_memory_scaling_ultracold_no_ancilla"
    / "results"
)
FAMILY = "no_ancilla"
STYLES = {
    4: {"color": "#3B0F70", "linestyle": "-", "marker": "o"},
    6: {"color": "#31688E", "linestyle": "--", "marker": "s"},
    8: {"color": "#21918C", "linestyle": "-.", "marker": "^"},
    10: {"color": "#5EC962", "linestyle": ":", "marker": "D"},
    12: {"color": "#D8A500", "linestyle": (0, (5, 1.5)), "marker": "v"},
}


def settings() -> ControlSettings:
    return ControlSettings(temperature_bounds=(T_MIN, float("inf")))


def balanced_problem(
    n_qubits: int, study_settings: ControlSettings
) -> tuple[object, LumpedTwoMemoryProblem]:
    distance = n_qubits // 2
    pair = random_pattern_pair(
        n_qubits, distance, pattern_seed(n_qubits, distance)
    )
    return pair, LumpedTwoMemoryProblem(pair, FAMILY, study_settings)


def pattern_rows() -> list[dict[str, object]]:
    rows = []
    for n_qubits in N_VALUES:
        distance = n_qubits // 2
        pair = random_pattern_pair(
            n_qubits, distance, pattern_seed(n_qubits, distance)
        )
        first, second = pair.bitstrings()
        rows.append(
            {
                "n_qubits": n_qubits,
                "separation_family": "balanced",
                "hamming_distance": pair.distance,
                "effective_distance": pair.effective_distance,
                "relative_distance": pair.effective_distance / n_qubits,
                "agreement_count": pair.agreement_count,
                "disagreement_count": pair.disagreement_count,
                "seed": pair.seed,
                "pattern_0": first,
                "pattern_1": second,
            }
        )
    return rows


def select(rows: list[dict[str, object]], **filters: object) -> list[dict[str, object]]:
    return [
        row
        for row in rows
        if all(row.get(key) == value for key, value in filters.items())
    ]


def mean_metric(
    rows: list[dict[str, object]], metric: str, **filters: object
) -> float:
    chosen = select(rows, **filters)
    return float(np.mean([float(row[metric]) for row in chosen]))


def numerical_audit(
    metrics: list[dict[str, object]],
    optimizations: list[dict[str, object]],
    study_settings: ControlSettings,
) -> tuple[float, float]:
    symmetry_groups: dict[tuple[object, ...], list[float]] = {}
    for row in metrics:
        key = (
            row["n_qubits"],
            row["protocol"],
            row["input_family"],
            row["noise_value"],
        )
        symmetry_groups.setdefault(key, []).append(
            float(row["final_target_fidelity"])
        )
    maximum_memory_spread = max(
        max(values) - min(values) for values in symmetry_groups.values()
    )

    objective_gaps = []
    for optimization in optimizations:
        n_qubits = int(optimization["n_qubits"])
        effective_distance = n_qubits // 2
        radii = {
            float(max(1, int(round(fraction * effective_distance))))
            for fraction in TRAIN_RADIUS_FRACTIONS
        }
        training_rows = [
            row
            for row in select(
                metrics,
                n_qubits=n_qubits,
                protocol="optimized",
                memory=0,
            )
            if (
                row["input_family"] == "independent_q"
                and float(row["noise_value"]) in TRAIN_Q
            )
            or (
                row["input_family"] == "exact_r"
                and float(row["noise_value"]) in radii
            )
        ]
        validation_objective = float(
            np.mean(
                [
                    study_settings.terminal_weight
                    * float(row["final_target_fidelity"])
                    + study_settings.retention_weight
                    * float(row["hold_mean_target_fidelity"])
                    + study_settings.trajectory_weight
                    * float(row["time_average_target_fidelity"])
                    for row in training_rows
                ]
            )
        )
        objective_gaps.append(
            abs(
                validation_objective
                - float(optimization["fidelity_objective"])
            )
        )
    return maximum_memory_spread, max(objective_gaps)


def coincident_pairs(control_data: list[dict[str, object]]) -> list[tuple[int, int]]:
    schedules = {}
    for n_qubits in N_VALUES:
        subset = [row for row in control_data if int(row["n_qubits"]) == n_qubits]
        schedules[n_qubits] = np.asarray(
            [[float(row["T"]), float(row["K"])] for row in subset]
        )
    return [
        (left, right)
        for index, left in enumerate(N_VALUES)
        for right in N_VALUES[index + 1 :]
        if np.allclose(schedules[left], schedules[right], rtol=0.0, atol=1.0e-12)
    ]


def save_control_figure(control_data: list[dict[str, object]]) -> None:
    configure_poster_style()
    figure, axes = plt.subplots(2, 1, figsize=(10.8, 8.2), sharex=True)
    maximum_temperature = max(float(row["T"]) for row in control_data)
    for n_qubits in N_VALUES:
        subset = [row for row in control_data if int(row["n_qubits"]) == n_qubits]
        times = np.asarray([float(row["time"]) for row in subset])
        values = np.asarray(
            [[float(row["T"]), float(row["K"])] for row in subset]
        )
        dense_time = np.linspace(0.0, 16.0, 501)
        style = STYLES[n_qubits]
        # Different dash patterns and marker shapes deliberately remain visible
        # when two optimized schedules coincide exactly.
        axes[0].plot(
            dense_time,
            np.interp(dense_time, times, values[:, 0]),
            color=style["color"],
            linestyle=style["linestyle"],
            marker=None,
            linewidth=3.1 if n_qubits in (8, 10) else 2.4,
            label=rf"$N={n_qubits}$",
            zorder=2 + n_qubits / 20,
        )
        axes[0].scatter(
            times,
            values[:, 0],
            color=style["color"],
            marker=style["marker"],
            edgecolor="white",
            zorder=5 + n_qubits / 20,
        )
        axes[1].plot(
            dense_time,
            np.interp(dense_time, times, values[:, 1]),
            color=style["color"],
            linestyle=style["linestyle"],
            linewidth=3.1 if n_qubits in (8, 10) else 2.4,
            zorder=2 + n_qubits / 20,
        )
        axes[1].scatter(
            times,
            values[:, 1],
            color=style["color"],
            marker=style["marker"],
            edgecolor="white",
            zorder=5 + n_qubits / 20,
        )
    overlaps = coincident_pairs(control_data)
    if overlaps:
        text = ", ".join(rf"$N={left}$ and $N={right}$" for left, right in overlaps)
        axes[1].text(
            0.02,
            0.04,
            f"Coincident schedules: {text}\nDistinct dash patterns show both cases.",
            transform=axes[1].transAxes,
            fontsize=10.5,
            va="bottom",
        )
    axes[0].set_ylabel(r"Temperature $T/\Gamma$")
    axes[0].set_ylim(0.0, maximum_temperature * 1.12)
    axes[0].set_title(r"(a) Optimized temperature schedules (linear scale)")
    axes[0].text(
        0.985,
        0.055,
        r"$T_{\min}/\Gamma=10^{-6}$ (below plot resolution)",
        transform=axes[0].transAxes,
        ha="right",
        va="bottom",
        color="0.30",
        fontsize=10.5,
    )
    axes[0].legend(ncol=5, loc="upper center", frameon=False)
    axes[1].set_ylabel(r"Parity coupling $K/\Gamma$")
    axes[1].set_xlabel(r"Dimensionless time $\Gamma t$")
    axes[1].set_ylim(0.15, 4.12)
    axes[1].set_title(r"(b) Cat-parity coupling")
    figure.suptitle(r"Optimal controls for two stored memories", y=0.995)
    figure.tight_layout()
    figure.savefig(FIGURES / "optimal_controls.png", bbox_inches="tight")
    figure.savefig(FIGURES / "optimal_controls.pdf", bbox_inches="tight")
    plt.close(figure)


def save_scaling_figure(rows: list[dict[str, object]]) -> None:
    configure_poster_style()
    figure, axes = plt.subplots(1, 2, figsize=(11.5, 4.8), sharey=True)
    for axis, q_value in zip(axes, (0.10, 0.20)):
        initial = [
            mean_metric(
                rows,
                "initial_target_fidelity",
                n_qubits=n,
                protocol="optimized",
                input_family="independent_q",
                noise_value=q_value,
            )
            for n in N_VALUES
        ]
        baseline = [
            mean_metric(
                rows,
                "final_target_fidelity",
                n_qubits=n,
                protocol="baseline",
                input_family="independent_q",
                noise_value=q_value,
            )
            for n in N_VALUES
        ]
        optimized = [
            mean_metric(
                rows,
                "final_target_fidelity",
                n_qubits=n,
                protocol="optimized",
                input_family="independent_q",
                noise_value=q_value,
            )
            for n in N_VALUES
        ]
        axis.plot(N_VALUES, initial, color="0.45", linestyle=":", marker="x", label=r"Input $F(0)$")
        axis.plot(N_VALUES, baseline, color="#E69F00", linestyle="--", marker="s", label="Constant control")
        axis.plot(N_VALUES, optimized, color="#0072B2", marker="o", label="Optimized control")
        axis.set_title(rf"$q={q_value:.2f}$")
        axis.set_xlabel(r"Data qubits $N$")
        axis.set_xticks(N_VALUES)
        axis.set_ylim(-0.02, 1.03)
    axes[0].set_ylabel(r"Target fidelity $F(t_f)$")
    axes[0].legend(frameon=False, loc="lower right")
    figure.suptitle(r"Balanced-pattern retrieval under independent bit flips")
    figure.tight_layout()
    figure.savefig(FIGURES / "balanced_noise_scaling.png", bbox_inches="tight")
    figure.savefig(FIGURES / "balanced_noise_scaling.pdf", bbox_inches="tight")
    plt.close(figure)


def save_n4_figure(rows: list[dict[str, object]]) -> None:
    configure_poster_style()
    figure, axes = plt.subplots(1, 2, figsize=(11.5, 4.6), sharey=True)
    for protocol, color, linestyle, marker, label in (
        ("baseline", "#E69F00", "--", "s", "Constant control"),
        ("optimized", "#0072B2", "-", "o", "Optimized control"),
    ):
        independent = [
            mean_metric(
                rows,
                "final_target_fidelity",
                n_qubits=4,
                protocol=protocol,
                input_family="independent_q",
                noise_value=float(q),
            )
            for q in Q_VALUES
        ]
        exact = [
            mean_metric(
                rows,
                "final_target_fidelity",
                n_qubits=4,
                protocol=protocol,
                input_family="exact_r",
                noise_value=float(radius),
            )
            for radius in range(3)
        ]
        axes[0].plot(Q_VALUES, independent, color=color, linestyle=linestyle, marker=marker, label=label)
        axes[1].plot(range(3), exact, color=color, linestyle=linestyle, marker=marker, label=label)
    axes[0].plot(
        Q_VALUES,
        [(1.0 - q) ** 4 + q**4 for q in Q_VALUES],
        color="0.45",
        linestyle=":",
        marker="x",
        label=r"Input $F(0)$",
    )
    axes[0].set_xlabel(r"Independent flip probability $q$")
    axes[1].set_xlabel(r"Exact error radius $r$")
    axes[1].set_xticks((0, 1, 2))
    axes[0].set_ylabel(r"Target fidelity $F(t_f)$")
    axes[0].set_ylim(-0.02, 1.03)
    axes[0].set_title(r"(a) Independent corruption")
    axes[1].set_title(r"(b) Exact Hamming shell")
    axes[0].legend(frameon=False)
    figure.suptitle(r"Four-qubit balanced-pattern retrieval")
    figure.tight_layout()
    figure.savefig(FIGURES / "n4_retrieval.png", bbox_inches="tight")
    figure.savefig(FIGURES / "n4_retrieval.pdf", bbox_inches="tight")
    plt.close(figure)


def save_exact_radius_figure(rows: list[dict[str, object]]) -> None:
    configure_poster_style()
    baseline = []
    optimized = []
    radii = []
    for n_qubits in N_VALUES:
        radius = max(1, int(round(0.40 * (n_qubits // 2))))
        radii.append(radius)
        baseline.append(
            mean_metric(
                rows,
                "final_target_fidelity",
                n_qubits=n_qubits,
                protocol="baseline",
                input_family="exact_r",
                noise_value=float(radius),
            )
        )
        optimized.append(
            mean_metric(
                rows,
                "final_target_fidelity",
                n_qubits=n_qubits,
                protocol="optimized",
                input_family="exact_r",
                noise_value=float(radius),
            )
        )
    figure, axis = plt.subplots(figsize=(7.2, 4.8))
    axis.plot(N_VALUES, baseline, color="#E69F00", linestyle="--", marker="s", label="Constant control")
    axis.plot(N_VALUES, optimized, color="#0072B2", marker="o", label="Optimized control")
    for n_qubits, value, radius in zip(N_VALUES, optimized, radii):
        axis.annotate(rf"$r={radius}$", (n_qubits, value), xytext=(0, 8), textcoords="offset points", ha="center", fontsize=10.5)
    axis.set_xlabel(r"Data qubits $N$")
    axis.set_ylabel(r"Target fidelity $F(t_f)$")
    axis.set_xticks(N_VALUES)
    axis.set_ylim(-0.02, 1.05)
    axis.legend(frameon=False, loc="lower right")
    axis.set_title(r"Exact-radius retrieval, $r\simeq0.4d_{\mathrm{eff}}$")
    figure.tight_layout()
    figure.savefig(FIGURES / "balanced_exact_radius.png", bbox_inches="tight")
    figure.savefig(FIGURES / "balanced_exact_radius.pdf", bbox_inches="tight")
    plt.close(figure)


def save_heatmap(rows: list[dict[str, object]]) -> None:
    configure_poster_style()
    matrix = np.asarray(
        [
            [
                mean_metric(
                    rows,
                    "final_target_fidelity",
                    n_qubits=n,
                    protocol="optimized",
                    input_family="independent_q",
                    noise_value=float(q),
                )
                for n in N_VALUES
            ]
            for q in Q_VALUES
        ]
    )
    figure, axis = plt.subplots(figsize=(8.4, 5.8), layout="constrained")
    image = axis.imshow(
        matrix,
        origin="lower",
        aspect="auto",
        vmin=0.0,
        vmax=1.0,
        cmap="viridis",
    )
    axis.set_xticks(np.arange(len(N_VALUES)), [rf"${n}$" for n in N_VALUES])
    axis.set_yticks(np.arange(len(Q_VALUES)), [rf"${q:.2f}$" for q in Q_VALUES])
    axis.set_xlabel(r"Data qubits $N$")
    axis.set_ylabel(r"Independent flip probability $q$")
    axis.set_title(r"Balanced-pattern noise tolerance")
    for q_index in range(len(Q_VALUES)):
        for n_index in range(len(N_VALUES)):
            value = matrix[q_index, n_index]
            axis.text(
                n_index,
                q_index,
                f"{value:.2f}",
                ha="center",
                va="center",
                color="white" if value < 0.58 else "black",
                fontsize=10,
            )
    colorbar = figure.colorbar(
        image,
        ax=axis,
        orientation="horizontal",
        location="bottom",
        shrink=0.78,
        aspect=36,
        pad=0.12,
        ticks=np.linspace(0.0, 1.0, 6),
    )
    colorbar.set_label(r"Optimized final fidelity $F(t_f)$")
    figure.savefig(FIGURES / "noise_tolerance_map.png", bbox_inches="tight")
    figure.savefig(FIGURES / "noise_tolerance_map.pdf", bbox_inches="tight")
    plt.close(figure)


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def save_constraint_comparison(rows: list[dict[str, object]]) -> None:
    source_path = BOUNDED_SOURCE / "poster_summary.csv"
    if not source_path.exists():
        return
    bounded = read_csv(source_path)
    old = []
    new = []
    for n_qubits in N_VALUES:
        old_rows = [
            row
            for row in bounded
            if int(row["n_qubits"]) == n_qubits
            and row["separation_family"] == "balanced"
            and row["protocol"] == "optimized"
            and row["input_family"] == "independent_q"
            and np.isclose(float(row["noise_value"]), 0.20)
        ]
        old.append(float(old_rows[0]["final_target_fidelity"]))
        new.append(
            mean_metric(
                rows,
                "final_target_fidelity",
                n_qubits=n_qubits,
                protocol="optimized",
                input_family="independent_q",
                noise_value=0.20,
            )
        )
    configure_poster_style()
    figure, axis = plt.subplots(figsize=(7.2, 4.6))
    axis.plot(
        N_VALUES,
        old,
        color="#CC79A7",
        linestyle="--",
        marker="s",
        label=r"Previous: $T/\Gamma\leq1.5$, joint separations",
    )
    axis.plot(
        N_VALUES,
        new,
        color="#0072B2",
        marker="o",
        label=r"Current: unbounded $T$, balanced only",
    )
    axis.set_xlabel(r"Data qubits $N$")
    axis.set_ylabel(r"Optimized fidelity $F(t_f)$ at $q=0.20$")
    axis.set_xticks(N_VALUES)
    axis.set_ylim(0.62, 1.01)
    axis.legend(frameon=False, loc="lower right")
    axis.set_title(r"Comparison with the previous joint-separation study")
    figure.tight_layout()
    figure.savefig(FIGURES / "temperature_constraint_comparison.png", bbox_inches="tight")
    figure.savefig(FIGURES / "temperature_constraint_comparison.pdf", bbox_inches="tight")
    plt.close(figure)


def write_report(
    metrics: list[dict[str, object]],
    optimizations: list[dict[str, object]],
    controls: list[dict[str, object]],
    runtime: float,
) -> None:
    q20 = [
        mean_metric(
            metrics,
            "final_target_fidelity",
            n_qubits=n,
            protocol="optimized",
            input_family="independent_q",
            noise_value=0.20,
        )
        for n in N_VALUES
    ]
    maximum_temperature = max(float(row["T"]) for row in controls)
    max_norm = max(float(row["maximum_probability_error"]) for row in metrics)
    min_population = min(float(row["minimum_population"]) for row in metrics)
    maximum_memory_spread, maximum_objective_gap = numerical_audit(
        metrics, optimizations, settings()
    )
    overlaps = coincident_pairs(controls)
    overlap_text = (
        ", ".join(f"N={left} and N={right}" for left, right in overlaps)
        if overlaps
        else "none"
    )
    lines = [
        "# Balanced two-memory scaling with unbounded temperature",
        "",
        "## Summary",
        "",
        "This study uses only balanced memory separation, $d_{\\mathrm{eff}}=N/2$, and parameterizes temperature as",
        "",
        "$$",
        "T(t)=10^{-6}\\Gamma+1.5\\Gamma\\,\\operatorname{softplus}[z(t)].",
        "$$",
        "",
        "The softplus coordinate is not projected and has no upper bound. The factor $1.5\\Gamma$ is a coordinate and smoothness-reference scale, not a constraint. The bounded parity control remains $0.25\\leq K/\\Gamma\\leq4$.",
        "",
        f"Five optimizations and {len(metrics)} validated cue/memory/protocol cases completed in {runtime:.1f} s. The largest optimized temperature knot was ${maximum_temperature:.6g}\\Gamma$.",
        "",
        f"At $q=0.20$, optimized fidelity changes from {q20[0]:.4f} at $N=4$ to {q20[-1]:.4f} at $N=12$.",
        "",
        "## Figures",
        "",
        "![Scaling](figures/balanced_noise_scaling.png)",
        "",
        "![Controls](figures/optimal_controls.png)",
        "",
        "![Noise map](figures/noise_tolerance_map.png)",
        "",
        "![Exact radius](figures/balanced_exact_radius.png)",
        "",
        "## Control-plot visibility",
        "",
        f"Exact coincident schedules: {overlap_text}. Every $N$ is assigned its own color, dash pattern, and marker. When curves coincide, a dashed/dotted overlay leaves the underlying solid curve visible and the figure explicitly identifies the overlap. The temperature panel uses a linear scale over the realized controls; the much smaller $10^{{-6}}\\Gamma$ numerical floor is annotated instead of reserving six empty logarithmic decades.",
        "",
        "## Context for the previous-run comparison",
        "",
        "The comparison figure is contextual rather than a controlled ablation: the previous run used the temperature ceiling and joint low/balanced-separation training, whereas this run uses an unbounded temperature coordinate and balanced-only training. The direct evidence about the ceiling is that an explicit hot start explored temperatures above $1.5\\Gamma$, yet every selected optimum remained below $0.362\\Gamma$; the removed ceiling was therefore inactive at the reported optima.",
        "",
        "## Numerical audit",
        "",
        f"Maximum probability error: ${max_norm:.3e}$. Minimum population: ${min_population:.3e}$. The largest memory-label symmetry difference was ${maximum_memory_spread:.3e}$, and the largest discrete-optimization versus continuous-validation objective gap was ${maximum_objective_gap:.3e}$.",
        "",
        "`results/metrics.csv` retains every memory-resolved fidelity case; `results/poster_summary.csv` averages only the two exactly symmetric target labels. Both optimized knot controls and dense piecewise-linear schedules are exported.",
    ]
    (HERE / "BALANCED_UNBOUNDED_REPORT.md").write_text(
        "\n".join(lines) + "\n", encoding="utf-8"
    )


def main() -> None:
    RESULTS.mkdir(exist_ok=True)
    FIGURES.mkdir(exist_ok=True)
    study_settings = settings()
    write_csv(RESULTS / "patterns.csv", pattern_rows())
    metrics: list[dict[str, object]] = []
    optimizations: list[dict[str, object]] = []
    controls: list[dict[str, object]] = []
    previous_knots: np.ndarray | None = None
    started_all = time.perf_counter()

    for n_qubits in N_VALUES:
        pair, problem = balanced_problem(n_qubits, study_settings)
        optimizer = UnboundedTemperatureOptimizer(
            ((problem, training_tasks(problem)),)
        )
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
        controls.extend(control_rows(n_qubits, FAMILY, problem, optimized.knots))
        tasks = evaluation_tasks(problem)
        for protocol, knots in (
            ("baseline", optimizer.baseline_knots()),
            ("optimized", optimized.knots),
        ):
            trajectory = problem.simulate_batch(knots, tasks)
            metrics.extend(
                metric_rows_for_trajectory(
                    n_qubits=n_qubits,
                    separation="balanced",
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
        write_csv(RESULTS / "control_schedules.partial.csv", controls)
        print(
            f"balanced N={n_qubits:2d} objective={optimized.objective:.6f} "
            f"max_T={np.max(optimized.knots[:, 0]):.6g} runtime={elapsed:.1f}s",
            flush=True,
        )

    runtime = time.perf_counter() - started_all
    summary = poster_summary_rows(metrics)
    dense = dense_control_rows(controls)
    write_csv(RESULTS / "metrics.csv", metrics)
    write_csv(RESULTS / "poster_summary.csv", summary)
    write_csv(RESULTS / "optimization_summary.csv", optimizations)
    write_csv(RESULTS / "control_schedules.csv", controls)
    write_csv(RESULTS / "dense_control_schedules.csv", dense)
    for name in (
        "metrics.partial.csv",
        "optimization_summary.partial.csv",
        "control_schedules.partial.csv",
    ):
        path = RESULTS / name
        if path.exists():
            path.unlink()

    save_control_figure(controls)
    save_scaling_figure(metrics)
    save_n4_figure(metrics)
    save_exact_radius_figure(metrics)
    save_heatmap(metrics)
    save_constraint_comparison(metrics)
    write_report(metrics, optimizations, controls, runtime)
    maximum_memory_spread, maximum_objective_gap = numerical_audit(
        metrics, optimizations, study_settings
    )
    metadata = {
        "study": "balanced two-memory scaling with positive unbounded temperature",
        "n_values": N_VALUES,
        "separation": "balanced, d_eff=N/2",
        "temperature_lower_bound": T_MIN,
        "temperature_upper_bound": None,
        "temperature_parameterization": "T_min + 1.5 softplus(z)",
        "temperature_regularization_reference_scale": T_REFERENCE_SCALE,
        "K_bounds": study_settings.k_bounds,
        "optimization_starts": "retrieval-freeze, hot-above-old-ceiling, inherited when available",
        "metric_rows": len(metrics),
        "poster_summary_rows": len(summary),
        "control_rows": len(controls),
        "dense_control_rows": len(dense),
        "runtime_seconds": runtime,
        "maximum_optimized_temperature": max(float(row["T"]) for row in controls),
        "coincident_schedule_pairs": coincident_pairs(controls),
        "maximum_normalization_error": max(float(row["maximum_probability_error"]) for row in metrics),
        "minimum_population": min(float(row["minimum_population"]) for row in metrics),
        "maximum_memory_symmetry_difference": maximum_memory_spread,
        "maximum_discrete_vs_continuous_objective_gap": maximum_objective_gap,
    }
    (RESULTS / "metadata.json").write_text(
        json.dumps(metadata, indent=2), encoding="utf-8"
    )
    print(
        f"Generated {len(optimizations)} optimizations, {len(metrics)} metrics, "
        f"{len(controls)} control knots, and {len(list(FIGURES.glob('*.png')))} figures "
        f"in {runtime:.1f}s.",
        flush=True,
    )


if __name__ == "__main__":
    main()
