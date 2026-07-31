"""Run the four-model ancilla sweep and generate numerical/visual reports."""

from __future__ import annotations

import csv
import json
from collections import Counter, defaultdict
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import BoundaryNorm, ListedColormap

from model import MODEL_SPECS, adaptive_times, classify_trajectory, solve_model


ROOT = Path(__file__).resolve().parent
RESULTS = ROOT / "results"
FIGURES = ROOT / "figures"

J = 1.0
K_VALUES = (0.25, 0.5, 1.0, 2.0)
G_VALUES = (0.25, 0.5, 1.0, 2.0)
BETA_VALUES = (0.5, 1.0, 2.0, 4.0)
ETA_VALUES = tuple(float(value) for value in np.linspace(0.0, 1.0, 21))
DISPLAY_ETAS = (0.0, 0.25, 0.5, 0.75, 1.0)
PHASE_ETAS = (0.25, 0.5, 0.75, 1.0)

REGIME_NAMES = {
    1: "Fidelity decreases monotonically",
    2: "Fidelity increases monotonically",
    3: "Fidelity increases to a peak and then decreases",
}
REGIME_CMAP = ListedColormap(["#D55E00", "#009E73", "#0072B2"])
REGIME_NORM = BoundaryNorm([0.5, 1.5, 2.5, 3.5], REGIME_CMAP.N)


def configure_style() -> None:
    plt.rcParams.update(
        {
            "figure.dpi": 120,
            "savefig.dpi": 180,
            "font.size": 10,
            "axes.titlesize": 11,
            "axes.labelsize": 10,
            "legend.fontsize": 8,
            "axes.grid": True,
            "grid.alpha": 0.22,
            "lines.linewidth": 2.0,
        }
    )


def build_solutions() -> dict[tuple[str, float, float, float], object]:
    solutions: dict[tuple[str, float, float, float], object] = {}
    for model_key in MODEL_SPECS:
        g_values = (1.0,) if model_key == "no_ancilla" else G_VALUES
        for k in K_VALUES:
            for g in g_values:
                for beta in BETA_VALUES:
                    solutions[(model_key, k, g, beta)] = solve_model(
                        model_key, j=J, k=k, g=g, beta=beta
                    )
    return solutions


def sweep_rows(solutions: dict[tuple[str, float, float, float], object]) -> list[dict[str, object]]:
    rows: list[dict[str, object]] = []
    for (model_key, k, g, beta), solution in solutions.items():
        for eta in ETA_VALUES:
            metrics = classify_trajectory(solution, eta)
            rows.append(
                {
                    "model": model_key,
                    "model_title": MODEL_SPECS[model_key].title,
                    "J": J,
                    "K": k,
                    "g": "" if model_key == "no_ancilla" else g,
                    "beta": beta,
                    "eta": eta,
                    **metrics,
                }
            )
    return rows


