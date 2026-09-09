"""Fit and dynamically validate analytic no-ancilla control schedules.

Run from the repository root with::

    python -m no_ancilla_control_fits.fit_controls

The source data are read only from ``generic_two_memory_scaling``.  Every
generated artifact is written below this package directory.
"""

from __future__ import annotations

import csv
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Sequence

import matplotlib.pyplot as plt
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import least_squares

from generic_two_memory_scaling.model import (
    ControlSettings,
    CueTask,
    LumpedTwoMemoryProblem,
    random_pattern_pair,
)


ROOT = Path(__file__).resolve().parent
SOURCE = ROOT.parent / "generic_two_memory_scaling" / "results" / "control_schedules.csv"
RESULTS = ROOT / "results"
FIGURES = ROOT / "figures"
REPORT = ROOT / "CONTROL_FIT_REPORT.md"
N_VALUES = (4, 6, 8, 10, 12)
TOTAL_TIME = 16.0
BOUNDS = {"T": (0.15, 1.50), "K": (0.25, 4.00)}


@dataclass(frozen=True)
class FitResult:
    control: str
    n_qubits: int
    family: str
    parameters: np.ndarray
    parameter_names: tuple[str, ...]
    fitted: np.ndarray
    rmse: float
    max_abs_error: float
    r_squared: float
    aicc: float
    loo_rmse: float
    bound_valid: bool
    selected: bool = False

    @property
    def n_parameters(self) -> int:
        return len(self.parameters)


