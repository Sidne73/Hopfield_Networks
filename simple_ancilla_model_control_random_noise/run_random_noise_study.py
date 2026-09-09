"""Rerun the four smooth-control experiments with random density matrices."""

from __future__ import annotations

import csv
import json
from pathlib import Path
import time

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
from simple_ancilla_model_control_random_noise.random_noise import (
    RandomNoiseRealization,
    density_diagnostics,
    generate_realizations,
    noise_population_for_model,
    stabilizer_population,
)


HERE = Path(__file__).resolve().parent
FIGURES = HERE / "figures"
RESULTS = HERE / "results"
ETA_VALUES = (0.25, 0.50, 0.75, 1.00)
SEEDS_16 = (20260801, 20260802, 20260803)
SEEDS_32 = (20261801, 20261802, 20261803)
ETA_COLORS = plt.cm.viridis(np.linspace(0.08, 0.90, len(ETA_VALUES)))
REALIZATION_COLORS = ("#0072B2", "#D55E00", "#009E73")


def configure_style() -> None:
    plt.rcParams.update(
        {
            "figure.dpi": 120,
            "savefig.dpi": 190,
            "font.size": 9.5,
            "axes.titlesize": 10.5,
            "axes.labelsize": 9.5,
            "legend.fontsize": 7.7,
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


def metric_row(
    model_key: str,
    realization: RandomNoiseRealization,
    eta: float,
    noise_population: np.ndarray,
    problem: ControlProblem,
    optimization: OptimizedControl,
    baseline: Trajectory,
    controlled: Trajectory,
    runtime_seconds: float,
) -> dict[str, object]:
    baseline_metrics = trajectory_metrics(baseline, problem.settings.retention_fraction)
    controlled_metrics = trajectory_metrics(controlled, problem.settings.retention_fraction)
    competing_ground_index = 8 if problem.spec.n_qubits == 4 else 16
    matrix_dimension = 16 if model_key in {
        "no_ancilla",
        "fully_protected_ancilla",
    } else 32
    seed = realization.seed_16 if matrix_dimension == 16 else realization.seed_32
    return {
        "model": model_key,
        "model_title": problem.spec.title,
        "realization": realization.realization,
        "random_matrix_dimension": matrix_dimension,
        "random_seed": seed,
        "eta": eta,
        "noise_target_population": float(noise_population[problem.spec.target_index]),
        "noise_competing_ground_population": float(
            noise_population[competing_ground_index]
        ),
        "initial_fidelity": baseline_metrics["initial_fidelity"],
        "baseline_peak_fidelity": baseline_metrics["peak_fidelity"],
        "baseline_peak_time": baseline_metrics["peak_time"],
        "baseline_final_fidelity": baseline_metrics["final_fidelity"],
        "baseline_hold_mean_fidelity": baseline_metrics["hold_mean_fidelity"],
        "baseline_time_average_fidelity": baseline_metrics["time_average_fidelity"],
        "controlled_peak_fidelity": controlled_metrics["peak_fidelity"],
        "controlled_peak_time": controlled_metrics["peak_time"],
        "controlled_final_fidelity": controlled_metrics["final_fidelity"],
        "controlled_hold_mean_fidelity": controlled_metrics["hold_mean_fidelity"],
        "controlled_time_average_fidelity": controlled_metrics[
            "time_average_fidelity"
        ],
        "final_fidelity_gain": (
            controlled_metrics["final_fidelity"]
            - baseline_metrics["final_fidelity"]
        ),
        "hold_mean_fidelity_gain": (
            controlled_metrics["hold_mean_fidelity"]
            - baseline_metrics["hold_mean_fidelity"]
        ),
        "optimized_objective": optimization.objective,
        "optimized_fidelity_objective": optimization.fidelity_objective,
        "regularization_cost": optimization.regularization,
        "optimizer_success": optimization.optimizer_success,
        "optimizer_message": optimization.optimizer_message,
        "optimizer_iterations": optimization.iterations,
        "optimizer_evaluations": optimization.evaluations,
        "runtime_seconds": runtime_seconds,
        "maximum_probability_error": controlled_metrics["maximum_probability_error"],
        "minimum_population": controlled_metrics["minimum_population"],
    }


def select_rows(
    rows: list[dict[str, object]], model_key: str, eta: float
) -> list[dict[str, object]]:
    return sorted(
        (
            row
            for row in rows
            if row["model"] == model_key and float(row["eta"]) == eta
        ),
        key=lambda row: int(row["realization"]),
    )


def load_identity_results() -> dict[tuple[str, float], float]:
    path = HERE.parent / "simple_ancilla_model_control" / "results" / "metrics.csv"
    if not path.exists():
        return {}
    with path.open(newline="", encoding="utf-8") as handle:
        return {
            (row["model"], float(row["eta"])): float(
                row["controlled_final_fidelity"]
            )
            for row in csv.DictReader(handle)
        }


def save_noise_population_figure(
    realizations: tuple[RandomNoiseRealization, ...]
) -> None:
    figure, axes = plt.subplots(2, 3, figsize=(12.0, 6.0), sharey="row")
    for column, realization in enumerate(realizations):
        for row_index, (dimension, density) in enumerate(
            ((16, realization.rho_16), (32, realization.rho_32))
        ):
            axis = axes[row_index, column]
            population = stabilizer_population(density)
            axis.bar(
                np.arange(dimension),
                population,
                width=0.82,
                color=REALIZATION_COLORS[column],
                alpha=0.82,
            )
            axis.axhline(
                1.0 / dimension,
                color="black",
                linestyle="--",
                linewidth=1.0,
                label=rf"Identity $1/{dimension}$",
            )
            purity = density_diagnostics(density)["purity"]
            axis.set_title(
                rf"R{realization.realization}, $d={dimension}$, "
                rf"$\mathrm{{Tr}}(\rho^2)={purity:.3f}$"
            )
            axis.set_xlabel("Joint stabilizer basis index")
            if column == 0:
                axis.set_ylabel("Diagonal population")
            if row_index == 0 and column == 0:
                axis.legend(loc="upper right")
    figure.suptitle(
        "Three random density matrices: populations that drive target fidelity",
        y=1.01,
    )
    figure.tight_layout()
    figure.savefig(FIGURES / "random_noise_populations.png", bbox_inches="tight")
    plt.close(figure)


def save_model_fidelity_figure(
    model_key: str,
    rows: list[dict[str, object]],
    trajectories: dict[tuple[str, int, float, str], Trajectory],
    settings: ControlSettings,
) -> None:
    spec = MODEL_SPECS[model_key]
    figure, axes = plt.subplots(2, 2, figsize=(10.8, 7.1), sharex=True, sharey=True)
    for axis, eta in zip(axes.flat, ETA_VALUES):
        case_rows = select_rows(rows, model_key, eta)
        for realization, color in zip(range(1, 4), REALIZATION_COLORS):
            baseline = trajectories[(model_key, realization, eta, "baseline")]
            controlled = trajectories[(model_key, realization, eta, "controlled")]
            axis.plot(
                baseline.times,
                baseline.fidelities,
                color=color,
                linestyle="--",
                alpha=0.55,
                label=f"R{realization} constant",
            )
            axis.plot(
                controlled.times,
                controlled.fidelities,
                color=color,
                label=f"R{realization} optimized",
            )
        final_values = np.asarray(
            [float(row["controlled_final_fidelity"]) for row in case_rows]
        )
        axis.axvspan(
            settings.total_time * (1.0 - settings.retention_fraction),
            settings.total_time,
            color="0.5",
            alpha=0.07,
        )
        axis.set_title(
            rf"$\eta={eta:.2f}$: optimized final "
            rf"${final_values.mean():.3f}\pm{final_values.std(ddof=1):.3f}$"
        )
        axis.set_xlim(0.0, settings.total_time)
        axis.set_ylim(0.0, 1.02)
        axis.set_xlabel(r"Time $t\Gamma$")
        axis.set_ylabel("Target fidelity")
    handles, labels = axes[0, 0].get_legend_handles_labels()
    figure.suptitle(f"{spec.title}: three random-noise realizations", y=0.995)
    figure.legend(
        handles,
        labels,
        loc="upper center",
        bbox_to_anchor=(0.5, 0.955),
        ncol=3,
        frameon=False,
    )
    figure.tight_layout(rect=(0.0, 0.0, 1.0, 0.87))
    figure.savefig(FIGURES / f"fidelity_{model_key}.png", bbox_inches="tight")
    plt.close(figure)


def save_model_control_figure(
    model_key: str,
    trajectories: dict[tuple[str, int, float, str], Trajectory],
    settings: ControlSettings,
) -> None:
    spec = MODEL_SPECS[model_key]
    names = ("T", "K") if spec.n_qubits == 4 else ("T", "K", "g")
    labels = (r"Temperature $T(t)$", r"Cat strength $K(t)$", r"Tag strength $g(t)$")
    bounds = (settings.temperature_bounds, settings.k_bounds, settings.g_bounds)
    figure, axes = plt.subplots(
        len(names), 1, figsize=(9.3, 2.55 * len(names)), sharex=True, squeeze=False
    )
    for channel, axis in enumerate(axes[:, 0]):
        for eta, color in zip(ETA_VALUES, ETA_COLORS):
            samples = np.stack(
                [
                    trajectories[(model_key, realization, eta, "controlled")].controls[
                        :, channel
                    ]
                    for realization in range(1, 4)
                ]
            )
            times = trajectories[(model_key, 1, eta, "controlled")].times
            axis.fill_between(
                times,
                samples.min(axis=0),
                samples.max(axis=0),
                color=color,
                alpha=0.16,
            )
            axis.plot(times, samples.mean(axis=0), color=color, label=rf"$\eta={eta:.2f}$")
        lower, upper = bounds[channel]
        axis.axhline(lower, color="0.5", linewidth=0.8, linestyle=":")
        axis.axhline(upper, color="0.5", linewidth=0.8, linestyle=":")
        axis.set_ylabel(labels[channel])
        axis.set_ylim(lower - 0.04 * (upper - lower), upper + 0.04 * (upper - lower))
    axes[0, 0].legend(ncol=len(ETA_VALUES), loc="upper right")
    axes[-1, 0].set_xlabel(r"Time $t\Gamma$")
    axes[-1, 0].set_xlim(0.0, settings.total_time)
    figure.suptitle(
        f"{spec.title}: mean optimized controls and realization range"
    )
    figure.tight_layout()
    figure.savefig(FIGURES / f"controls_{model_key}.png", bbox_inches="tight")
    plt.close(figure)


def save_summary_figure(rows: list[dict[str, object]]) -> None:
    identity_results = load_identity_results()
    figure, axes = plt.subplots(2, 2, figsize=(10.8, 7.0), sharex=True, sharey=True)
    for axis, (model_key, spec) in zip(axes.flat, MODEL_SPECS.items()):
        initial_means = []
        baseline_means = []
        controlled_means = []
        controlled_minima = []
        controlled_maxima = []
        identity_values = []
        for eta in ETA_VALUES:
            case_rows = select_rows(rows, model_key, eta)
            initial_means.append(
                np.mean([float(row["initial_fidelity"]) for row in case_rows])
            )
            baseline_means.append(
                np.mean([float(row["baseline_final_fidelity"]) for row in case_rows])
            )
            values = np.asarray(
                [float(row["controlled_final_fidelity"]) for row in case_rows]
            )
            controlled_means.append(values.mean())
            controlled_minima.append(values.min())
            controlled_maxima.append(values.max())
            identity_values.append(identity_results.get((model_key, eta), np.nan))
        axis.plot(
            ETA_VALUES,
            initial_means,
            color="0.60",
            linestyle=":",
            marker="o",
            label="Random-noise initial mean",
        )
        axis.plot(
            ETA_VALUES,
            baseline_means,
            color="0.35",
            linestyle="--",
            marker="v",
            label="Constant-control final mean",
        )
        axis.fill_between(
            ETA_VALUES,
            controlled_minima,
            controlled_maxima,
            color="#0072B2",
            alpha=0.18,
            label="Optimized realization range",
        )
        axis.plot(
            ETA_VALUES,
            controlled_means,
            color="#0072B2",
            marker="o",
            label="Optimized final mean",
        )
        if np.all(np.isfinite(identity_values)):
            axis.plot(
                ETA_VALUES,
                identity_values,
                color="#CC79A7",
                linestyle="-.",
                marker="s",
                label="Previous identity-noise final",
            )
        axis.set_title(spec.title)
        axis.set_xlabel(r"Initial noise weight $\eta$")
        axis.set_ylabel("Target fidelity")
        axis.set_xlim(0.2, 1.05)
        axis.set_ylim(0.0, 1.02)
    handles, labels = axes[0, 0].get_legend_handles_labels()
    figure.suptitle("Random density matrices versus the previous identity noise", y=0.995)
    figure.legend(
        handles,
        labels,
        loc="upper center",
        bbox_to_anchor=(0.5, 0.955),
        ncol=3,
        frameon=False,
    )
    figure.tight_layout(rect=(0.0, 0.0, 1.0, 0.87))
    figure.savefig(FIGURES / "final_fidelity_summary.png", bbox_inches="tight")
    plt.close(figure)


def report_table(
    rows: list[dict[str, object]],
    model_key: str,
    identity_results: dict[tuple[str, float], float],
) -> list[str]:
    lines = [
        "| $\\eta$ | Initial $F$, mean $\\pm$ SD | Constant final, mean | R1 optimized | R2 optimized | R3 optimized | Random mean $\\pm$ SD | Identity-noise optimized |",
        "|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for eta in ETA_VALUES:
        case_rows = select_rows(rows, model_key, eta)
        initial = np.asarray([float(row["initial_fidelity"]) for row in case_rows])
        baseline = np.asarray(
            [float(row["baseline_final_fidelity"]) for row in case_rows]
        )
        controlled = np.asarray(
            [float(row["controlled_final_fidelity"]) for row in case_rows]
        )
        identity = identity_results.get((model_key, eta), float("nan"))
        identity_text = f"{identity:.4f}" if np.isfinite(identity) else "n/a"
        lines.append(
            "| "
            f"{eta:.2f} | {initial.mean():.4f} $\\pm$ {initial.std(ddof=1):.4f} | "
            f"{baseline.mean():.4f} | {controlled[0]:.4f} | {controlled[1]:.4f} | "
            f"{controlled[2]:.4f} | {controlled.mean():.4f} $\\pm$ "
            f"{controlled.std(ddof=1):.4f} | {identity_text} |"
        )
    return lines


def write_report(
    rows: list[dict[str, object]],
    diagnostics: list[dict[str, object]],
    settings: ControlSettings,
) -> None:
    identity_results = load_identity_results()
    all_success = all(bool(row["optimizer_success"]) for row in rows)
    worst_probability_error = max(float(row["maximum_probability_error"]) for row in rows)
    minimum_population = min(float(row["minimum_population"]) for row in rows)
    total_runtime = sum(float(row["runtime_seconds"]) for row in rows)
    spans = []
    identity_differences = []
    for model_key in MODEL_SPECS:
        for eta in ETA_VALUES:
            case_rows = select_rows(rows, model_key, eta)
            values = np.asarray(
                [float(row["controlled_final_fidelity"]) for row in case_rows]
            )
            spans.append((values.max() - values.min(), model_key, eta))
            previous = identity_results.get((model_key, eta))
            if previous is not None:
                identity_differences.append(abs(values.mean() - previous))
    largest_span, span_model, span_eta = max(spans)
    mean_identity_difference = (
        float(np.mean(identity_differences)) if identity_differences else float("nan")
    )
    minimum_eigenvalue = min(float(row["minimum_eigenvalue"]) for row in diagnostics)
    maximum_hermiticity_error = max(
        float(row["hermiticity_error"]) for row in diagnostics
    )

    lines = [
        "# Simple ancilla optimal control with random-matrix noise",
        "",
        "## Summary",
        "",
        "The four original one-ancilla control experiments were rerun three times after replacing each maximally mixed noise endpoint by a reproducible random physical density matrix. The target state, values of $\\eta$, Hamiltonians, bath, control bounds, objective, and integration horizon are unchanged.",
        "",
        "![Final-fidelity summary](figures/final_fidelity_summary.png)",
        "",
        f"All 48 optimizations converged: {'yes' if all_success else 'no; inspect `results/metrics.csv`'}. The largest optimized-final spread across the three matrices was {largest_span:.4f} for {MODEL_SPECS[span_model].title} at $\\eta={span_eta:.2f}$. The mean absolute change of the random-matrix mean from the earlier identity-noise result was {mean_identity_difference:.4f}. Total optimization and validation time was {total_runtime:.1f} seconds.",
        "",
        "## Random density matrices",
        "",
        "For each realization $r$, a complex Ginibre matrix $A_r$ was sampled and converted to a Hilbert--Schmidt random density matrix",
        "",
        "$$",
        "\\rho_{r,d}=\\frac{A_rA_r^\\dagger}{\\operatorname{Tr}(A_rA_r^\\dagger)},\\qquad d\\in\\{16,32\\}.",
        "$$",
        "",
        "This produces a Hermitian, positive-semidefinite, trace-one matrix with genuine off-diagonal coherences. It is not a randomly rescaled identity. The three 16-dimensional matrices use seeds 20260801--20260803 and the three 32-dimensional matrices use seeds 20261801--20261803. The matrices are saved in `results/random_density_matrices.npz`.",
        "",
        "The same 16-dimensional realization is used for the no-ancilla model and, embedded in the correct-$Z_5$ sector, for the fully protected tag. The same 32-dimensional realization is shared by the protected-noisy and unprotected-noisy models. This pairing makes comparisons between bath protections use identical initial noise.",
        "",
        "![Random noise populations](figures/random_noise_populations.png)",
        "",
        f"Across all six matrices, the smallest eigenvalue was {minimum_eigenvalue:.2e} and the largest Hermiticity error was {maximum_hermiticity_error:.2e}. Their purities and other checks are listed in `results/noise_diagnostics.csv`.",
        "",
        "## Initial and target states",
        "",
        "For each matrix and each noise weight, the initial state remains",
        "",
        "$$",
        "\\rho_{\\eta,r}(0)=(1-\\eta)|G_0\\rangle\\langle G_0|+\\eta\\rho_{r,d},",
        "$$",
        "",
        "with $\\eta\\in\\{0.25,0.50,0.75,1.00\\}$. The target is the same joint-$+1$ stabilizer state $|G_0\\rangle$ and $F(t)=\\langle G_0|\\rho(t)|G_0\\rangle$.",
        "",
        "Unlike the identity, each random matrix generally assigns different initial populations to the target and its degenerate ground-state partner. Those values are recorded in `results/metrics.csv` as `noise_target_population` and `noise_competing_ground_population`.",
        "",
        "## Why the population solver remains exact",
        "",
        "The random matrices contain coherences in the joint stabilizer basis, whereas the original identity input did not. Nevertheless, the target populations are closed under the dynamics used here. The Hamiltonian is diagonal in this basis, so its commutator does not change diagonal populations. Each energy-resolved local Pauli jump maps any basis vector to one unique basis vector; consequently $\\dot p_i$ depends only on the populations $p_j=\\rho_{jj}$, not on off-diagonal elements. The optimized fidelity can therefore be obtained exactly from the stabilizer-basis diagonal of each full random matrix without discarding a feedback from coherences into $F(t)$.",
        "",
        "## Control procedure",
        "",
        "The four- and five-qubit Hamiltonians are unchanged:",
        "",
        "$$",
        "H_4(t)=-(Z_1Z_2+Z_3Z_4)-K(t)X_1X_2X_3X_4,",
        "$$",
        "",
        "$$",
        "H_5(t)=H_4(t)-g(t)Z_1Z_3Z_5.",
        "$$",
        "",
        f"The controls have {settings.n_knots} linearly interpolated knots over $t_f={settings.total_time:g}/\\Gamma$, with $T\\in[{settings.temperature_bounds[0]:.2f},{settings.temperature_bounds[1]:.2f}]$, $K\\in[{settings.k_bounds[0]:.2f},{settings.k_bounds[1]:.2f}]$, and $g\\in[{settings.g_bounds[0]:.2f},{settings.g_bounds[1]:.2f}]$. The same slope and curvature penalties, bounded L-BFGS-B optimizer, {settings.n_steps}-step discrete adjoint, and high-accuracy DOP853 validation as the original study are used.",
        "",
        "The constant reference remains $T=0.5$, $K=1$, and $g=1$ when present.",
        "",
        "## Results",
        "",
        "Each R1--R3 column below is an independent random density matrix. The final column reproduces the earlier identity-noise result for direct comparison.",
        "",
    ]

    for model_key, spec in MODEL_SPECS.items():
        lines.extend(
            [
                f"### {spec.title}",
                "",
                *report_table(rows, model_key, identity_results),
                "",
                f"![{spec.title} fidelity](figures/fidelity_{model_key}.png)",
                "",
                f"![{spec.title} controls](figures/controls_{model_key}.png)",
                "",
            ]
        )

    lines.extend(
        [
            "## Interpretation",
            "",
            "Random density matrices remove the exact equality between the two degenerate ground-sector populations in the noise endpoint. Therefore the three realizations need not converge to precisely the previous identity-noise values, particularly at large $\\eta$. The realization spread measures sensitivity to that randomly sampled population imbalance.",
            "",
            "These runs still describe a target mixed with global random-state noise. They do not turn the preparation into a local corrupted memory cue: a cue-based retrieval study would instead apply specified local errors to $|G_0\\rangle$.",
            "",
            "## Numerical checks and reproduction",
            "",
            f"High-accuracy validation conserved total probability to {worst_probability_error:.2e}; the smallest numerical population was {minimum_population:.2e}.",
            "",
            "- `random_noise.py`: Wishart sampling, physicality diagnostics, and model-support mapping.",
            "- `run_random_noise_study.py`: all 48 optimizations, plots, data, and this report.",
            "- `results/random_density_matrices.npz`: the six full complex density matrices.",
            "- `results/noise_populations.csv`: their joint-stabilizer-basis diagonals.",
            "- `results/noise_diagnostics.csv`: trace, positivity, purity, and coherence checks.",
            "- `results/metrics.csv`: realization-level fidelity and optimizer results.",
            "- `results/trajectories.csv`: constant and optimized fidelity trajectories.",
            "- `results/control_schedules.csv`: optimized $T(t)$, $K(t)$, and $g(t)$ schedules.",
            "- Run `python -m simple_ancilla_model_control_random_noise.run_random_noise_study` from the repository root.",
        ]
    )
    (HERE / "RANDOM_NOISE_CONTROL_RESULTS.md").write_text(
        "\n".join(lines) + "\n", encoding="utf-8"
    )


def save_random_inputs(
    realizations: tuple[RandomNoiseRealization, ...]
) -> tuple[list[dict[str, object]], list[dict[str, object]]]:
    matrix_payload: dict[str, np.ndarray] = {}
    diagnostics_rows: list[dict[str, object]] = []
    population_rows: list[dict[str, object]] = []
    for realization in realizations:
        for dimension, seed, density in (
            (16, realization.seed_16, realization.rho_16),
            (32, realization.seed_32, realization.rho_32),
        ):
            matrix_payload[f"rho_{dimension}_r{realization.realization}"] = density
            diagnostics_rows.append(
                {
                    "dimension": dimension,
                    "realization": realization.realization,
                    "seed": seed,
                    **density_diagnostics(density),
                }
            )
            for index, population in enumerate(stabilizer_population(density)):
                population_rows.append(
                    {
                        "dimension": dimension,
                        "realization": realization.realization,
                        "seed": seed,
                        "basis_index": index,
                        "population": float(population),
                    }
                )
    np.savez_compressed(RESULTS / "random_density_matrices.npz", **matrix_payload)
    write_csv(RESULTS / "noise_diagnostics.csv", diagnostics_rows)
    write_csv(RESULTS / "noise_populations.csv", population_rows)
    return diagnostics_rows, population_rows


def main() -> None:
    settings = ControlSettings()
    configure_style()
    FIGURES.mkdir(exist_ok=True)
    RESULTS.mkdir(exist_ok=True)
    realizations = generate_realizations(SEEDS_16, SEEDS_32)
    diagnostics_rows, _ = save_random_inputs(realizations)
    save_noise_population_figure(realizations)

    metric_rows: list[dict[str, object]] = []
    trajectory_rows: list[dict[str, object]] = []
    control_rows: list[dict[str, object]] = []
    trajectories: dict[tuple[str, int, float, str], Trajectory] = {}

    for model_key, spec in MODEL_SPECS.items():
        for realization in realizations:
            noise_population = noise_population_for_model(model_key, realization)
            problem = ControlProblem(
                model_key, settings, noise_population=noise_population
            )
            previous_knots: np.ndarray | None = None
            for eta in ETA_VALUES:
                started = time.perf_counter()
                starts = () if previous_knots is None else (previous_knots,)
                optimization = problem.optimize(eta, additional_starts=starts)
                previous_knots = optimization.knots
                baseline = problem.simulate(problem.baseline_knots(), eta)
                controlled = problem.simulate(optimization.knots, eta)
                runtime_seconds = time.perf_counter() - started
                key = (model_key, realization.realization, eta)
                trajectories[(*key, "baseline")] = baseline
                trajectories[(*key, "controlled")] = controlled
                row = metric_row(
                    model_key,
                    realization,
                    eta,
                    noise_population,
                    problem,
                    optimization,
                    baseline,
                    controlled,
                    runtime_seconds,
                )
                metric_rows.append(row)
                print(
                    f"{model_key:34s} R{realization.realization} eta={eta:.2f} "
                    f"F_final {float(row['baseline_final_fidelity']):.4f} -> "
                    f"{float(row['controlled_final_fidelity']):.4f}; "
                    f"success={optimization.optimizer_success}; "
                    f"{runtime_seconds:.1f}s",
                    flush=True,
                )
                for protocol, trajectory in (
                    ("baseline", baseline),
                    ("controlled", controlled),
                ):
                    for sample_index, (sample_time, fidelity) in enumerate(
                        zip(trajectory.times, trajectory.fidelities)
                    ):
                        trajectory_rows.append(
                            {
                                "model": model_key,
                                "realization": realization.realization,
                                "eta": eta,
                                "protocol": protocol,
                                "time": float(sample_time),
                                "fidelity": float(fidelity),
                            }
                        )
                        if protocol == "controlled":
                            control_rows.append(
                                {
                                    "model": model_key,
                                    "realization": realization.realization,
                                    "eta": eta,
                                    "time": float(sample_time),
                                    "T": float(trajectory.controls[sample_index, 0]),
                                    "K": float(trajectory.controls[sample_index, 1]),
                                    "g": (
                                        float(trajectory.controls[sample_index, 2])
                                        if spec.n_qubits == 5
                                        else ""
                                    ),
                                }
                            )
                # Preserve completed work if a long run is interrupted.
                write_csv(RESULTS / "metrics.partial.csv", metric_rows)

        save_model_fidelity_figure(model_key, metric_rows, trajectories, settings)
        save_model_control_figure(model_key, trajectories, settings)

    save_summary_figure(metric_rows)
    write_csv(RESULTS / "metrics.csv", metric_rows)
    write_csv(RESULTS / "trajectories.csv", trajectory_rows)
    write_csv(RESULTS / "control_schedules.csv", control_rows)
    partial = RESULTS / "metrics.partial.csv"
    if partial.exists():
        partial.unlink()
    metadata = {
        "parent_control_study": "simple_ancilla_model_control",
        "random_matrix_ensemble": "complex square Ginibre Wishart / Hilbert-Schmidt",
        "random_realizations": 3,
        "seeds_16": SEEDS_16,
        "seeds_32": SEEDS_32,
        "eta_values": ETA_VALUES,
        "fixed_J": 1.0,
        "fixed_bath_rate_Gamma": 1.0,
        "total_time": settings.total_time,
        "control_knots": settings.n_knots,
        "optimization_steps": settings.n_steps,
        "temperature_bounds": settings.temperature_bounds,
        "K_bounds": settings.k_bounds,
        "g_bounds": settings.g_bounds,
        "baseline": {
            "T": settings.baseline_temperature,
            "beta": 1.0 / settings.baseline_temperature,
            "K": settings.baseline_k,
            "g": settings.baseline_g,
        },
        "slope_penalty": settings.slope_penalty,
        "curvature_penalty": settings.curvature_penalty,
        "optimizer": "bounded L-BFGS-B with analytic discrete-adjoint gradient",
        "validation_integrator": "DOP853",
        "validation_rtol": 2.0e-10,
        "validation_atol": 2.0e-12,
        "coherence_handling": (
            "full matrices saved; their joint-basis diagonals evolve autonomously "
            "under the Pauli-resolved population dynamics"
        ),
    }
    (RESULTS / "metadata.json").write_text(
        json.dumps(metadata, indent=2), encoding="utf-8"
    )
    write_report(metric_rows, diagnostics_rows, settings)
    print(
        f"Generated {len(metric_rows)} optimized cases, "
        f"{len(trajectory_rows)} trajectory rows, {len(control_rows)} control rows, "
        f"and {len(list(FIGURES.glob('*.png')))} figures.",
        flush=True,
    )


if __name__ == "__main__":
    main()
