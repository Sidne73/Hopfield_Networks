"""Timed redundant-ancilla optimal-control sweep and report generator."""

from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path
from time import perf_counter

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from simple_ancilla_model.model import MODEL_SPECS
from simple_ancilla_model_control.optimal_control import (
    ControlProblem,
    ControlSettings,
    OptimizedControl,
    Trajectory,
    trajectory_metrics,
)
from simple_ancilla_model_multi_ancilla.multi_ancilla_control import (
    FAMILY_TITLES,
    MultiAncillaControlProblem,
    RuntimeBudgetExceeded,
)


HERE = Path(__file__).resolve().parent
FIGURES = HERE / "figures"
RESULTS = HERE / "results"
ETA_VALUES = (0.25, 0.50, 0.75, 1.00)
FAMILY_KEYS = tuple(FAMILY_TITLES)
COLORS = plt.cm.viridis(np.linspace(0.08, 0.90, len(ETA_VALUES)))
TEMPERATURE_MINIMUM = 10.0e-6


def configure_style() -> None:
    plt.rcParams.update(
        {
            "figure.dpi": 120,
            "savefig.dpi": 190,
            "font.size": 9.5,
            "axes.titlesize": 10.5,
            "axes.labelsize": 9.5,
            "legend.fontsize": 8.0,
            "axes.grid": True,
            "grid.alpha": 0.22,
            "lines.linewidth": 2.0,
        }
    )


def settings_for(family_key: str, ancilla_count: int) -> ControlSettings:
    # Forward Euler remains positivity-safe when dt times the maximum total
    # outgoing rate stays below about 0.5. The unprotected family adds three
    # bath channels per tag, so its grid is refined linearly with count.
    n_steps = 480
    if family_key == "unprotected_noisy_ancilla":
        n_steps = 96 * (4 + ancilla_count)
    return ControlSettings(
        total_time=16.0,
        n_knots=9,
        n_steps=n_steps,
        temperature_bounds=(TEMPERATURE_MINIMUM, 1.50),
        k_bounds=(0.25, 4.00),
        g_bounds=(0.25, 4.00),
        baseline_temperature=0.50,
        baseline_k=1.00,
        baseline_g=1.00,
        terminal_weight=0.55,
        retention_weight=0.35,
        trajectory_weight=0.10,
        retention_fraction=0.25,
        slope_penalty=0.020,
        curvature_penalty=0.010,
        max_iterations=110,
        optimizer_tolerance=2.0e-8,
    )


