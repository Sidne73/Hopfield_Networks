"""Optimize the cat-memory control and regenerate the report figures."""

from pathlib import Path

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


def main() -> None:
    settings = ControlSettings()
    initial = ensemble_average_initial_state(count=24, seed=17)
    optimization = optimize_controls(settings, initial_vector=initial)
    np.save(HERE / "optimized_uniform_controls.npy", optimization.controls)
    controlled = exact_trajectory(optimization.controls, initial, settings)
    uncontrolled = exact_trajectory(
        np.zeros_like(optimization.controls), initial, settings
    )

    FIGURES.mkdir(exist_ok=True)
    boundaries = np.linspace(0.0, settings.total_time, settings.n_segments + 1)

    figure, axis = plt.subplots(figsize=(8.4, 4.7), constrained_layout=True)
    labels = (r"$\Omega_x(t)$", r"$\Omega_y(t)$", r"$\Omega_z(t)$")
    colors = ("tab:blue", "tab:orange", "tab:green")
    for component in range(3):
        axis.stairs(
            optimization.controls[:, component],
            boundaries,
            label=labels[component],
            color=colors[component],
            linewidth=2.0,
        )
    axis.axhline(0.0, color="black", linewidth=0.8, alpha=0.55)
    axis.set(
        title="Optimized uniform control field for the cat memory",
        xlabel=r"Time $(1/\gamma)$",
        ylabel=r"Field amplitude $(\gamma)$",
        xlim=(0.0, settings.total_time),
    )
    axis.grid(alpha=0.22)
    axis.legend()
    figure.savefig(FIGURES / "optimized-cat-control-fields.png", dpi=180)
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
        label="Gradient-optimized control",
        color="tab:blue",
    )
    fidelity_axis.set(
        title=(
            "Cat-memory retrieval with Markovian dephasing "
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
    figure.savefig(FIGURES / "cat-fidelity-control-comparison.png", dpi=180)
    plt.close(figure)

    uncontrolled_area = np.trapz(
        uncontrolled.fidelities, uncontrolled.times
    ) / settings.total_time
    controlled_area = np.trapz(
        controlled.fidelities, controlled.times
    ) / settings.total_time
    print(f"Initial mean fidelity: {uncontrolled.fidelities[0]:.9f}")
    print(f"Uncontrolled final fidelity: {uncontrolled.fidelities[-1]:.9f}")
    print(f"Controlled final fidelity: {controlled.fidelities[-1]:.9f}")
    print(f"Uncontrolled time-averaged fidelity: {uncontrolled_area:.9f}")
    print(f"Controlled time-averaged fidelity: {controlled_area:.9f}")
    print(
        "Maximum optimized amplitude: "
        f"{np.max(np.abs(optimization.controls)):.9f}"
    )
    print(
        "Discretized objective: "
        f"{optimization.objective_history[0]:.9f} -> "
        f"{optimization.objective_history[-1]:.9f}"
    )


if __name__ == "__main__":
    main()
