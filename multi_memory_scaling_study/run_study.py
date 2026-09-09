"""Run structural and first dynamical memory-count scaling experiments."""

from __future__ import annotations

import csv
import json
from collections import defaultdict
from math import prod, sqrt
from pathlib import Path
from time import perf_counter

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from .model import MultiMemoryLumpedProblem, expected_random_class_count, random_codebook


ROOT = Path(__file__).resolve().parent
RESULTS = ROOT / "results"
FIGURES = ROOT / "figures"

STRUCTURAL_N = (12, 16, 24)
STRUCTURAL_P = tuple(range(2, 10))
STRUCTURAL_SAMPLES = 400

DYNAMICAL_N = 10
DYNAMICAL_P = tuple(range(2, 7))
DYNAMICAL_SEEDS = tuple(range(12))
Q_VALUES = (0.10, 0.20)
MINIMUM_DISTANCE = 3

# The N=10 two-memory no-ancilla optimum had T=0.15 at every knot and
# mean K=3.33425100215076.  Holding those values fixed isolates memory load.
TEMPERATURE = 0.15
K_VALUE = 3.33425100215076
TOTAL_TIME = 16.0
ISING_SCALE = 2.0


def write_csv(path: Path, rows: list[dict[str, object]]) -> None:
    if not rows:
        raise ValueError(f"no rows for {path}")
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def structural_study() -> list[dict[str, object]]:
    rows: list[dict[str, object]] = []
    for n_qubits in STRUCTURAL_N:
        for memory_count in STRUCTURAL_P:
            for sample in range(STRUCTURAL_SAMPLES):
                seed = 20_260_802_000 + 10_000 * n_qubits + 100 * memory_count + sample
                codebook = random_codebook(n_qubits, memory_count, seed)
                rows.append(
                    {
                        "n_qubits": n_qubits,
                        "memory_count": memory_count,
                        "sample": sample,
                        "class_count": codebook.class_count,
                        "max_class_count": min(n_qubits, 2 ** (memory_count - 1)),
                        "expected_class_count": expected_random_class_count(n_qubits, memory_count),
                        "lumped_dimension": codebook.lumped_dimension,
                        "full_dimension": 2**n_qubits,
                        "compression_ratio": codebook.compression_ratio,
                        "log2_lumped_dimension": float(np.log2(codebook.lumped_dimension)),
                    }
                )
    return rows


def structural_summary(rows: list[dict[str, object]]) -> list[dict[str, object]]:
    groups: dict[tuple[int, int], list[dict[str, object]]] = defaultdict(list)
    for row in rows:
        groups[(int(row["n_qubits"]), int(row["memory_count"]))].append(row)
    summary: list[dict[str, object]] = []
    for (n_qubits, memory_count), group in sorted(groups.items()):
        class_counts = np.asarray([row["class_count"] for row in group], dtype=float)
        ratios = np.asarray([row["compression_ratio"] for row in group], dtype=float)
        dimensions = np.asarray([row["log2_lumped_dimension"] for row in group], dtype=float)
        summary.append(
            {
                "n_qubits": n_qubits,
                "memory_count": memory_count,
                "samples": len(group),
                "mean_class_count": float(class_counts.mean()),
                "expected_class_count": float(group[0]["expected_class_count"]),
                "mean_log2_dimension": float(dimensions.mean()),
                "median_compression_ratio": float(np.median(ratios)),
                "p90_compression_ratio": float(np.quantile(ratios, 0.9)),
                "full_dimension_fraction": float(np.mean(ratios == 1.0)),
            }
        )
    return summary


