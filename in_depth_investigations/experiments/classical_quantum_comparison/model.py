"""Matched classical and quantum Hopfield recall models.

The quantum model is deliberately constructed so that, at zero transverse
field and for diagonal input states, its populations obey exactly the same
continuous-time Glauber master equation as the classical model.  This makes
the zero-control comparison a numerical identity rather than an assumption.
"""

from __future__ import annotations

from dataclasses import dataclass
from itertools import combinations, product
from math import comb
from typing import Iterable

import numpy as np
from numpy.typing import NDArray
from scipy.sparse import csr_matrix, diags, eye, kron
from scipy.sparse.linalg import expm_multiply


RealArray = NDArray[np.float64]
ComplexArray = NDArray[np.complex128]


@dataclass(frozen=True)
class RecallProblem:
    """A small Hebbian memory problem including spin-inverted attractors."""

    patterns: RealArray
    targets: RealArray
    weights: RealArray
    states: RealArray
    flip_indices: NDArray[np.int64]
    energies: RealArray


def default_patterns() -> RealArray:
    """Return two orthogonal six-spin patterns.

    A zero-bias pairwise Hopfield Hamiltonian also stores their global
    inverses, so the operational target set contains four attractors.
    """

    return np.asarray(
        [
            [+1, +1, +1, +1, +1, +1],
            [+1, +1, +1, -1, -1, -1],
        ],
        dtype=np.float64,
    )


def enumerate_states(n_spins: int) -> RealArray:
    return np.asarray(list(product((-1.0, +1.0), repeat=n_spins)))


def hebbian_weights(patterns: RealArray) -> RealArray:
    """Return ``W_ij = sum_mu xi_i^mu xi_j^mu / N`` with zero diagonal."""

    patterns = np.asarray(patterns, dtype=np.float64)
    if patterns.ndim != 2:
        raise ValueError("patterns must be a rank-two array")
    n_spins = patterns.shape[1]
    weights = patterns.T @ patterns / n_spins
    np.fill_diagonal(weights, 0.0)
    return weights


def spin_energies(states: RealArray, weights: RealArray) -> RealArray:
    """Evaluate ``E(s) = -1/2 s^T W s`` for every row of ``states``."""

    return -0.5 * np.einsum("bi,ij,bj->b", states, weights, states)


def build_problem(patterns: RealArray | None = None) -> RecallProblem:
    patterns = default_patterns() if patterns is None else np.asarray(patterns, dtype=float)
    n_spins = patterns.shape[1]
    states = enumerate_states(n_spins)
    state_to_index = {tuple(state): index for index, state in enumerate(states)}
    flip_indices = np.empty((n_spins, len(states)), dtype=np.int64)
    for site in range(n_spins):
        for index, state in enumerate(states):
            flipped = state.copy()
            flipped[site] *= -1
            flip_indices[site, index] = state_to_index[tuple(flipped)]
    weights = hebbian_weights(patterns)
    # A pairwise, zero-field Hopfield model necessarily has global spin-flip
    # symmetry.  Count the inverse configurations as stored attractors rather
    # than silently declaring them retrieval failures.
    targets = np.vstack((patterns, -patterns))
    return RecallProblem(
        patterns=patterns,
        targets=targets,
        weights=weights,
        states=states,
        flip_indices=flip_indices,
        energies=spin_energies(states, weights),
    )


def energy_changes(problem: RecallProblem) -> RealArray:
    """Return ``DeltaE[i,s] = E(s with i flipped) - E(s)``."""

    return problem.energies[problem.flip_indices] - problem.energies[None, :]


def glauber_rates(
    problem: RecallProblem, beta: float, attempt_rate: float = 1.0
) -> RealArray:
    """Heat-bath rates satisfying local detailed balance."""

    if beta < 0 or attempt_rate <= 0:
        raise ValueError("beta must be non-negative and attempt_rate positive")
    x = beta * energy_changes(problem)
    # Stable logistic evaluation for the small model and for future scans.
    rates = np.empty_like(x)
    positive = x >= 0
    rates[positive] = np.exp(-x[positive]) / (1.0 + np.exp(-x[positive]))
    rates[~positive] = 1.0 / (1.0 + np.exp(x[~positive]))
    return attempt_rate * rates


def classical_generator(problem: RecallProblem, rates: RealArray) -> csr_matrix:
    """Build ``dp/dt = G p`` using the column-vector convention."""

    dimension = len(problem.states)
    rows: list[int] = []
    columns: list[int] = []
    values: list[float] = []
    outgoing = rates.sum(axis=0)
    for site in range(problem.targets.shape[1]):
        for source in range(dimension):
            rows.append(int(problem.flip_indices[site, source]))
            columns.append(source)
            values.append(float(rates[site, source]))
    rows.extend(range(dimension))
    columns.extend(range(dimension))
    values.extend((-outgoing).tolist())
    return csr_matrix((values, (rows, columns)), shape=(dimension, dimension))


