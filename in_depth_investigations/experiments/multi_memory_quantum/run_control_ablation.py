"""Four-way noise-by-feedback ablation for retention and corrupted-cue recall.

This script is additive: it does not read or overwrite any of the original
three-condition trajectory files, figures, or ``summary.json``.
"""

from __future__ import annotations

import csv
import json
from dataclasses import asdict
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from multi_memory_quantum import (
    MEMORIES,
    MEMORY_LABELS,
    Settings,
    bit_flip_corruption,
    fidelity,
    memory_populations,
    physicality_errors,
    projector,
    run_four_conditions,
    time_average,
)


HERE = Path(__file__).resolve().parent
DATA = HERE / "data"
FIGURES = HERE / "figures"

CONDITIONS = (
    "no_phase_no_feedback",
    "no_phase_with_feedback",
    "phase_no_feedback",
    "phase_with_feedback",
)
LABELS = {
    "no_phase_no_feedback": "No phase noise, no feedback",
    "no_phase_with_feedback": "No phase noise + feedback",
    "phase_no_feedback": "Phase noise, no feedback",
    "phase_with_feedback": "Phase noise + feedback",
}
STYLES = {
    "no_phase_no_feedback": dict(color="#009E73", linestyle="-", marker=None),
    "no_phase_with_feedback": dict(color="#E69F00", linestyle="--", marker=None),
    "phase_no_feedback": dict(color="0.38", linestyle="-", marker=None),
    "phase_with_feedback": dict(color="#0072B2", linestyle="--", marker=None),
}


def _at_feedback_boundary(time: float, settings: Settings) -> bool:
    if time <= 0:
        return False
    return bool(np.isclose(time / settings.cycle_time, round(time / settings.cycle_time)))


def summarize_trajectory(trajectory, ket, label: str) -> dict[str, object]:
    values = fidelity(trajectory.states, ket)
    populations = memory_populations(trajectory.states)
    wrong_column = 1 if label == "A" else 0
    return {
        "initial_fidelity": float(values[0]),
        "final_fidelity": float(values[-1]),
        "time_average_fidelity": time_average(trajectory.times, values),
        "maximum_fidelity": float(values.max()),
        "time_of_maximum": float(trajectory.times[np.argmax(values)]),
        "final_wrong_memory_population": float(populations[-1, wrong_column]),
        "final_outside_memory_population": float(populations[-1, 2]),
        "physicality_errors": physicality_errors(trajectory.states),
    }


def aggregate_condition_summaries(per_label: dict[str, dict[str, dict]]) -> dict[str, dict]:
    output: dict[str, dict] = {}
    scalar_keys = (
        "initial_fidelity",
        "final_fidelity",
        "time_average_fidelity",
        "maximum_fidelity",
        "time_of_maximum",
        "final_wrong_memory_population",
        "final_outside_memory_population",
    )
    for condition in CONDITIONS:
        output[condition] = {
            key: float(np.mean([per_label[label][condition][key] for label in MEMORY_LABELS]))
            for key in scalar_keys
        }
        output[condition]["label_spread_final_fidelity"] = float(
            np.ptp([per_label[label][condition]["final_fidelity"] for label in MEMORY_LABELS])
        )
    return output


