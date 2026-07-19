"""Compare regularized and unregularized uniform/site-dependent controls."""

from dataclasses import replace
from pathlib import Path
import subprocess
import sys

import matplotlib.pyplot as plt
import numpy as np

from naive_control import (
    ControlSettings,
    ensemble_average_initial_state,
    exact_trajectory,
    optimize_controls,
)


HERE = Path(__file__).resolve().parent
FIGURES = HERE / "figures"
REGULARIZED_UNIFORM = HERE / "optimized_uniform_controls.npy"
REGULARIZED_SITE = HERE / "optimized_site_dependent_controls.npy"
ZERO_UNIFORM = HERE / "optimized_uniform_controls_zero_regularization.npy"
ZERO_SITE = HERE / "optimized_site_dependent_controls_zero_regularization.npy"


def time_average(trajectory, total_time: float) -> float:
    """Return the trapezoidal time average of a fidelity trajectory."""

    return float(np.trapz(trajectory.fidelities, trajectory.times) / total_time)


def ensure_regularized_controls() -> None:
    """Generate the reference controls if they are not already present."""

    if not REGULARIZED_UNIFORM.exists():
        subprocess.run(
            [sys.executable, str(HERE / "run_control_experiment.py")],
            cwd=HERE,
            check=True,
        )
    if not REGULARIZED_SITE.exists():
        subprocess.run(
            [sys.executable, str(HERE / "run_site_dependent_experiment.py")],
            cwd=HERE,
            check=True,
        )


def plot_uniform_fields(controls: np.ndarray, settings: ControlSettings) -> None:
    boundaries = np.linspace(0.0, settings.total_time, settings.n_segments + 1)
    figure, axis = plt.subplots(figsize=(8.4, 4.7), constrained_layout=True)
    labels = (r"$\Omega_x(t)$", r"$\Omega_y(t)$", r"$\Omega_z(t)$")
    colors = ("tab:blue", "tab:orange", "tab:green")
    for component in range(3):
        axis.stairs(
            controls[:, component],
            boundaries,
            label=labels[component],
            color=colors[component],
            linewidth=2.0,
        )
    axis.axhline(0.0, color="black", linewidth=0.8, alpha=0.55)
    axis.set(
        title="Uniform control without amplitude or smoothness regularization",
        xlabel=r"Time $(1/\gamma)$",
        ylabel=r"Field amplitude $(\gamma)$",
        xlim=(0.0, settings.total_time),
    )
    axis.grid(alpha=0.22)
    axis.legend()
    figure.savefig(
        FIGURES / "zero-regularization-uniform-control-fields.png", dpi=180
    )
    plt.close(figure)


def plot_site_fields(controls: np.ndarray, settings: ControlSettings) -> None:
    boundaries = np.linspace(0.0, settings.total_time, settings.n_segments + 1)
    reshaped = controls.reshape(settings.n_segments, 4, 3)
    figure, axes = plt.subplots(
        4,
        1,
        figsize=(9.0, 10.0),
        sharex=True,
        sharey=True,
        constrained_layout=True,
    )
    labels = (r"$\Omega_{x,q}(t)$", r"$\Omega_{y,q}(t)$", r"$\Omega_{z,q}(t)$")
    colors = ("tab:blue", "tab:orange", "tab:green")
    for site, axis in enumerate(axes):
        for component in range(3):
            axis.stairs(
                reshaped[:, site, component],
                boundaries,
                color=colors[component],
                linewidth=1.7,
                label=labels[component],
            )
        axis.axhline(0.0, color="black", linewidth=0.7, alpha=0.55)
        axis.set_ylabel(f"Qubit {site + 1}\nAmplitude")
        axis.grid(alpha=0.22)
    axes[0].set_title(
        "Site-dependent control without amplitude or smoothness regularization"
    )
    axes[0].legend(ncol=3, loc="upper left")
    axes[-1].set_xlabel(r"Time $(1/\gamma)$")
    axes[-1].set_xlim(0.0, settings.total_time)
    figure.savefig(
        FIGURES / "zero-regularization-site-dependent-control-fields.png",
        dpi=180,
    )
    plt.close(figure)


