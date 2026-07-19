"""Plot nondegenerate syndrome-space bounds for phase-error correction."""

from math import comb
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np


HERE = Path(__file__).resolve().parent


def maximum_dimension(qubits: int, correctable_weight: int) -> int:
    syndrome_count = sum(comb(qubits, weight) for weight in range(correctable_weight + 1))
    return (2**qubits) // syndrome_count


def main() -> None:
    qubits = np.arange(2, 21)
    raw_plus_cat_dimension = 2 ** (qubits - 1)
    one_error = np.asarray([maximum_dimension(int(n), 1) for n in qubits])
    two_errors = np.asarray([maximum_dimension(int(n), 2) for n in qubits])

    figure, axis = plt.subplots(figsize=(8.2, 5.1), constrained_layout=True)
    axis.plot(
        qubits,
        raw_plus_cat_dimension,
        marker="o",
        linewidth=2.2,
        color="0.35",
        label=r"Positive-$X^{\otimes N}$ cat manifold, $2^{N-1}$",
    )
    axis.plot(
        qubits,
        one_error,
        marker="s",
        linewidth=2.2,
        color="#0072B2",
        label=r"Correct one phase error, $K\leq2^N/(N+1)$",
    )
    axis.plot(
        qubits,
        two_errors,
        marker="^",
        linewidth=2.0,
        color="#D55E00",
        label="Correct up to two phase errors",
    )
    axis.scatter([4], [4], s=110, marker="*", color="#CC79A7", zorder=5)
    axis.annotate(
        "four-memory experiment",
        xy=(4, 4),
        xytext=(5.0, 2.2),
        arrowprops={"arrowstyle": "->", "color": "#CC79A7"},
        color="#8A4670",
    )
    axis.set(
        title="Memory-manifold dimension versus phase-error protection",
        xlabel="Number of physical qubits $N$",
        ylabel="Maximum memory-space dimension $K$",
        xticks=np.arange(2, 21, 2),
        yscale="log",
    )
    axis.grid(alpha=0.22, which="both")
    axis.legend()
    figure.savefig(HERE / "capacity_protection_bound.png", dpi=190)
    plt.close(figure)


if __name__ == "__main__":
    main()

