"""Optimize all four simple-ancilla models and generate data, plots, and report."""

from __future__ import annotations

import csv
import json
from pathlib import Path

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


HERE = Path(__file__).resolve().parent
FIGURES = HERE / "figures"
RESULTS = HERE / "results"
ETA_VALUES = (0.25, 0.50, 0.75, 1.00)
COLORS = plt.cm.viridis(np.linspace(0.08, 0.90, len(ETA_VALUES)))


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


def write_csv(path: Path, rows: list[dict[str, object]]) -> None:
    if not rows:
        return
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def metric_row(
    model_key: str,
    eta: float,
    problem: ControlProblem,
    optimization: OptimizedControl,
    baseline: Trajectory,
    controlled: Trajectory,
) -> dict[str, object]:
    baseline_metrics = trajectory_metrics(baseline, problem.settings.retention_fraction)
    controlled_metrics = trajectory_metrics(controlled, problem.settings.retention_fraction)
    return {
        "model": model_key,
        "model_title": problem.spec.title,
        "eta": eta,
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
        "controlled_time_average_fidelity": controlled_metrics["time_average_fidelity"],
        "final_fidelity_gain": (
            controlled_metrics["final_fidelity"] - baseline_metrics["final_fidelity"]
        ),
        "hold_mean_fidelity_gain": (
            controlled_metrics["hold_mean_fidelity"]
            - baseline_metrics["hold_mean_fidelity"]
        ),
        "time_average_fidelity_gain": (
            controlled_metrics["time_average_fidelity"]
            - baseline_metrics["time_average_fidelity"]
        ),
        "optimized_objective": optimization.objective,
        "optimized_fidelity_objective": optimization.fidelity_objective,
        "regularization_cost": optimization.regularization,
        "optimizer_success": optimization.optimizer_success,
        "optimizer_message": optimization.optimizer_message,
        "optimizer_iterations": optimization.iterations,
        "optimizer_evaluations": optimization.evaluations,
        "maximum_probability_error": controlled_metrics["maximum_probability_error"],
        "minimum_population": controlled_metrics["minimum_population"],
    }


def save_model_fidelity_figure(
    model_key: str,
    trajectories: dict[tuple[str, float, str], Trajectory],
    rows_by_case: dict[tuple[str, float], dict[str, object]],
    settings: ControlSettings,
) -> None:
    spec = MODEL_SPECS[model_key]
    figure, axes = plt.subplots(2, 2, figsize=(10.8, 7.0), sharex=True, sharey=True)
    for axis, eta, color in zip(axes.flat, ETA_VALUES, COLORS):
        baseline = trajectories[(model_key, eta, "baseline")]
        controlled = trajectories[(model_key, eta, "controlled")]
        row = rows_by_case[(model_key, eta)]
        axis.axvspan(
            settings.total_time * (1.0 - settings.retention_fraction),
            settings.total_time,
            color="0.5",
            alpha=0.08,
            label="Retention window",
        )
        axis.plot(
            baseline.times,
            baseline.fidelities,
            color="0.42",
            linestyle="--",
            label=r"Constant $T=0.5, K=g=1$",
        )
        axis.plot(
            controlled.times,
            controlled.fidelities,
            color=color,
            label="Optimized smooth control",
        )
        axis.scatter(
            [controlled.times[-1]],
            [controlled.fidelities[-1]],
            color=color,
            s=23,
            zorder=3,
        )
        axis.set_title(
            rf"$\eta={eta:.2f}$: final gain {float(row['final_fidelity_gain']):+.3f}"
        )
        axis.set_xlim(0.0, settings.total_time)
        axis.set_ylim(0.0, 1.02)
        axis.set_xlabel(r"Time $t\Gamma$")
        axis.set_ylabel("Target fidelity")
    handles, labels = axes[0, 0].get_legend_handles_labels()
    figure.suptitle(f"{spec.title}: retrieval and retention", y=0.995)
    figure.legend(
        handles,
        labels,
        loc="upper center",
        bbox_to_anchor=(0.5, 0.955),
        ncol=3,
        frameon=False,
    )
    figure.tight_layout(rect=(0.0, 0.0, 1.0, 0.89))
    figure.savefig(FIGURES / f"fidelity_{model_key}.png", bbox_inches="tight")
    plt.close(figure)