def plot_fidelities(
    uncontrolled,
    regularized_uniform,
    zero_uniform,
    regularized_site,
    zero_site,
) -> None:
    figure, axes = plt.subplots(
        2,
        2,
        figsize=(11.2, 7.2),
        sharex=True,
        constrained_layout=True,
        gridspec_kw={"height_ratios": (3.0, 1.2)},
    )
    cases = (
        (
            axes[0, 0],
            axes[1, 0],
            regularized_uniform,
            zero_uniform,
            "Uniform control",
        ),
        (
            axes[0, 1],
            axes[1, 1],
            regularized_site,
            zero_site,
            "Site-dependent control",
        ),
    )
    for fidelity_axis, difference_axis, regularized, unregularized, title in cases:
        fidelity_axis.plot(
            uncontrolled.times,
            uncontrolled.fidelities,
            color="tab:gray",
            linewidth=2.0,
            label="No external control",
        )
        fidelity_axis.plot(
            regularized.times,
            regularized.fidelities,
            color="tab:blue",
            linewidth=1.9,
            linestyle="--",
            label="Regularized",
        )
        fidelity_axis.plot(
            unregularized.times,
            unregularized.fidelities,
            color="tab:red",
            linewidth=1.9,
            label=r"$\lambda_\Omega=\lambda_s=0$",
        )
        fidelity_axis.set(title=title, ylabel="Mean fidelity", ylim=(0.0, 1.0))
        fidelity_axis.grid(alpha=0.22)
        fidelity_axis.legend(fontsize=9)

        delta = unregularized.fidelities - regularized.fidelities
        difference_axis.plot(
            unregularized.times,
            1000.0 * delta,
            color="tab:purple",
            linewidth=1.8,
        )
        difference_axis.axhline(0.0, color="black", linewidth=0.8)
        difference_axis.set(
            xlabel=r"Time $(1/\gamma)$",
            ylabel=r"$10^3\Delta F$",
            xlim=(unregularized.times[0], unregularized.times[-1]),
        )
        difference_axis.grid(alpha=0.22)
    figure.suptitle(
        "Effect of removing control regularization on cat-memory fidelity"
    )
    figure.savefig(
        FIGURES / "zero-regularization-fidelity-comparison.png", dpi=180
    )
    plt.close(figure)


def main() -> None:
    regularized_settings = ControlSettings()
    settings = replace(
        regularized_settings,
        amplitude_penalty=0.0,
        smoothness_penalty=0.0,
    )
    initial = ensemble_average_initial_state(count=24, seed=17)
    ensure_regularized_controls()

    uniform_optimization = optimize_controls(
        settings,
        iterations=220,
        learning_rate=20.0,
        seed=5,
        initial_vector=initial,
    )
    np.save(ZERO_UNIFORM, uniform_optimization.controls)

    site_warm_start = np.tile(uniform_optimization.controls, (1, 4))
    site_optimization = optimize_controls(
        settings,
        iterations=150,
        learning_rate=5.0,
        initial_vector=initial,
        site_dependent=True,
        initial_controls=site_warm_start,
    )
    np.save(ZERO_SITE, site_optimization.controls)

    regularized_uniform_controls = np.load(REGULARIZED_UNIFORM)
    regularized_site_controls = np.load(REGULARIZED_SITE)
    uncontrolled = exact_trajectory(
        np.zeros_like(uniform_optimization.controls), initial, settings
    )
    regularized_uniform = exact_trajectory(
        regularized_uniform_controls, initial, settings
    )
    zero_uniform = exact_trajectory(
        uniform_optimization.controls, initial, settings
    )
    regularized_site = exact_trajectory(
        regularized_site_controls,
        initial,
        settings,
        site_dependent=True,
    )
    zero_site = exact_trajectory(
        site_optimization.controls,
        initial,
        settings,
        site_dependent=True,
    )

    FIGURES.mkdir(exist_ok=True)
    plot_uniform_fields(uniform_optimization.controls, settings)
    plot_site_fields(site_optimization.controls, settings)
    plot_fidelities(
        uncontrolled,
        regularized_uniform,
        zero_uniform,
        regularized_site,
        zero_site,
    )

    trajectories = {
        "No control": uncontrolled,
        "Regularized uniform": regularized_uniform,
        "Unregularized uniform": zero_uniform,
        "Regularized site-dependent": regularized_site,
        "Unregularized site-dependent": zero_site,
    }
    print("case,final_fidelity,time_averaged_fidelity,max_amplitude")
    maxima = {
        "No control": 0.0,
        "Regularized uniform": float(np.max(np.abs(regularized_uniform_controls))),
        "Unregularized uniform": float(
            np.max(np.abs(uniform_optimization.controls))
        ),
        "Regularized site-dependent": float(
            np.max(np.abs(regularized_site_controls))
        ),
        "Unregularized site-dependent": float(
            np.max(np.abs(site_optimization.controls))
        ),
    }
    for name, trajectory in trajectories.items():
        print(
            f"{name},{trajectory.fidelities[-1]:.9f},"
            f"{time_average(trajectory, settings.total_time):.9f},"
            f"{maxima[name]:.9f}"
        )


if __name__ == "__main__":
    main()