def classical_transition_matrix(generator: csr_matrix, time: float) -> RealArray:
    """Return ``P(output | input)`` as a column-stochastic matrix."""

    if time < 0:
        raise ValueError("time must be non-negative")
    identity = np.eye(generator.shape[0], dtype=np.float64)
    result = expm_multiply(time * generator, identity)
    return np.asarray(result.real)


def _single_flip_matrix(problem: RecallProblem, site: int, amplitudes: RealArray) -> csr_matrix:
    dimension = len(problem.states)
    columns = np.arange(dimension)
    rows = problem.flip_indices[site]
    return csr_matrix((amplitudes, (rows, columns)), shape=(dimension, dimension))


def transverse_hamiltonian(problem: RecallProblem, omega: float) -> csr_matrix:
    """Return ``H = diag(E) - omega sum_i X_i`` in the spin basis."""

    if omega < 0:
        raise ValueError("omega must be non-negative")
    dimension = len(problem.states)
    hamiltonian = diags(problem.energies.astype(np.complex128), format="csr")
    if omega:
        unit = np.ones(dimension)
        for site in range(problem.targets.shape[1]):
            hamiltonian -= omega * _single_flip_matrix(problem, site, unit)
    return hamiltonian.tocsr()


def quantum_jump_operators(
    problem: RecallProblem, rates: RealArray, dephasing_rate: float
) -> tuple[csr_matrix, ...]:
    """Return matched Glauber jumps plus local computational dephasing.

    ``L_i = sum_s sqrt(w_i(s)) |s^i><s|`` maps diagonal density matrices to
    the classical Glauber master equation.  Local ``Z_i`` dephasing is then
    added at rate ``dephasing_rate``.
    """

    if dephasing_rate < 0:
        raise ValueError("dephasing_rate must be non-negative")
    jumps: list[csr_matrix] = []
    n_spins = problem.targets.shape[1]
    for site in range(n_spins):
        jumps.append(_single_flip_matrix(problem, site, np.sqrt(rates[site])))
    if dephasing_rate:
        for site in range(n_spins):
            jumps.append(
                diags(
                    np.sqrt(dephasing_rate) * problem.states[:, site],
                    format="csr",
                    dtype=np.complex128,
                )
            )
    return tuple(jumps)


def liouvillian(hamiltonian: csr_matrix, jumps: Iterable[csr_matrix]) -> csr_matrix:
    """Column-vectorized GKSL generator."""

    dimension = hamiltonian.shape[0]
    identity = eye(dimension, dtype=np.complex128, format="csr")
    generator = -1j * (
        kron(identity, hamiltonian, format="csr")
        - kron(hamiltonian.T, identity, format="csr")
    )
    for jump in jumps:
        jump = jump.astype(np.complex128).tocsr()
        loss = jump.getH() @ jump
        generator += kron(jump.conjugate(), jump, format="csr")
        generator -= 0.5 * kron(identity, loss, format="csr")
        generator -= 0.5 * kron(loss.T, identity, format="csr")
    return generator.tocsr()


def basis_density_vectors(dimension: int) -> ComplexArray:
    """Return vectorized ``|s><s|`` for every computational input state."""

    vectors = np.zeros((dimension * dimension, dimension), dtype=np.complex128)
    for index in range(dimension):
        vectors[index + dimension * index, index] = 1.0
    return vectors


def quantum_population_transition_matrix(
    generator: csr_matrix, dimension: int, time: float
) -> RealArray:
    """Propagate every basis cue and return its final measurement statistics."""

    evolved = expm_multiply(time * generator, basis_density_vectors(dimension))
    diagonal_rows = np.arange(dimension) * (dimension + 1)
    probabilities = np.asarray(evolved[diagonal_rows, :].real)
    probabilities[np.abs(probabilities) < 1e-13] = 0.0
    return probabilities


def hamming_distances(left: RealArray, right: RealArray) -> NDArray[np.int64]:
    """Pairwise Hamming distance between row sets."""

    return np.count_nonzero(left[:, None, :] != right[None, :, :], axis=2)


def label_score_matrix(problem: RecallProblem) -> RealArray:
    """Score a measured bit string by nearest-memory decoding.

    Ties are split uniformly.  Hence the score is the success probability of
    a decoder that makes an unbiased random choice among equidistant labels.
    Rows are intended labels and columns are measured configurations.
    """

    distances = hamming_distances(problem.targets, problem.states)
    minima = distances.min(axis=0)
    tied = distances == minima[None, :]
    return tied / tied.sum(axis=0, keepdims=True)


