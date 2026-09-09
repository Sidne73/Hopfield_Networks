"""Run the full N=4--12 two-memory local-cue scaling experiment."""

from __future__ import annotations

import csv
import json
from math import sqrt
from pathlib import Path
import time

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from generic_two_memory_scaling.model import (
    FAMILY_TITLES,
    ControlSettings,
    CueTask,
    LumpedTwoMemoryProblem,
    OptimizedControl,
    PatternPair,
    RobustControlOptimizer,
    random_pattern_pair,
    trajectory_metrics,
)


HERE = Path(__file__).resolve().parent
RESULTS = HERE / "results"
FIGURES = HERE / "figures"
N_VALUES = (4, 6, 8, 10, 12)
FAMILIES = tuple(FAMILY_TITLES)
Q_VALUES = (0.00, 0.05, 0.10, 0.15, 0.20, 0.25, 0.30, 0.40)
TRAIN_Q = (0.10, 0.20)
TRAIN_RADIUS_FRACTIONS = (0.25, 0.40)
MODEL_COLORS = {
    "no_ancilla": "#0072B2",
    "fully_protected_ancilla": "#009E73",
    "protected_noisy_ancilla": "#D55E00",
    "unprotected_noisy_ancilla": "#CC79A7",
}
SEPARATION_COLORS = {"low": "#E69F00", "balanced": "#0072B2"}


def configure_style() -> None:
    plt.rcParams.update(
        {
            "figure.dpi": 120,
            "savefig.dpi": 190,
            "font.size": 9.2,
            "axes.titlesize": 10.2,
            "axes.labelsize": 9.2,
            "legend.fontsize": 7.5,
            "axes.grid": True,
            "grid.alpha": 0.22,
            "lines.linewidth": 1.8,
        }
    )


def write_csv(path: Path, rows: list[dict[str, object]]) -> None:
    if not rows:
        return
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def distances_for_size(n_qubits: int) -> tuple[tuple[str, int], ...]:
    low = max(1, int(round(0.25 * n_qubits)))
    balanced = n_qubits // 2
    if low == balanced:
        return (("balanced", balanced),)
    return (("low", low), ("balanced", balanced))


def pattern_seed(n_qubits: int, distance: int) -> int:
    return 2026080200 + 100 * n_qubits + distance


def build_problems(
    n_qubits: int, family: str, settings: ControlSettings
) -> tuple[tuple[str, PatternPair, LumpedTwoMemoryProblem], ...]:
    result = []
    for separation, distance in distances_for_size(n_qubits):
        pair = random_pattern_pair(
            n_qubits, distance, pattern_seed(n_qubits, distance)
        )
        result.append(
            (separation, pair, LumpedTwoMemoryProblem(pair, family, settings))
        )
    return tuple(result)


def training_tasks(problem: LumpedTwoMemoryProblem) -> tuple[CueTask, ...]:
    radii = sorted(
        {
            max(
                1,
                int(round(fraction * problem.patterns.effective_distance)),
            )
            for fraction in TRAIN_RADIUS_FRACTIONS
        }
    )
    tasks: list[CueTask] = []
    # Label exchange is an exact symmetry of the Hamiltonian, tag preparation,
    # bath, and objective. The memory-1 training terms would duplicate the
    # memory-0 value and gradient; validation still propagates both memories.
    memory = 0
    tasks.extend(
        problem.independent_bit_flip_task(memory, value) for value in TRAIN_Q
    )
    tasks.extend(problem.exact_radius_task(memory, radius) for radius in radii)
    return tuple(tasks)