def write_csv(path: Path, rows: list[dict[str, object]]) -> None:
    if not rows:
        return
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def save_trajectory_figures(solutions: dict[tuple[str, float, float, float], object]) -> list[dict[str, object]]:
    trajectory_rows: list[dict[str, object]] = []
    colors = plt.cm.viridis(np.linspace(0.05, 0.95, len(DISPLAY_ETAS)))
    for model_key, spec in MODEL_SPECS.items():
        figure, axes = plt.subplots(2, 2, figsize=(11.2, 7.4), constrained_layout=True)
        for axis, beta in zip(axes.flat, BETA_VALUES):
            solution = solutions[(model_key, 1.0, 1.0, beta)]
            times = adaptive_times(solution)
            for eta, color in zip(DISPLAY_ETAS, colors):
                fidelity = solution.fidelity(times, eta)
                axis.plot(times, fidelity, color=color, label=rf"$\eta={eta:g}$")
                for time, value in zip(times, fidelity):
                    trajectory_rows.append(
                        {
                            "figure": f"trajectories_{model_key}",
                            "model": model_key,
                            "J": J,
                            "K": 1.0,
                            "g": "" if model_key == "no_ancilla" else 1.0,
                            "beta": beta,
                            "eta": eta,
                            "time": float(time),
                            "fidelity": float(value),
                        }
                    )
            axis.set_xscale("symlog", linthresh=0.1)
            axis.set_ylim(-0.02, 1.02)
            axis.set_title(rf"$\beta={beta:g}$")
            axis.set_xlabel(r"$t\Gamma$")
            axis.set_ylabel("Target fidelity")
        axes[0, 0].legend(ncol=2)
        figure.suptitle(f"{spec.title}: fidelity trajectories ($J=K=1$, $g=1$ when present)")
        figure.savefig(FIGURES / f"trajectories_{model_key}.png", bbox_inches="tight")
        plt.close(figure)

    figure, axes = plt.subplots(2, 2, figsize=(11.2, 7.4), constrained_layout=True)
    for axis, (model_key, spec) in zip(axes.flat, MODEL_SPECS.items()):
        for k, color in zip(K_VALUES, plt.cm.plasma(np.linspace(0.1, 0.9, len(K_VALUES)))):
            solution = solutions[(model_key, k, 1.0, 2.0)]
            times = adaptive_times(solution)
            axis.plot(times, solution.fidelity(times, 0.5), color=color, label=rf"$K={k:g}$")
        axis.set_xscale("symlog", linthresh=0.1)
        axis.set_ylim(-0.02, 1.02)
        axis.set_title(spec.title)
        axis.set_xlabel(r"$t\Gamma$")
        axis.set_ylabel("Target fidelity")
        axis.legend()
    figure.suptitle(r"Coherence-strength sweep ($J=g=1$, $\beta=2$, $\eta=0.5$)")
    figure.savefig(FIGURES / "trajectories_K_sweep.png", bbox_inches="tight")
    plt.close(figure)

    figure, axes = plt.subplots(1, 3, figsize=(15.2, 4.4), constrained_layout=True)
    ancilla_models = [key for key in MODEL_SPECS if key != "no_ancilla"]
    for axis, model_key in zip(axes, ancilla_models):
        for g, color in zip(G_VALUES, plt.cm.cividis(np.linspace(0.05, 0.95, len(G_VALUES)))):
            solution = solutions[(model_key, 1.0, g, 2.0)]
            times = adaptive_times(solution)
            axis.plot(times, solution.fidelity(times, 0.5), color=color, label=rf"$g={g:g}$")
        axis.set_xscale("symlog", linthresh=0.1)
        axis.set_ylim(-0.02, 1.02)
        axis.set_title(MODEL_SPECS[model_key].title)
        axis.set_xlabel(r"$t\Gamma$")
        axis.set_ylabel("Target fidelity")
        axis.legend()
    figure.suptitle(r"Tag-strength sweep ($J=K=1$, $\beta=2$, $\eta=0.5$)")
    figure.savefig(FIGURES / "trajectories_g_sweep.png", bbox_inches="tight")
    plt.close(figure)
    return trajectory_rows


def rows_for(rows: list[dict[str, object]], **filters: object) -> list[dict[str, object]]:
    return [row for row in rows if all(row[key] == value for key, value in filters.items())]


def matrix_from_rows(
    rows: list[dict[str, object]],
    y_values: tuple[float, ...],
    x_values: tuple[float, ...],
    y_key: str,
    x_key: str,
    metric: str,
    regime: int | None = None,
) -> np.ndarray:
    lookup = {(float(row[y_key]), float(row[x_key])): row for row in rows}
    matrix = np.full((len(y_values), len(x_values)), np.nan)
    for y_index, y_value in enumerate(y_values):
        for x_index, x_value in enumerate(x_values):
            row = lookup[(float(y_value), float(x_value))]
            if regime is None or int(row["regime"]) == regime:
                matrix[y_index, x_index] = float(row[metric])
    return matrix


def image_extent(x_values: tuple[float, ...], y_values: tuple[float, ...]) -> tuple[float, float, float, float]:
    x_step = (x_values[-1] - x_values[0]) / max(len(x_values) - 1, 1)
    y_step = (y_values[-1] - y_values[0]) / max(len(y_values) - 1, 1)
    return (
        x_values[0] - x_step / 2,
        x_values[-1] + x_step / 2,
        y_values[0] - y_step / 2,
        y_values[-1] + y_step / 2,
    )


def draw_regime_map(axis: plt.Axes, matrix: np.ndarray, x_values: tuple[float, ...], y_values: tuple[float, ...]) -> None:
    image = axis.imshow(
        matrix,
        origin="lower",
        aspect="auto",
        cmap=REGIME_CMAP,
        norm=REGIME_NORM,
        interpolation="nearest",
    )
    x_indices = np.arange(len(x_values))
    shown_x = x_indices[::4] if len(x_values) > 8 else x_indices
    axis.set_xticks(shown_x, [f"{x_values[index]:g}" for index in shown_x])
    axis.set_yticks(np.arange(len(y_values)), [f"{value:g}" for value in y_values])
    return image


