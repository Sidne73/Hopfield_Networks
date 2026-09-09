"""Shape-preserving piecewise-cubic controls and direct validation."""

from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Callable

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy.integrate import solve_ivp
from scipy.interpolate import PchipInterpolator

from generic_two_memory_balanced_unbounded_temperature.run_study import (
    FAMILY,
    FIGURES,
    HERE,
    N_VALUES,
    RESULTS,
    STYLES,
    balanced_problem,
    configure_poster_style,
    settings,
    write_csv,
)
from generic_two_memory_scaling.model import CueTask, LumpedTwoMemoryProblem


SOURCE = RESULTS / "control_schedules.csv"


def read_source() -> dict[int, dict[str, np.ndarray]]:
    grouped: dict[int, dict[str, list[float]]] = {}
    with SOURCE.open(newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            if row["model"] != FAMILY:
                continue
            record = grouped.setdefault(
                int(row["n_qubits"]), {"time": [], "T": [], "K": []}
            )
            for name in ("time", "T", "K"):
                record[name].append(float(row[name]))
    if set(grouped) != set(N_VALUES):
        raise RuntimeError(f"missing schedules: found {sorted(grouped)}")
    return {
        n: {name: np.asarray(values, dtype=float) for name, values in record.items()}
        for n, record in grouped.items()
    }


def build_interpolators(
    source: dict[int, dict[str, np.ndarray]],
) -> dict[tuple[int, str], PchipInterpolator]:
    result = {}
    for n_qubits in N_VALUES:
        for control in ("T", "K"):
            result[(n_qubits, control)] = PchipInterpolator(
                source[n_qubits]["time"],
                source[n_qubits][control],
                extrapolate=False,
            )
    return result


def control_callable(
    n_qubits: int,
    interpolators: dict[tuple[int, str], PchipInterpolator],
) -> Callable[[float], np.ndarray]:
    def controls(time: float) -> np.ndarray:
        clipped = float(np.clip(time, 0.0, 16.0))
        return np.asarray(
            [
                float(interpolators[(n_qubits, "T")](clipped)),
                float(interpolators[(n_qubits, "K")](clipped)),
            ]
        )

    return controls


def coefficient_rows(
    source: dict[int, dict[str, np.ndarray]],
    interpolators: dict[tuple[int, str], PchipInterpolator],
) -> list[dict[str, object]]:
    """Export P_k(t)=c3 dt^3+c2 dt^2+c1 dt+c0 on each interval."""

    rows = []
    for n_qubits in N_VALUES:
        times = source[n_qubits]["time"]
        for control in ("T", "K"):
            coefficients = interpolators[(n_qubits, control)].c
            for interval in range(len(times) - 1):
                rows.append(
                    {
                        "n_qubits": n_qubits,
                        "control": control,
                        "interval": interval,
                        "time_left": float(times[interval]),
                        "time_right": float(times[interval + 1]),
                        "c3": float(coefficients[0, interval]),
                        "c2": float(coefficients[1, interval]),
                        "c1": float(coefficients[2, interval]),
                        "c0": float(coefficients[3, interval]),
                        "formula": "c3*(t-time_left)^3+c2*(t-time_left)^2+c1*(t-time_left)+c0",
                    }
                )
    return rows


def dense_rows(
    interpolators: dict[tuple[int, str], PchipInterpolator],
) -> list[dict[str, object]]:
    rows = []
    for n_qubits in N_VALUES:
        controls = control_callable(n_qubits, interpolators)
        for time in np.linspace(0.0, 16.0, 481):
            values = controls(float(time))
            rows.append(
                {
                    "n_qubits": n_qubits,
                    "time": float(time),
                    "normalized_time": float(time / 16.0),
                    "T": float(values[0]),
                    "K": float(values[1]),
                    "family": "shape-preserving piecewise cubic Hermite",
                }
            )
    return rows


def simulate_callable(
    problem: LumpedTwoMemoryProblem,
    tasks: tuple[CueTask, ...],
    controls: Callable[[float], np.ndarray],
) -> tuple[np.ndarray, np.ndarray]:
    times = np.linspace(0.0, 16.0, problem.settings.n_steps + 1)
    initial = np.asarray([task.initial for task in tasks], dtype=float)
    batch = len(tasks)

    def rhs(time: float, flat: np.ndarray) -> np.ndarray:
        populations = flat.reshape(batch, problem.dimension)
        rates = problem.rates_only(controls(time))
        derivatives = np.empty_like(populations)
        for task_index in range(batch):
            flows = rates * populations[task_index, problem.initial_indices]
            derivatives[task_index] = np.bincount(
                problem.final_indices,
                weights=flows,
                minlength=problem.dimension,
            ) - np.bincount(
                problem.initial_indices,
                weights=flows,
                minlength=problem.dimension,
            )
        return derivatives.ravel()

    solution = solve_ivp(
        rhs,
        (0.0, 16.0),
        initial.ravel(),
        method="DOP853",
        t_eval=times,
        rtol=2.0e-10,
        atol=2.0e-12,
        max_step=problem.dt,
    )
    if not solution.success:
        raise RuntimeError(solution.message)
    return times, solution.y.T.reshape(len(times), batch, problem.dimension)


def validate(
    source: dict[int, dict[str, np.ndarray]],
    interpolators: dict[tuple[int, str], PchipInterpolator],
) -> list[dict[str, object]]:
    rows = []
    study_settings = settings()
    for n_qubits in N_VALUES:
        _, problem = balanced_problem(n_qubits, study_settings)
        radius = max(1, int(round(0.40 * (n_qubits // 2))))
        tasks = tuple(
            task
            for memory in (0, 1)
            for task in (
                problem.independent_bit_flip_task(memory, 0.20),
                problem.exact_radius_task(memory, radius),
            )
        )
        knots = np.column_stack((source[n_qubits]["T"], source[n_qubits]["K"]))
        piecewise_linear = problem.simulate_batch(
            knots, tasks, n_times=study_settings.n_steps + 1
        )
        _, cubic_population = simulate_callable(
            problem, tasks, control_callable(n_qubits, interpolators)
        )
        for task_index, task in enumerate(tasks):
            linear_fidelity = piecewise_linear.populations[:, task_index] @ task.data_target
            cubic_fidelity = cubic_population[:, task_index] @ task.data_target
            rows.append(
                {
                    "n_qubits": n_qubits,
                    "memory": task.memory,
                    "input_family": task.input_family,
                    "noise_value": task.noise_value,
                    "piecewise_linear_terminal_fidelity": float(linear_fidelity[-1]),
                    "piecewise_cubic_terminal_fidelity": float(cubic_fidelity[-1]),
                    "terminal_difference_cubic_minus_linear": float(cubic_fidelity[-1] - linear_fidelity[-1]),
                    "maximum_absolute_trajectory_difference": float(np.max(np.abs(cubic_fidelity - linear_fidelity))),
                    "piecewise_linear_objective": float(problem.objective_weights @ linear_fidelity),
                    "piecewise_cubic_objective": float(problem.objective_weights @ cubic_fidelity),
                    "objective_difference_cubic_minus_linear": float(problem.objective_weights @ (cubic_fidelity - linear_fidelity)),
                    "cubic_minimum_population": float(cubic_population[:, task_index].min()),
                    "cubic_maximum_normalization_error": float(
                        np.max(np.abs(cubic_population[:, task_index].sum(axis=1) - 1.0))
                    ),
                }
            )
    return rows


def save_fit_figure(
    source: dict[int, dict[str, np.ndarray]],
    interpolators: dict[tuple[int, str], PchipInterpolator],
) -> None:
    configure_poster_style()
    figure, axes = plt.subplots(2, 1, figsize=(10.8, 8.2), sharex=True)
    dense_time = np.linspace(0.0, 16.0, 601)
    maximum_temperature = max(np.max(source[n]["T"]) for n in N_VALUES)
    for n_qubits in N_VALUES:
        style = STYLES[n_qubits]
        controls = control_callable(n_qubits, interpolators)
        dense = np.asarray([controls(float(time)) for time in dense_time])
        for index, control in enumerate(("T", "K")):
            axes[index].plot(
                dense_time,
                dense[:, index],
                color=style["color"],
                linestyle=style["linestyle"],
                linewidth=3.1 if n_qubits in (8, 10) else 2.4,
                label=rf"$N={n_qubits}$" if index == 0 else None,
                zorder=2 + n_qubits / 20,
            )
            axes[index].scatter(
                source[n_qubits]["time"],
                source[n_qubits][control],
                color=style["color"],
                marker=style["marker"],
                edgecolor="white",
                zorder=5 + n_qubits / 20,
            )
    axes[0].set_ylabel(r"Temperature $T/\Gamma$")
    axes[0].set_ylim(0.0, maximum_temperature * 1.12)
    axes[0].set_title(r"(a) Shape-preserving temperature curves (linear scale)")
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
    axes[1].set_title(r"(b) Shape-preserving parity-coupling curves")
    figure.suptitle(r"Piecewise-cubic analytic controls", y=0.995)
    figure.tight_layout()
    figure.savefig(FIGURES / "analytic_controls.png", bbox_inches="tight")
    figure.savefig(FIGURES / "analytic_controls.pdf", bbox_inches="tight")
    plt.close(figure)


def save_validation_figure(rows: list[dict[str, object]]) -> None:
    configure_poster_style()
    figure, axes = plt.subplots(1, 2, figsize=(11.4, 4.6))
    families = {
        "independent_q": ("o", "#0072B2", r"Independent flips, $q=0.20$"),
        "exact_r": ("s", "#D55E00", "Exact-radius cue"),
    }
    for family, (marker, color, label) in families.items():
        subset = [row for row in rows if row["input_family"] == family]
        axes[0].scatter(
            [row["piecewise_linear_terminal_fidelity"] for row in subset],
            [row["piecewise_cubic_terminal_fidelity"] for row in subset],
            marker=marker,
            color=color,
            label=label,
        )
        maxima = []
        for n_qubits in N_VALUES:
            values = [
                abs(float(row["terminal_difference_cubic_minus_linear"]))
                for row in subset
                if int(row["n_qubits"]) == n_qubits
            ]
            maxima.append(max(max(values), 1.0e-16))
        axes[1].plot(N_VALUES, maxima, marker=marker, color=color, label=label)
    limits = (0.42, 1.01)
    axes[0].plot(limits, limits, color="0.3", linestyle="--", linewidth=1.2)
    axes[0].set_xlim(*limits)
    axes[0].set_ylim(*limits)
    axes[0].set_xlabel(r"Piecewise-linear fidelity $F(t_f)$")
    axes[0].set_ylabel(r"Piecewise-cubic fidelity $F(t_f)$")
    axes[0].set_title(r"(a) Direct propagation")
    axes[0].legend(frameon=False)
    axes[1].set_yscale("log")
    axes[1].set_xlabel(r"Data qubits $N$")
    axes[1].set_ylabel(r"Maximum $|\Delta F(t_f)|$")
    axes[1].set_xticks(N_VALUES)
    axes[1].set_title(r"(b) Terminal interpolation error")
    axes[1].legend(frameon=False)
    figure.suptitle(r"Dynamic validation of the analytic controls")
    figure.tight_layout()
    figure.savefig(FIGURES / "analytic_validation.png", bbox_inches="tight")
    figure.savefig(FIGURES / "analytic_validation.pdf", bbox_inches="tight")
    plt.close(figure)


def write_report(validation: list[dict[str, object]]) -> None:
    terminal = np.asarray(
        [abs(float(row["terminal_difference_cubic_minus_linear"])) for row in validation]
    )
    trajectory = np.asarray(
        [float(row["maximum_absolute_trajectory_difference"]) for row in validation]
    )
    objective = np.asarray(
        [abs(float(row["objective_difference_cubic_minus_linear"])) for row in validation]
    )
    max_norm = max(float(row["cubic_maximum_normalization_error"]) for row in validation)
    min_population = min(float(row["cubic_minimum_population"]) for row in validation)
    lines = [
        "# Shape-preserving analytic controls",
        "",
        "## Why the fitting method changed",
        "",
        "A constant temperature selected by aggressive small-sample model penalties can reproduce terminal fidelity while visibly failing to represent the obtained seven-knot schedule. This study therefore uses a shape-preserving piecewise cubic Hermite interpolant (PCHIP) for both controls. It passes exactly through every optimized knot, introduces no oscillatory overshoot, preserves positive temperature, and remains analytic within each knot interval.",
        "",
        "For interval $t_k\\leq t\\leq t_{k+1}$,",
        "",
        "$$",
        "u(t)=c_{3,k}(t-t_k)^3+c_{2,k}(t-t_k)^2+c_{1,k}(t-t_k)+c_{0,k}.",
        "$$",
        "",
        "Every interval coefficient is exported in `results/analytic_piecewise_coefficients.csv`.",
        "",
        "The temperature panel is shown on a linear scale over the realized schedules so their separation remains visible. The numerical floor $T_{\\min}/\\Gamma=10^{-6}$ is annotated but lies below the plot resolution.",
        "",
        "![Analytic controls](figures/analytic_controls.png)",
        "",
        "## Direct dynamic validation",
        "",
        f"Across {len(validation)} balanced-separation propagations, the mean and worst terminal-fidelity changes relative to the optimized piecewise-linear schedules are ${np.mean(terminal):.3e}$ and ${np.max(terminal):.3e}$. The maximum trajectory difference is ${np.max(trajectory):.3e}$ and the worst weighted-objective difference is ${np.max(objective):.3e}$.",
        "",
        f"Probability is conserved to ${max_norm:.3e}$; the minimum population is ${min_population:.3e}$.",
        "",
        "![Validation](figures/analytic_validation.png)",
        "",
        "PCHIP is a faithful analytic representation of the obtained controls, not a universal law in $N$. The coefficient table is intended for symbolic interval analysis and direct continuous-control propagation.",
    ]
    (HERE / "ANALYTIC_CONTROL_REPORT.md").write_text(
        "\n".join(lines) + "\n", encoding="utf-8"
    )


def main() -> None:
    RESULTS.mkdir(exist_ok=True)
    FIGURES.mkdir(exist_ok=True)
    source = read_source()
    interpolators = build_interpolators(source)
    coefficients = coefficient_rows(source, interpolators)
    dense = dense_rows(interpolators)
    validation = validate(source, interpolators)
    write_csv(RESULTS / "analytic_piecewise_coefficients.csv", coefficients)
    write_csv(RESULTS / "analytic_dense_controls.csv", dense)
    write_csv(RESULTS / "analytic_dynamic_validation.csv", validation)
    save_fit_figure(source, interpolators)
    save_validation_figure(validation)
    write_report(validation)
    summary = {
        "method": "shape-preserving piecewise cubic Hermite interpolation",
        "validation_cases": len(validation),
        "mean_absolute_terminal_difference": float(
            np.mean([abs(float(row["terminal_difference_cubic_minus_linear"])) for row in validation])
        ),
        "maximum_absolute_terminal_difference": max(
            abs(float(row["terminal_difference_cubic_minus_linear"])) for row in validation
        ),
        "maximum_absolute_trajectory_difference": max(
            float(row["maximum_absolute_trajectory_difference"]) for row in validation
        ),
        "maximum_absolute_objective_difference": max(
            abs(float(row["objective_difference_cubic_minus_linear"])) for row in validation
        ),
        "maximum_normalization_error": max(
            float(row["cubic_maximum_normalization_error"]) for row in validation
        ),
        "minimum_population": min(float(row["cubic_minimum_population"]) for row in validation),
    }
    (RESULTS / "analytic_summary.json").write_text(
        json.dumps(summary, indent=2), encoding="utf-8"
    )
    print(json.dumps(summary, indent=2), flush=True)


if __name__ == "__main__":
    main()
