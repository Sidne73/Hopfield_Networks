"""Fit and dynamically validate compact formulas for the ultracold controls."""

from __future__ import annotations

import csv
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from generic_two_memory_scaling.model import ControlSettings, LumpedTwoMemoryProblem, random_pattern_pair
from generic_two_memory_scaling_ultracold_no_ancilla.run_study import (
    COLORS,
    FAMILY,
    FIGURES,
    N_VALUES,
    RESULTS,
    T_MAX,
    T_MIN,
    configure_poster_style,
    distances_for_size,
    write_csv,
)
from no_ancilla_control_fits import fit_controls as fitting


HERE = Path(__file__).resolve().parent
SOURCE = RESULTS / "control_schedules.csv"
BOUNDS = {"T": (T_MIN, T_MAX), "K": (0.25, 4.00)}


def read_source() -> dict[int, dict[str, np.ndarray]]:
    grouped: dict[int, dict[str, list[float]]] = {}
    with SOURCE.open(newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            if row["model"] != FAMILY:
                continue
            n_qubits = int(row["n_qubits"])
            record = grouped.setdefault(n_qubits, {"time": [], "T": [], "K": []})
            record["time"].append(float(row["time"]))
            record["T"].append(float(row["T"]))
            record["K"].append(float(row["K"]))
    if set(grouped) != set(N_VALUES):
        raise RuntimeError(f"expected schedules for {N_VALUES}, found {sorted(grouped)}")
    return {
        n: {name: np.asarray(values, dtype=float) for name, values in record.items()}
        for n, record in grouped.items()
    }


def validate_dynamics(
    source: dict[int, dict[str, np.ndarray]],
    selected: dict[tuple[int, str], fitting.FitResult],
) -> list[dict[str, object]]:
    rows: list[dict[str, object]] = []
    study_settings = ControlSettings(temperature_bounds=(T_MIN, T_MAX))
    for n_qubits in N_VALUES:
        knots = np.column_stack((source[n_qubits]["T"], source[n_qubits]["K"]))
        analytic = fitting.control_callable(n_qubits, selected)
        for separation, distance in distances_for_size(n_qubits):
            seed = 2026080200 + 100 * n_qubits + distance
            patterns = random_pattern_pair(n_qubits, distance, seed)
            problem = LumpedTwoMemoryProblem(patterns, FAMILY, study_settings)
            radius = max(1, int(round(0.40 * patterns.effective_distance)))
            tasks = tuple(
                task
                for memory in (0, 1)
                for task in (
                    problem.independent_bit_flip_task(memory, 0.20),
                    problem.exact_radius_task(memory, radius),
                )
            )
            source_trajectory = problem.simulate_batch(
                knots, tasks, n_times=study_settings.n_steps + 1
            )
            _, analytic_populations = fitting.simulate_callable(problem, tasks, analytic)
            for task_index, task in enumerate(tasks):
                target = task.data_target
                source_fidelity = source_trajectory.populations[:, task_index] @ target
                analytic_fidelity = analytic_populations[:, task_index] @ target
                rows.append(
                    {
                        "n_qubits": n_qubits,
                        "separation": separation,
                        "hamming_distance": distance,
                        "memory": task.memory,
                        "input_family": task.input_family,
                        "noise_value": task.noise_value,
                        "source_terminal_fidelity": float(source_fidelity[-1]),
                        "analytic_terminal_fidelity": float(analytic_fidelity[-1]),
                        "terminal_difference_analytic_minus_source": float(analytic_fidelity[-1] - source_fidelity[-1]),
                        "max_absolute_trajectory_difference": float(np.max(np.abs(analytic_fidelity - source_fidelity))),
                        "source_weighted_fidelity_objective": float(problem.objective_weights @ source_fidelity),
                        "analytic_weighted_fidelity_objective": float(problem.objective_weights @ analytic_fidelity),
                        "objective_difference_analytic_minus_source": float(problem.objective_weights @ (analytic_fidelity - source_fidelity)),
                        "analytic_minimum_population": float(np.min(analytic_populations[:, task_index])),
                        "analytic_maximum_normalization_error": float(
                            np.max(np.abs(analytic_populations[:, task_index].sum(axis=1) - 1.0))
                        ),
                    }
                )
    return rows


def save_analytic_figure(
    source: dict[int, dict[str, np.ndarray]],
    selected: dict[tuple[int, str], fitting.FitResult],
) -> None:
    configure_poster_style()
    figure, axes = plt.subplots(2, 1, figsize=(10.8, 8.2), sharex=True)
    dense_time = np.linspace(0.0, 16.0, 601)
    for n_qubits in N_VALUES:
        callable_control = fitting.control_callable(n_qubits, selected)
        dense = np.asarray([callable_control(time) for time in dense_time])
        color = COLORS[n_qubits]
        axes[0].semilogy(dense_time, dense[:, 0], color=color, label=rf"$N={n_qubits}$")
        axes[0].scatter(source[n_qubits]["time"], source[n_qubits]["T"], color=color, edgecolor="white", zorder=3)
        axes[1].plot(dense_time, dense[:, 1], color=color)
        axes[1].scatter(source[n_qubits]["time"], source[n_qubits]["K"], color=color, edgecolor="white", zorder=3)
    axes[0].set_ylabel(r"Temperature $T/\Gamma$")
    axes[0].set_ylim(5.0e-7, 1.8)
    axes[0].set_title(r"(a) Analytic temperature fits and optimized knots")
    axes[0].legend(ncol=5, loc="upper center", frameon=False)
    axes[1].set_ylabel(r"Parity coupling $K/\Gamma$")
    axes[1].set_xlabel(r"Dimensionless time $\Gamma t$")
    axes[1].set_title(r"(b) Analytic parity-coupling fits and optimized knots")
    axes[1].set_ylim(0.15, 4.12)
    figure.suptitle(r"Compact analytic representation of the ultracold controls", y=0.995)
    figure.tight_layout()
    figure.savefig(FIGURES / "poster_analytic_control_fits.png", bbox_inches="tight")
    figure.savefig(FIGURES / "poster_analytic_control_fits.pdf", bbox_inches="tight")
    plt.close(figure)


def save_validation_figure(rows: list[dict[str, object]]) -> None:
    configure_poster_style()
    figure, axes = plt.subplots(1, 2, figsize=(11.4, 4.6))
    styles = {
        "independent_q": ("o", "#0072B2", r"Independent flips, $q=0.20$"),
        "exact_r": ("s", "#D55E00", r"Exact-radius cue"),
    }
    for family, (marker, color, label) in styles.items():
        subset = [row for row in rows if row["input_family"] == family]
        axes[0].scatter(
            [row["source_terminal_fidelity"] for row in subset],
            [row["analytic_terminal_fidelity"] for row in subset],
            marker=marker,
            color=color,
            label=label,
            alpha=0.78,
        )
        means = []
        maxima = []
        for n_qubits in N_VALUES:
            values = np.asarray(
                [
                    float(row["terminal_difference_analytic_minus_source"])
                    for row in subset
                    if int(row["n_qubits"]) == n_qubits
                ]
            )
            means.append(float(np.mean(values)))
            # Keep exact-zero/numerical-zero cases visible on the logarithmic
            # poster axis rather than silently dropping N values.
            maxima.append(max(float(np.max(np.abs(values))), 1.0e-16))
        axes[1].plot(N_VALUES, maxima, marker=marker, color=color, label=label)
    limits = (0.42, 1.01)
    axes[0].plot(limits, limits, color="0.3", linestyle="--", linewidth=1.2)
    axes[0].set_xlim(*limits)
    axes[0].set_ylim(*limits)
    axes[0].set_xlabel(r"Piecewise-linear fidelity $F(t_f)$")
    axes[0].set_ylabel(r"Analytic-control fidelity $F(t_f)$")
    axes[0].set_title(r"(a) Direct propagation comparison")
    axes[0].legend(frameon=False)
    axes[1].set_yscale("log")
    axes[1].set_xlabel(r"Data qubits $N$")
    axes[1].set_ylabel(r"Maximum $|\Delta F(t_f)|$")
    axes[1].set_xticks(N_VALUES)
    axes[1].set_title(r"(b) Terminal approximation error")
    axes[1].legend(frameon=False)
    figure.suptitle(r"Dynamic validation of the analytic controls")
    figure.tight_layout()
    figure.savefig(FIGURES / "poster_analytic_validation.png", bbox_inches="tight")
    figure.savefig(FIGURES / "poster_analytic_validation.pdf", bbox_inches="tight")
    plt.close(figure)


def write_report(
    selected: dict[tuple[int, str], fitting.FitResult],
    validation: list[dict[str, object]],
) -> None:
    terminal = np.asarray(
        [abs(float(row["terminal_difference_analytic_minus_source"])) for row in validation]
    )
    trajectory = np.asarray(
        [float(row["max_absolute_trajectory_difference"]) for row in validation]
    )
    objective = np.asarray(
        [abs(float(row["objective_difference_analytic_minus_source"])) for row in validation]
    )
    maximum_norm = max(float(row["analytic_maximum_normalization_error"]) for row in validation)
    minimum_population = min(float(row["analytic_minimum_population"]) for row in validation)
    lines = [
        "# Analytic fits to the ultralow-temperature controls",
        "",
        "## Summary",
        "",
        "Low-complexity bounded curves were selected from constant, affine, quadratic, cosine-ramp, exponential-relaxation, clipped-affine, and temperature-floor-exponential candidates. Selection uses dense bound checks, leave-one-knot-out prediction, and AICc; the seven optimized knots do not justify a high-degree interpolant.",
        "",
        f"Across {len(validation)} direct DOP853 propagations, the mean and worst terminal-fidelity changes are ${np.mean(terminal):.3e}$ and ${np.max(terminal):.3e}$. The maximum pointwise trajectory difference is ${np.max(trajectory):.3e}$ and the worst weighted-objective change is ${np.max(objective):.3e}$.",
        "",
        "Define normalized time $s=\\Gamma t/16$. Selected fits are:",
        "",
        "| $N$ | Control | Family | Formula | Coefficients | RMSE | LOO RMSE |",
        "|---:|:---:|---|---|---|---:|---:|",
    ]
    for n_qubits in N_VALUES:
        for control in ("T", "K"):
            fit = selected[(n_qubits, control)]
            lines.append(
                f"| {n_qubits} | {control} | `{fit.family}` | {fitting.formula_text(fit.family, control)} | {fitting.format_parameters(fit)} | {fit.rmse:.3e} | {fit.loo_rmse:.3e} |"
            )
    lines += [
        "",
        "![Analytic fits](figures/poster_analytic_control_fits.png)",
        "",
        "![Dynamic validation](figures/poster_analytic_validation.png)",
        "",
        "## Interpretation and limits",
        "",
        "At an ultralow floor, very small changes in the fitted temperature can cross narrow energy resonances. Terminal fidelity is therefore the decisive validation metric; knot RMSE alone is insufficient. The fitted formulas approximate the obtained schedules rather than proving a continuum optimum or an asymptotic law in $N$.",
        "",
        f"Validation conserved probability to ${maximum_norm:.3e}$; the minimum population was ${minimum_population:.3e}$.",
        "",
        "Use the fits as compact poster formulas or low-dimensional initializations. Repropagate them whenever the Hamiltonian, temperature floor, cue ensemble, or evolution time changes.",
    ]
    (HERE / "ANALYTIC_CONTROL_REPORT.md").write_text(
        "\n".join(lines) + "\n", encoding="utf-8"
    )


def main() -> None:
    RESULTS.mkdir(exist_ok=True)
    FIGURES.mkdir(exist_ok=True)
    fitting.BOUNDS = dict(BOUNDS)
    source = read_source()
    all_fits, selected = fitting.fit_all(source)
    validation = validate_dynamics(source, selected)
    write_csv(RESULTS / "analytic_candidate_diagnostics.csv", fitting.fit_rows(all_fits))
    selected_rows = [row for row in fitting.fit_rows(all_fits) if bool(row["selected"])]
    write_csv(RESULTS / "analytic_fit_parameters.csv", selected_rows)
    write_csv(RESULTS / "analytic_dense_controls.csv", fitting.selected_curve_rows(selected))
    write_csv(RESULTS / "analytic_dynamic_validation.csv", validation)
    save_analytic_figure(source, selected)
    save_validation_figure(validation)
    write_report(selected, validation)
    summary = {
        "validation_cases": len(validation),
        "mean_absolute_terminal_difference": float(
            np.mean([abs(float(row["terminal_difference_analytic_minus_source"])) for row in validation])
        ),
        "maximum_absolute_terminal_difference": max(
            abs(float(row["terminal_difference_analytic_minus_source"])) for row in validation
        ),
        "maximum_absolute_trajectory_difference": max(
            float(row["max_absolute_trajectory_difference"]) for row in validation
        ),
        "maximum_absolute_objective_difference": max(
            abs(float(row["objective_difference_analytic_minus_source"])) for row in validation
        ),
        "maximum_normalization_error": max(
            float(row["analytic_maximum_normalization_error"]) for row in validation
        ),
        "minimum_population": min(
            float(row["analytic_minimum_population"]) for row in validation
        ),
    }
    (RESULTS / "analytic_summary.json").write_text(
        json.dumps(summary, indent=2), encoding="utf-8"
    )
    print(json.dumps(summary, indent=2), flush=True)


if __name__ == "__main__":
    main()