def read_source() -> dict[int, dict[str, np.ndarray]]:
    grouped: dict[int, dict[str, list[float]]] = {}
    with SOURCE.open(newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            if row["model"] != "no_ancilla":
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


def candidate_names(control: str) -> tuple[str, ...]:
    common = (
        "constant",
        "affine",
        "quadratic",
        "cosine_ramp",
        "exponential_relaxation",
        "clipped_affine",
    )
    return common + (("floor_exponential",) if control == "T" else ())


def parameter_names(family: str) -> tuple[str, ...]:
    return {
        "constant": ("c",),
        "affine": ("a", "b"),
        "quadratic": ("a", "b", "c"),
        "cosine_ramp": ("a", "b"),
        "exponential_relaxation": ("a", "b", "lambda"),
        "clipped_affine": ("a", "b"),
        "floor_exponential": ("A", "lambda"),
    }[family]


def evaluate_family(
    family: str,
    s: np.ndarray | float,
    parameters: Sequence[float],
    bounds: tuple[float, float],
) -> np.ndarray:
    x = np.asarray(s, dtype=float)
    p = np.asarray(parameters, dtype=float)
    if family == "constant":
        return np.full_like(x, p[0], dtype=float)
    if family == "affine":
        return p[0] + p[1] * x
    if family == "quadratic":
        return p[0] + p[1] * x + p[2] * x**2
    if family == "cosine_ramp":
        return p[0] + p[1] * (1.0 - np.cos(np.pi * x)) / 2.0
    if family == "exponential_relaxation":
        return p[0] + p[1] * np.exp(-p[2] * x)
    if family == "clipped_affine":
        return np.clip(p[0] + p[1] * x, bounds[0], bounds[1])
    if family == "floor_exponential":
        return bounds[0] + p[0] * np.exp(-p[1] * x)
    raise KeyError(family)


def fit_parameters(
    family: str,
    s: np.ndarray,
    y: np.ndarray,
    bounds: tuple[float, float],
) -> np.ndarray:
    s = np.asarray(s, dtype=float)
    y = np.asarray(y, dtype=float)
    if family == "constant":
        return np.asarray([np.mean(y)])
    if family == "affine":
        return np.linalg.lstsq(np.column_stack((np.ones_like(s), s)), y, rcond=None)[0]
    if family == "quadratic":
        design = np.column_stack((np.ones_like(s), s, s**2))
        return np.linalg.lstsq(design, y, rcond=None)[0]
    if family == "cosine_ramp":
        design = np.column_stack((np.ones_like(s), (1.0 - np.cos(np.pi * s)) / 2.0))
        return np.linalg.lstsq(design, y, rcond=None)[0]

    scale = bounds[1] - bounds[0]
    affine = np.linalg.lstsq(np.column_stack((np.ones_like(s), s)), y, rcond=None)[0]
    if family == "clipped_affine":
        starts = (affine, np.asarray([y[0], y[-1] - y[0]]))
        lower = np.asarray([bounds[0] - 2.0 * scale, -5.0 * scale])
        upper = np.asarray([bounds[1] + 2.0 * scale, 5.0 * scale])
    elif family == "floor_exponential":
        amplitude = max(0.0, y[0] - bounds[0])
        starts = tuple(np.asarray([amplitude, rate]) for rate in (0.2, 1.0, 4.0, 12.0))
        lower = np.asarray([0.0, 0.01])
        upper = np.asarray([scale, 30.0])
    elif family == "exponential_relaxation":
        starts = tuple(
            np.asarray([y[-1], y[0] - y[-1], rate])
            for rate in (0.1, 0.5, 2.0, 8.0)
        )
        lower = np.asarray([bounds[0] - 3.0 * scale, -5.0 * scale, 0.01])
        upper = np.asarray([bounds[1] + 3.0 * scale, 5.0 * scale, 30.0])
    else:
        raise KeyError(family)

    best = None
    for start in starts:
        start = np.clip(start, lower + 1.0e-10, upper - 1.0e-10)
        trial = least_squares(
            lambda p: evaluate_family(family, s, p, bounds) - y,
            start,
            bounds=(lower, upper),
            xtol=1.0e-13,
            ftol=1.0e-13,
            gtol=1.0e-13,
            max_nfev=5000,
        )
        sse = float(np.sum(trial.fun**2))
        if best is None or sse < best[0]:
            best = (sse, trial.x)
    assert best is not None
    return best[1]


def loo_error(
    family: str,
    s: np.ndarray,
    y: np.ndarray,
    bounds: tuple[float, float],
) -> float:
    errors = []
    for omitted in range(len(y)):
        keep = np.arange(len(y)) != omitted
        try:
            parameters = fit_parameters(family, s[keep], y[keep], bounds)
            prediction = float(evaluate_family(family, s[omitted], parameters, bounds))
            errors.append(prediction - y[omitted])
        except (ValueError, np.linalg.LinAlgError):
            return float("inf")
    return float(np.sqrt(np.mean(np.square(errors))))


def fit_candidate(
    control: str,
    n_qubits: int,
    family: str,
    s: np.ndarray,
    y: np.ndarray,
) -> FitResult:
    bounds = BOUNDS[control]
    parameters = fit_parameters(family, s, y, bounds)
    fitted = evaluate_family(family, s, parameters, bounds)
    residual = fitted - y
    sse = float(np.sum(residual**2))
    rmse = float(np.sqrt(sse / len(y)))
    max_error = float(np.max(np.abs(residual)))
    total = float(np.sum((y - np.mean(y)) ** 2))
    r_squared = 1.0 if total <= 1.0e-28 and sse <= 1.0e-28 else (
        float("nan") if total <= 1.0e-28 else 1.0 - sse / total
    )
    count = len(parameters)
    safe_sse = max(sse, np.finfo(float).tiny)
    aic = len(y) * np.log(safe_sse / len(y)) + 2.0 * count
    aicc = aic + 2.0 * count * (count + 1) / (len(y) - count - 1)
    dense = evaluate_family(family, np.linspace(0.0, 1.0, 2001), parameters, bounds)
    bound_valid = bool(
        np.all(np.isfinite(dense))
        and np.min(dense) >= bounds[0] - 1.0e-10
        and np.max(dense) <= bounds[1] + 1.0e-10
    )
    return FitResult(
        control=control,
        n_qubits=n_qubits,
        family=family,
        parameters=parameters,
        parameter_names=parameter_names(family),
        fitted=fitted,
        rmse=rmse,
        max_abs_error=max_error,
        r_squared=r_squared,
        aicc=float(aicc),
        loo_rmse=loo_error(family, s, y, bounds),
        bound_valid=bound_valid,
    )


def select_candidate(candidates: list[FitResult], y: np.ndarray) -> FitResult:
    """Select by AICc, with a conservative predictive-error safeguard.

    A model must be physically bounded.  Among models whose LOO error is no
    worse than 1.5 times the best LOO error (plus a tiny scale-aware tolerance),
    AICc decides.  The rule prevents an excellent in-sample but unstable curve
    from winning on seven knots.
    """

    valid = [candidate for candidate in candidates if candidate.bound_valid]
    if not valid:
        raise RuntimeError("no bound-valid candidate")
    best_loo = min(candidate.loo_rmse for candidate in valid)
    tolerance = 1.0e-10 + 0.01 * max(float(np.ptp(y)), 1.0e-6)
    predictive = [
        candidate
        for candidate in valid
        if candidate.loo_rmse <= 1.5 * best_loo + tolerance
    ]
    winner = min(predictive, key=lambda item: (item.aicc, item.n_parameters, item.loo_rmse))
    # Clipping is unnecessary when the unconstrained affine curve is already
    # bound-valid and numerically identical.  Prefer the differentiable form in
    # that case; retain clipping only when it encodes a genuinely active bound.
    if winner.family == "clipped_affine":
        affine = next((item for item in valid if item.family == "affine"), None)
        if affine is not None and abs(affine.rmse - winner.rmse) <= 1.0e-10:
            winner = affine
    return FitResult(**{**winner.__dict__, "selected": True})


def fit_all(
    source: dict[int, dict[str, np.ndarray]],
) -> tuple[list[FitResult], dict[tuple[int, str], FitResult]]:
    all_results: list[FitResult] = []
    selected: dict[tuple[int, str], FitResult] = {}
    for n_qubits in N_VALUES:
        s = source[n_qubits]["time"] / TOTAL_TIME
        for control in ("T", "K"):
            y = source[n_qubits][control]
            candidates = [
                fit_candidate(control, n_qubits, family, s, y)
                for family in candidate_names(control)
            ]
            winner = select_candidate(candidates, y)
            selected[(n_qubits, control)] = winner
            all_results.extend(
                winner if item.family == winner.family else item for item in candidates
            )
    return all_results, selected


def control_callable(
    n_qubits: int, selected: dict[tuple[int, str], FitResult]
) -> Callable[[float], np.ndarray]:
    temperature = selected[(n_qubits, "T")]
    coupling = selected[(n_qubits, "K")]

    def controls(time: float) -> np.ndarray:
        s = np.clip(time / TOTAL_TIME, 0.0, 1.0)
        return np.asarray(
            [
                float(evaluate_family(temperature.family, s, temperature.parameters, BOUNDS["T"])),
                float(evaluate_family(coupling.family, s, coupling.parameters, BOUNDS["K"])),
            ]
        )

    return controls


def simulate_callable(
    problem: LumpedTwoMemoryProblem,
    tasks: Sequence[CueTask],
    controls: Callable[[float], np.ndarray],
) -> tuple[np.ndarray, np.ndarray]:
    times = np.linspace(0.0, problem.settings.total_time, problem.settings.n_steps + 1)
    initial = np.asarray([task.initial for task in tasks], dtype=float)
    batch = len(tasks)

    def rhs(time: float, flat: np.ndarray) -> np.ndarray:
        population = flat.reshape(batch, problem.dimension)
        rates = problem.rates_only(controls(time))
        derivative = np.empty_like(population)
        for task_index in range(batch):
            flows = rates * population[task_index, problem.initial_indices]
            derivative[task_index] = np.bincount(
                problem.final_indices, weights=flows, minlength=problem.dimension
            ) - np.bincount(
                problem.initial_indices, weights=flows, minlength=problem.dimension
            )
        return derivative.ravel()

    solution = solve_ivp(
        rhs,
        (0.0, problem.settings.total_time),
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


def distances_for_size(n_qubits: int) -> tuple[tuple[str, int], ...]:
    low = max(1, int(round(0.25 * n_qubits)))
    balanced = n_qubits // 2
    return (("balanced", balanced),) if low == balanced else (
        ("low", low),
        ("balanced", balanced),
    )


def validate_dynamics(
    source: dict[int, dict[str, np.ndarray]],
    selected: dict[tuple[int, str], FitResult],
) -> list[dict[str, object]]:
    rows: list[dict[str, object]] = []
    settings = ControlSettings()
    for n_qubits in N_VALUES:
        knots = np.column_stack((source[n_qubits]["T"], source[n_qubits]["K"]))
        analytic = control_callable(n_qubits, selected)
        for separation, distance in distances_for_size(n_qubits):
            seed = 2026080200 + 100 * n_qubits + distance
            patterns = random_pattern_pair(n_qubits, distance, seed)
            problem = LumpedTwoMemoryProblem(patterns, "no_ancilla", settings)
            radius = max(1, int(round(0.4 * patterns.effective_distance)))
            tasks = tuple(
                task
                for memory in (0, 1)
                for task in (
                    problem.independent_bit_flip_task(memory, 0.20),
                    problem.exact_radius_task(memory, radius),
                )
            )
            source_trajectory = problem.simulate_batch(
                knots, tasks, n_times=settings.n_steps + 1
            )
            _, analytic_populations = simulate_callable(problem, tasks, analytic)
            for task_index, task in enumerate(tasks):
                target = task.data_target
                source_fidelity = source_trajectory.populations[:, task_index] @ target
                analytic_fidelity = analytic_populations[:, task_index] @ target
                source_objective = float(problem.objective_weights @ source_fidelity)
                analytic_objective = float(problem.objective_weights @ analytic_fidelity)
                rows.append(
                    {
                        "n_qubits": n_qubits,
                        "separation": separation,
                        "hamming_distance": distance,
                        "memory": task.memory,
                        "input_family": task.input_family,
                        "noise_value": task.noise_value,
                        "source_terminal_fidelity": source_fidelity[-1],
                        "analytic_terminal_fidelity": analytic_fidelity[-1],
                        "terminal_difference_analytic_minus_source": analytic_fidelity[-1] - source_fidelity[-1],
                        "terminal_fidelity_loss": source_fidelity[-1] - analytic_fidelity[-1],
                        "max_absolute_trajectory_difference": np.max(np.abs(analytic_fidelity - source_fidelity)),
                        "source_weighted_fidelity_objective": source_objective,
                        "analytic_weighted_fidelity_objective": analytic_objective,
                        "objective_difference_analytic_minus_source": analytic_objective - source_objective,
                        "analytic_minimum_population": np.min(analytic_populations[:, task_index]),
                        "analytic_maximum_normalization_error": np.max(
                            np.abs(analytic_populations[:, task_index].sum(axis=1) - 1.0)
                        ),
                    }
                )
    return rows


def n_scaling_rows(
    source: dict[int, dict[str, np.ndarray]],
) -> list[dict[str, object]]:
    n = np.asarray(N_VALUES, dtype=float)
    features: dict[str, np.ndarray] = {}
    for control in ("T", "K"):
        features[f"{control}_start"] = np.asarray([source[size][control][0] for size in N_VALUES])
        features[f"{control}_end"] = np.asarray([source[size][control][-1] for size in N_VALUES])
        features[f"{control}_mean"] = np.asarray([np.mean(source[size][control]) for size in N_VALUES])
        features[f"{control}_delta"] = features[f"{control}_end"] - features[f"{control}_start"]

    rows: list[dict[str, object]] = []
    designs = {
        "constant": lambda values: np.ones((len(values), 1)),
        "linear_N": lambda values: np.column_stack((np.ones(len(values)), (values - 8.0) / 4.0)),
        "affine_inverse_N": lambda values: np.column_stack((np.ones(len(values)), 1.0 / values)),
    }
    for feature, y in features.items():
        candidate_rows = []
        for family, design_function in designs.items():
            design = design_function(n)
            parameters = np.linalg.lstsq(design, y, rcond=None)[0]
            fitted = design @ parameters
            errors = []
            for omitted in range(len(n)):
                keep = np.arange(len(n)) != omitted
                train_design = design_function(n[keep])
                held_design = design_function(n[[omitted]])
                trial = np.linalg.lstsq(train_design, y[keep], rcond=None)[0]
                errors.append(float((held_design @ trial).item() - y[omitted]))
            candidate_rows.append(
                {
                    "feature": feature,
                    "family": family,
                    "parameters_json": json.dumps(parameters.tolist()),
                    "rmse": float(np.sqrt(np.mean((fitted - y) ** 2))),
                    "loo_rmse": float(np.sqrt(np.mean(np.square(errors)))),
                    "selected": False,
                }
            )
        winner = min(candidate_rows, key=lambda row: (float(row["loo_rmse"]), len(json.loads(str(row["parameters_json"])))))
        winner["selected"] = True
        rows.extend(candidate_rows)
    return rows


def write_csv(path: Path, rows: list[dict[str, object]]) -> None:
    if not rows:
        return
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def fit_rows(results: list[FitResult]) -> list[dict[str, object]]:
    rows = []
    for result in results:
        rows.append(
            {
                "n_qubits": result.n_qubits,
                "control": result.control,
                "family": result.family,
                "formula_parameters_json": json.dumps(
                    dict(zip(result.parameter_names, result.parameters.tolist()))
                ),
                "n_parameters": result.n_parameters,
                "rmse": result.rmse,
                "max_abs_error": result.max_abs_error,
                "r_squared": result.r_squared,
                "aicc": result.aicc,
                "loo_rmse": result.loo_rmse,
                "bound_valid": result.bound_valid,
                "selected": result.selected,
            }
        )
    return rows


def selected_curve_rows(
    selected: dict[tuple[int, str], FitResult], points: int = 401
) -> list[dict[str, object]]:
    rows = []
    for n_qubits in N_VALUES:
        times = np.linspace(0.0, TOTAL_TIME, points)
        controls = control_callable(n_qubits, selected)
        for index, time in enumerate(times):
            values = controls(float(time))
            rows.append(
                {
                    "n_qubits": n_qubits,
                    "time": time,
                    "normalized_time": time / TOTAL_TIME,
                    "T": values[0],
                    "K": values[1],
                    "T_family": selected[(n_qubits, "T")].family,
                    "K_family": selected[(n_qubits, "K")].family,
                }
            )
    return rows


def configure_plots() -> None:
    plt.rcParams.update(
        {
            "font.size": 10,
            "axes.grid": True,
            "grid.alpha": 0.25,
            "figure.dpi": 130,
        }
    )


def save_fit_figure(
    source: dict[int, dict[str, np.ndarray]],
    selected: dict[tuple[int, str], FitResult],
) -> None:
    figure, axes = plt.subplots(2, 1, figsize=(8.0, 7.0), sharex=True)
    colors = plt.cm.viridis(np.linspace(0.08, 0.92, len(N_VALUES)))
    dense_time = np.linspace(0.0, TOTAL_TIME, 501)
    for color, n_qubits in zip(colors, N_VALUES):
        control = control_callable(n_qubits, selected)
        dense = np.asarray([control(time) for time in dense_time])
        for index, name in enumerate(("T", "K")):
            axes[index].plot(dense_time, dense[:, index], color=color, label=f"$N={n_qubits}$")
            axes[index].scatter(
                source[n_qubits]["time"], source[n_qubits][name], color=color, s=25, zorder=3
            )
    axes[0].set_ylabel("Temperature $T/\\Gamma$")
    axes[1].set_ylabel("Parity coupling $K/\\Gamma$")
    axes[1].set_xlabel("Time $\\Gamma t$")
    axes[0].legend(ncol=3, fontsize=9)
    figure.suptitle("Selected analytic curves and optimized control knots")
    figure.tight_layout()
    figure.savefig(FIGURES / "analytic_control_fits.png", bbox_inches="tight")
    plt.close(figure)


def save_residual_figure(
    source: dict[int, dict[str, np.ndarray]],
    selected: dict[tuple[int, str], FitResult],
) -> None:
    figure, axes = plt.subplots(1, 2, figsize=(10.0, 3.8))
    colors = plt.cm.viridis(np.linspace(0.08, 0.92, len(N_VALUES)))
    for color, n_qubits in zip(colors, N_VALUES):
        s = source[n_qubits]["time"] / TOTAL_TIME
        for axis, name in zip(axes, ("T", "K")):
            fit = selected[(n_qubits, name)]
            residual = evaluate_family(fit.family, s, fit.parameters, BOUNDS[name]) - source[n_qubits][name]
            axis.plot(source[n_qubits]["time"], residual, marker="o", color=color, label=f"$N={n_qubits}$")
    for axis, name in zip(axes, ("T", "K")):
        axis.axhline(0.0, color="black", lw=0.8)
        axis.set_title(f"{name} knot residuals")
        axis.set_xlabel("Time $\\Gamma t$")
        axis.set_ylabel("Fit minus optimized")
    axes[1].legend(fontsize=8)
    figure.tight_layout()
    figure.savefig(FIGURES / "fit_residuals.png", bbox_inches="tight")
    plt.close(figure)


def save_validation_figure(rows: list[dict[str, object]]) -> None:
    figure, axes = plt.subplots(1, 2, figsize=(10.0, 4.0))
    for family, marker, color in (("independent_q", "o", "#0072B2"), ("exact_r", "s", "#D55E00")):
        subset = [row for row in rows if row["input_family"] == family]
        axes[0].scatter(
            [row["source_terminal_fidelity"] for row in subset],
            [row["analytic_terminal_fidelity"] for row in subset],
            label=family,
            marker=marker,
            color=color,
            alpha=0.75,
        )
        means = []
        for n_qubits in N_VALUES:
            values = [
                float(row["terminal_difference_analytic_minus_source"])
                for row in subset
                if row["n_qubits"] == n_qubits
            ]
            means.append(np.mean(values))
        axes[1].plot(N_VALUES, means, marker=marker, color=color, label=family)
    axes[0].plot([0.45, 1.0], [0.45, 1.0], color="black", lw=1.0, ls="--")
    axes[0].set_xlabel("Piecewise-linear terminal fidelity")
    axes[0].set_ylabel("Analytic-fit terminal fidelity")
    axes[0].legend()
    axes[1].axhline(0.0, color="black", lw=0.8)
    axes[1].set_xlabel("$N$")
    axes[1].set_ylabel("Mean analytic minus source fidelity")
    axes[1].legend()
    figure.suptitle("Dynamic validation of the analytic controls")
    figure.tight_layout()
    figure.savefig(FIGURES / "dynamic_validation.png", bbox_inches="tight")
    plt.close(figure)


def format_parameters(fit: FitResult) -> str:
    return ", ".join(
        f"${name}={value:.7g}$" for name, value in zip(fit.parameter_names, fit.parameters)
    )


def formula_text(family: str, control: str) -> str:
    low, high = BOUNDS[control]
    return {
        "constant": "$u(s)=c$",
        "affine": "$u(s)=a+bs$",
        "quadratic": "$u(s)=a+bs+cs^2$",
        "cosine_ramp": "$u(s)=a+b[1-\\cos(\\pi s)]/2$",
        "exponential_relaxation": "$u(s)=a+b\\exp(-\\lambda s)$",
        "clipped_affine": rf"$u(s)=\operatorname{{clip}}(a+bs,{low:g},{high:g})$",
        "floor_exponential": rf"$u(s)={low:g}+A\exp(-\lambda s)$",
    }[family]


def write_report(
    source: dict[int, dict[str, np.ndarray]],
    all_fits: list[FitResult],
    selected: dict[tuple[int, str], FitResult],
    validation: list[dict[str, object]],
    scaling: list[dict[str, object]],
) -> None:
    max_terminal_abs = max(abs(float(row["terminal_difference_analytic_minus_source"])) for row in validation)
    mean_terminal_abs = float(np.mean([abs(float(row["terminal_difference_analytic_minus_source"])) for row in validation]))
    max_trajectory = max(float(row["max_absolute_trajectory_difference"]) for row in validation)
    mean_objective_abs = float(np.mean([abs(float(row["objective_difference_analytic_minus_source"])) for row in validation]))
    max_objective_abs = max(abs(float(row["objective_difference_analytic_minus_source"])) for row in validation)
    max_norm = max(float(row["analytic_maximum_normalization_error"]) for row in validation)
    min_population = min(float(row["analytic_minimum_population"]) for row in validation)

    lines = [
        "# Analytic fits to the optimized no-ancilla controls",
        "",
        "## Executive summary",
        "",
        "The seven-knot schedules from the two-memory scaling experiment admit compact analytic approximations. Temperature is an active-bound solution: it is exactly $T=0.15\\Gamma$ for $N=6,8,10,12$, while $N=4$ is described by a clipped cooling ramp that reaches the same floor early. The parity control $K$ requires only constant, affine, cosine-ramp, or quadratic descriptions depending on $N$; no high-order interpolation is justified by seven knots.",
        "",
        f"Across {len(validation)} representative propagations (both memories, all available separations, $q=0.20$, and the training-like exact-radius cue), the mean absolute terminal-fidelity change is {mean_terminal_abs:.3e} and the worst absolute change is {max_terminal_abs:.3e}. The largest pointwise fidelity-trajectory difference is {max_trajectory:.3e}; the worst change in the original weighted fidelity functional is {max_objective_abs:.3e}. These errors quantify replacement of the piecewise-linear schedule by the continuous formulas, not uncertainty in the original optimum.",
        "",
        "There is no defensible universal coefficient law in $N$ from five independently optimized schedules. The mean $K$ level has a broad upward tendency, but endpoints and ramp directions are non-monotone. Extrapolation beyond $N=4$--$12$ would therefore be an unsupported model assumption.",
        "",
        "## 1. Source schedules and units",
        "",
        "The source is `../generic_two_memory_scaling/results/control_schedules.csv`, restricted to `model=no_ancilla`. At each $N$, one schedule was optimized jointly across the two cue ensembles and the available low/balanced memory separations. There are seven equally spaced knots on $0\\leq\\Gamma t\\leq16$. Units use the bath rate $\\Gamma=1$, with bounds $0.15\\leq T/\\Gamma\\leq1.50$ and $0.25\\leq K/\\Gamma\\leq4.00$.",
        "",
        "Define normalized time",
        "",
        "$$",
        "s=\\frac{t}{t_f}=\\frac{\\Gamma t}{16},\\qquad 0\\leq s\\leq1.",
        "$$",
        "",
        "All coefficients below are dimensionless in the $\\Gamma=1$ convention.",
        "",
        "## 2. Candidate families and selection",
        "",
        "The candidates were constant, affine, quadratic, a fixed-shape cosine ramp, a three-parameter exponential relaxation, and a clipped affine ramp. Temperature also included an exponential relaxation to the known lower bound. These families encode flat driving, a constant-rate ramp, one smooth curvature, a smooth finite-time anneal, and the projected optimizer's active control bound.",
        "",
        "For every candidate the analysis reports knot RMSE, maximum absolute knot error, $R^2$, small-sample corrected Akaike information criterion (AICc), leave-one-knot-out RMSE, and a dense-grid bound check. Selection is restricted to physically bounded curves whose leave-one-out error is within a conservative factor of the best predictive error; AICc then penalizes unnecessary parameters. Complete diagnostics are in `results/candidate_fit_diagnostics.csv`.",
        "",
        "With $n=7$, AICc strongly penalizes three-parameter curves. A polynomial of degree six could interpolate the data exactly but would have zero residual degrees of freedom, uncontrolled between-knot behavior, and no physical interpretation; it was deliberately excluded.",
        "",
        "## 3. Selected analytic controls",
        "",
        "| $N$ | Control | Family and formula | Coefficients | RMSE | Max error | $R^2$ | LOO RMSE |",
        "|---:|:---:|---|---|---:|---:|---:|---:|",
    ]
    for n_qubits in N_VALUES:
        for control in ("T", "K"):
            fit = selected[(n_qubits, control)]
            r2 = "n/a" if not np.isfinite(fit.r_squared) else f"{fit.r_squared:.6f}"
            lines.append(
                f"| {n_qubits} | {control} | {fit.family}; {formula_text(fit.family, control)} | {format_parameters(fit)} | {fit.rmse:.3e} | {fit.max_abs_error:.3e} | {r2} | {fit.loo_rmse:.3e} |"
            )
    lines += [
        "",
        "The clipping operator is $\\operatorname{clip}(x,l,u)=\\min[u,\\max(l,x)]$. It is continuous but has slope discontinuities where a bound becomes active. If a differentiable control is required for symbolic work, it should be replaced by a separately validated smooth approximation rather than silently dropping the bound.",
        "",
        "![Analytic control fits](figures/analytic_control_fits.png)",
        "",
        "![Fit residuals](figures/fit_residuals.png)",
        "",
        "## 4. Physical interpretation",
        "",
        "### Temperature",
        "",
        "The Glauber-type transition probability in the reduced generator is $[1+\\exp(\\Delta E/T)]^{-1}$. Lowering $T$ suppresses energetically uphill errors while retaining downhill relaxation. The optimized solution pushes $T$ to its allowed minimum for almost the entire protocol, so the fit should preserve this active constraint. For $N\\geq6$, a constant at the exact bound is both the simplest and exact description. The short $N=4$ cooling transient is represented by a clipped ramp rather than by oscillatory interpolation.",
        "",
        "### Parity coupling",
        "",
        "The term $-K(t)P$ splits the two global cat-parity sectors by $2K$. Large $K$ energetically favors the target parity and suppresses parity leakage, but it can also alter which $X/Y$-assisted syndrome-repair paths remain accessible. The $N=4$ rising ramp has the familiar retrieve-then-freeze interpretation. The mild falling or nearly flat schedules at larger $N$ show that this interpretation is not universal: $K$ is balancing parity protection, repair kinetics, and the objective's late-retention weighting.",
        "",
        "The small non-monotonic knot deviations should not be overinterpreted. Every source schedule came from only 20 projected-Adam iterations with explicit slope/curvature penalties; it is a good bounded iterate, not a proof of the continuum optimum.",
        "",
        "## 5. Dynamic validation",
        "",
        "The formulas were inserted directly into the same time-dependent population master equation and integrated independently with DOP853. They were not resampled onto seven knots. Validation uses both memory labels, $q=0.20$, exact radius $r=\\max[1,\\operatorname{round}(0.4d_{\\mathrm{eff}})]$, and every low/balanced separation present in the source study.",
        "",
        "| $N$ | Cases | Mean source $F(t_f)$ | Mean analytic $F(t_f)$ | Mean signed change | Worst absolute change |",
        "|---:|---:|---:|---:|---:|---:|",
    ]
    for n_qubits in N_VALUES:
        subset = [row for row in validation if row["n_qubits"] == n_qubits]
        source_mean = np.mean([float(row["source_terminal_fidelity"]) for row in subset])
        analytic_mean = np.mean([float(row["analytic_terminal_fidelity"]) for row in subset])
        differences = np.asarray([float(row["terminal_difference_analytic_minus_source"]) for row in subset])
        lines.append(
            f"| {n_qubits} | {len(subset)} | {source_mean:.6f} | {analytic_mean:.6f} | {np.mean(differences):+.3e} | {np.max(np.abs(differences)):.3e} |"
        )
    lines += [
        "",
        f"Probability conservation remained accurate to {max_norm:.3e}; the minimum integrated population was {min_population:.3e}. Full task-level values and weighted-objective differences are in `results/dynamic_validation.csv`.",
        "",
        "![Dynamic validation](figures/dynamic_validation.png)",
        "",
        "A fitted control can occasionally yield a slightly higher terminal fidelity than the source because the original optimization maximized a regularized mixture of terminal, late-retention, and trajectory fidelity rather than terminal fidelity alone. Such a gain is not evidence that the curve is a re-optimized protocol.",
        "",
        "## 6. Dependence on system size",
        "",
        "Start, end, mean, and end-minus-start features were compared against a constant, a linear law in $N$, and an affine law in $1/N$, using leave-one-$N$-out prediction. The complete comparison is in `results/n_scaling_diagnostics.csv`.",
        "",
        "The one reasonably stable descriptive trend is the knot-mean parity coupling",
        "",
        "$$",
        "\\overline{K}_N/\\Gamma\\approx3.1051+0.09816(N-8),",
        "$$",
        "",
        "with in-sample RMSE $0.0639$ and leave-one-$N$-out RMSE $0.1142$. This summarizes the tested interval only. Ramp directions and endpoints do not follow the same law, so this is not a universal schedule $K_N(t)$.",
        "",
        "| Feature | Predictively selected family | LOO RMSE |",
        "|---|---|---:|",
    ]
    for feature in sorted({str(row["feature"]) for row in scaling}):
        winner = next(row for row in scaling if row["feature"] == feature and row["selected"])
        lines.append(f"| `{feature}` | {winner['family']} | {float(winner['loo_rmse']):.3e} |")
    lines += [
        "",
        "These feature fits are diagnostics, not scaling laws. Five $N$ values are too few to distinguish asymptotic behavior, and the selected temporal family itself changes with $N$. A genuine analytic scaling claim requires additional sizes, repeated optimizations or uncertainty estimates, and ideally controls re-optimized within one common parametric family.",
        "",
        "## 7. Cautions for analytic use",
        "",
        "1. The formulas approximate the obtained controls, not the globally optimal controls.",
        "2. The fits are validated only on $0\\leq\\Gamma t\\leq16$ and must not be extrapolated in time.",
        "3. The $N$ dependence must not be extrapolated beyond the five simulated sizes.",
        "4. Replacing a clipped ramp by a smooth function changes the generator near the active bound and requires new propagation checks.",
        "5. For gradient-based follow-up work, the fitted coefficients should be used as a low-dimensional initialization and re-optimized against the physical objective.",
        "6. Fidelity agreement on the representative tasks does not guarantee agreement for all $q$, all radii, or a modified memory Hamiltonian.",
        "",
        "## 8. Reproducibility and artifacts",
        "",
        "Run `python -m no_ancilla_control_fits.fit_controls` from the repository root. The script deterministically reads the original CSV, refits every candidate, propagates the validation ensemble, regenerates all tables, and creates the figures.",
        "",
        "- `results/candidate_fit_diagnostics.csv`: all candidate scores and selected flags.",
        "- `results/selected_fit_parameters.csv`: the ten selected formulas and coefficients.",
        "- `results/selected_control_curves.csv`: dense samples of the selected formulas.",
        "- `results/dynamic_validation.csv`: task-level propagation comparison.",
        "- `results/n_scaling_diagnostics.csv`: limited coefficient/feature scaling tests.",
        "- `results/summary.json`: machine-readable headline numerical checks.",
        "- `test_fits.py`: formula, bounds, source-data, and generated-result checks.",
        "",
    ]
    REPORT.write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    RESULTS.mkdir(parents=True, exist_ok=True)
    FIGURES.mkdir(parents=True, exist_ok=True)
    configure_plots()
    source = read_source()
    all_fits, selected = fit_all(source)
    validation = validate_dynamics(source, selected)
    scaling = n_scaling_rows(source)
    curves = selected_curve_rows(selected)
    write_csv(RESULTS / "candidate_fit_diagnostics.csv", fit_rows(all_fits))
    write_csv(
        RESULTS / "selected_fit_parameters.csv",
        [row for row in fit_rows(all_fits) if row["selected"]],
    )
    write_csv(RESULTS / "selected_control_curves.csv", curves)
    write_csv(RESULTS / "dynamic_validation.csv", validation)
    write_csv(RESULTS / "n_scaling_diagnostics.csv", scaling)
    summary = {
        "source": str(SOURCE.relative_to(ROOT.parent)).replace("\\", "/"),
        "n_values": list(N_VALUES),
        "source_knots_per_control": 7,
        "validation_cases": len(validation),
        "mean_absolute_terminal_fidelity_change": float(
            np.mean([abs(float(row["terminal_difference_analytic_minus_source"])) for row in validation])
        ),
        "maximum_absolute_terminal_fidelity_change": max(
            abs(float(row["terminal_difference_analytic_minus_source"])) for row in validation
        ),
        "maximum_absolute_trajectory_fidelity_change": max(
            float(row["max_absolute_trajectory_difference"]) for row in validation
        ),
        "mean_absolute_weighted_fidelity_objective_change": float(
            np.mean([abs(float(row["objective_difference_analytic_minus_source"])) for row in validation])
        ),
        "maximum_absolute_weighted_fidelity_objective_change": max(
            abs(float(row["objective_difference_analytic_minus_source"])) for row in validation
        ),
        "maximum_normalization_error": max(
            float(row["analytic_maximum_normalization_error"]) for row in validation
        ),
        "minimum_population": min(float(row["analytic_minimum_population"]) for row in validation),
        "selected_families": {
            str(n): {control: selected[(n, control)].family for control in ("T", "K")}
            for n in N_VALUES
        },
    }
    (RESULTS / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    save_fit_figure(source, selected)
    save_residual_figure(source, selected)
    save_validation_figure(validation)
    write_report(source, all_fits, selected, validation, scaling)
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