def cue_indices_at_radius(problem: RecallProblem, target_index: int, radius: int) -> NDArray[np.int64]:
    distances = hamming_distances(
        problem.targets[target_index : target_index + 1], problem.states
    )[0]
    return np.flatnonzero(distances == radius)


def recall_by_radius(
    problem: RecallProblem, transition: RealArray
) -> dict[str, RealArray]:
    """Compute exact-attractor and decoded-label recall by corruption radius."""

    n_spins = problem.targets.shape[1]
    target_state_indices = np.argmax(
        np.all(problem.targets[:, None, :] == problem.states[None, :, :], axis=2),
        axis=1,
    )
    decoder = label_score_matrix(problem)
    exact = np.zeros(n_spins + 1)
    label = np.zeros(n_spins + 1)
    counts = np.zeros(n_spins + 1, dtype=int)
    exact_per_target = np.zeros((len(problem.targets), n_spins + 1))
    label_per_target = np.zeros_like(exact_per_target)
    for target_index in range(len(problem.targets)):
        output_index = target_state_indices[target_index]
        for radius in range(n_spins + 1):
            cues = cue_indices_at_radius(problem, target_index, radius)
            exact_value = transition[output_index, cues].mean()
            label_value = (decoder[target_index] @ transition[:, cues]).mean()
            exact_per_target[target_index, radius] = exact_value
            label_per_target[target_index, radius] = label_value
            counts[radius] += len(cues)
    exact[:] = exact_per_target.mean(axis=0)
    label[:] = label_per_target.mean(axis=0)
    return {
        "radius": np.arange(n_spins + 1),
        "exact": exact,
        "label": label,
        "exact_per_target": exact_per_target,
        "label_per_target": label_per_target,
        "cue_counts": counts,
        "cues_per_target": np.asarray([comb(n_spins, r) for r in range(n_spins + 1)]),
    }


def target_confusion_matrix(problem: RecallProblem, transition: RealArray) -> RealArray:
    """Return decoded label probabilities for uncorrupted stored inputs."""

    decoder = label_score_matrix(problem)
    target_state_indices = np.argmax(
        np.all(problem.targets[:, None, :] == problem.states[None, :, :], axis=2),
        axis=1,
    )
    return decoder @ transition[:, target_state_indices]


def cat_state(problem: RecallProblem, representative: int, parity: int = +1) -> ComplexArray:
    """Return ``(|xi> + parity|-xi>)/sqrt(2)`` for a stored pattern."""

    if parity not in (-1, +1):
        raise ValueError("parity must be +1 or -1")
    pattern = problem.patterns[representative]
    plus_index = np.flatnonzero(np.all(problem.states == pattern, axis=1))[0]
    minus_index = np.flatnonzero(np.all(problem.states == -pattern, axis=1))[0]
    state = np.zeros(len(problem.states), dtype=np.complex128)
    state[plus_index] = 1 / np.sqrt(2)
    state[minus_index] = parity / np.sqrt(2)
    return state


def pure_dephasing_fidelity(n_spins: int, rate: float, times: RealArray) -> RealArray:
    """Fidelity of an N-spin cat under independent ``sqrt(rate) Z_i`` noise."""

    return 0.5 * (1.0 + np.exp(-2.0 * n_spins * rate * times))


def ideal_parity_feedback_fidelity(
    n_spins: int, rate: float, times: RealArray, cycle_time: float
) -> RealArray:
    """Cat fidelity with perfect parity correction at each cycle boundary.

    Between corrections, an odd number of phase flips occupies the minus-cat
    sector.  At each boundary it is mapped back to the plus-cat sector.
    """

    if cycle_time <= 0:
        raise ValueError("cycle_time must be positive")
    residual = np.mod(times, cycle_time)
    # Treat floating-point points at a boundary as immediately corrected.
    residual[np.isclose(residual, cycle_time, atol=1e-10)] = 0.0
    return 0.5 * (1.0 + np.exp(-2.0 * n_spins * rate * residual))


def logical_coherence_factor_after_correction(
    problem: RecallProblem, correction_site: int, error_site: int
) -> float:
    """Relative phase retained between the two cat-memory labels.

    A ``Z_error`` followed by fixed ``Z_correction`` multiplies cat label mu
    by ``xi_error^mu xi_correction^mu``.  The returned value is the relative
    sign between the two representatives.
    """

    phases = (
        problem.patterns[:, error_site] * problem.patterns[:, correction_site]
    )
    return float(phases[0] * phases[1])