def dynamical_study() -> list[dict[str, object]]:
    rows: list[dict[str, object]] = []
    for seed_index in DYNAMICAL_SEEDS:
        seed = 20_260_900 + seed_index
        full_codebook = random_codebook(
            DYNAMICAL_N,
            max(DYNAMICAL_P),
            seed,
            minimum_effective_distance=MINIMUM_DISTANCE,
        )
        for memory_count in DYNAMICAL_P:
            codebook = type(full_codebook)(full_codebook.patterns[:memory_count], seed=seed)
            problem = MultiMemoryLumpedProblem(codebook, ising_scale=ISING_SCALE)
            initials: list[np.ndarray] = []
            column_keys: list[tuple[int, float]] = []
            for memory in range(memory_count):
                for q_value in Q_VALUES:
                    initials.append(problem.independent_flip_cue(memory, q_value))
                    column_keys.append((memory, q_value))
            initial_matrix = np.column_stack(initials)
            final_matrix = problem.propagate_constant(
                initial_matrix,
                temperature=TEMPERATURE,
                k_value=K_VALUE,
                total_time=TOTAL_TIME,
            )
            target_indices = np.asarray(
                [problem.target_index(memory) for memory in range(memory_count)], dtype=int
            )
            distances = [
                codebook.effective_distance(left, right)
                for left in range(memory_count)
                for right in range(left)
            ]
            for column, (memory, q_value) in enumerate(column_keys):
                target = int(target_indices[memory])
                competitors = np.delete(target_indices, memory)
                gaps = problem.single_flip_gaps(memory)
                rows.append(
                    {
                        "n_qubits": DYNAMICAL_N,
                        "memory_count": memory_count,
                        "seed_index": seed_index,
                        "seed": seed,
                        "memory": memory,
                        "q": q_value,
                        "class_count": problem.class_count,
                        "lumped_dimension": problem.dimension,
                        "compression_ratio": problem.dimension / 2**DYNAMICAL_N,
                        "minimum_code_distance": min(distances),
                        "mean_code_distance": float(np.mean(distances)),
                        "initial_target_fidelity": float(initial_matrix[target, column]),
                        "final_target_fidelity": float(final_matrix[target, column]),
                        "retrieval_gain": float(final_matrix[target, column] - initial_matrix[target, column]),
                        "final_stored_manifold": float(final_matrix[target_indices, column].sum()),
                        "best_competitor_fidelity": float(final_matrix[competitors, column].max()),
                        "minimum_single_flip_gap": float(gaps.min()),
                        "mean_single_flip_gap": float(gaps.mean()),
                        "stable_site_fraction": float(np.mean(gaps > 1e-12)),
                        "strict_local_minimum": int(np.all(gaps > 1e-12)),
                        "normalization_error": float(abs(final_matrix[:, column].sum() - 1.0)),
                        "minimum_population": float(final_matrix[:, column].min()),
                    }
                )
            print(
                f"dynamic seed={seed_index:02d} p={memory_count} "
                f"C={problem.class_count} D={problem.dimension}"
            )
    return rows


def dynamical_summary(rows: list[dict[str, object]]) -> list[dict[str, object]]:
    # Average memories within a codebook first, then estimate uncertainty across codebooks.
    codebook_groups: dict[tuple[int, float, int], list[dict[str, object]]] = defaultdict(list)
    for row in rows:
        codebook_groups[(int(row["memory_count"]), float(row["q"]), int(row["seed_index"]))].append(row)
    seed_rows: list[dict[str, float]] = []
    metric_names = (
        "initial_target_fidelity",
        "final_target_fidelity",
        "retrieval_gain",
        "final_stored_manifold",
        "best_competitor_fidelity",
        "minimum_single_flip_gap",
        "mean_single_flip_gap",
        "stable_site_fraction",
        "strict_local_minimum",
        "class_count",
        "lumped_dimension",
        "compression_ratio",
    )
    for (memory_count, q_value, seed_index), group in codebook_groups.items():
        row = {"memory_count": float(memory_count), "q": q_value, "seed_index": float(seed_index)}
        for metric in metric_names:
            row[metric] = float(np.mean([float(item[metric]) for item in group]))
        seed_rows.append(row)

    summary: list[dict[str, object]] = []
    groups: dict[tuple[int, float], list[dict[str, float]]] = defaultdict(list)
    for row in seed_rows:
        groups[(int(row["memory_count"]), row["q"])].append(row)
    for (memory_count, q_value), group in sorted(groups.items()):
        output: dict[str, object] = {
            "n_qubits": DYNAMICAL_N,
            "memory_count": memory_count,
            "q": q_value,
            "codebooks": len(group),
        }
        for metric in metric_names:
            values = np.asarray([row[metric] for row in group])
            output[f"mean_{metric}"] = float(values.mean())
            output[f"se_{metric}"] = float(values.std(ddof=1) / sqrt(values.size))
        summary.append(output)
    return summary


def save_structural_figure(rows: list[dict[str, object]]) -> None:
    figure, axes = plt.subplots(1, 2, figsize=(11.0, 4.2))
    for n_qubits in STRUCTURAL_N:
        selected = [row for row in rows if row["n_qubits"] == n_qubits]
        axes[0].plot(
            [row["memory_count"] for row in selected],
            [row["mean_class_count"] for row in selected],
            marker="o",
            label=f"N={n_qubits}",
        )
        axes[1].semilogy(
            [row["memory_count"] for row in selected],
            [row["median_compression_ratio"] for row in selected],
            marker="o",
            label=f"N={n_qubits}",
        )
    axes[0].set(xlabel="stored memories p", ylabel="mean occupied classes C")
    axes[1].set(xlabel="stored memories p", ylabel=r"median $D_{lump}/2^N$", ylim=(1e-5, 1.15))
    for axis in axes:
        axis.grid(alpha=0.25)
        axis.legend(frameon=False)
    figure.suptitle("Random-codebook signature classes and exact-reduction cost")
    figure.tight_layout()
    figure.savefig(FIGURES / "signature_class_scaling.png", dpi=180, bbox_inches="tight")
    plt.close(figure)


