"""Quantify coherence versus an environment record of the error branch."""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from control_compatibility import (
    CompatibilitySettings,
    apply_partially_resolved_cycle,
    coherent_memory_superposition,
    stored_memories,
)


HERE = Path(__file__).resolve().parent
FIGURES = HERE / "figures"
DATA = HERE / "data"


def main() -> None:
    settings = CompatibilitySettings()
    memories = stored_memories()
    target = coherent_memory_superposition(memories)
    initial = np.outer(target, target.conj())
    resolutions = np.linspace(0.0, 1.0, 41)
    cycle_count = round(settings.total_time / settings.cycle_time)
    times = np.linspace(0.0, settings.total_time, cycle_count + 1)
    fidelity_grid = np.empty((len(resolutions), len(times)), dtype=float)

    for row, resolution in enumerate(resolutions):
        rho = initial.copy()
        fidelity_grid[row, 0] = 1.0
        for cycle in range(cycle_count):
            rho = apply_partially_resolved_cycle(rho, settings, resolution)
            fidelity_grid[row, cycle + 1] = np.real(np.vdot(target, rho @ target))

    FIGURES.mkdir(exist_ok=True)
    DATA.mkdir(exist_ok=True)
    figure, axis = plt.subplots(figsize=(8.2, 5.0), constrained_layout=True)
    image = axis.pcolormesh(
        times,
        resolutions,
        fidelity_grid,
        shading="auto",
        vmin=0.25,
        vmax=1.0,
        cmap="viridis",
    )
    contours = axis.contour(
        times,
        resolutions,
        fidelity_grid,
        levels=(0.5, 0.75, 0.9),
        colors="white",
        linewidths=1.0,
    )
    axis.clabel(contours, inline=True, fontsize=9, fmt="F=%.2f")
    axis.set(
        title="Quantum-memory coherence versus environment-record availability",
        xlabel=r"Storage time $(1/\gamma)$",
        ylabel="Probability that the complete error branch is externally recorded",
    )
    figure.colorbar(image, ax=axis, label="Coherent memory-manifold fidelity")
    figure.savefig(FIGURES / "syndrome-resolution-sweep.png", dpi=190)
    plt.close(figure)

    rows = []
    for resolution, trajectory in zip(resolutions, fidelity_grid):
        for time, fidelity in zip(times, trajectory):
            rows.append((resolution, time, fidelity))
    np.savetxt(
        DATA / "syndrome_resolution_sweep.csv",
        np.asarray(rows),
        delimiter=",",
        header="resolution_probability,time,fidelity",
        comments="",
    )
    final = fidelity_grid[:, -1]
    required_index = np.flatnonzero(final >= 0.9)
    required = resolutions[required_index[0]] if len(required_index) else np.nan
    print(f"resolution_for_final_fidelity_at_least_0.9,{required:.6f}")
    print(f"parity_only_final_fidelity,{final[0]:.9f}")
    print(f"fully_resolved_final_fidelity,{final[-1]:.9f}")


if __name__ == "__main__":
    main()