def main() -> None:
    DATA.mkdir(parents=True, exist_ok=True)
    FIGURES.mkdir(parents=True, exist_ok=True)
    settings = Settings()

    runs: dict[str, dict[str, dict]] = {"retention": {}, "recall": {}}
    summaries: dict[str, dict[str, dict]] = {"retention": {}, "recall": {}}
    for label, ket in zip(MEMORY_LABELS, MEMORIES):
        initial_states = {
            "retention": projector(ket),
            "recall": bit_flip_corruption(
                projector(ket), settings.bit_flip_probability
            ),
        }
        for task, initial_state in initial_states.items():
            runs[task][label] = run_four_conditions(initial_state, settings)
            summaries[task][label] = {
                condition: summarize_trajectory(trajectory, ket, label)
                for condition, trajectory in runs[task][label].items()
            }

    csv_path = DATA / "control_backaction_ablation.csv"
    with csv_path.open("w", newline="", encoding="utf-8") as handle:
        fields = (
            "task",
            "memory",
            "condition",
            "time_t_gamma",
            "fidelity",
            "correct_memory_population",
            "wrong_memory_population",
            "outside_memory_population",
            "post_correction_sample",
        )
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        for task in ("retention", "recall"):
            for label, ket in zip(MEMORY_LABELS, MEMORIES):
                wrong_column = 1 if label == "A" else 0
                for condition in CONDITIONS:
                    trajectory = runs[task][label][condition]
                    values = fidelity(trajectory.states, ket)
                    populations = memory_populations(trajectory.states)
                    controlled = "with_feedback" in condition
                    for index, time in enumerate(trajectory.times):
                        writer.writerow(
                            {
                                "task": task,
                                "memory": label,
                                "condition": condition,
                                "time_t_gamma": f"{time:.10g}",
                                "fidelity": f"{values[index]:.12g}",
                                "correct_memory_population": f"{populations[index, 0 if label == 'A' else 1]:.12g}",
                                "wrong_memory_population": f"{populations[index, wrong_column]:.12g}",
                                "outside_memory_population": f"{populations[index, 2]:.12g}",
                                "post_correction_sample": controlled
                                and _at_feedback_boundary(float(time), settings),
                            }
                        )

    aggregate = {
        task: aggregate_condition_summaries(summaries[task])
        for task in ("retention", "recall")
    }
    effects = {}
    for task in ("retention", "recall"):
        means = aggregate[task]
        clean_backaction = (
            means["no_phase_with_feedback"]["final_fidelity"]
            - means["no_phase_no_feedback"]["final_fidelity"]
        )
        noisy_feedback_gain = (
            means["phase_with_feedback"]["final_fidelity"]
            - means["phase_no_feedback"]["final_fidelity"]
        )
        effects[task] = {
            "clean_controller_backaction_final": clean_backaction,
            "noisy_feedback_gain_final": noisy_feedback_gain,
            "noise_by_feedback_interaction_final": noisy_feedback_gain
            - clean_backaction,
        }

    output = {
        "settings": asdict(settings),
        "timing_convention": {
            "primary_time_t_gamma": settings.total_time,
            "same_time_grid_for_all_conditions": True,
            "feedback_cycle_tau_gamma": settings.cycle_time,
            "controlled_boundary_samples": "immediately after the ideal parity-feedback map",
            "uncontrolled_boundary_samples": "ordinary continuous-time samples",
        },
        "conditions": LABELS,
        "per_memory": summaries,
        "mean_across_memories": aggregate,
        "factorial_effects": effects,
    }
    with (DATA / "control_backaction_ablation_summary.json").open(
        "w", encoding="utf-8"
    ) as handle:
        json.dump(output, handle, indent=2)

    figure, axes = plt.subplots(
        2, 2, figsize=(11.4, 8.4), sharex=True, sharey=True
    )
    for row, task in enumerate(("retention", "recall")):
        for column, (label, ket) in enumerate(zip(MEMORY_LABELS, MEMORIES)):
            axis = axes[row, column]
            for condition in CONDITIONS:
                trajectory = runs[task][label][condition]
                axis.plot(
                    trajectory.times,
                    fidelity(trajectory.states, ket),
                    linewidth=2.0,
                    label=LABELS[condition],
                    **STYLES[condition],
                )
            axis.set_title(f"{task.capitalize()}, memory {label}")
            axis.set_xlim(0, settings.total_time)
            axis.set_ylim(0.5, 1.01)
            axis.grid(alpha=0.22)
            if row == 1:
                axis.set_xlabel(r"Time $t\gamma$")
            if column == 0:
                axis.set_ylabel("Target fidelity")
    handles, legend_labels = axes[0, 0].get_legend_handles_labels()
    figure.legend(
        handles,
        legend_labels,
        loc="lower center",
        ncol=2,
        frameon=False,
        bbox_to_anchor=(0.5, 0.015),
    )
    figure.suptitle(
        "Four-way controller-backaction ablation\n"
        + rf"fixed endpoint $t\gamma={settings.total_time:g}$; feedback boundaries are post-correction samples",
        y=0.98,
    )
    figure.subplots_adjust(
        left=0.08, right=0.985, bottom=0.15, top=0.86, hspace=0.24, wspace=0.04
    )
    figure.savefig(
        FIGURES / "four-way-control-ablation.png", dpi=220, bbox_inches="tight"
    )
    plt.close(figure)

    print(json.dumps(output["factorial_effects"], indent=2))


if __name__ == "__main__":
    main()
