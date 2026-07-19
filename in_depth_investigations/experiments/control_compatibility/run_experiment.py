"""Generate plots and tables for the memory-compatibility experiment."""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from control_compatibility import CompatibilitySettings, simulate


HERE = Path(__file__).resolve().parent
FIGURES = HERE / "figures"
DATA = HERE / "data"


def main() -> None:
    settings = CompatibilitySettings()
    result = simulate(settings)
    FIGURES.mkdir(exist_ok=True)
    DATA.mkdir(exist_ok=True)

    figure, axes = plt.subplots(
        1, 2, figsize=(11.2, 4.6), sharex=True, constrained_layout=True
    )
    colors = {
        "ideal": "#009E73",
        "uncontrolled": "0.42",
        "parity": "#0072B2",
        "oracle": "#D55E00",
    }
    axes[0].plot(
        result.times,
        result.ideal_basis_fidelity,
        color=colors["ideal"],
        linewidth=2.3,
        label="No dephasing",
    )
    axes[0].plot(
        result.times,
        result.uncontrolled_basis_fidelity,
        color=colors["uncontrolled"],
        linewidth=2.3,
        label="Dephasing, uncontrolled",
    )
    axes[0].plot(
        result.times,
        result.parity_basis_fidelity,
        color=colors["parity"],
        linewidth=2.0,
        linestyle="--",
        label="Parity-only feedback",
    )
    axes[0].set(
        title="Stored memories tested individually",
        xlabel=r"Time $(1/\gamma)$",
        ylabel="Mean basis-memory fidelity",
        xlim=(0.0, settings.total_time),
        ylim=(0.0, 1.03),
    )
    axes[0].grid(alpha=0.22)

    axes[1].plot(
        result.times,
        result.ideal_superposition_fidelity,
        color=colors["ideal"],
        linewidth=2.3,
        label="No dephasing",
    )
    axes[1].plot(
        result.times,
        result.uncontrolled_superposition_fidelity,
        color=colors["uncontrolled"],
        linewidth=2.3,
        label="Dephasing, uncontrolled",
    )
    axes[1].plot(
        result.times,
        result.parity_superposition_fidelity,
        color=colors["parity"],
        linewidth=2.2,
        label="Parity-only feedback",
    )
    axes[1].plot(
        result.times,
        result.oracle_superposition_fidelity,
        color=colors["oracle"],
        linewidth=1.8,
        linestyle=":",
        label="Location-resolved upper bound",
    )
    axes[1].set(
        title="Coherent superposition of memories",
        xlabel=r"Time $(1/\gamma)$",
        ylabel="Memory-manifold fidelity",
        xlim=(0.0, settings.total_time),
        ylim=(0.0, 1.03),
    )
    axes[1].grid(alpha=0.22)
    handles, labels = axes[1].get_legend_handles_labels()
    figure.legend(handles, labels, loc="outside lower center", ncol=4)
    figure.savefig(FIGURES / "memory-compatibility-fidelities.png", dpi=190)
    plt.close(figure)

    figure, axis = plt.subplots(figsize=(6.0, 5.0), constrained_layout=True)
    image = axis.imshow(
        result.final_pairwise_coherence_matrix,
        vmin=0.0,
        vmax=1.0,
        cmap="magma",
    )
    axis.set(
        title="Normalized inter-memory coherence after parity feedback",
        xlabel="Memory index",
        ylabel="Memory index",
        xticks=range(4),
        yticks=range(4),
    )
    for row in range(4):
        for column in range(4):
            value = result.final_pairwise_coherence_matrix[row, column]
            axis.text(
                column,
                row,
                f"{value:.2f}",
                ha="center",
                va="center",
                color="white" if value < 0.55 else "black",
            )
    figure.colorbar(image, ax=axis, label="Normalized magnitude")
    figure.savefig(FIGURES / "pairwise-coherence-matrix.png", dpi=190)
    plt.close(figure)

    table = np.column_stack(
        (
            result.times,
            result.uncontrolled_basis_fidelity,
            result.parity_basis_fidelity,
            result.uncontrolled_superposition_fidelity,
            result.parity_superposition_fidelity,
            result.oracle_superposition_fidelity,
            result.parity_logical_coherence,
        )
    )
    np.savetxt(
        DATA / "compatibility_trajectories.csv",
        table,
        delimiter=",",
        header=(
            "time,uncontrolled_basis_fidelity,parity_basis_fidelity,"
            "uncontrolled_superposition_fidelity,parity_superposition_fidelity,"
            "oracle_superposition_fidelity,parity_logical_coherence"
        ),
        comments="",
    )

    print("metric,uncontrolled,parity_feedback,oracle")
    print(
        "final_basis_fidelity,"
        f"{result.uncontrolled_basis_fidelity[-1]:.9f},"
        f"{result.parity_basis_fidelity[-1]:.9f},"
        f"{result.oracle_basis_fidelity[-1]:.9f}"
    )
    print(
        "final_superposition_fidelity,"
        f"{result.uncontrolled_superposition_fidelity[-1]:.9f},"
        f"{result.parity_superposition_fidelity[-1]:.9f},"
        f"{result.oracle_superposition_fidelity[-1]:.9f}"
    )
    print(
        "final_parity_logical_coherence,,"
        f"{result.parity_logical_coherence[-1]:.9f},"
    )


if __name__ == "__main__":
    main()

