"""Optimize independent X/Y/Z controls on every qubit and generate plots."""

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
UNIFORM_CONTROLS = HERE / "optimized_uniform_controls.npy"


def main() -> None:
    settings = ControlSettings()
    initial = ensemble_average_initial_state(count=24, seed=17)

    # The replicated optimized uniform field is a physically meaningful warm
    # start and guarantees that the larger site-dependent search begins in the
    # previously studied control family.
    if not UNIFORM_CONTROLS.exists():
        subprocess.run(
            [sys.executable, str(HERE / "run_control_experiment.py")],
            cwd=HERE,
            check=True,
        )
    uniform_controls = np.load(UNIFORM_CONTROLS)
    warm_start = np.tile(uniform_controls, (1, 4))
    optimization = optimize_controls(
        settings,
        iterations=150,
        learning_rate=5.0,
        initial_vector=initial,
        site_dependent=True,
        initial_controls=warm_start,
    )
    np.save(HERE / "optimized_site_dependent_controls.npy", optimization.controls)

    controlled = exact_trajectory(
        optimization.controls,
        initial,
        settings,
        site_dependent=True,
    )
    uncontrolled = exact_trajectory(
        np.zeros_like(optimization.controls),
        initial,
        settings,
        site_dependent=True,
    )

    FIGURES.mkdir(exist_ok=True)
    boundaries = np.linspace(0.0, settings.total_time, settings.n_segments + 1)
    reshaped_controls = optimization.controls.reshape(
        settings.n_segments, 4, 3
    )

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
                reshaped_controls[:, site, component],
                boundaries,
                color=colors[component],
                linewidth=1.7,
                label=labels[component],
            )
        axis.axhline(0.0, color="black", linewidth=0.7, alpha=0.55)
        axis.set_ylabel(f"Qubit {site + 1}\nAmplitude")
        axis.grid(alpha=0.22)
    axes[0].set_title("Optimized site-dependent fields for the cat memory")
    axes[0].legend(ncol=3, loc="upper left")
    axes[-1].set_xlabel(r"Time $(1/\gamma)$")
    axes[-1].set_xlim(0.0, settings.total_time)
    figure.savefig(
        FIGURES / "optimized-cat-site-dependent-fields.png", dpi=180
    )
    plt.close(figure)

    figure, (fidelity_axis, difference_axis) = plt.subplots(
        2,
        1,
        figsize=(8.4, 6.3),
        sharex=True,
        gridspec_kw={"height_ratios": (3.0, 1.2)},
        constrained_layout=True,
    )
    fidelity_axis.plot(
        uncontrolled.times,
        uncontrolled.fidelities,
        linewidth=2.2,
        label="No external control",
        color="tab:gray",
    )
    fidelity_axis.plot(
        controlled.times,
        controlled.fidelities,
        linewidth=2.0,
        linestyle="--",
        label="Site-dependent optimized control",
        color="tab:red",
    )
    fidelity_axis.set(
        title=(
            "Cat-memory retrieval with site-dependent control "
            r"($\beta_c=2,\ \kappa_\phi=0.12\gamma$)"
        ),
        ylabel="Mean fidelity",
        ylim=(0.0, 1.0),
    )
    fidelity_axis.grid(alpha=0.22)
    fidelity_axis.legend()

    difference = controlled.fidelities - uncontrolled.fidelities
    difference_axis.plot(
        controlled.times,
        1000.0 * difference,
        color="tab:purple",
        linewidth=1.8,
    )
    difference_axis.axhline(0.0, color="black", linewidth=0.8)
    difference_axis.set(
        xlabel=r"Time $(1/\gamma)$",
        ylabel=r"$10^3\Delta F$",
        xlim=(0.0, settings.total_time),
    )
    difference_axis.grid(alpha=0.22)
    figure.savefig(
        FIGURES / "cat-fidelity-site-dependent-comparison.png", dpi=180
    )
    plt.close(figure)

    uncontrolled_area = np.trapz(
        uncontrolled.fidelities, uncontrolled.times
    ) / settings.total_time
    controlled_area = np.trapz(
        controlled.fidelities, controlled.times
    ) / settings.total_time
    print(f"Initial mean fidelity: {uncontrolled.fidelities[0]:.9f}")
    print(f"Uncontrolled final fidelity: {uncontrolled.fidelities[-1]:.9f}")
    print(f"Site-controlled final fidelity: {controlled.fidelities[-1]:.9f}")
    print(f"Uncontrolled time-averaged fidelity: {uncontrolled_area:.9f}")
    print(f"Site-controlled time-averaged fidelity: {controlled_area:.9f}")
    print(
        "Maximum site-dependent amplitude: "
        f"{np.max(np.abs(optimization.controls)):.9f}"
    )
    print(
        "Discretized objective: "
        f"{optimization.objective_history[0]:.9f} -> "
        f"{optimization.objective_history[-1]:.9f}"
    )


if __name__ == "__main__":
    main()
