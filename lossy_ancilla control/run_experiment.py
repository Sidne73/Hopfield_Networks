"""Run the lossy-ancilla comparison and regenerate its report artifacts."""

from pathlib import Path

import matplotlib.pyplot as plt

from lossy_ancilla import AncillaSettings, compare


HERE = Path(__file__).resolve().parent
FIGURES = HERE / "figures"


def main() -> None:
    settings = AncillaSettings()
    result = compare(settings)
    FIGURES.mkdir(exist_ok=True)

    figure, (fidelity_axis, population_axis) = plt.subplots(
        2,
        1,
        figsize=(8.6, 6.4),
        sharex=True,
        gridspec_kw={"height_ratios": (3.0, 1.25)},
        constrained_layout=True,
    )
    fidelity_axis.plot(
        result.uncontrolled.times,
        result.uncontrolled.fidelities,
        color="0.38",
        linewidth=2.3,
        label="No ancilla coupling",
    )
    fidelity_axis.plot(
        result.controlled.times,
        result.controlled.fidelities,
        color="#0072B2",
        linewidth=2.3,
        label="Lossy-ancilla control",
    )
    fidelity_axis.set(
        title=(
            "Autonomous correction of the four-qubit cat memory\n"
            rf"$g={settings.ancilla_coupling:g}\gamma$, "
            rf"$\kappa_a={settings.ancilla_decay_rate:g}\gamma$, "
            rf"$\gamma_\phi={settings.dephasing_rate:g}\gamma$"
        ),
        ylabel=r"System fidelity $F(t)$",
        ylim=(0.0, 1.0),
    )
    fidelity_axis.grid(alpha=0.22)
    fidelity_axis.legend(loc="lower right")

    population_axis.plot(
        result.controlled.times,
        result.controlled.ancilla_excited_populations,
        color="#D55E00",
        linewidth=1.9,
    )
    population_axis.fill_between(
        result.controlled.times,
        result.controlled.ancilla_excited_populations,
        color="#D55E00",
        alpha=0.14,
    )
    population_axis.set(
        xlabel=r"Time $(1/\gamma)$",
        ylabel=r"Ancilla $P_e$",
        xlim=(0.0, settings.total_time),
        ylim=(0.0, max(0.05, 1.12 * result.peak_ancilla_excitation)),
    )
    population_axis.grid(alpha=0.22)
    figure.savefig(
        FIGURES / "lossy-ancilla-fidelity-comparison.png", dpi=190
    )
    plt.close(figure)

    print("parameter,value")
    print(f"beta_control,{settings.beta_control:.9f}")
    print(f"engineered_rate,{settings.engineered_rate:.9f}")
    print(f"dephasing_rate,{settings.dephasing_rate:.9f}")
    print(f"ancilla_coupling,{settings.ancilla_coupling:.9f}")
    print(f"ancilla_decay_rate,{settings.ancilla_decay_rate:.9f}")
    print(f"ancilla_frequency,{settings.ancilla_frequency:.9f}")
    print(f"initial_fidelity,{result.initial_fidelity:.9f}")
    print(
        "uncontrolled_final_fidelity,"
        f"{result.uncontrolled_final_fidelity:.9f}"
    )
    print(f"controlled_final_fidelity,{result.controlled_final_fidelity:.9f}")
    print(f"final_fidelity_gain,{result.final_fidelity_gain:.9f}")
    print(
        "uncontrolled_time_average,"
        f"{result.uncontrolled_time_average:.9f}"
    )
    print(f"controlled_time_average,{result.controlled_time_average:.9f}")
    print(f"time_average_gain,{result.time_average_gain:.9f}")
    print(f"peak_ancilla_excitation,{result.peak_ancilla_excitation:.9f}")


if __name__ == "__main__":
    main()