def save_model_control_figure(
    model_key: str,
    trajectories: dict[tuple[str, float, str], Trajectory],
    settings: ControlSettings,
) -> None:
    spec = MODEL_SPECS[model_key]
    names = ("T", "K") if spec.n_qubits == 4 else ("T", "K", "g")
    labels = (r"Temperature $T(t)$", r"Cat strength $K(t)$", r"Tag strength $g(t)$")
    bounds = (settings.temperature_bounds, settings.k_bounds, settings.g_bounds)
    figure, axes = plt.subplots(
        len(names), 1, figsize=(9.2, 2.45 * len(names)), sharex=True, squeeze=False
    )
    for channel, (name, axis) in enumerate(zip(names, axes[:, 0])):
        for eta, color in zip(ETA_VALUES, COLORS):
            trajectory = trajectories[(model_key, eta, "controlled")]
            axis.plot(
                trajectory.times,
                trajectory.controls[:, channel],
                color=color,
                label=rf"$\eta={eta:.2f}$",
            )
        lower, upper = bounds[channel]
        axis.axhline(lower, color="0.5", linewidth=0.8, linestyle=":")
        axis.axhline(upper, color="0.5", linewidth=0.8, linestyle=":")
        axis.set_ylabel(labels[channel])
        axis.set_ylim(lower - 0.04 * (upper - lower), upper + 0.04 * (upper - lower))
    axes[0, 0].legend(ncol=len(ETA_VALUES), loc="upper right")
    axes[-1, 0].set_xlabel(r"Time $t\Gamma$")
    axes[-1, 0].set_xlim(0.0, settings.total_time)
    inactive = "; $g$ is absent" if spec.n_qubits == 4 else ""
    figure.suptitle(f"{spec.title}: optimized control functions{inactive}")
    figure.tight_layout()
    figure.savefig(FIGURES / f"controls_{model_key}.png", bbox_inches="tight")
    plt.close(figure)


def save_summary_figure(rows_by_case: dict[tuple[str, float], dict[str, object]]) -> None:
    figure, axes = plt.subplots(2, 2, figsize=(10.8, 7.0), sharex=True, sharey=True)
    for axis, (model_key, spec) in zip(axes.flat, MODEL_SPECS.items()):
        rows = [rows_by_case[(model_key, eta)] for eta in ETA_VALUES]
        initial = [float(row["initial_fidelity"]) for row in rows]
        baseline_peak = [float(row["baseline_peak_fidelity"]) for row in rows]
        baseline_final = [float(row["baseline_final_fidelity"]) for row in rows]
        controlled_final = [float(row["controlled_final_fidelity"]) for row in rows]
        axis.plot(ETA_VALUES, initial, color="0.65", linestyle=":", marker="o", label="Initial")
        axis.plot(
            ETA_VALUES,
            baseline_peak,
            color="#D55E00",
            linestyle="--",
            marker="s",
            label="Constant-control peak",
        )
        axis.plot(
            ETA_VALUES,
            baseline_final,
            color="0.35",
            linestyle="--",
            marker="v",
            label="Constant-control final",
        )
        axis.plot(
            ETA_VALUES,
            controlled_final,
            color="#0072B2",
            marker="o",
            label="Optimized final",
        )
        axis.set_title(spec.title)
        axis.set_xlabel(r"Initial noise $\eta$")
        axis.set_ylabel("Target fidelity")
        axis.set_xlim(0.2, 1.05)
        axis.set_ylim(0.0, 1.02)
    handles, labels = axes[0, 0].get_legend_handles_labels()
    figure.suptitle("Peak capture and final-time retention across all four models", y=0.995)
    figure.legend(
        handles,
        labels,
        loc="upper center",
        bbox_to_anchor=(0.5, 0.955),
        ncol=4,
        frameon=False,
    )
    figure.tight_layout(rect=(0.0, 0.0, 1.0, 0.89))
    figure.savefig(FIGURES / "final_fidelity_summary.png", bbox_inches="tight")
    plt.close(figure)


