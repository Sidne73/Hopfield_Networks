from math import exp

from verify_two_memory_theorem import (
    cadence_identity,
    four_cat_terminal_bound,
    subsets,
    two_memory_class_weights,
    two_memory_result,
)


def test_two_memory_endpoint_and_branch_enumeration() -> None:
    result = two_memory_result(kappa_phi=0.12, time=8.0)
    assert abs(result.entanglement_fidelity - 0.5107468006725449) < 1e-14
    assert abs(result.average_fidelity - 0.6738312004483632) < 1e-14
    assert abs(result.branch_entanglement_fidelity - result.entanglement_fidelity) < 1e-14


def test_two_memory_syndrome_class_weights() -> None:
    result = two_memory_result()
    r = result.logical_error_probability
    expected = {
        (0, 0): (1.0 - r) ** 2,
        (0, 1): r**2,
        (1, 0): r * (1.0 - r),
        (1, 1): r * (1.0 - r),
    }
    actual = two_memory_class_weights(result.q)
    assert max(abs(actual[key] - expected[key]) for key in expected) < 1e-14
    assert abs(sum(actual.values()) - 1.0) < 1e-14


def test_pathwise_cadence_identity_for_all_subset_pairs() -> None:
    assert all(cadence_identity(first, second) for first in subsets() for second in subsets())


def test_expanded_four_cat_terminal_bound() -> None:
    q = (1.0 - exp(-2.0 * 0.12 * 8.0)) / 2.0
    a0 = (1.0 - q) ** 4 + q**4
    a1 = q * (1.0 - q) ** 3 + q**3 * (1.0 - q)
    assert abs(four_cat_terminal_bound(q) - (a0 + a1)) < 1e-14