def save_dynamical_figure(rows: list[dict[str, object]]) -> None:
    figure, axes = plt.subplots(1, 2, figsize=(11.0, 4.2))
    colors = {0.10: "#1f77b4", 0.20: "#d62728"}
    for q_value in Q_VALUES:
        selected = [row for row in rows if row["q"] == q_value]
        p_values = np.asarray([row["memory_count"] for row in selected])
        final = np.asarray([row["mean_final_target_fidelity"] for row in selected])
        error = np.asarray([row["se_final_target_fidelity"] for row in selected])
        initial = np.asarray([row["mean_initial_target_fidelity"] for row in selected])
        axes[0].errorbar(p_values, final, yerr=error, marker="o", capsize=3, color=colors[q_value], label=f"final, q={q_value:.2f}")
        axes[0].plot(p_values, initial, linestyle="--", color=colors[q_value], alpha=0.65, label=f"input, q={q_value:.2f}")
    stability = [row for row in rows if row["q"] == Q_VALUES[0]]
    p_values = np.asarray([row["memory_count"] for row in stability])
    axes[1].errorbar(
        p_values,
        [row["mean_stable_site_fraction"] for row in stability],
        yerr=[row["se_stable_site_fraction"] for row in stability],
        marker="o",
        capsize=3,
        label="stable sites",
    )
    axes[1].errorbar(
        p_values,
        [row["mean_strict_local_minimum"] for row in stability],
        yerr=[row["se_strict_local_minimum"] for row in stability],
        marker="s",
        capsize=3,
        label="memories that are strict minima",
    )
    axes[0].set(xlabel="stored memories p", ylabel="target fidelity", ylim=(-0.02, 1.02))
    axes[1].set(xlabel="stored memories p", ylabel="fraction", ylim=(-0.02, 1.02))
    for axis in axes:
        axis.grid(alpha=0.25)
        axis.legend(frameon=False, fontsize=8)
    figure.suptitle("First memory-load diagnostic: N=10, fixed transferred no-ancilla control")
    figure.tight_layout()
    figure.savefig(FIGURES / "memory_count_dynamics.png", dpi=180, bbox_inches="tight")
    plt.close(figure)


def main() -> None:
    RESULTS.mkdir(exist_ok=True)
    FIGURES.mkdir(exist_ok=True)
    started = perf_counter()
    structural = structural_study()
    structural_grouped = structural_summary(structural)
    write_csv(RESULTS / "structural_samples.csv", structural)
    write_csv(RESULTS / "structural_summary.csv", structural_grouped)
    save_structural_figure(structural_grouped)
    dynamics = dynamical_study()
    dynamics_grouped = dynamical_summary(dynamics)
    write_csv(RESULTS / "dynamical_samples.csv", dynamics)
    write_csv(RESULTS / "dynamical_summary.csv", dynamics_grouped)
    save_dynamical_figure(dynamics_grouped)
    metadata = {
        "study": "exact multi-memory signature reduction and first memory-load diagnostic",
        "structural_n": STRUCTURAL_N,
        "structural_p": STRUCTURAL_P,
        "structural_samples_per_cell": STRUCTURAL_SAMPLES,
        "dynamical_n": DYNAMICAL_N,
        "dynamical_p": DYNAMICAL_P,
        "dynamical_codebooks": len(DYNAMICAL_SEEDS),
        "q_values": Q_VALUES,
        "minimum_projective_code_distance": MINIMUM_DISTANCE,
        "temperature": TEMPERATURE,
        "K": K_VALUE,
        "total_time": TOTAL_TIME,
        "ising_scale": ISING_SCALE,
        "protocol_note": "constant transfer diagnostic; T and mean K from N=10 p=2 no-ancilla optimum",
        "runtime_seconds": perf_counter() - started,
        "maximum_normalization_error": max(float(row["normalization_error"]) for row in dynamics),
        "minimum_population": min(float(row["minimum_population"]) for row in dynamics),
    }
    (RESULTS / "metadata.json").write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    print(json.dumps(metadata, indent=2))


if __name__ == "__main__":
    main()
