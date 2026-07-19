"""Independent finite-branch checks for the referee-driven theory corrections.

This module deliberately does not import the simulation implementation.  It
enumerates all 16 physical phase-error subsets from the mathematical
definitions and checks the two-memory logical channel, the expanded four-cat
terminal bound, and pathwise cadence invariance.
"""

from __future__ import annotations

from dataclasses import dataclass
from itertools import combinations
from math import exp


SITES = frozenset(range(4))


@dataclass(frozen=True)
class TwoMemoryResult:
    q: float
    logical_error_probability: float
    entanglement_fidelity: float
    average_fidelity: float
    branch_entanglement_fidelity: float


def subsets() -> tuple[frozenset[int], ...]:
    return tuple(
        frozenset(choice)
        for weight in range(5)
        for choice in combinations(range(4), weight)
    )


def branch_probability(error: frozenset[int], q: float) -> float:
    return q ** len(error) * (1.0 - q) ** (4 - len(error))


def residual_support(error: frozenset[int]) -> frozenset[int]:
    """Support of f(E)=Z_1^{|E| mod 2} Z_E, with site 1 indexed by 0."""

    return error.symmetric_difference({0}) if len(error) % 2 else error


def two_memory_class(error: frozenset[int]) -> tuple[int, int]:
    """Return (XXXX syndrome, residual logical-Z class).

    The logical class is the parity of the physical phase errors on sites 3
    and 4 (zero-based sites 2 and 3) after fixed-Z1 parity recovery.
    """

    syndrome = len(error) % 2
    logical_z = len(error.intersection({2, 3})) % 2
    return syndrome, logical_z


def two_memory_result(kappa_phi: float = 0.12, time: float = 8.0) -> TwoMemoryResult:
    q = (1.0 - exp(-2.0 * kappa_phi * time)) / 2.0
    r = 2.0 * q * (1.0 - q)
    branch_identity = sum(
        branch_probability(error, q)
        for error in subsets()
        if two_memory_class(error)[1] == 0
    )
    return TwoMemoryResult(
        q=q,
        logical_error_probability=r,
        entanglement_fidelity=1.0 - r,
        average_fidelity=(2.0 * (1.0 - r) + 1.0) / 3.0,
        branch_entanglement_fidelity=branch_identity,
    )


def two_memory_class_weights(q: float) -> dict[tuple[int, int], float]:
    weights = {(syndrome, logical): 0.0 for syndrome in (0, 1) for logical in (0, 1)}
    for error in subsets():
        weights[two_memory_class(error)] += branch_probability(error, q)
    return weights


def four_cat_class(error: frozenset[int]) -> tuple[int, frozenset[int]]:
    """Return parity syndrome and complement-equivalence class representative."""

    syndrome = len(error) % 2
    complement = SITES.difference(error)
    representative = min(error, complement, key=lambda value: tuple(sorted(value)))
    return syndrome, representative


def four_cat_terminal_bound(q: float) -> float:
    class_weights: dict[tuple[int, frozenset[int]], float] = {}
    for error in subsets():
        key = four_cat_class(error)
        class_weights[key] = class_weights.get(key, 0.0) + branch_probability(error, q)
    return sum(
        max(weight for (sector, _), weight in class_weights.items() if sector == syndrome)
        for syndrome in (0, 1)
    )


def cadence_identity(first: frozenset[int], second: frozenset[int]) -> bool:
    composed = residual_support(first).symmetric_difference(residual_support(second))
    accumulated = residual_support(first.symmetric_difference(second))
    return composed == accumulated


def main() -> None:
    result = two_memory_result()
    weights = two_memory_class_weights(result.q)
    q = result.q
    r = result.logical_error_probability
    expected_weights = {
        (0, 0): (1.0 - r) ** 2,
        (0, 1): r**2,
        (1, 0): r * (1.0 - r),
        (1, 1): r * (1.0 - r),
    }
    max_weight_error = max(abs(weights[key] - expected_weights[key]) for key in weights)
    cadence_failures = sum(
        not cadence_identity(first, second) for first in subsets() for second in subsets()
    )
    print(f"q={q:.15f}")
    print(f"r={r:.15f}")
    print(f"F_e_two_memory={result.entanglement_fidelity:.15f}")
    print(f"F_avg_two_memory={result.average_fidelity:.15f}")
    print(f"branch_formula_error={abs(result.branch_entanglement_fidelity-result.entanglement_fidelity):.3e}")
    print(f"class_weight_error={max_weight_error:.3e}")
    print(f"cadence_failures={cadence_failures}")
    print(f"F_e_four_cat_terminal={four_cat_terminal_bound(q):.15f}")


if __name__ == "__main__":
    main()