def save_phase_maps(rows: list[dict[str, object]]) -> None:
    no_ancilla = rows_for(rows, model="no_ancilla")
    figure, axes = plt.subplots(2, 2, figsize=(11.5, 7.2), constrained_layout=True)
    for axis, beta in zip(axes.flat, BETA_VALUES):
        selected = rows_for(no_ancilla, beta=beta)
        matrix = matrix_from_rows(selected, K_VALUES, ETA_VALUES, "K", "eta", "regime")
        image = draw_regime_map(axis, matrix, ETA_VALUES, K_VALUES)
        axis.set_title(rf"$\beta={beta:g}$")
        axis.set_xlabel(r"Noise weight $\eta$")
        axis.set_ylabel(r"$K/J$")
    colorbar = figure.colorbar(image, ax=axes, ticks=(1, 2, 3), shrink=0.86)
    colorbar.ax.set_yticklabels(("decrease", "increase", "peak"))
    figure.suptitle("No ancilla: dynamical-regime phase map")
    figure.savefig(FIGURES / "phase_no_ancilla.png", bbox_inches="tight")
    plt.close(figure)

    for model_key in (key for key in MODEL_SPECS if key != "no_ancilla"):
        figure, axes = plt.subplots(2, 2, figsize=(11.5, 7.2), constrained_layout=True)
        for axis, eta in zip(axes.flat, PHASE_ETAS):
            selected = rows_for(rows, model=model_key, beta=2.0, eta=eta)
            matrix = matrix_from_rows(selected, G_VALUES, K_VALUES, "g", "K", "regime")
            image = draw_regime_map(axis, matrix, K_VALUES, G_VALUES)
            axis.set_title(rf"$\eta={eta:g}$")
            axis.set_xlabel(r"$K/J$")
            axis.set_ylabel(r"$g/J$")
        colorbar = figure.colorbar(image, ax=axes, ticks=(1, 2, 3), shrink=0.86)
        colorbar.ax.set_yticklabels(("decrease", "increase", "peak"))
        figure.suptitle(f"{MODEL_SPECS[model_key].title}: phase map at $\\beta=2$")
        figure.savefig(FIGURES / f"phase_K_g_{model_key}.png", bbox_inches="tight")
        plt.close(figure)

        figure, axes = plt.subplots(2, 2, figsize=(11.5, 7.2), constrained_layout=True)
        for axis, eta in zip(axes.flat, PHASE_ETAS):
            selected = rows_for(rows, model=model_key, g=1.0, eta=eta)
            matrix = matrix_from_rows(selected, BETA_VALUES, K_VALUES, "beta", "K", "regime")
            image = draw_regime_map(axis, matrix, K_VALUES, BETA_VALUES)
            axis.set_title(rf"$\eta={eta:g}$")
            axis.set_xlabel(r"$K/J$")
            axis.set_ylabel(r"$\beta J$")
        colorbar = figure.colorbar(image, ax=axes, ticks=(1, 2, 3), shrink=0.86)
        colorbar.ax.set_yticklabels(("decrease", "increase", "peak"))
        figure.suptitle(f"{MODEL_SPECS[model_key].title}: phase map at $g=1$")
        figure.savefig(FIGURES / f"phase_K_beta_{model_key}.png", bbox_inches="tight")
        plt.close(figure)


def metric_panel(
    axis: plt.Axes,
    matrix: np.ndarray,
    x_values: tuple[float, ...],
    y_values: tuple[float, ...],
    title: str,
    cmap: str,
    *,
    log10: bool = False,
    fidelity_scale: bool = False,
) -> None:
    shown = np.log10(matrix) if log10 else matrix
    image = axis.imshow(
        shown,
        origin="lower",
        aspect="auto",
        cmap=cmap,
        interpolation="nearest",
        vmin=0.0 if fidelity_scale else None,
        vmax=1.0 if fidelity_scale else None,
    )
    x_indices = np.arange(len(x_values))
    shown_x = x_indices[::4] if len(x_values) > 8 else x_indices
    axis.set_xticks(shown_x, [f"{x_values[index]:g}" for index in shown_x])
    axis.set_yticks(np.arange(len(y_values)), [f"{value:g}" for value in y_values])
    axis.set_title(title)
    plt.colorbar(image, ax=axis, shrink=0.82)


