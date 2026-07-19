"""Generate the pair-XX control figure and numerical summary."""

from pathlib import Path

import matplotlib.pyplot as plt

from two_body_control import TwoBodySettings, compare


HERE = Path(__file__).resolve().parent
FIGURES = HERE / "figures"


def main() -> None:
    settings = TwoBodySettings()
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
        linewidth=2.0,
        label=r"Dephasing with pair-$XX$ control",
    )
    axis.set(
        title=(
            "Two-body pair-flip control of the cat memory\n"
            rf"$g_2={settings.pair_coupling:g}\gamma$, "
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
    difference_axis.grid(alpha=0.22)
    figure.savefig(FIGURES / "two-body-fidelity.png", dpi=190)
    plt.close(figure)

    print("metric,ideal_no_dephasing,noisy_uncontrolled,noisy_controlled")
    print(
        f"initial_fidelity,{result.initial_fidelity:.9f},"
        f"{result.initial_fidelity:.9f},{result.initial_fidelity:.9f}"
    )
    print(
        f"final_fidelity,{result.ideal_final_fidelity:.9f},"
        f"{result.uncontrolled_final_fidelity:.9f},"
        f"{result.controlled_final_fidelity:.9f}"
    )
    print(
        f"time_average,{result.ideal_time_average:.9f},"
        f"{result.uncontrolled_time_average:.9f},"
        f"{result.controlled_time_average:.9f}"
    )
    print(f"final_gain_over_noisy_uncontrolled,{result.final_gain:.9f}")
    print(f"time_average_gain,{result.time_average_gain:.9f}")
    print(f"maximum_gain,{result.maximum_gain:.9f}")
    print(f"minimum_gain,{result.minimum_gain:.9f}")


if __name__ == "__main__":
    main()