def evaluation_tasks(problem: LumpedTwoMemoryProblem) -> tuple[CueTask, ...]:
    tasks: list[CueTask] = []
    for memory in (0, 1):
        tasks.extend(
            problem.independent_bit_flip_task(memory, value) for value in Q_VALUES
        )
        tasks.extend(
            problem.exact_radius_task(memory, radius)
            for radius in range(problem.patterns.n_qubits // 2 + 1)
        )
    return tuple(tasks)


def optimization_row(
    n_qubits: int,
    family: str,
    optimization: OptimizedControl,
    runtime: float,
    task_count: int,
) -> dict[str, object]:
    return {
        "n_qubits": n_qubits,
        "model": family,
        "model_title": FAMILY_TITLES[family],
        "training_tasks": task_count,
        "objective": optimization.objective,
        "fidelity_objective": optimization.fidelity_objective,
        "regularization": optimization.regularization,
        "success": optimization.success,
        "message": optimization.message,
        "iterations": optimization.iterations,
        "evaluations": optimization.evaluations,
        "runtime_seconds": runtime,
        "start_objectives": ";".join(
            f"{value:.12g}" for value in optimization.start_objectives
        ),
    }


def metric_rows_for_trajectory(
    *,
    n_qubits: int,
    separation: str,
    pair: PatternPair,
    family: str,
    protocol: str,
    problem: LumpedTwoMemoryProblem,
    tasks: tuple[CueTask, ...],
    trajectory,
) -> list[dict[str, object]]:
    rows: list[dict[str, object]] = []
    for task_index, task in enumerate(tasks):
        metrics = trajectory_metrics(
            trajectory, task, task_index, problem.settings.retention_fraction
        )
        rows.append(
            {
                "n_qubits": n_qubits,
                "separation_family": separation,
                "hamming_distance": pair.distance,
                "effective_distance": pair.effective_distance,
                "relative_distance": pair.effective_distance / n_qubits,
                "pattern_seed": pair.seed,
                "pattern_0": pair.bitstrings()[0],
                "pattern_1": pair.bitstrings()[1],
                "agreement_count": pair.agreement_count,
                "disagreement_count": pair.disagreement_count,
                "model": family,
                "model_title": FAMILY_TITLES[family],
                "protocol": protocol,
                "memory": task.memory,
                "input_family": task.input_family,
                "noise_value": task.noise_value,
                "noise_fraction": (
                    task.noise_value / n_qubits
                    if task.input_family == "exact_r"
                    else task.noise_value
                ),
                **metrics,
            }
        )
    return rows


def control_rows(
    n_qubits: int,
    family: str,
    problem: LumpedTwoMemoryProblem,
    knots: np.ndarray,
) -> list[dict[str, object]]:
    rows = []
    for knot_index, time_value in enumerate(problem.knot_times):
        row: dict[str, object] = {
            "n_qubits": n_qubits,
            "model": family,
            "model_title": FAMILY_TITLES[family],
            "knot": knot_index,
            "time": float(time_value),
            "T": float(knots[knot_index, 0]),
            "K": float(knots[knot_index, 1]),
            "g": float(knots[knot_index, 2]) if problem.has_ancilla else "",
        }
        rows.append(row)
    return rows


def select(
    rows: list[dict[str, object]], **filters: object
) -> list[dict[str, object]]:
    return [
        row
        for row in rows
        if all(row.get(key) == value for key, value in filters.items())
    ]


def mean_metric(
    rows: list[dict[str, object]], metric: str, **filters: object
) -> float:
    values = [float(row[metric]) for row in select(rows, **filters)]
    return float(np.mean(values)) if values else float("nan")


def save_independent_scaling_figure(rows: list[dict[str, object]]) -> None:
    figure, axes = plt.subplots(2, 2, figsize=(11.0, 7.2), sharex=True, sharey=True)
    for axis, family in zip(axes.flat, FAMILIES):
        for separation in ("low", "balanced"):
            for protocol, style in (("baseline", "--"), ("optimized", "-")):
                values = [
                    mean_metric(
                        rows,
                        "final_target_fidelity",
                        n_qubits=n_qubits,
                        model=family,
                        separation_family=separation,
                        input_family="independent_q",
                        noise_value=0.20,
                        protocol=protocol,
                    )
                    for n_qubits in N_VALUES
                ]
                axis.plot(
                    N_VALUES,
                    values,
                    marker="o",
                    linestyle=style,
                    color=SEPARATION_COLORS[separation],
                    label=f"{separation}, {protocol}",
                )
        axis.set_title(FAMILY_TITLES[family])
        axis.set_ylim(-0.02, 1.02)
        axis.set_xticks(N_VALUES)
        axis.set_xlabel("Data qubits N")
        axis.set_ylabel("Final target fidelity")
    axes[0, 0].legend(ncol=2, loc="lower right")
    figure.suptitle("Independent local bit flips at q=0.20")
    figure.tight_layout()
    figure.savefig(FIGURES / "independent_q_scaling.png", bbox_inches="tight")
    plt.close(figure)


def save_exact_radius_figure(rows: list[dict[str, object]]) -> None:
    figure, axes = plt.subplots(2, 2, figsize=(11.0, 7.2), sharex=True, sharey=True)
    colors = plt.cm.viridis(np.linspace(0.05, 0.90, len(N_VALUES)))
    for axis, family in zip(axes.flat, FAMILIES):
        for color, n_qubits in zip(colors, N_VALUES):
            case = select(
                rows,
                n_qubits=n_qubits,
                model=family,
                separation_family="balanced",
                input_family="exact_r",
                protocol="optimized",
            )
            radii = sorted({int(float(row["noise_value"])) for row in case})
            distance = int(case[0]["effective_distance"])
            values = [
                mean_metric(
                    case,
                    "final_target_fidelity",
                    noise_value=float(radius),
                )
                for radius in radii
            ]
            axis.plot(
                np.asarray(radii) / distance,
                values,
                marker="o",
                color=color,
                label=f"N={n_qubits}",
            )
        axis.axvline(0.5, color="black", linestyle=":", linewidth=1.0)
        axis.set_title(FAMILY_TITLES[family])
        axis.set_xlabel(r"Corruption radius $r/d_{\mathrm{eff}}$")
        axis.set_ylabel("Optimized final target fidelity")
        axis.set_ylim(-0.02, 1.02)
    axes[0, 0].legend(ncol=2, loc="lower left")
    figure.suptitle("Exact-radius cues for balanced memory pairs")
    figure.tight_layout()
    figure.savefig(FIGURES / "exact_radius_scaling.png", bbox_inches="tight")
    plt.close(figure)


def save_retrieval_gain_figure(rows: list[dict[str, object]]) -> None:
    figure, axes = plt.subplots(1, 2, figsize=(11.0, 4.2), sharey=True)
    for axis, separation in zip(axes, ("low", "balanced")):
        for family in FAMILIES:
            values = [
                mean_metric(
                    rows,
                    "retrieval_gain",
                    n_qubits=n_qubits,
                    model=family,
                    separation_family=separation,
                    input_family="independent_q",
                    noise_value=0.20,
                    protocol="optimized",
                )
                for n_qubits in N_VALUES
            ]
            axis.plot(
                N_VALUES,
                values,
                marker="o",
                color=MODEL_COLORS[family],
                label=FAMILY_TITLES[family],
            )
        axis.axhline(0.0, color="black", linewidth=1.0)
        axis.set_title(f"{separation.capitalize()} separation")
        axis.set_xlabel("Data qubits N")
        axis.set_ylabel(r"Retrieval gain $F(t_f)-F(0)$")
        axis.set_xticks(N_VALUES)
    axes[0].legend(loc="best")
    figure.suptitle("Did the controlled dynamics improve the noisy cue? (q=0.20)")
    figure.tight_layout()
    figure.savefig(FIGURES / "retrieval_gain_scaling.png", bbox_inches="tight")
    plt.close(figure)


def save_confusion_figure(rows: list[dict[str, object]]) -> None:
    figure, axes = plt.subplots(2, 2, figsize=(11.0, 7.2), sharex=True, sharey=True)
    for axis, family in zip(axes.flat, FAMILIES):
        target = []
        competing = []
        outside = []
        for q_value in Q_VALUES:
            target_value = mean_metric(
                rows,
                "final_target_fidelity",
                n_qubits=12,
                model=family,
                separation_family="balanced",
                input_family="independent_q",
                noise_value=q_value,
                protocol="optimized",
            )
            competitor_value = mean_metric(
                rows,
                "final_competing_fidelity",
                n_qubits=12,
                model=family,
                separation_family="balanced",
                input_family="independent_q",
                noise_value=q_value,
                protocol="optimized",
            )
            manifold_value = mean_metric(
                rows,
                "final_memory_manifold_population",
                n_qubits=12,
                model=family,
                separation_family="balanced",
                input_family="independent_q",
                noise_value=q_value,
                protocol="optimized",
            )
            target.append(target_value)
            competing.append(competitor_value)
            outside.append(max(0.0, 1.0 - manifold_value))
        axis.stackplot(
            Q_VALUES,
            target,
            competing,
            outside,
            labels=("intended memory", "competing memory", "outside manifold"),
            colors=("#009E73", "#D55E00", "#999999"),
            alpha=0.82,
        )
        axis.set_title(FAMILY_TITLES[family])
        axis.set_xlabel("Independent bit-flip probability q")
        axis.set_ylabel("Final population")
        axis.set_ylim(0.0, 1.0)
    axes[0, 0].legend(loc="lower left")
    figure.suptitle("Optimized N=12 output decomposition, balanced memories")
    figure.tight_layout()
    figure.savefig(FIGURES / "n12_output_decomposition.png", bbox_inches="tight")
    plt.close(figure)


def save_control_figure(control_rows_data: list[dict[str, object]]) -> None:
    figure, axes = plt.subplots(2, 2, figsize=(11.0, 7.2), sharex=True)
    for axis, family in zip(axes.flat, FAMILIES):
        rows = select(control_rows_data, n_qubits=12, model=family)
        times = np.asarray([float(row["time"]) for row in rows])
        axis.plot(times, [float(row["T"]) for row in rows], marker="o", label="T")
        axis.plot(times, [float(row["K"]) for row in rows], marker="s", label="K")
        if family != "no_ancilla":
            axis.plot(times, [float(row["g"]) for row in rows], marker="^", label="g")
        axis.set_title(FAMILY_TITLES[family])
        axis.set_xlabel(r"Time $\Gamma t$")
        axis.set_ylabel("Control value")
    axes[0, 0].legend(loc="best")
    figure.suptitle("Robust optimized schedules at N=12")
    figure.tight_layout()
    figure.savefig(FIGURES / "n12_control_schedules.png", bbox_inches="tight")
    plt.close(figure)


def wishart_rows() -> list[dict[str, object]]:
    rows = []
    for n_qubits in N_VALUES:
        dimension = 2**n_qubits
        mean = 1.0 / dimension
        standard_deviation = sqrt(
            (dimension - 1.0) / (dimension**2 * (dimension**2 + 1.0))
        )
        rows.append(
            {
                "n_qubits": n_qubits,
                "dimension": dimension,
                "mean_target_population": mean,
                "sd_target_population": standard_deviation,
                "relative_sd": standard_deviation / mean,
            }
        )
    return rows


def save_wishart_figure(rows: list[dict[str, object]]) -> None:
    n_values = [int(row["n_qubits"]) for row in rows]
    mean = [float(row["mean_target_population"]) for row in rows]
    deviation = [float(row["sd_target_population"]) for row in rows]
    figure, axis = plt.subplots(figsize=(6.4, 4.2))
    axis.semilogy(n_values, mean, marker="o", label=r"Mean $1/2^N$")
    axis.semilogy(n_values, deviation, marker="s", label="Standard deviation")
    axis.set(xlabel="Data qubits N", ylabel="Wishart target population")
    axis.set_xticks(N_VALUES)
    axis.legend()
    axis.set_title("Global random-state noise concentrates toward the identity")
    figure.tight_layout()
    figure.savefig(FIGURES / "wishart_concentration.png", bbox_inches="tight")
    plt.close(figure)


def format_table(
    rows: list[dict[str, object]],
    *,
    input_family: str,
    noise_selector,
    caption: str,
) -> list[str]:
    lines = [
        f"### {caption}",
        "",
        "| $N$ | Model | Noise | Initial $F$ | Constant final | Optimized final | Retrieval gain | Control gain |",
        "|---:|---|---:|---:|---:|---:|---:|---:|",
    ]
    for n_qubits in N_VALUES:
        for family in FAMILIES:
            noise_value = noise_selector(n_qubits)
            filters = {
                "n_qubits": n_qubits,
                "model": family,
                "separation_family": "balanced",
                "input_family": input_family,
                "noise_value": float(noise_value),
            }
            initial = mean_metric(
                rows, "initial_target_fidelity", protocol="optimized", **filters
            )
            baseline = mean_metric(
                rows, "final_target_fidelity", protocol="baseline", **filters
            )
            optimized = mean_metric(
                rows, "final_target_fidelity", protocol="optimized", **filters
            )
            noise_label = (
                f"{noise_value:.2f}"
                if input_family == "independent_q"
                else str(int(noise_value))
            )
            lines.append(
                f"| {n_qubits} | {FAMILY_TITLES[family]} | {noise_label} | "
                f"{initial:.4f} | {baseline:.4f} | {optimized:.4f} | "
                f"{optimized - initial:+.4f} | {optimized - baseline:+.4f} |"
            )
    lines.append("")
    return lines


def write_report(
    metric_rows: list[dict[str, object]],
    optimization_rows: list[dict[str, object]],
    settings: ControlSettings,
    total_runtime: float,
) -> None:
    all_success = all(bool(row["success"]) for row in optimization_rows)
    max_probability_error = max(
        float(row["maximum_probability_error"]) for row in metric_rows
    )
    min_population = min(float(row["minimum_population"]) for row in metric_rows)
    q20_changes = {}
    for family in FAMILIES:
        values = []
        for n_qubits in (4, 12):
            values.append(
                mean_metric(
                    metric_rows,
                    "final_target_fidelity",
                    n_qubits=n_qubits,
                    model=family,
                    separation_family="balanced",
                    input_family="independent_q",
                    noise_value=0.20,
                    protocol="optimized",
                )
            )
        q20_changes[family] = tuple(values)

    best_growth_family = max(
        FAMILIES, key=lambda key: q20_changes[key][1] - q20_changes[key][0]
    )
    best_growth = q20_changes[best_growth_family][1] - q20_changes[best_growth_family][0]
    radius_selector = lambda n: max(1, int(round(0.40 * (n // 2))))

    symmetry_groups: dict[tuple[object, ...], list[float]] = {}
    for row in metric_rows:
        key = (
            row["n_qubits"],
            row["separation_family"],
            row["model"],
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
    for optimization in optimization_rows:
        n_qubits = int(optimization["n_qubits"])
        family = str(optimization["model"])
        training_validation_rows = []
        for separation, _ in distances_for_size(n_qubits):
            separation_rows = select(
                metric_rows,
                n_qubits=n_qubits,
                model=family,
                separation_family=separation,
                protocol="optimized",
                memory=0,
            )
            effective_distance = int(separation_rows[0]["effective_distance"])
            radii = {
                float(max(1, int(round(fraction * effective_distance))))
                for fraction in TRAIN_RADIUS_FRACTIONS
            }
            training_validation_rows.extend(
                row
                for row in separation_rows
                if (
                    row["input_family"] == "independent_q"
                    and float(row["noise_value"]) in TRAIN_Q
                )
                or (
                    row["input_family"] == "exact_r"
                    and float(row["noise_value"]) in radii
                )
            )
        validation_objective = float(
            np.mean(
                [
                    settings.terminal_weight * float(row["final_target_fidelity"])
                    + settings.retention_weight
                    * float(row["hold_mean_target_fidelity"])
                    + settings.trajectory_weight
                    * float(row["time_average_target_fidelity"])
                    for row in training_validation_rows
                ]
            )
        )
        objective_gaps.append(
            abs(validation_objective - float(optimization["fidelity_objective"]))
        )
    maximum_objective_gap = max(objective_gaps)

    n12_low_q20 = {
        family: mean_metric(
            metric_rows,
            "final_target_fidelity",
            n_qubits=12,
            model=family,
            separation_family="low",
            input_family="independent_q",
            noise_value=0.20,
            protocol="optimized",
        )
        for family in FAMILIES
    }
    n12_exact_no_ancilla = mean_metric(
        metric_rows,
        "final_target_fidelity",
        n_qubits=12,
        model="no_ancilla",
        separation_family="balanced",
        input_family="exact_r",
        noise_value=float(radius_selector(12)),
        protocol="optimized",
    )

    lines = [
        "# Pattern-generated two-memory scaling with optimal control",
        "",
        "## Executive summary",
        "",
        "This study generalizes the four-data-qubit simple-ancilla model to arbitrary even $N$ and two arbitrary bipolar patterns. It uses the two physically meaningful cue ensembles that were absent from the global-random-state study: a uniform shell of exactly $r$ bit flips and independent local bit flips with probability $q$. One bounded control schedule is optimized jointly for both memories, both cue families, and both tested memory separations at each $N$ and ancilla model.",
        "",
        rf"The full sweep contains {len(optimization_rows)} robust optimizations and {len(metric_rows)} validated protocol/cue cases for $N\in\{{4,6,8,10,12\}}$. All fixed optimization budgets completed: {'yes' if all_success else 'no; inspect `results/optimization_summary.csv`'}. Total optimization and validation time was {total_runtime:.1f} seconds.",
        "",
        f"At $q=0.20$ and balanced memory separation, the largest $N=4$ to $N=12$ optimized-fidelity change was {best_growth:+.4f} for {FAMILY_TITLES[best_growth_family]}. This is an observed finite-size trend, not an asymptotic theorem.",
        "",
        "![Independent local-noise scaling](figures/independent_q_scaling.png)",
        "",
        "![Retrieval gain scaling](figures/retrieval_gain_scaling.png)",
        "",
        "## 1. Generic two-pattern construction",
        "",
        r"Let the two stored bipolar patterns be $\boldsymbol\xi^0,\boldsymbol\xi^1\in\{-1,+1\}^N$. The code accepts the patterns as data; no Pauli term or target index is specific to a particular bit string. The Hebbian matrix is",
        "",
        "$$",
        r"J_{ij}=\frac{J_0}{N}\left(\xi_i^0\xi_j^0+\xi_i^1\xi_j^1\right),\qquad J_{ii}=0,",
        "$$",
        "",
        "and the diagonal memory Hamiltonian is",
        "",
        "$$",
        r"H_Z=-\sum_{i<j}J_{ij}Z_iZ_j.",
        "$$",
        "",
        r"Define $\tau_i=\xi_i^0\xi_i^1$. Sites with $\tau_i=+1$ form the agreement block $A$ and sites with $\tau_i=-1$ form the disagreement block $B$. Gauging the first pattern to all $+1$ gives",
        "",
        "$$",
        r"H_Z=-\frac{J_0}{N}\left[M_A^2+M_B^2-N\right],",
        r"\qquad M_A=\sum_{i\in A}\widetilde Z_i,\quad M_B=\sum_{i\in B}\widetilde Z_i.",
        "$$",
        "",
        r"Thus two arbitrary patterns are exactly two ferromagnetic blocks. Their four computational ground configurations are $\pm\boldsymbol\xi^0$ and $\pm\boldsymbol\xi^1$. Adding",
        "",
        "$$",
        r"H_{\mathrm{mem}}(t)=H_Z-K(t)X_1X_2\cdots X_N",
        "$$",
        "",
        "selects the two even-cat memories",
        "",
        "$$",
        r"|M_\mu\rangle=\frac{|\boldsymbol\xi^\mu\rangle+|-\boldsymbol\xi^\mu\rangle}{\sqrt2}.",
        "$$",
        "",
        r"The original `0000`/`0011` model is recovered at $N=4$, $J_0=2$: the two blocks are $\{1,2\}$ and $\{3,4\}$, so $H_Z=-(Z_1Z_2+Z_3Z_4)$. Automated tests compare every entry of all four $N=4$ generators with the parent implementation.",
        "",
        "### Pattern-generated tag",
        "",
        r"Choose any $i_+\in A$ and $i_-\in B$. The even-weight operator",
        "",
        "$$",
        r"L=\xi_{i_+}^0\xi_{i_-}^0 Z_{i_+}Z_{i_-}",
        "$$",
        "",
        r"commutes with global $X$, has eigenvalue $+1$ on $|M_0\rangle$ and $-1$ on $|M_1\rangle$, and generates the generic tag term",
        "",
        "$$",
        r"H_{\mathrm{tag}}(t)=-g(t)LZ_{\mathrm a}.",
        "$$",
        "",
        "This reduces to $-gZ_1Z_3Z_5$ in the previous model.",
        "",
        "## 2. Exact reduced open-system dynamics",
        "",
        "Local $X$, $Y$, and $Z$ bath operators are resolved against the instantaneous commuting Hamiltonian and use the bounded detailed-balance rate",
        "",
        "$$",
        r"w(\Delta E,T)=\frac{1}{1+e^{\Delta E/T}}.",
        "$$",
        "",
        "Permutation symmetry inside $A$ and $B$ closes the dynamics on the two violated-check counts $(k_A,k_B)$, global-cat parity, memory label, and optional tag bits. The degeneracy of a reduced state is",
        "",
        "$$",
        r"\binom{|A|-1}{k_A}\binom{|B|-1}{k_B}.",
        "$$",
        "",
        "All microscopic jump multiplicities are retained. The reduced dimensions are $4|A||B|$ without a tag and $8|A||B|$ with a tag, instead of $2^N$ and $2^{N+1}$. This is an exact strong-lumpability reduction for the declared symmetric Hamiltonian, bath, and cue ensembles; it is not a mean-field approximation.",
        "",
        "## 3. Primary noisy inputs",
        "",
        "### Exact-radius cues",
        "",
        r"For memory $\mu$, all error masks of Hamming weight $r$ are averaged uniformly:",
        "",
        "$$",
        r"\rho_{\mu,r}(0)=\binom Nr^{-1}\sum_{|E|=r}X_E|M_\mu\rangle\langle M_\mu|X_E.",
        "$$",
        "",
        "This resolves basin geometry directly and distinguishes guaranteed small-radius correction from ambiguous cues near another memory.",
        "",
        "### Independent local bit flips",
        "",
        "The second input is the physical product channel",
        "",
        "$$",
        r"\rho_{\mu,q}(0)=\sum_Eq^{|E|}(1-q)^{N-|E|}X_E|M_\mu\rangle\langle M_\mu|X_E.",
        "$$",
        "",
        "Its exact initial target fidelity is",
        "",
        "$$",
        r"F_\mu(0)=(1-q)^N+q^N.",
        "$$",
        "",
        "The raw fidelity therefore decreases with $N$. Associative scaling is demonstrated only if the dynamics reconstructs the intended label strongly enough that the final fidelity or retrieval gain improves.",
        "",
        "## 4. Ancilla conventions and fair objective",
        "",
        "The four models are:",
        "",
        "| Model | Initial tag | Tag bath | Interpretation |",
        "|---|---|---|---|",
        "| No ancilla | None | None | Memory-blind associative baseline |",
        "| Protected addressed tag | Correct label | No | Addressed retrieval; the tag supplies the intended label |",
        "| Protected maximally mixed tag | Correct/wrong with equal weight | No | Frozen tag uncertainty |",
        "| Bath-coupled maximally mixed tag | Correct/wrong with equal weight | Yes | Tag can be thermally repaired |",
        "",
        "The primary objective is data-memory fidelity after tracing over the tag. Joint data-plus-correct-tag fidelity is also saved. This prevents an auxiliary tag error from being mistaken for loss of an otherwise correctly retrieved data memory.",
        "",
        "The addressed tag is explicitly not memory blind. At complete cue erasure it performs label-conditioned preparation, whereas the no-ancilla model must infer the basin from the data.",
        "",
        "## 5. Control protocol and sweep",
        "",
        rf"The study uses $N\in\{{4,6,8,10,12\}}$ and two pattern distances: approximately $N/4$ (low separation) and $N/2$ (balanced separation). For each $N$ and model, one schedule is trained jointly on both separations, $q\in\{{0.10,0.20\}}$, and exact-radius cues at approximately 25% and 40% of the effective inter-memory distance. Label-exchange symmetry makes the memory-0 and memory-1 training objectives exactly equal, so one representative is evaluated during optimization; validation explicitly propagates both memories.",
        "",
        rf"There are {settings.n_knots} linearly interpolated knots over $t_f={settings.total_time:g}/\Gamma$, with $T\in[{settings.temperature_bounds[0]:.2f},{settings.temperature_bounds[1]:.2f}]$, $K\in[{settings.k_bounds[0]:.2f},{settings.k_bounds[1]:.2f}]$, and $g\in[{settings.g_bounds[0]:.2f},{settings.g_bounds[1]:.2f}]$. The objective weights are {settings.terminal_weight:.0%} terminal fidelity, {settings.retention_weight:.0%} last-quarter mean fidelity, and {settings.trajectory_weight:.0%} whole-trajectory mean fidelity, with the same normalized slope and curvature penalties as the preceding control study.",
        "",
        f"The baseline is constant $T=0.5$, $K=1$, and $g=1$. Fixed-budget projected Adam uses an analytic discrete adjoint on a {settings.n_steps}-step positivity-preserving Euler grid and retains the best bounded iterate or the baseline, whichever scores higher. Every reported trajectory is independently recomputed with DOP853.",
        "",
        "## 6. Results",
        "",
        *format_table(
            metric_rows,
            input_family="independent_q",
            noise_selector=lambda _n: 0.20,
            caption="Independent flips at $q=0.20$, balanced separation",
        ),
        *format_table(
            metric_rows,
            input_family="exact_r",
            noise_selector=radius_selector,
            caption=r"Exact-radius cues near $r/d_{\mathrm{eff}}=0.40$, balanced separation",
        ),
        "### Observed scaling trends",
        "",
        f"- In the memory-blind no-ancilla model at $q=0.20$ and balanced separation, optimized final fidelity rises from {q20_changes['no_ancilla'][0]:.4f} at $N=4$ to {q20_changes['no_ancilla'][1]:.4f} at $N=12$, even though the raw cue fidelity falls from 0.4112 to 0.0687.",
        f"- The protected maximally mixed tag shows the largest increase, {q20_changes['protected_noisy_ancilla'][0]:.4f} to {q20_changes['protected_noisy_ancilla'][1]:.4f}, because increasing block barriers let the optimizer suppress the initially wrong protected tag by driving $g$ to its lower bound rather than allowing that frozen tag to select the wrong data label.",
        f"- The bath-coupled mixed tag reaches {q20_changes['unprotected_noisy_ancilla'][1]:.4f} at $N=12$, essentially the same scale as the no-ancilla result. In this two-pattern benchmark the repairable tag changes the route and control schedule but does not create a clear large-$N$ fidelity advantage.",
        f"- The correctly addressed tag starts at unit final fidelity for $N=4$ but falls to {q20_changes['fully_protected_ancilla'][1]:.4f} for balanced $N=12$. The label is supplied correctly, yet the number of local parity-changing channels grows with $N$; label selection does not by itself protect the global cat coherence and all excited stabilizer sectors.",
        f"- Separation matters differently with and without an address. At $N=12$ and $q=0.20$, the no-ancilla result is {n12_low_q20['no_ancilla']:.4f} for low separation versus {q20_changes['no_ancilla'][1]:.4f} for balanced separation, while the correct tag lifts the low-separation case to {n12_low_q20['fully_protected_ancilla']:.4f} by explicitly resolving the fragile small label block.",
        f"- For the balanced exact-radius cue selected in the table, the no-ancilla fidelity reaches {n12_exact_no_ancilla:.4f} at $N=12$. This is the clearest direct basin-retrieval result: the input has zero exact target fidelity, while collective relaxation reconstructs the intended cat with near-unit probability.",
        "",
        "![Exact-radius scaling](figures/exact_radius_scaling.png)",
        "",
        "![N=12 output decomposition](figures/n12_output_decomposition.png)",
        "",
        "![N=12 optimized controls](figures/n12_control_schedules.png)",
        "",
        "All realization-level values, both memories, both protocols, and every tested noise strength are retained in `results/metrics.csv`; the tables above average only the two symmetric intended memories.",
        "",
        "## 7. Why global random-matrix noise behaves differently",
        "",
        "For a square complex Ginibre/Wishart state in dimension $d=2^N$, the target population obeys",
        "",
        "$$",
        r"\mathbb E[p_M]=\frac1d,\qquad",
        r"\operatorname{SD}(p_M)=\sqrt{\frac{d-1}{d^2(d^2+1)}}\sim d^{-3/2}.",
        "$$",
        "",
        "Thus random realizations become less distinguishable as $N$ grows, but the intended memory information also vanishes. This concentration is real and is plotted below, but it is not evidence of improved associative recall.",
        "",
        "![Wishart concentration](figures/wishart_concentration.png)",
        "",
        "## 8. Physical interpretation",
        "",
        "1. **Pattern generality.** For exactly two Hebbian patterns, arbitrary bit strings are gauge/permutation equivalent once their mutual distance is fixed. Testing different strings at the same distance would reproduce the same reduced dynamics; varying separation is the nonredundant codebook test in this symmetric model.",
        "2. **Why size can help.** If both blocks contain $O(N)$ spins and $q<1/2$, their noisy magnetizations concentrate around the correct signs. The energy released by repairing a block becomes collective, while thermally crossing between memory sectors requires a growing fluctuation. The numerical sweep tests whether this statistical separation is realized within the fixed control time.",
        "3. **Why low separation is harder.** When the disagreement block is small, few spins distinguish the memories. A single error can reverse that block at small $N$, and its barrier grows more slowly than for balanced patterns.",
        "4. **What the tag changes.** A correct protected tag explicitly breaks memory degeneracy. A protected random tag freezes incorrect side information; a bath-coupled tag can repair that side information but also adds a noise channel. These are different physical tasks and are not merged into one claim.",
        "5. **Retrieval versus retention.** Final fidelity alone can increase even when the dynamics never beats the input cue. The report therefore places $F(t_f)-F(0)$ beside control gain over the constant schedule.",
        "",
        "## 9. Limitations",
        "",
        r"- The $X^{\otimes N}$ term is mathematically clean but increasingly nonlocal. A hardware study must replace it by an ancilla-mediated parity interaction, stabilizer pump, or explicit gadget and count the overhead.",
        "- The rank-two Hebbian interaction is all-to-all inside each block. It can be represented through two collective overlap operators, but finite-connectivity hardware will break the exact permutation reduction.",
        "- The Davies generator is assumed to follow time-dependent controls instantaneously, as in the preceding study.",
        "- Only data-qubit $X$ cue corruption is used here. Phase noise, relaxation, coherent rotations, and controller imperfections remain separate scaling axes.",
        "- The model stores two complement-symmetric cat memories. Scaling the memory count $p$ changes the site-class structure and is a distinct next experiment.",
        "- Results through $N=12$ establish a finite-size trend only. They do not establish a thermodynamic retrieval threshold or quantum advantage.",
        "",
        "## 10. Numerical checks and reproduction",
        "",
        f"High-accuracy validation conserved probability to {max_probability_error:.2e}; the smallest population was {min_population:.2e}. The largest memory-0 versus memory-1 final-fidelity difference was {maximum_memory_spread:.2e}, and the largest discrete-adjoint versus DOP853 training-fidelity-objective difference was {maximum_objective_gap:.2e}.",
        "",
        "Automated tests verify the exact $N=4$ parent-generator regression for all four ancilla families, Hilbert-space degeneracy counting, detailed balance of the lumped generator, cue normalization and analytic initial fidelity, and the discrete-adjoint gradient against finite differences.",
        "",
        "- `model.py`: arbitrary pattern pairs, exact lumped generator, local cue ensembles, robust adjoint optimizer, and DOP853 validation.",
        "- `run_scaling_study.py`: full sweep, checkpoints, figures, CSV/JSON outputs, and this report.",
        "- `test_scaling.py`: regression, physicality, detailed-balance, cue, and gradient tests.",
        "- `results/patterns.csv`: the reproducible arbitrary pattern pairs.",
        "- `results/optimization_summary.csv`: convergence and runtime for every robust schedule.",
        "- `results/metrics.csv`: all cue-, memory-, model-, size-, separation-, and protocol-level metrics.",
        "- `results/control_schedules.csv`: optimized knot values.",
        "- Run `python -m generic_two_memory_scaling.run_scaling_study` from the repository root.",
        "",
        "## References",
        "",
        "- P. Rotondo *et al.*, [Open quantum generalisation of Hopfield neural networks](https://arxiv.org/abs/1701.01727).",
        "- B. P. Marsh *et al.*, [Enhancing Associative Memory Recall and Storage Capacity Using Confocal Cavity QED](https://doi.org/10.1103/PhysRevX.11.021048).",
        "- A. Labay-Mora *et al.*, [Theoretical framework for quantum associative memories](https://doi.org/10.1088/2058-9565/ade184).",
    ]
    (HERE / "SCALING_RESULTS.md").write_text(
        "\n".join(lines) + "\n", encoding="utf-8"
    )


def pattern_rows_for_all_sizes() -> list[dict[str, object]]:
    rows = []
    for n_qubits in N_VALUES:
        for separation, distance in distances_for_size(n_qubits):
            pair = random_pattern_pair(
                n_qubits, distance, pattern_seed(n_qubits, distance)
            )
            first, second = pair.bitstrings()
            rows.append(
                {
                    "n_qubits": n_qubits,
                    "separation_family": separation,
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


def main() -> None:
    configure_style()
    RESULTS.mkdir(exist_ok=True)
    FIGURES.mkdir(exist_ok=True)
    settings = ControlSettings()
    pattern_rows = pattern_rows_for_all_sizes()
    write_csv(RESULTS / "patterns.csv", pattern_rows)

    metrics: list[dict[str, object]] = []
    optimizations: list[dict[str, object]] = []
    controls: list[dict[str, object]] = []
    started_all = time.perf_counter()

    for family in FAMILIES:
        previous_knots: np.ndarray | None = None
        for n_qubits in N_VALUES:
            built = build_problems(n_qubits, family, settings)
            grouped_tasks = tuple(
                (problem, training_tasks(problem))
                for _, _, problem in built
            )
            optimizer = RobustControlOptimizer(grouped_tasks)
            started = time.perf_counter()
            additional = () if previous_knots is None else (previous_knots,)
            optimized = optimizer.optimize(additional_starts=additional)
            elapsed = time.perf_counter() - started
            previous_knots = optimized.knots.copy()
            optimizations.append(
                optimization_row(
                    n_qubits,
                    family,
                    optimized,
                    elapsed,
                    optimizer.task_count,
                )
            )
            representative_problem = built[-1][2]
            controls.extend(
                control_rows(
                    n_qubits,
                    family,
                    representative_problem,
                    optimized.knots,
                )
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
                            family=family,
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
                f"{family:34s} N={n_qubits:2d} objective={optimized.objective:.6f} "
                f"success={optimized.success} runtime={elapsed:.1f}s",
                flush=True,
            )

    total_runtime = time.perf_counter() - started_all
    write_csv(RESULTS / "metrics.csv", metrics)
    write_csv(RESULTS / "optimization_summary.csv", optimizations)
    write_csv(RESULTS / "control_schedules.csv", controls)
    for name in (
        "metrics.partial.csv",
        "optimization_summary.partial.csv",
        "control_schedules.partial.csv",
    ):
        path = RESULTS / name
        if path.exists():
            path.unlink()

    wishart = wishart_rows()
    write_csv(RESULTS / "wishart_concentration.csv", wishart)
    save_independent_scaling_figure(metrics)
    save_exact_radius_figure(metrics)
    save_retrieval_gain_figure(metrics)
    save_confusion_figure(metrics)
    save_control_figure(controls)
    save_wishart_figure(wishart)
    write_report(metrics, optimizations, settings, total_runtime)

    metadata = {
        "study": "generic two-memory local-cue scaling",
        "n_values": N_VALUES,
        "families": FAMILIES,
        "separation_families": {
            "low": "round(0.25 N)",
            "balanced": "N/2",
        },
        "independent_q_values": Q_VALUES,
        "training_q_values": TRAIN_Q,
        "training_radius_fractions_of_effective_distance": TRAIN_RADIUS_FRACTIONS,
        "ising_scale_J0": settings.ising_scale,
        "bath_rate_Gamma": 1.0,
        "total_time": settings.total_time,
        "control_knots": settings.n_knots,
        "adjoint_steps": settings.n_steps,
        "temperature_bounds": settings.temperature_bounds,
        "K_bounds": settings.k_bounds,
        "g_bounds": settings.g_bounds,
        "objective_weights": {
            "terminal": settings.terminal_weight,
            "retention": settings.retention_weight,
            "trajectory": settings.trajectory_weight,
        },
        "retention_fraction": settings.retention_fraction,
        "slope_penalty": settings.slope_penalty,
        "curvature_penalty": settings.curvature_penalty,
        "optimizer": "fixed-budget projected Adam with exact discrete-adjoint gradient",
        "validation_integrator": "DOP853",
        "lumping": "exact agreement/disagreement permutation strong lumping",
        "total_runtime_seconds": total_runtime,
        "metric_rows": len(metrics),
        "optimization_rows": len(optimizations),
    }
    (RESULTS / "metadata.json").write_text(
        json.dumps(metadata, indent=2), encoding="utf-8"
    )
    print(
        f"Generated {len(optimizations)} optimizations, {len(metrics)} metric rows, "
        f"{len(controls)} control rows, and {len(list(FIGURES.glob('*.png')))} figures "
        f"in {total_runtime:.1f}s.",
        flush=True,
    )


if __name__ == "__main__":
    main()