def report_table(rows: list[dict[str, object]], model_key: str) -> list[str]:
    lines = [
        "| $\\eta$ | Initial $F$ | Baseline peak | Baseline final | Controlled final | Controlled hold mean | Final gain |",
        "|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for row in rows:
        if row["model"] != model_key:
            continue
        lines.append(
            "| "
            f"{float(row['eta']):.2f} | {float(row['initial_fidelity']):.3f} | "
            f"{float(row['baseline_peak_fidelity']):.3f} | "
            f"{float(row['baseline_final_fidelity']):.3f} | "
            f"{float(row['controlled_final_fidelity']):.3f} | "
            f"{float(row['controlled_hold_mean_fidelity']):.3f} | "
            f"{float(row['final_fidelity_gain']):+.3f} |"
        )
    return lines


def write_report(rows: list[dict[str, object]], settings: ControlSettings) -> None:
    largest_gain = max(rows, key=lambda row: float(row["final_fidelity_gain"]))
    worst_probability_error = max(float(row["maximum_probability_error"]) for row in rows)
    minimum_population = min(float(row["minimum_population"]) for row in rows)
    all_success = all(bool(row["optimizer_success"]) for row in rows)

    lines = [
        "# Smooth optimal control of the simple ancilla models",
        "",
        "## Summary",
        "",
        "Time-dependent, bounded controls capture and retain substantially more target fidelity than the constant-parameter reference in the transient-retrieval models. The optimization treats $T=1/\\beta$ as the thermal control, avoiding an unbounded inverse-temperature variable, and penalizes both the slope and curvature of all control schedules.",
        "",
        "![Final-fidelity summary](figures/final_fidelity_summary.png)",
        "",
        f"The largest final-time gain is {float(largest_gain['final_fidelity_gain']):.3f} for {largest_gain['model_title']} at $\\eta={float(largest_gain['eta']):.2f}$. All 16 optimizations converged: {'yes' if all_success else 'no; inspect results/metrics.csv'}. High-accuracy validation conserved total probability to {worst_probability_error:.2e}; the smallest numerical population was {minimum_population:.2e}.",
        "",
        "## System Hamiltonians",
        "",
        "For the four data qubits, with $J=1$, the controlled Hamiltonian is",
        "",
        "$$",
        "H_4(t)=-J(Z_1Z_2+Z_3Z_4)-K(t)X_1X_2X_3X_4.",
        "$$",
        "",
        "The three tagged models add a fifth qubit and the label-matching term",
        "",
        "$$",
        "H_5(t)=H_4(t)-g(t)Z_1Z_3Z_5.",
        "$$",
        "",
        "The target is the joint $+1$ stabilizer state at population index zero. The four variants differ only in preparation support and which qubits are bath-coupled:",
        "",
        "| Model | Noise endpoint | Local Pauli bath sites | Active controls |",
        "|---|---|---|---|",
        "| No ancilla | Maximally mixed four-qubit state | 1--4 | $T(t),K(t)$ |",
        "| Fully protected ancilla | Maximally mixed data, correct tag | 1--4 | $T(t),K(t),g(t)$ |",
        "| Protected noisy ancilla | Maximally mixed five-qubit state | 1--4 | $T(t),K(t),g(t)$ |",
        "| Unprotected noisy ancilla | Maximally mixed five-qubit state | 1--5 | $T(t),K(t),g(t)$ |",
        "",
        "The initial state is the same convex noise model as in `simple_ancilla_model`,",
        "",
        "$$",
        "\\rho_\\eta(0)=(1-\\eta)|G\\rangle\\langle G|+\\eta\\,\\rho_{\\mathrm{noise}},",
        "$$",
        "",
        "with $\\eta\\in\\{0.25,0.50,0.75,1.00\\}$.",
        "",
        "## Bath and Lindblad dynamics",
        "",
        "Every bath site has local $X$, $Y$, and $Z$ couplings resolved into the instantaneous Bohr-frequency sectors of $H(t)$. The Lindblad equation is",
        "",
        "$$",
        "\\dot\\rho=-i[H(t),\\rho]+\\sum_{q,\\alpha,\\omega}\\gamma_{T(t)}(\\omega)\\left[A_{q\\alpha}(\\omega;t)\\rho A_{q\\alpha}^{\\dagger}(\\omega;t)-\\frac12\\left\\{A_{q\\alpha}^{\\dagger}(\\omega;t)A_{q\\alpha}(\\omega;t),\\rho\\right\\}\\right].",
        "$$",
        "",
        "For a transition with $\\Delta E=E_f-E_i$, the bounded detailed-balance rate is",
        "",
        "$$",
        "W_{i\\rightarrow f}(t)=\\frac{\\Gamma}{1+\\exp[\\Delta E(t)/T(t)]},\\qquad \\Gamma=1.",
        "$$",
        "",
        "All stabilizers commute and the chosen inputs are diagonal in their joint eigenbasis. Energy-resolved Pauli jumps permute that basis, so the full Lindblad equation reduces exactly to $\\dot p=Q[T(t),K(t),g(t)]p$ on 16 or 32 populations, and the target fidelity is $F(t)=p_0(t)$.",
        "",
        "## Optimal-control procedure",
        "",
        f"Each active control is specified at {settings.n_knots} equally spaced knots and linearly interpolated, making it continuous in time. The bounds are $T\\in[{settings.temperature_bounds[0]:.2f},{settings.temperature_bounds[1]:.2f}]$, $K\\in[{settings.k_bounds[0]:.2f},{settings.k_bounds[1]:.2f}]$, and $g\\in[{settings.g_bounds[0]:.2f},{settings.g_bounds[1]:.2f}]$. The no-ancilla Hamiltonian has no $g$ term, so optimizing $g$ there would be meaningless and it is omitted.",
        "",
        "The regularized maximization objective is the discrete counterpart of",
        "",
        "$$",
        "\\Phi=0.55F(t_f)+\\frac{0.35}{0.25t_f}\\int_{0.75t_f}^{t_f}F(t)\\,dt+\\frac{0.10}{t_f}\\int_0^{t_f}F(t)\\,dt-\\mathcal R[u].",
        "$$",
        "",
        "The final-quarter average rewards freezing rather than a narrow terminal spike. For controls normalized by their allowed ranges, the smoothness term is",
        "",
        "$$",
        "\\mathcal R[u]=0.020\\,\\langle|\\Delta u|^2\\rangle+0.010\\,\\langle|\\Delta^2u|^2\\rangle.",
        "$$",
        "",
        f"Bound-constrained L-BFGS-B uses an analytic discrete-adjoint gradient on {settings.n_steps} time steps over $t_f={settings.total_time:g}/\\Gamma$. Two deterministic starts are used for every case (constant controls and a retrieval-to-freeze ramp), plus the neighboring-$\\eta$ solution as a warm start when available. All plotted trajectories are then recomputed with the adaptive eighth-order DOP853 integrator at relative tolerance $2\\times10^{{-10}}$.",
        "",
        "The constant reference is $T=0.5$ ($\\beta=2$), $K=1$, and $g=1$ when present.",
        "",
        "## Results",
        "",
    ]

    for model_key, spec in MODEL_SPECS.items():
        lines.extend(
            [
                f"### {spec.title}",
                "",
                *report_table(rows, model_key),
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
            "- In the transient-retrieval cases, the optimized schedule converts a temporary fidelity peak into a high late-time plateau. The terminal and final-quarter fidelities are nearly identical when freezing succeeds.",
            "- Every optimum places $T(t)$ at its lower bound, $T=0.15$ ($\\beta=6.67$), throughout the horizon. Thus the concern about inverse-temperature blow-up is real in this idealized model: changing variables keeps the optimization numerically bounded, but a physical lower-temperature bound is still essential. The nontrivial time dependence is carried by the smooth $K(t)$ and $g(t)$ schedules.",
            "- The fully protected ancilla has a unique target within its invariant correct-tag sector and can approach unit fidelity. A protected but initially noisy tag retains a strict ceiling because wrong-tag population cannot be repaired.",
            "- The unprotected tag can transfer population early and then suppress later tag flips by lowering $T$ and reshaping $K$ and $g$. This is finite-horizon kinetic trapping, not a change to the eventual fixed-control Gibbs degeneracy.",
            "- The no-ancilla model has no label-selective $g$ term. $T(t)$ and $K(t)$ can retain a biased target population, but cannot break the symmetry between the two degenerate cats for a fully mixed input.",
            "",
            "## Assumptions and limitations",
            "",
            "The control assumes that the bath temperature and Hamiltonian coefficients can be changed on the retrieval timescale and that the Davies generator follows those changes instantaneously. Very rapid experimental temperature control may violate that adiabatic-bath assumption. Piecewise-linear controls are continuous but have slope changes at the knots; the curvature penalty suppresses these changes without imposing a hardware-specific slew-rate constraint. The population reduction does not cover initial stabilizer-basis coherences, non-Pauli bath operators, control calibration noise, or measurement feedback. Bounds are essential: without the lower bound on $T$, the optimizer can reproduce the inverse-temperature blow-up by driving $T$ toward zero.",
            "",
            "## Reproduction and data",
            "",
            "- `optimal_control.py`: controlled generator, analytic adjoint, optimizer, and high-accuracy simulator.",
            "- `run_control_study.py`: regenerates all data, figures, and this report.",
            "- `results/metrics.csv`: scalar results and optimizer diagnostics for all 16 cases.",
            "- `results/control_schedules.csv`: sampled optimized $T(t)$, $K(t)$, and $g(t)$.",
            "- `results/trajectories.csv`: baseline and controlled fidelity trajectories.",
            "- `results/metadata.json`: bounds, objective weights, and numerical settings.",
            "- `test_optimal_control.py`: gradient, conservation, parent-model agreement, and bound tests.",
            "- Run `python -m simple_ancilla_model_control.run_control_study` from the repository root after installing `requirements.txt`.",
        ]
    )
    (HERE / "CONTROL_RESULTS.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    settings = ControlSettings()
    configure_style()
    FIGURES.mkdir(exist_ok=True)
    RESULTS.mkdir(exist_ok=True)

    metric_rows: list[dict[str, object]] = []
    trajectory_rows: list[dict[str, object]] = []
    control_rows: list[dict[str, object]] = []
    trajectories: dict[tuple[str, float, str], Trajectory] = {}
    rows_by_case: dict[tuple[str, float], dict[str, object]] = {}

    for model_key, spec in MODEL_SPECS.items():
        problem = ControlProblem(model_key, settings)
        previous_knots: np.ndarray | None = None
        for eta in ETA_VALUES:
            starts = () if previous_knots is None else (previous_knots,)
            optimization = problem.optimize(eta, additional_starts=starts)
            previous_knots = optimization.knots
            baseline = problem.simulate(problem.baseline_knots(), eta)
            controlled = problem.simulate(optimization.knots, eta)
            trajectories[(model_key, eta, "baseline")] = baseline
            trajectories[(model_key, eta, "controlled")] = controlled

            row = metric_row(
                model_key, eta, problem, optimization, baseline, controlled
            )
            metric_rows.append(row)
            rows_by_case[(model_key, eta)] = row
            print(
                f"{model_key:34s} eta={eta:.2f} "
                f"F_final {float(row['baseline_final_fidelity']):.4f} -> "
                f"{float(row['controlled_final_fidelity']):.4f}; "
                f"success={optimization.optimizer_success}"
            )

            for label, trajectory in (("baseline", baseline), ("controlled", controlled)):
                for time, fidelity in zip(trajectory.times, trajectory.fidelities):
                    trajectory_rows.append(
                        {
                            "model": model_key,
                            "eta": eta,
                            "protocol": label,
                            "time": float(time),
                            "fidelity": float(fidelity),
                        }
                    )
            for index, time in enumerate(controlled.times):
                control_rows.append(
                    {
                        "model": model_key,
                        "eta": eta,
                        "time": float(time),
                        "T": float(controlled.controls[index, 0]),
                        "K": float(controlled.controls[index, 1]),
                        "g": (
                            float(controlled.controls[index, 2])
                            if spec.n_qubits == 5
                            else ""
                        ),
                    }
                )

        save_model_fidelity_figure(model_key, trajectories, rows_by_case, settings)
        save_model_control_figure(model_key, trajectories, settings)

    save_summary_figure(rows_by_case)
    write_csv(RESULTS / "metrics.csv", metric_rows)
    write_csv(RESULTS / "trajectories.csv", trajectory_rows)
    write_csv(RESULTS / "control_schedules.csv", control_rows)
    metadata = {
        "parent_model": "simple_ancilla_model",
        "fixed_J": 1.0,
        "fixed_bath_rate_Gamma": 1.0,
        "eta_values": ETA_VALUES,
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
        "objective_weights": {
            "terminal": settings.terminal_weight,
            "final_retention_window": settings.retention_weight,
            "whole_trajectory": settings.trajectory_weight,
        },
        "retention_fraction": settings.retention_fraction,
        "slope_penalty": settings.slope_penalty,
        "curvature_penalty": settings.curvature_penalty,
        "optimizer": "bounded L-BFGS-B with analytic discrete-adjoint gradient",
        "validation_integrator": "DOP853",
        "validation_rtol": 2.0e-10,
        "validation_atol": 2.0e-12,
        "noise_endpoint": "same ensemble-mean endpoints as simple_ancilla_model",
    }
    (RESULTS / "metadata.json").write_text(
        json.dumps(metadata, indent=2), encoding="utf-8"
    )
    write_report(metric_rows, settings)
    print(
        f"Generated {len(metric_rows)} optimized cases, "
        f"{len(trajectory_rows)} trajectory rows, {len(control_rows)} control rows, "
        f"and {len(list(FIGURES.glob('*.png')))} figures."
    )


if __name__ == "__main__":
    main()
