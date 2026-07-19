"""Generate the coherent XXXX-control figure and numerical summary."""

from pathlib import Path

import matplotlib.pyplot as plt

from coherent_nonlocal import NonlocalSettings, compare


HERE = Path(__file__).resolve().parent
FIGURES = HERE / "figures"


def main() -> None:
    settings = NonlocalSettings()
    result = compare(settings)
    FIGURES.mkdir(exist_ok=True)

    figure, (axis, difference_axis) = plt.subplots(
        2,
        1,
        figsize=(8.7, 6.4),
        sharex=True,
        gridspec_kw={"height_ratios": (3.0, 1.2)},
        constrained_layout=True,
    )
    axis.plot(
        result.ideal.times,
        result.ideal.fidelities,
        color="#009E73",
        linewidth=2.3,
        label="No phase dephasing",
    )
    axis.plot(
        result.noisy_uncontrolled.times,
        result.noisy_uncontrolled.fidelities,
        color="0.4",
        linewidth=2.3,
        label="Dephasing, no external control",
    )
    axis.plot(
        result.noisy_controlled.times,
        result.noisy_controlled.fidelities,
        color="#0072B2",
        linewidth=1.9,
        linestyle="--",
        label=r"Dephasing with $-uXXXX$ control",
    )
    axis.set(
        title=(
            "Direct coherent stabilizer control under Markovian dephasing\n"
            rf"$u={settings.control_strength:g}\gamma$, "
            rf"$\gamma_\phi={settings.dephasing_rate:g}\gamma$"
        ),
        ylabel=r"Mean fidelity $F(t)$",
        ylim=(0.0, 1.0),
    )
    axis.grid(alpha=0.22)
    axis.legend(loc="lower right")

    difference = (
        result.noisy_controlled.fidelities
        - result.noisy_uncontrolled.fidelities
    )
    difference_axis.plot(
        result.noisy_controlled.times,
        difference,
        color="#CC79A7",
        linewidth=1.8,
    )
    difference_axis.axhline(0.0, color="black", linewidth=0.8)
    difference_axis.set(
        xlabel=r"Time $(1/\gamma)$",
        ylabel=r"$\Delta F$",
        xlim=(0.0, settings.total_time),
    )
    difference_axis.ticklabel_format(axis="y", style="sci", scilimits=(-3, 3))
    difference_axis.grid(alpha=0.22)
    figure.savefig(FIGURES / "coherent-xxxx-fidelity.png", dpi=190)
    plt.close(figure)

    print("metric,ideal_no_dephasing,noisy_uncontrolled,noisy_controlled")
    print(
        f"initial_fidelity,{result.initial_fidelity:.12f},"
        f"{result.initial_fidelity:.12f},{result.initial_fidelity:.12f}"
    )
    print(
        f"final_fidelity,{result.ideal_final_fidelity:.12f},"
        f"{result.uncontrolled_final_fidelity:.12f},"
        f"{result.controlled_final_fidelity:.12f}"
    )
    print(
        f"time_average,{result.ideal_time_average:.12f},"
        f"{result.uncontrolled_time_average:.12f},"
        f"{result.controlled_time_average:.12f}"
    )
    print(f"final_gain_over_noisy_uncontrolled,{result.final_gain:.12e}")
    print(f"time_average_gain,{result.time_average_gain:.12e}")
    print(
        "maximum_trajectory_difference,"
        f"{result.maximum_trajectory_difference:.12e}"
    )


if __name__ == "__main__":
    main()