def save_metric_maps(rows: list[dict[str, object]]) -> None:
    for model_key, spec in MODEL_SPECS.items():
        selected = rows_for(rows, model=model_key, beta=2.0)
        if model_key != "no_ancilla":
            selected = rows_for(selected, g=1.0)
        regime_matrix = matrix_from_rows(selected, K_VALUES, ETA_VALUES, "K", "eta", "regime")
        final_matrix = matrix_from_rows(
            selected, K_VALUES, ETA_VALUES, "K", "eta", "equilibrium_fidelity", regime=2
        )
        peak_matrix = matrix_from_rows(
            selected, K_VALUES, ETA_VALUES, "K", "eta", "peak_fidelity", regime=3
        )
        time_matrix = matrix_from_rows(
            selected, K_VALUES, ETA_VALUES, "K", "eta", "peak_to_1e_time", regime=3
        )
        figure, axes = plt.subplots(2, 2, figsize=(12.2, 8.0), constrained_layout=True)
        draw_regime_map(axes[0, 0], regime_matrix, ETA_VALUES, K_VALUES)
        axes[0, 0].set_title("Regime")
        metric_panel(
            axes[0, 1], final_matrix, ETA_VALUES, K_VALUES,
            "Regime 2: final fidelity", "Greens", fidelity_scale=True
        )
        metric_panel(
            axes[1, 0], peak_matrix, ETA_VALUES, K_VALUES,
            "Regime 3: peak fidelity", "Blues", fidelity_scale=True
        )
        metric_panel(
            axes[1, 1], time_matrix, ETA_VALUES, K_VALUES,
            r"Regime 3: $\log_{10}$ peak-to-$1/e$ time", "magma", log10=True
        )
        for axis in axes.flat:
            axis.set_xlabel(r"Noise weight $\eta$")
            axis.set_ylabel(r"$K/J$")
        figure.suptitle(f"{spec.title}: regime metrics at $\\beta=2$, $g=1$ when present")
        figure.savefig(FIGURES / f"metrics_{model_key}.png", bbox_inches="tight")
        plt.close(figure)