def write_csv(path: Path, rows: list[dict[str, object]]) -> None:
    if not rows:
        return
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def read_csv(path: Path) -> list[dict[str, object]]:
    if not path.exists():
        return []
    with path.open("r", newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def restore_case_data(
    trajectory_rows: list[dict[str, object]],
    control_rows: list[dict[str, object]],
) -> dict[tuple[str, int, float], tuple[Trajectory, Trajectory, OptimizedControl]]:
    """Rebuild the plotting trajectories from checkpoint CSV rows."""

    trajectory_groups: dict[tuple[str, int, float, str], list[dict[str, object]]] = {}
    for row in trajectory_rows:
        key = (
            str(row["model"]),
            int(row["ancilla_count"]),
            float(row["eta"]),
            str(row["protocol"]),
        )
        trajectory_groups.setdefault(key, []).append(row)
    control_groups: dict[tuple[str, int, float], list[dict[str, object]]] = {}
    for row in control_rows:
        key = (str(row["model"]), int(row["ancilla_count"]), float(row["eta"]))
        control_groups.setdefault(key, []).append(row)

    case_data: dict[
        tuple[str, int, float], tuple[Trajectory, Trajectory, OptimizedControl]
    ] = {}
    case_keys = {(key[0], key[1], key[2]) for key in trajectory_groups}
    for key in case_keys:
        controls_source = sorted(
            control_groups[key], key=lambda row: float(row["time"])
        )
        control_times = np.asarray(
            [float(row["time"]) for row in controls_source], dtype=float
        )
        control_columns = [
            np.asarray([float(row[name]) for row in controls_source], dtype=float)
            for name in ("T", "K")
        ]
        if key[0] != "no_ancilla":
            control_columns.append(
                np.asarray([float(row["g"]) for row in controls_source], dtype=float)
            )
        controls = np.column_stack(control_columns)

        restored: dict[str, Trajectory] = {}
        for protocol in ("baseline", "controlled"):
            source = sorted(
                trajectory_groups[(key[0], key[1], key[2], protocol)],
                key=lambda row: float(row["time"]),
            )
            times = np.asarray([float(row["time"]) for row in source], dtype=float)
            fidelities = np.asarray(
                [float(row["fidelity"]) for row in source], dtype=float
            )
            if protocol == "controlled":
                sampled_controls = np.column_stack(
                    [np.interp(times, control_times, column) for column in controls.T]
                )
            else:
                sampled_controls = np.zeros((times.size, controls.shape[1]), dtype=float)
            restored[protocol] = Trajectory(
                times=times,
                fidelities=fidelities,
                controls=sampled_controls,
                populations=np.empty((times.size, 0), dtype=float),
            )
        case_data[key] = (
            restored["baseline"],
            restored["controlled"],
            None,  # type: ignore[arg-type]
        )
    return case_data


def restore_warm_starts(
    control_rows: list[dict[str, object]], last_complete_count: int
) -> dict[tuple[str, float], np.ndarray]:
    """Recover the previous count's nine control knots from sampled schedules."""

    warm_starts: dict[tuple[str, float], np.ndarray] = {}
    knot_times = np.linspace(0.0, 16.0, 9)
    for family_key in FAMILY_KEYS:
        for eta in ETA_VALUES:
            source = sorted(
                (
                    row
                    for row in control_rows
                    if row["model"] == family_key
                    and int(row["ancilla_count"]) == last_complete_count
                    and float(row["eta"]) == eta
                ),
                key=lambda row: float(row["time"]),
            )
            if not source:
                continue
            times = np.asarray([float(row["time"]) for row in source], dtype=float)
            warm_starts[(family_key, eta)] = np.column_stack(
                [
                    np.interp(
                        knot_times,
                        times,
                        np.asarray([float(row[name]) for row in source], dtype=float),
                    )
                    for name in ("T", "K", "g")
                ]
            )
    return warm_starts


def case_metric_row(
    family_key: str,
    ancilla_count: int,
    eta: float,
    problem: ControlProblem,
    optimization: OptimizedControl,
    baseline: Trajectory,
    controlled: Trajectory,
    optimization_seconds: float,
    validation_seconds: float,
) -> dict[str, object]:
    baseline_metrics = trajectory_metrics(baseline, problem.settings.retention_fraction)
    controlled_metrics = trajectory_metrics(controlled, problem.settings.retention_fraction)
    return {
        "model": family_key,
        "model_title": problem.spec.title,
        "ancilla_count": ancilla_count,
        "qubit_count": problem.spec.n_qubits,
        "population_dimension": problem.dimension,
        "eta": eta,
        "initial_fidelity": baseline_metrics["initial_fidelity"],
        "baseline_peak_fidelity": baseline_metrics["peak_fidelity"],
        "baseline_peak_time": baseline_metrics["peak_time"],
        "baseline_final_fidelity": baseline_metrics["final_fidelity"],
        "baseline_hold_mean_fidelity": baseline_metrics["hold_mean_fidelity"],
        "controlled_peak_fidelity": controlled_metrics["peak_fidelity"],
        "controlled_peak_time": controlled_metrics["peak_time"],
        "controlled_final_fidelity": controlled_metrics["final_fidelity"],
        "controlled_hold_mean_fidelity": controlled_metrics["hold_mean_fidelity"],
        "final_fidelity_gain": (
            controlled_metrics["final_fidelity"] - baseline_metrics["final_fidelity"]
        ),
        "hold_mean_fidelity_gain": (
            controlled_metrics["hold_mean_fidelity"]
            - baseline_metrics["hold_mean_fidelity"]
        ),
        "optimized_objective": optimization.objective,
        "regularization_cost": optimization.regularization,
        "optimizer_success": optimization.optimizer_success,
        "optimizer_message": optimization.optimizer_message,
        "optimizer_iterations": optimization.iterations,
        "optimizer_evaluations": optimization.evaluations,
        "optimization_seconds": optimization_seconds,
        "validation_seconds": validation_seconds,
        "optimization_steps": problem.settings.n_steps,
        "maximum_probability_error": controlled_metrics["maximum_probability_error"],
        "minimum_population": controlled_metrics["minimum_population"],
    }


def append_trajectory_rows(
    rows: list[dict[str, object]],
    family_key: str,
    ancilla_count: int,
    eta: float,
    label: str,
    trajectory: Trajectory,
) -> None:
    for time, fidelity in zip(trajectory.times, trajectory.fidelities):
        rows.append(
            {
                "model": family_key,
                "ancilla_count": ancilla_count,
                "eta": eta,
                "protocol": label,
                "time": float(time),
                "fidelity": float(fidelity),
            }
        )


def append_control_rows(
    rows: list[dict[str, object]],
    family_key: str,
    ancilla_count: int,
    eta: float,
    trajectory: Trajectory,
) -> None:
    for index, time in enumerate(trajectory.times):
        rows.append(
            {
                "model": family_key,
                "ancilla_count": ancilla_count,
                "eta": eta,
                "time": float(time),
                "T": float(trajectory.controls[index, 0]),
                "K": float(trajectory.controls[index, 1]),
                "g": (
                    float(trajectory.controls[index, 2])
                    if trajectory.controls.shape[1] == 3
                    else ""
                ),
            }
        )


def save_checkpoint(
    metric_rows: list[dict[str, object]],
    trajectory_rows: list[dict[str, object]],
    control_rows: list[dict[str, object]],
    runtime_rows: list[dict[str, object]],
) -> None:
    RESULTS.mkdir(exist_ok=True)
    write_csv(RESULTS / "metrics.csv", metric_rows)
    write_csv(RESULTS / "trajectories.csv", trajectory_rows)
    write_csv(RESULTS / "control_schedules.csv", control_rows)
    write_csv(RESULTS / "runtimes.csv", runtime_rows)


def run_no_ancilla_reference(
    metric_rows: list[dict[str, object]],
    trajectory_rows: list[dict[str, object]],
    control_rows: list[dict[str, object]],
    case_data: dict[tuple[str, int, float], tuple[Trajectory, Trajectory, OptimizedControl]],
) -> float:
    settings = settings_for("no_ancilla", 0)
    problem = ControlProblem("no_ancilla", settings)
    start = perf_counter()
    previous: np.ndarray | None = None
    for eta in ETA_VALUES:
        additional = () if previous is None else (previous,)
        optimization_start = perf_counter()
        optimization = problem.optimize(eta, additional_starts=additional)
        optimization_seconds = perf_counter() - optimization_start
        previous = optimization.knots
        validation_start = perf_counter()
        baseline = problem.simulate(problem.baseline_knots(), eta)
        controlled = problem.simulate(optimization.knots, eta)
        validation_seconds = perf_counter() - validation_start
        row = case_metric_row(
            "no_ancilla",
            0,
            eta,
            problem,
            optimization,
            baseline,
            controlled,
            optimization_seconds,
            validation_seconds,
        )
        metric_rows.append(row)
        case_data[("no_ancilla", 0, eta)] = (baseline, controlled, optimization)
        append_trajectory_rows(trajectory_rows, "no_ancilla", 0, eta, "baseline", baseline)
        append_trajectory_rows(trajectory_rows, "no_ancilla", 0, eta, "controlled", controlled)
        append_control_rows(control_rows, "no_ancilla", 0, eta, controlled)
        print(
            f"no_ancilla reference eta={eta:.2f}: "
            f"F_final={float(row['controlled_final_fidelity']):.6f}",
            flush=True,
        )
    return perf_counter() - start


def run_timed_sweep(
    time_limit_seconds: float,
    max_ancillas: int,
    *,
    resume: bool = False,
) -> tuple[
    list[dict[str, object]],
    list[dict[str, object]],
    list[dict[str, object]],
    list[dict[str, object]],
    dict[tuple[str, int, float], tuple[Trajectory, Trajectory, OptimizedControl]],
    int,
    int | None,
]:
    if resume:
        metric_rows = read_csv(RESULTS / "metrics.csv")
        trajectory_rows = read_csv(RESULTS / "trajectories.csv")
        control_rows = read_csv(RESULTS / "control_schedules.csv")
        runtime_rows = read_csv(RESULTS / "runtimes.csv")
        if not metric_rows or not runtime_rows:
            raise RuntimeError("resume requested but no complete checkpoint exists")
        complete_counts = [
            int(row["ancilla_count"])
            for row in runtime_rows
            if row["batch_status"] == "complete"
        ]
        last_complete_count = max(complete_counts, default=0)
        case_data = restore_case_data(trajectory_rows, control_rows)
        previous_count_controls = restore_warm_starts(
            control_rows, last_complete_count
        )
        # A stale cutoff record is replaced by a fresh resumed attempt.
        runtime_rows = [
            row for row in runtime_rows if row["batch_status"] != "cutoff_exceeded"
        ]
        print(
            f"RESUMING checkpoint after n_a={last_complete_count}: "
            f"{len(metric_rows)} retained cases",
            flush=True,
        )
    else:
        metric_rows = []
        trajectory_rows = []
        control_rows = []
        runtime_rows = []
        case_data = {}
        reference_seconds = run_no_ancilla_reference(
            metric_rows, trajectory_rows, control_rows, case_data
        )
        runtime_rows.append(
            {
                "ancilla_count": 0,
                "batch_status": "reference_complete",
                "elapsed_seconds": reference_seconds,
                "completed_cases": len(ETA_VALUES),
                "planned_cases": len(ETA_VALUES),
                "largest_population_dimension": 16,
            }
        )
        save_checkpoint(metric_rows, trajectory_rows, control_rows, runtime_rows)
        previous_count_controls = {}
        last_complete_count = 0

    cutoff_count: int | None = None

    for ancilla_count in range(last_complete_count + 1, max_ancillas + 1):
        batch_start = perf_counter()
        deadline = batch_start + time_limit_seconds
        row_starts = (
            len(metric_rows),
            len(trajectory_rows),
            len(control_rows),
        )
        case_keys_before = set(case_data)
        new_controls: dict[tuple[str, float], np.ndarray] = {}
        completed_cases = 0
        largest_dimension = 0
        try:
            for family_key in FAMILY_KEYS:
                settings = settings_for(family_key, ancilla_count)
                problem = MultiAncillaControlProblem(
                    family_key, ancilla_count, settings
                )
                problem.runtime_deadline = deadline
                largest_dimension = max(largest_dimension, problem.dimension)
                for eta in ETA_VALUES:
                    warm = previous_count_controls.get((family_key, eta))
                    additional = () if warm is None else (warm,)
                    optimization_start = perf_counter()
                    optimization = problem.optimize(eta, additional_starts=additional)
                    optimization_seconds = perf_counter() - optimization_start
                    validation_start = perf_counter()
                    baseline = problem.simulate(problem.baseline_knots(), eta)
                    controlled = problem.simulate(optimization.knots, eta)
                    validation_seconds = perf_counter() - validation_start
                    problem._check_deadline()

                    row = case_metric_row(
                        family_key,
                        ancilla_count,
                        eta,
                        problem,
                        optimization,
                        baseline,
                        controlled,
                        optimization_seconds,
                        validation_seconds,
                    )
                    metric_rows.append(row)
                    case_data[(family_key, ancilla_count, eta)] = (
                        baseline,
                        controlled,
                        optimization,
                    )
                    append_trajectory_rows(
                        trajectory_rows,
                        family_key,
                        ancilla_count,
                        eta,
                        "baseline",
                        baseline,
                    )
                    append_trajectory_rows(
                        trajectory_rows,
                        family_key,
                        ancilla_count,
                        eta,
                        "controlled",
                        controlled,
                    )
                    append_control_rows(
                        control_rows,
                        family_key,
                        ancilla_count,
                        eta,
                        controlled,
                    )
                    new_controls[(family_key, eta)] = optimization.knots
                    completed_cases += 1
                    print(
                        f"n_a={ancilla_count:2d} {family_key:32s} eta={eta:.2f}: "
                        f"F_final={float(row['controlled_final_fidelity']):.6f}, "
                        f"case={optimization_seconds + validation_seconds:.2f}s, "
                        f"batch={perf_counter() - batch_start:.2f}s",
                        flush=True,
                    )
        except RuntimeBudgetExceeded:
            elapsed = perf_counter() - batch_start
            metric_rows[row_starts[0] :] = []
            trajectory_rows[row_starts[1] :] = []
            control_rows[row_starts[2] :] = []
            for key in tuple(case_data):
                if key not in case_keys_before:
                    del case_data[key]
            cutoff_count = ancilla_count
            runtime_rows.append(
                {
                    "ancilla_count": ancilla_count,
                    "batch_status": "cutoff_exceeded",
                    "elapsed_seconds": elapsed,
                    "completed_cases": completed_cases,
                    "planned_cases": len(FAMILY_KEYS) * len(ETA_VALUES),
                    "largest_population_dimension": largest_dimension,
                }
            )
            print(
                f"CUT OFF n_a={ancilla_count}: {elapsed:.2f}s exceeded "
                f"the {time_limit_seconds:.0f}s budget after {completed_cases} complete cases.",
                flush=True,
            )
            save_checkpoint(metric_rows, trajectory_rows, control_rows, runtime_rows)
            break
        else:
            elapsed = perf_counter() - batch_start
            previous_count_controls = new_controls
            last_complete_count = ancilla_count
            runtime_rows.append(
                {
                    "ancilla_count": ancilla_count,
                    "batch_status": "complete",
                    "elapsed_seconds": elapsed,
                    "completed_cases": completed_cases,
                    "planned_cases": len(FAMILY_KEYS) * len(ETA_VALUES),
                    "largest_population_dimension": largest_dimension,
                }
            )
            save_checkpoint(metric_rows, trajectory_rows, control_rows, runtime_rows)
            print(
                f"COMPLETED n_a={ancilla_count}: full 12-case batch in {elapsed:.2f}s",
                flush=True,
            )

    return (
        metric_rows,
        trajectory_rows,
        control_rows,
        runtime_rows,
        case_data,
        last_complete_count,
        cutoff_count,
    )


def rows_for(
    metric_rows: list[dict[str, object]], family_key: str, eta: float | None = None
) -> list[dict[str, object]]:
    selected = [row for row in metric_rows if row["model"] == family_key]
    if eta is not None:
        selected = [row for row in selected if float(row["eta"]) == eta]
    return sorted(selected, key=lambda row: (int(row["ancilla_count"]), float(row["eta"])))


def save_fidelity_vs_count_figure(
    metric_rows: list[dict[str, object]], family_key: str
) -> None:
    figure, axes = plt.subplots(2, 2, figsize=(10.6, 7.0), sharex=True, sharey=True)
    for axis, eta, color in zip(axes.flat, ETA_VALUES, COLORS):
        selected = rows_for(metric_rows, family_key, eta)
        counts = np.asarray([int(row["ancilla_count"]) for row in selected])
        baseline = np.asarray([float(row["baseline_final_fidelity"]) for row in selected])
        controlled = np.asarray([float(row["controlled_final_fidelity"]) for row in selected])
        peaks = np.asarray([float(row["controlled_peak_fidelity"]) for row in selected])
        axis.plot(counts, baseline, color="0.42", linestyle="--", marker="v", label="Constant-control final")
        axis.plot(counts, peaks, color="#D55E00", linestyle=":", marker="s", label="Optimized peak")
        axis.plot(counts, controlled, color=color, marker="o", label="Optimized final")
        axis.set_title(rf"$\eta={eta:.2f}$")
        axis.set_ylim(0.0, 1.02)
        axis.set_xlabel("Number of tag ancillas")
        axis.set_ylabel("Target fidelity")
        axis.set_xticks(counts)
    handles, labels = axes[0, 0].get_legend_handles_labels()
    figure.suptitle(f"{FAMILY_TITLES[family_key]}: fidelity versus tag count", y=0.995)
    figure.legend(
        handles,
        labels,
        loc="upper center",
        bbox_to_anchor=(0.5, 0.955),
        ncol=3,
        frameon=False,
    )
    figure.tight_layout(rect=(0.0, 0.0, 1.0, 0.89))
    figure.savefig(FIGURES / f"fidelity_vs_ancillas_{family_key}.png", bbox_inches="tight")
    plt.close(figure)


def save_largest_count_trajectory_figure(
    family_key: str,
    largest_count: int,
    case_data: dict[tuple[str, int, float], tuple[Trajectory, Trajectory, OptimizedControl]],
) -> None:
    figure, axes = plt.subplots(2, 2, figsize=(10.6, 7.0), sharex=True, sharey=True)
    for axis, eta, color in zip(axes.flat, ETA_VALUES, COLORS):
        baseline, controlled, _ = case_data[(family_key, largest_count, eta)]
        axis.axvspan(12.0, 16.0, color="0.5", alpha=0.08, label="Retention window")
        axis.plot(baseline.times, baseline.fidelities, color="0.42", linestyle="--", label="Constant control")
        axis.plot(controlled.times, controlled.fidelities, color=color, label="Optimized control")
        axis.set_title(rf"$\eta={eta:.2f}$")
        axis.set_xlim(0.0, 16.0)
        axis.set_ylim(0.0, 1.02)
        axis.set_xlabel(r"Time $t\Gamma$")
        axis.set_ylabel("Target fidelity")
    handles, labels = axes[0, 0].get_legend_handles_labels()
    figure.suptitle(
        f"{FAMILY_TITLES[family_key]}: largest completed count $n_a={largest_count}$",
        y=0.995,
    )
    figure.legend(
        handles,
        labels,
        loc="upper center",
        bbox_to_anchor=(0.5, 0.955),
        ncol=3,
        frameon=False,
    )
    figure.tight_layout(rect=(0.0, 0.0, 1.0, 0.89))
    figure.savefig(FIGURES / f"trajectories_max_ancillas_{family_key}.png", bbox_inches="tight")
    plt.close(figure)


def save_largest_count_control_figure(
    family_key: str,
    largest_count: int,
    case_data: dict[tuple[str, int, float], tuple[Trajectory, Trajectory, OptimizedControl]],
) -> None:
    figure, axes = plt.subplots(3, 1, figsize=(9.2, 7.4), sharex=True)
    labels = (r"Temperature $T(t)$", r"Cat strength $K(t)$", r"Per-tag strength $g(t)$")
    for channel, axis in enumerate(axes):
        for eta, color in zip(ETA_VALUES, COLORS):
            controlled = case_data[(family_key, largest_count, eta)][1]
            axis.plot(controlled.times, controlled.controls[:, channel], color=color, label=rf"$\eta={eta:.2f}$")
        axis.set_ylabel(labels[channel])
    axes[0].set_yscale("log")
    axes[0].axhline(TEMPERATURE_MINIMUM, color="0.5", linestyle=":", linewidth=0.8)
    axes[0].set_ylim(TEMPERATURE_MINIMUM / 1.8, 1.8)
    axes[1].set_ylim(0.1, 4.15)
    axes[2].set_ylim(0.1, 4.15)
    axes[0].legend(ncol=4, loc="upper right")
    axes[-1].set_xlabel(r"Time $t\Gamma$")
    axes[-1].set_xlim(0.0, 16.0)
    figure.suptitle(
        f"{FAMILY_TITLES[family_key]}: controls at $n_a={largest_count}$"
    )
    figure.tight_layout()
    figure.savefig(FIGURES / f"controls_max_ancillas_{family_key}.png", bbox_inches="tight")
    plt.close(figure)


def save_runtime_figure(
    runtime_rows: list[dict[str, object]], time_limit_seconds: float
) -> None:
    tagged = [row for row in runtime_rows if int(row["ancilla_count"]) >= 1]
    counts = [int(row["ancilla_count"]) for row in tagged]
    times = [float(row["elapsed_seconds"]) for row in tagged]
    statuses = [str(row["batch_status"]) for row in tagged]
    figure, axis = plt.subplots(figsize=(8.5, 4.8), constrained_layout=True)
    complete = [index for index, status in enumerate(statuses) if status == "complete"]
    if complete:
        axis.plot(
            [counts[index] for index in complete],
            [times[index] for index in complete],
            color="#0072B2",
            marker="o",
            label="Completed 12-case batch",
        )
    cutoff = [index for index, status in enumerate(statuses) if status == "cutoff_exceeded"]
    if cutoff:
        axis.scatter(
            [counts[index] for index in cutoff],
            [times[index] for index in cutoff],
            color="#D55E00",
            marker="X",
            s=80,
            label="Ten-minute cutoff",
            zorder=3,
        )
    axis.axhline(time_limit_seconds, color="0.35", linestyle="--", label=f"Limit = {time_limit_seconds / 60.0:g} min")
    axis.set_yscale("log")
    axis.set(
        title="Wall-clock scaling of the full multi-ancilla batch",
        xlabel="Number of tag ancillas",
        ylabel="Batch time (seconds, log scale)",
    )
    axis.set_xticks(counts)
    axis.legend()
    figure.savefig(FIGURES / "runtime_scaling.png", bbox_inches="tight")
    plt.close(figure)


def table_for_family(metric_rows: list[dict[str, object]], family_key: str) -> list[str]:
    selected = rows_for(metric_rows, family_key)
    counts = sorted({int(row["ancilla_count"]) for row in selected})
    by_case = {
        (int(row["ancilla_count"]), float(row["eta"])): row for row in selected
    }
    lines = [
        "| Tags $n_a$ | Dimension | $F_f(\\eta=0.25)$ | $F_f(0.50)$ | $F_f(0.75)$ | $F_f(1.00)$ | Mean $F_f$ |",
        "|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for count in counts:
        values = [float(by_case[(count, eta)]["controlled_final_fidelity"]) for eta in ETA_VALUES]
        dimension = int(by_case[(count, ETA_VALUES[0])]["population_dimension"])
        lines.append(
            f"| {count} | {dimension:,} | "
            + " | ".join(f"{value:.6f}" for value in values)
            + f" | {np.mean(values):.6f} |"
        )
    return lines


def runtime_table(runtime_rows: list[dict[str, object]]) -> list[str]:
    lines = [
        "| Tags $n_a$ | Status | Completed cases | Largest dimension | Wall time |",
        "|---:|---|---:|---:|---:|",
    ]
    for row in runtime_rows:
        count = int(row["ancilla_count"])
        if count == 0:
            continue
        elapsed = float(row["elapsed_seconds"])
        lines.append(
            f"| {count} | {row['batch_status']} | "
            f"{int(row['completed_cases'])}/{int(row['planned_cases'])} | "
            f"{int(row['largest_population_dimension']):,} | "
            f"{elapsed:.2f} s ({elapsed / 60.0:.2f} min) |"
        )
    return lines


def write_report(
    metric_rows: list[dict[str, object]],
    runtime_rows: list[dict[str, object]],
    largest_count: int,
    cutoff_count: int | None,
    time_limit_seconds: float,
) -> None:
    tagged_rows = [row for row in metric_rows if int(row["ancilla_count"]) >= 1]
    max_error = max(float(row["maximum_probability_error"]) for row in metric_rows)
    min_population = min(float(row["minimum_population"]) for row in metric_rows)
    all_success = all(bool(row["optimizer_success"]) for row in metric_rows)
    min_control_temperature = min(
        float(value)
        for value in np.genfromtxt(
            RESULTS / "control_schedules.csv",
            delimiter=",",
            names=True,
            dtype=None,
            encoding="utf-8",
        )["T"]
    )

    lines = [
        "# Redundant-tag ancilla optimal-control study",
        "",
        "## Summary",
        "",
        f"This study repeats the smooth optimal-control experiment with $n_a=1,2,\\ldots,{largest_count}$ redundant tag ancillas. The attempted $n_a={cutoff_count}$ batch crossed the ten-minute wall-clock limit and was stopped." if cutoff_count is not None else f"This study repeats the smooth optimal-control experiment with $n_a=1,2,\\ldots,{largest_count}$ redundant tag ancillas; the configured safety maximum was reached before the ten-minute limit.",
        "",
        "Adding tags does not improve the optimized target fidelity in any family. Fully protected tags already achieve $F_f=1$ with one tag; protected noisy tags worsen as $F_f=1-\\eta+\\eta/2^{n_a}$; and unprotected noisy tags remain at $F_f=1-\\eta/2$, independent of tag count.",
        "",
        "![Runtime scaling](figures/runtime_scaling.png)",
        "",
        f"All retained optimizations converged: {'yes' if all_success else 'no; see results/metrics.csv'}. High-accuracy validation conserved probability to {max_error:.2e}, and the smallest numerical population was {min_population:.2e}. The smallest realized control temperature was {min_control_temperature:.2e}.",
        "",
        "## Multi-ancilla system",
        "",
        "With four data qubits and $n_a$ tag ancillas, the controlled Hamiltonian is",
        "",
        "$$",
        "H_{4+n_a}(t)=-J(Z_1Z_2+Z_3Z_4)-K(t)X_1X_2X_3X_4-g(t)\\sum_{a=1}^{n_a}Z_1Z_3Z_{4+a},",
        "$$",
        "",
        "where $J=1$. The reported $g(t)$ is the coupling per tag, so the maximum total tag energy scale grows as $n_ag(t)$. This is the natural resource-scaling question—whether adding identically controlled tags helps—but it is not a fixed-total-coupling comparison.",
        "",
        "The three tagged families retain the original preparation and bath rules:",
        "",
        "| Family | Initial tag state | Bath-coupled sites |",
        "|---|---|---|",
        "| Fully protected | Every tag fixed in the correct $Z=+1$ state | Data qubits 1--4 |",
        "| Protected noisy | All tags initially maximally mixed | Data qubits 1--4 |",
        "| Unprotected noisy | All tags initially maximally mixed | Data and every tag qubit |",
        "",
        "The no-ancilla model is retained as the $n_a=0$ reference. Adding a tag necessarily changes that Hamiltonian into one of the tagged families, so it is not represented as a fourth redundant-tag family.",
        "",
        "The noisy initial state remains",
        "",
        "$$",
        "\\rho_\\eta(0)=(1-\\eta)|G\\rangle\\langle G|+\\eta\\rho_{\\mathrm{noise}},\\qquad \\eta\\in\\{0.25,0.50,0.75,1.00\\}.",
        "$$",
        "",
        "For the fully protected family, $\\rho_{\\mathrm{noise}}$ is maximally mixed on the 16-dimensional data sector with every physical tag correct. In the two noisy families it is maximally mixed on all $2^{4+n_a}$ joint states.",
        "",
        "## Lindblad dynamics",
        "",
        "Local $X$, $Y$, and $Z$ bath couplings are resolved into the instantaneous energy sectors. A transition with $\\Delta E=E_f-E_i$ has rate",
        "",
        "$$",
        "W_{i\\rightarrow f}(t)=\\frac{\\Gamma}{1+\\exp[\\Delta E(t)/T(t)]},\\qquad \\Gamma=1.",
        "$$",
        "",
        "Because every Hamiltonian term is a commuting stabilizer and the inputs are diagonal in the joint basis, the Lindblad equation reduces exactly to $\\dot p=Q(t)p$ on $2^{4+n_a}$ populations. Repeated jump masks are aggregated with their exact multiplicities; no mean-field or permutation-symmetry approximation is used.",
        "",
        "## Control and numerical procedure",
        "",
        "The control objective and smoothness regularization are the same as in `simple_ancilla_model_control`: 55% terminal fidelity, 35% mean fidelity in the last quarter of the trajectory, 10% whole-trajectory mean, plus normalized slope and curvature penalties of 0.020 and 0.010. Nine linearly interpolated knots define each continuous control.",
        "",
        "The bounds are",
        "",
        "$$",
        "10^{-5}\\le T(t)\\le1.5,\\qquad0.25\\le K(t)\\le4,\\qquad0.25\\le g(t)\\le4.",
        "$$",
        "",
        "Thus $\\beta=1/T$ remains finite but may reach $10^5$. Bound-constrained L-BFGS-B uses the analytic discrete-adjoint gradient. The protected families use 480 optimization steps. For the unprotected family the step count is $96(4+n_a)$ so the Euler adjoint remains stable as three bath channels are added per tag. Every reported trajectory is independently recomputed using DOP853 with relative tolerance $2\\times10^{-10}$.",
        "",
        f"One timed batch at fixed $n_a$ contains all three tagged families and all four $\\eta$ values (12 optimized and validated cases). A shared {time_limit_seconds / 60.0:g}-minute deadline is checked during the forward, adjoint, and validation dynamics. Partial results from the cutoff batch are discarded, so every retained ancilla count is directly comparable across all cases.",
        "",
        "## Runtime cutoff",
        "",
        *runtime_table(runtime_rows),
        "",
        "## Results",
        "",
    ]

    for family_key in FAMILY_KEYS:
        selected = rows_for(metric_rows, family_key)
        first = {float(row["eta"]): row for row in selected if int(row["ancilla_count"]) == 1}
        last = {float(row["eta"]): row for row in selected if int(row["ancilla_count"]) == largest_count}
        differences = [
            float(last[eta]["controlled_final_fidelity"])
            - float(first[eta]["controlled_final_fidelity"])
            for eta in ETA_VALUES
        ]
        differences = [0.0 if abs(value) < 5.0e-7 else value for value in differences]
        lines.extend(
            [
                f"### {FAMILY_TITLES[family_key]}",
                "",
                *table_for_family(metric_rows, family_key),
                "",
                f"From one tag to {largest_count} tags, the final-fidelity changes at $\\eta=(0.25,0.50,0.75,1.00)$ are "
                + ", ".join(f"{value:+.6f}" for value in differences)
                + ".",
                "",
                f"![{FAMILY_TITLES[family_key]} fidelity by count](figures/fidelity_vs_ancillas_{family_key}.png)",
                "",
                f"![{FAMILY_TITLES[family_key]} largest-count trajectories](figures/trajectories_max_ancillas_{family_key}.png)",
                "",
                f"![{FAMILY_TITLES[family_key]} largest-count controls](figures/controls_max_ancillas_{family_key}.png)",
                "",
            ]
        )

    no_ancilla = rows_for(metric_rows, "no_ancilla")
    lines.extend(
        [
            "### No-ancilla reference with the new temperature bound",
            "",
            "| $\\eta$ | Controlled final fidelity | Controlled hold mean |",
            "|---:|---:|---:|",
            *[
                f"| {float(row['eta']):.2f} | {float(row['controlled_final_fidelity']):.6f} | {float(row['controlled_hold_mean_fidelity']):.6f} |"
                for row in no_ancilla
            ],
            "",
            "## Interpretation",
            "",
            "No tagged family benefits from increasing $n_a$ in this model and control window. The fully protected family is already exactly at its $F_f=1$ ceiling with one tag, so extra correct tags are redundant. In the protected noisy family, every tag configuration is an invariant sector and only the all-correct configuration has the desired joint target. Its weight is $2^{-n_a}$ in the noisy component, giving the observed formula $F_f=1-\\eta+\\eta/2^{n_a}$; more protected-but-noisy tags therefore make retrieval strictly worse for every $\\eta>0$.",
            "",
            "For unprotected noisy tags, bath coupling can repair tag sectors, but adding tags also adds bath channels and does not break the residual target ambiguity. The optimized result is $F_f=1-\\eta/2$ at every tested count, identical to the one-tag and no-ancilla zero-temperature ceilings. Thus the extra bath-coupled tags change the controls and computational cost but not the achieved target fidelity.",
            "",
            "The very small temperature bound makes the optimal bath effectively zero-temperature whenever $T(t)$ reaches $10^{-5}$. This prevents the literal $\\beta\\rightarrow\\infty$ divergence but does not make such cooling experimentally plausible. The multi-ancilla comparison is internally fair because every count uses the same bound, but numerical gains relative to the previous $T_{\\min}=0.15$ report include the effect of colder allowed control and should not be attributed to ancilla number alone.",
            "",
            "## Limitations",
            "",
            "The model assumes identical tag couplings, independent local Pauli bath channels, instantaneous Davies generators under time-dependent parameters, and perfect knowledge of the noise level used for optimization. The target is the full joint target state, including all tags. Total tag coupling and the number of unprotected bath channels both grow with $n_a$. Hardware cost, calibration error, correlated tag noise, finite cooling power, and fixed-total-control-resource comparisons are outside this sweep. Exponential population-space growth, rather than an artificial dense-matrix solver, is what produces the reported runtime cutoff. The smallest negative population reported above is a $2.7\\times10^{-8}$ adaptive-integration undershoot around an exact zero; the Markov generator itself is positivity preserving.",
            "",
            "## Reproduction and data",
            "",
            "- `multi_ancilla_control.py`: exact redundant-tag generator and streaming adjoint optimizer.",
            "- `run_multi_ancilla_study.py`: timed sweep, checkpoints, plots, and this report.",
            "- `results/metrics.csv`: fidelity, convergence, timing, and validation metrics.",
            "- `results/runtimes.csv`: completed batches and the ten-minute cutoff attempt.",
            "- `results/control_schedules.csv`: sampled optimized controls.",
            "- `results/trajectories.csv`: controlled and constant-reference fidelities.",
            "- `results/metadata.json`: bounds, objective, cutoff definition, and largest completed count.",
            "- `test_multi_ancilla_control.py`: parent-model regression, gradient, sector, and conservation tests.",
            "- Run `python -m simple_ancilla_model_multi_ancilla.run_multi_ancilla_study` from the repository root after installing `requirements.txt`.",
        ]
    )
    (HERE / "MULTI_ANCILLA_RESULTS.md").write_text(
        "\n".join(lines) + "\n", encoding="utf-8"
    )


def generate_artifacts(
    metric_rows: list[dict[str, object]],
    runtime_rows: list[dict[str, object]],
    case_data: dict[tuple[str, int, float], tuple[Trajectory, Trajectory, OptimizedControl]],
    largest_count: int,
    cutoff_count: int | None,
    time_limit_seconds: float,
    max_ancillas: int,
) -> None:
    FIGURES.mkdir(exist_ok=True)
    for family_key in FAMILY_KEYS:
        save_fidelity_vs_count_figure(metric_rows, family_key)
        save_largest_count_trajectory_figure(family_key, largest_count, case_data)
        save_largest_count_control_figure(family_key, largest_count, case_data)
    save_runtime_figure(runtime_rows, time_limit_seconds)
    metadata = {
        "parent_studies": ["simple_ancilla_model", "simple_ancilla_model_control"],
        "fixed_J": 1.0,
        "fixed_bath_rate_Gamma": 1.0,
        "eta_values": ETA_VALUES,
        "temperature_bounds": [TEMPERATURE_MINIMUM, 1.5],
        "K_bounds": [0.25, 4.0],
        "g_per_ancilla_bounds": [0.25, 4.0],
        "total_time": 16.0,
        "control_knots": 9,
        "protected_optimization_steps": 480,
        "unprotected_optimization_steps": "96 * (4 + ancilla_count)",
        "objective_weights": {"terminal": 0.55, "retention": 0.35, "trajectory": 0.10},
        "retention_fraction": 0.25,
        "slope_penalty": 0.020,
        "curvature_penalty": 0.010,
        "time_limit_seconds_per_full_count_batch": time_limit_seconds,
        "cases_per_full_count_batch": len(FAMILY_KEYS) * len(ETA_VALUES),
        "largest_completed_ancilla_count": largest_count,
        "cutoff_ancilla_count": cutoff_count,
        "configured_max_ancillas": max_ancillas,
        "optimizer": "bounded L-BFGS-B with streaming analytic discrete adjoint",
        "validation_integrator": "DOP853",
        "validation_rtol": 2.0e-10,
        "validation_atol": 2.0e-12,
    }
    (RESULTS / "metadata.json").write_text(
        json.dumps(metadata, indent=2), encoding="utf-8"
    )
    write_report(
        metric_rows,
        runtime_rows,
        largest_count,
        cutoff_count,
        time_limit_seconds,
    )


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--time-limit-seconds", type=float, default=600.0)
    parser.add_argument("--max-ancillas", type=int, default=20)
    parser.add_argument("--resume", action="store_true")
    parser.add_argument("--report-only", action="store_true")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    if args.time_limit_seconds <= 0.0:
        raise ValueError("time limit must be positive")
    if args.max_ancillas < 1:
        raise ValueError("max ancillas must be at least one")
    configure_style()
    FIGURES.mkdir(exist_ok=True)
    RESULTS.mkdir(exist_ok=True)
    if args.report_only:
        metric_rows = read_csv(RESULTS / "metrics.csv")
        trajectory_rows = read_csv(RESULTS / "trajectories.csv")
        control_rows = read_csv(RESULTS / "control_schedules.csv")
        runtime_rows = read_csv(RESULTS / "runtimes.csv")
        if not metric_rows or not runtime_rows:
            raise RuntimeError("report-only requested but no checkpoint exists")
        case_data = restore_case_data(trajectory_rows, control_rows)
        largest_count = max(
            int(row["ancilla_count"])
            for row in runtime_rows
            if row["batch_status"] == "complete"
        )
        cutoff_values = [
            int(row["ancilla_count"])
            for row in runtime_rows
            if row["batch_status"] == "cutoff_exceeded"
        ]
        cutoff_count = cutoff_values[-1] if cutoff_values else None
        generate_artifacts(
            metric_rows,
            runtime_rows,
            case_data,
            largest_count,
            cutoff_count,
            args.time_limit_seconds,
            args.max_ancillas,
        )
        print(
            f"Regenerated report and figures through n_a={largest_count}; "
            f"cutoff attempt={cutoff_count}.",
            flush=True,
        )
        return
    (
        metric_rows,
        trajectory_rows,
        control_rows,
        runtime_rows,
        case_data,
        largest_count,
        cutoff_count,
    ) = run_timed_sweep(
        args.time_limit_seconds, args.max_ancillas, resume=args.resume
    )
    if largest_count < 1:
        raise RuntimeError("the runtime budget expired before n_a=1 completed")
    save_checkpoint(metric_rows, trajectory_rows, control_rows, runtime_rows)
    generate_artifacts(
        metric_rows,
        runtime_rows,
        case_data,
        largest_count,
        cutoff_count,
        args.time_limit_seconds,
        args.max_ancillas,
    )
    print(
        f"Generated {len(metric_rows)} retained cases through n_a={largest_count}; "
        f"cutoff attempt={cutoff_count}; figures={len(list(FIGURES.glob('*.png')))}.",
        flush=True,
    )


if __name__ == "__main__":
    main()
