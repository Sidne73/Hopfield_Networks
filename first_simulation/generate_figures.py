"""Regenerate the fidelity figures embedded in SIMULATION_DETAILS.md."""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from qhn_simulator import MEMORIES, simulate_fidelity


FIGURE_DIRECTORY = Path(__file__).resolve().parent / "figures"


def make_figure(memory_key: str, filename: str, beta: float = 2.0) -> None:
    result = simulate_fidelity(
        beta,
        memory_key=memory_key,
        ambient_relaxation_rate=0.0,
        ambient_dephasing_rate=0.0,
        n_initial_states=8,
        initial_kind="pure",
        seed=7,
    )
    figure, axis = plt.subplots(figsize=(8.2, 4.7), constrained_layout=True)
    for index in range(result.fidelities.shape[1]):
        axis.plot(
            result.times,
            result.fidelities[:, index],
            linewidth=1.45,
            alpha=0.88,
            label=f"Initial state {index + 1}",
        )
    axis.axhline(
        result.equilibrium_fidelity,
        color="black",
        linestyle="--",
        linewidth=1.7,
        label=f"Engineered-bath Gibbs limit = {result.equilibrium_fidelity:.3f}",
    )
    axis.set(
        title=f"{result.memory.label}, beta = {beta:g}",
        xlabel="Time (1/gamma)",
        ylabel="Stored-state fidelity",
        xlim=(result.times[0], result.times[-1]),
        ylim=(0.0, 1.0),
    )
    axis.grid(alpha=0.22)
    axis.legend(ncol=3, fontsize=8, loc="lower right")
    FIGURE_DIRECTORY.mkdir(exist_ok=True)
    figure.savefig(FIGURE_DIRECTORY / filename, dpi=170)
    plt.close(figure)


def make_all_memory_mean_figure() -> None:
    """Compare mean trajectories under the same two-bath conditions."""

    beta_control = 2.0
    beta_ambient = 0.5
    relaxation_rate = 0.08
    dephasing_rate = 0.12
    figure, axis = plt.subplots(figsize=(8.4, 5.0), constrained_layout=True)
    colors = plt.rcParams["axes.prop_cycle"].by_key()["color"]
    line_styles = ("-", "--", "-.", ":")

    for index, key in enumerate(MEMORIES):
        result = simulate_fidelity(
            beta_control,
            memory_key=key,
            beta_ambient=beta_ambient,
            ambient_relaxation_rate=relaxation_rate,
            ambient_dephasing_rate=dephasing_rate,
            n_initial_states=32,
            initial_kind="pure",
            seed=23,
        )
        color = colors[index % len(colors)]
        axis.plot(
            result.times,
            result.fidelities.mean(axis=1),
            color=color,
            linestyle=line_styles[index],
            linewidth=2.2,
            label=f"{result.memory.label}  (Fss={result.equilibrium_fidelity:.3f})",
        )
        axis.axhline(
            result.equilibrium_fidelity,
            color=color,
            linestyle=":",
            linewidth=1.1,
            alpha=0.75,
        )

    axis.set(
        title=(
            "Mean retrieval with engineered and ambient noise\n"
            "beta_c=2, beta_a=0.5, kappa_1=0.08 gamma, "
            "kappa_phi=0.12 gamma"
        ),
        xlabel="Time (1/gamma)",
        ylabel="Mean stored-state fidelity",
        xlim=(0.0, 8.0),
        ylim=(0.0, 1.0),
    )
    axis.grid(alpha=0.22)
    axis.legend(fontsize=8, loc="lower right")
    FIGURE_DIRECTORY.mkdir(exist_ok=True)
    figure.savefig(
        FIGURE_DIRECTORY / "mean-fidelity-all-memories-ambient.png", dpi=170
    )
    plt.close(figure)


def make_dephasing_scan_figure() -> None:
    """Show how pure computational dephasing changes each exact steady state."""

    dephasing_rates = np.linspace(0.0, 0.30, 16)
    figure, axis = plt.subplots(figsize=(8.2, 4.8), constrained_layout=True)

    line_styles = ("-", "--", "-.", ":")
    for index, (key, memory) in enumerate(MEMORIES.items()):
        steady_fidelities = []
        for dephasing_rate in dephasing_rates:
            result = simulate_fidelity(
                2.0,
                memory_key=key,
                beta_ambient=1.0,
                ambient_relaxation_rate=0.0,
                ambient_dephasing_rate=float(dephasing_rate),
                n_initial_states=1,
                n_times=2,
                t_max=0.01,
            )
            steady_fidelities.append(result.equilibrium_fidelity)
        axis.plot(
            dephasing_rates,
            steady_fidelities,
            marker="o",
            markersize=3.5,
            linestyle=line_styles[index],
            linewidth=2.0,
            label=memory.label,
        )

    axis.set(
        title="Exact steady fidelity versus computational-basis dephasing",
        xlabel="Dephasing rate kappa_phi/gamma",
        ylabel="Steady-state fidelity",
        xlim=(0.0, 0.30),
        ylim=(0.45, 0.95),
    )
    axis.grid(alpha=0.22)
    axis.legend(fontsize=8)
    FIGURE_DIRECTORY.mkdir(exist_ok=True)
    figure.savefig(
        FIGURE_DIRECTORY / "steady-fidelity-vs-dephasing.png", dpi=170
    )
    plt.close(figure)


if __name__ == "__main__":
    make_figure("product_0011", "fidelity-product-0011.png")
    make_figure("cat_0011_1100", "fidelity-coherent-cat.png")
    make_figure("linear_cluster", "fidelity-linear-cluster.png")
    make_all_memory_mean_figure()
    make_dephasing_scan_figure()