def write_presentation(rows: list[dict[str, object]]) -> None:
    counts: dict[str, Counter[int]] = defaultdict(Counter)
    for row in rows:
        counts[str(row["model"])][int(row["regime"])] += 1
    non_strict_count = sum(str(row["strict_requested_shape"]).lower() != "true" for row in rows)

    lines = [
        "# Simple ancilla model: Lindblad retrieval sweep",
        "",
        "## Executive summary",
        "",
        "The tag ancilla can turn label mixing into an activated process, but only a tag that is both initialized correctly and excluded from $X_5/Y_5$ bath couplings gives near-unit asymptotic target fidelity. A protected but initially noisy tag preserves its initial wrong-sector weight. A bath-coupled tag eventually restores the twofold Gibbs ambiguity, so its main benefit is a longer finite-time retrieval window rather than a new asymptotic attractor.",
        "",
        "## Models",
        "",
        "The untagged Hamiltonian is",
        "",
        "$$",
        "H_4=-J(Z_1Z_2+Z_3Z_4)-KX_1X_2X_3X_4.",
        "$$",
        "",
        "The tagged Hamiltonian is",
        "",
        "$$",
        "H_5=H_4-gZ_1Z_3Z_5.",
        "$$",
        "",
        "| Model | Initial random-noise endpoint | Retrieval-bath sites | Consequence |",
        "|---|---|---|---|",
        "| No ancilla | Maximally mixed four-qubit state | Data qubits 1--4 | Generic bath ultimately mixes the two cats |",
        "| Fully protected ancilla | Maximally mixed data with tag fixed to the correct value | Data qubits 1--4 | Correct tag sector is invariant and has a unique target ground state |",
        "| Protected noisy ancilla | Maximally mixed five-qubit state | Data qubits 1--4 | Initial wrong-tag population is frozen |",
        "| Unprotected noisy ancilla | Maximally mixed five-qubit state | All five qubits | Tag flips reconnect the degenerate tagged cats |",
        "",
        r"The maximally mixed endpoint is the exact ensemble mean of a unitarily invariant normalized random positive matrix. The noisy input is $\rho_0=(1-\eta)|g\rangle\langle g|+\eta\sigma$. Linearity means only the $\eta=0$ and $\eta=1$ endpoint solutions are required; every intermediate curve is their convex combination.",
        "",
        "## Sweep and classification",
        "",
        f"$J=1$ is fixed. The sweep uses $K/J\\in{K_VALUES}$, $g/J\\in{G_VALUES}$, $\\beta J\\in{BETA_VALUES}$, and 21 values of $\\eta$ from 0 to 1. There are {len(rows):,} classified parameter points.",
        "",
        "1. **Decrease:** the global maximum is the initial fidelity and the equilibrium value is not larger.",
        "2. **Increase:** the equilibrium fidelity is larger than the initial fidelity and there is no finite-time overshoot.",
        "3. **Peak:** fidelity exceeds both its initial and equilibrium values at a finite time and then decays.",
        "",
        f"The phase maps use this global-maximum classification so every point belongs to one of the three requested regimes. {non_strict_count} of {len(rows):,} points have a smaller secondary wiggle and are therefore not strictly monotonic in the calculus sense; these are flagged by `strict_requested_shape=false` in the CSV rather than hidden or assigned an unrequested fourth color.",
        "",
        "For regime 3, the characteristic decay time is the elapsed time from the peak until the excess fidelity above equilibrium falls to $1/e$ of its peak value. The output table also records the time to enter a 5% band above equilibrium.",
        "",
        "## Regime counts",
        "",
        "| Model | Decrease | Increase | Peak then decrease |",
        "|---|---:|---:|---:|",
    ]
    for model_key, spec in MODEL_SPECS.items():
        count = counts[model_key]
        lines.append(f"| {spec.title} | {count[1]} | {count[2]} | {count[3]} |")

    lines.extend(["", "## Fidelity trajectories", ""])
    for model_key, spec in MODEL_SPECS.items():
        lines.extend(
            [
                f"### {spec.title}",
                "",
                f"![{spec.title} trajectories](figures/trajectories_{model_key}.png)",
                "",
            ]
        )
    lines.extend(
        [
            "### Hamiltonian-strength comparisons",
            "",
            "![K sweep](figures/trajectories_K_sweep.png)",
            "",
            "![g sweep](figures/trajectories_g_sweep.png)",
            "",
            "## Phase maps",
            "",
            "The colors identify decreasing (orange), increasing (green), and finite-time peak (blue) behavior.",
            "",
            "![No-ancilla phase map](figures/phase_no_ancilla.png)",
            "",
        ]
    )
    for model_key in (key for key in MODEL_SPECS if key != "no_ancilla"):
        title = MODEL_SPECS[model_key].title
        lines.extend(
            [
                f"### {title}",
                "",
                f"![{title} K-g phase map](figures/phase_K_g_{model_key}.png)",
                "",
                f"![{title} K-beta phase map](figures/phase_K_beta_{model_key}.png)",
                "",
            ]
        )

    lines.extend(["## Regime-specific metrics", ""])
    for model_key, spec in MODEL_SPECS.items():
        model_rows = rows_for(rows, model=model_key)
        peaks = [row for row in model_rows if int(row["regime"]) == 3]
        increases = [row for row in model_rows if int(row["regime"]) == 2]
        lines.extend([f"### {spec.title}", ""])
        if increases:
            best_final = max(increases, key=lambda row: float(row["equilibrium_fidelity"]))
            lines.append(
                f"The largest regime-2 final fidelity is {float(best_final['equilibrium_fidelity']):.6f} at "
                f"$K={best_final['K']}$, $g={best_final['g'] or 'n/a'}$, $\\beta={best_final['beta']}$, and $\\eta={float(best_final['eta']):.2f}$."
            )
        if peaks:
            best_peak = max(peaks, key=lambda row: float(row["peak_fidelity"]))
            slowest_peak = max(peaks, key=lambda row: float(row["peak_to_1e_time"]))
            lines.append(
                f"The largest regime-3 peak is {float(best_peak['peak_fidelity']):.6f} at "
                f"$K={best_peak['K']}$, $g={best_peak['g'] or 'n/a'}$, $\\beta={best_peak['beta']}$, and $\\eta={float(best_peak['eta']):.2f}$."
            )
            lines.append(
                f"The longest peak-to-$1/e$ decay time in the grid is {float(slowest_peak['peak_to_1e_time']):.6g}/\\Gamma at "
                f"$K={slowest_peak['K']}$, $g={slowest_peak['g'] or 'n/a'}$, $\\beta={slowest_peak['beta']}$, and $\\eta={float(slowest_peak['eta']):.2f}$."
            )
        lines.extend(["", f"![{spec.title} metrics](figures/metrics_{model_key}.png)", ""])

    lines.extend(
        [
            "## Interpretation",
            "",
            "- Increasing $K$ suppresses loss of the positive-cat stabilizer and generally raises the low-temperature cat-manifold population.",
            "- Increasing $g$ creates a larger mismatch penalty between the data label $Z_1Z_3$ and the ancilla tag $Z_5$. It delays label transfer only when the bath can flip the tag; when $Z_5$ is conserved, it instead makes each tag sector a target-selective cooling problem.",
            r"- Higher $\beta$ improves ground-space occupation but can make the decay from a transient peak extremely slow. This is why time is displayed on a symmetric-log scale and why the spectral solution, rather than a short fixed integration window, is used.",
            r"- A protected noisy tag cannot repair probability initialized in the wrong $Z_5$ sector. This is visible as an $\eta$-dependent ceiling even when the within-sector thermal fidelity is nearly one.",
            "- An unprotected tag does not change the asymptotic factor-of-two ambiguity: a primitive detailed-balance bath assigns equal equilibrium weight to the two degenerate tagged ground states. It can nevertheless move the regime boundary and extend the useful finite-time peak.",
            "",
            "## Numerical method and limitations",
            "",
            "The energy-resolved Pauli Lindblad equation is reduced exactly to a population master equation in the common stabilizer eigenbasis. The reduction is exact for the target fidelity of the chosen perfect/random-mixture inputs: Pauli jumps permute joint eigenstates, so off-diagonal density-matrix elements do not feed the target population. The study uses the ensemble-mean random density matrix rather than one seed-dependent realization. It does not include the separately added phase-dephasing channel, coherent control, readout error, or non-Pauli bath couplings.",
            "",
            "## Data and reproduction",
            "",
        "- `results/sweep_results.csv`: every classified parameter point and metric.",
            "- `results/representative_trajectories.csv`: plotted reference trajectories.",
            "- `results/regime_counts.csv`: regime counts by model.",
            "- `results/metadata.json`: grid and definition metadata.",
            "- Run `python run_study.py` with the dependencies in `requirements.txt` to regenerate everything.",
        ]
    )
    (ROOT / "RESULTS.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    RESULTS.mkdir(exist_ok=True)
    FIGURES.mkdir(exist_ok=True)
    configure_style()
    solutions = build_solutions()
    rows = sweep_rows(solutions)
    write_csv(RESULTS / "sweep_results.csv", rows)
    trajectories = save_trajectory_figures(solutions)
    write_csv(RESULTS / "representative_trajectories.csv", trajectories)
    save_phase_maps(rows)
    save_metric_maps(rows)

    count_rows = []
    for model_key, spec in MODEL_SPECS.items():
        counter = Counter(int(row["regime"]) for row in rows if row["model"] == model_key)
        count_rows.append(
            {
                "model": model_key,
                "model_title": spec.title,
                "decrease": counter[1],
                "increase": counter[2],
                "peak_then_decrease": counter[3],
            }
        )
    write_csv(RESULTS / "regime_counts.csv", count_rows)

    metadata = {
        "fixed_J": J,
        "K_values": K_VALUES,
        "g_values": G_VALUES,
        "beta_values": BETA_VALUES,
        "eta_values": ETA_VALUES,
        "bath_rate_Gamma": 1.0,
        "noise_endpoint": "unitarily invariant random-density ensemble mean",
        "eta_linearity": "rho(eta,t)=(1-eta)rho(0,t)+eta rho(1,t)",
        "regimes": REGIME_NAMES,
        "peak_decay_time": "elapsed time from peak to 1/e of peak excess above equilibrium",
        "thermalization_time_5pct": "absolute time after which peak excess first falls to 5%",
        "row_count": len(rows),
    }
    (RESULTS / "metadata.json").write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    write_presentation(rows)
    print(f"Generated {len(rows)} sweep rows, {len(trajectories)} trajectory rows, and {len(list(FIGURES.glob('*.png')))} figures.")


if __name__ == "__main__":
    main()
