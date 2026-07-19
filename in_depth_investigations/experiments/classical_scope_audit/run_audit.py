"""Reproducibility and decoder-convention audit for the six-spin baseline."""

from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np


HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / "classical_quantum_comparison"
sys.path.insert(0, str(SOURCE))

from model import (  # noqa: E402
    build_problem,
    classical_generator,
    classical_transition_matrix,
    glauber_rates,
    hamming_distances,
)


DATA = HERE / "data"
FIGURES = HERE / "figures"


def target_state_indices(problem) -> np.ndarray:
    return np.argmax(
        np.all(problem.targets[:, None, :] == problem.states[None, :, :], axis=2),
        axis=1,
    )


def decoder_scores(problem, convention: str) -> np.ndarray:
    """Return score[target, measured state] for a declared tie convention."""

    distances = hamming_distances(problem.targets, problem.states)
    minima = distances.min(axis=0)
    tied = distances == minima[None, :]
    multiplicity = tied.sum(axis=0)
    if convention == "fractional":
        return tied / multiplicity[None, :]
    if convention == "failure":
        return tied * (multiplicity == 1)[None, :]
    if convention == "lowest_index":
        scores = np.zeros_like(distances, dtype=float)
        scores[np.argmin(distances, axis=0), np.arange(distances.shape[1])] = 1.0
        return scores
    raise ValueError(f"unknown convention: {convention}")


def recall_by_radius(problem, transition: np.ndarray, decoder: np.ndarray) -> np.ndarray:
    distances = hamming_distances(problem.targets, problem.states)
    n = problem.targets.shape[1]
    output = np.zeros((len(problem.targets), n + 1), dtype=float)
    for target in range(len(problem.targets)):
        for radius in range(n + 1):
            cues = np.flatnonzero(distances[target] == radius)
            output[target, radius] = np.mean(decoder[target] @ transition[:, cues])
    return output


def main() -> None:
    DATA.mkdir(parents=True, exist_ok=True)
    FIGURES.mkdir(parents=True, exist_ok=True)
    problem = build_problem()
    beta = 3.0
    attempt_rate = 1.0
    time = 4.0
    generator = classical_generator(problem, glauber_rates(problem, beta, attempt_rate))
    transition = classical_transition_matrix(generator, time)

    conventions = ("fractional", "failure", "lowest_index")
    rows: list[dict[str, object]] = []
    curves: dict[str, np.ndarray] = {}
    per_target: dict[str, list[list[float]]] = {}
    for convention in conventions:
        values = recall_by_radius(problem, transition, decoder_scores(problem, convention))
        curves[convention] = values.mean(axis=0)
        per_target[convention] = values.tolist()
        for radius, mean in enumerate(curves[convention]):
            rows.append(
                {
                    "tie_convention": convention,
                    "radius": radius,
                    "mean_label_success": float(mean),
                    "worst_label_success": float(values[:, radius].min()),
                    "best_label_success": float(values[:, radius].max()),
                    "cues_per_target": int(np.count_nonzero(hamming_distances(problem.targets[:1], problem.states)[0] == radius)),
                }
            )

    with (DATA / "tie_convention_recall.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)

    np.savetxt(DATA / "hebbian_coupling_matrix.csv", problem.weights, delimiter=",")
    np.savetxt(DATA / "classical_transition_matrix.csv", transition, delimiter=",")
    summary = {
        "N": int(problem.targets.shape[1]),
        "M": int(len(problem.targets)),
        "seed_patterns": problem.patterns.astype(int).tolist(),
        "operational_targets": problem.targets.astype(int).tolist(),
        "hebbian_coupling_matrix": problem.weights.tolist(),
        "energy_convention": "E(s) = -0.5 * s^T J s",
        "beta": beta,
        "attempt_rate_Gamma_G": attempt_rate,
        "dimensionless_readout_time_t_Gamma_G": time,
        "decoder": "argmin Hamming distance to the four operational targets",
        "tie_conventions": {
            "fractional": "split unit credit uniformly among all nearest labels",
            "failure": "score every non-unique nearest-label outcome as failure",
            "lowest_index": "choose the first target in the printed target ordering",
        },
        "mean_recall_by_radius": {key: value.tolist() for key, value in curves.items()},
        "per_target_recall_by_radius": per_target,
        "transverse_field_status": (
            "The nonzero-Omega calculation uses fixed configuration-conditioned jumps "
            "constructed at Omega=0. It is an algorithmic perturbation of a fixed "
            "classical Markov embedding, not a Davies model of H(Omega), and is removed "
            "from the central physical argument."
        ),
    }
    with (DATA / "summary.json").open("w", encoding="utf-8") as handle:
        json.dump(summary, handle, indent=2)

    fig, axis = plt.subplots(figsize=(7.4, 4.6))
    styles = {
        "fractional": ("#0072B2", "o", "fractional ties"),
        "failure": ("#D55E00", "s", "ties count as failure"),
        "lowest_index": ("#009E73", "^", "deterministic first label"),
    }
    radii = np.arange(problem.targets.shape[1] + 1)
    for convention in conventions:
        color, marker, label = styles[convention]
        axis.plot(radii, curves[convention], color=color, marker=marker, label=label)
    axis.axvspan(-0.1, 1.1, color="#999999", alpha=0.12, label="unique-decoding radius")
    axis.set(xlabel="Exact cue radius $r$", ylabel="Mean decoded-label success", ylim=(-0.02, 1.02))
    axis.grid(alpha=0.25)
    axis.legend(frameon=False)
    fig.tight_layout()
    fig.savefig(FIGURES / "tie-convention-audit.png", dpi=220)
    plt.close(fig)
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()

