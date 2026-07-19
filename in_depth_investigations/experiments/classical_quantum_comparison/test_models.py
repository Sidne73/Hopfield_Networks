"""Regression and physical-consistency tests for the matched comparison."""

from __future__ import annotations

import numpy as np

from model import (
    build_problem,
    classical_generator,
    classical_transition_matrix,
    energy_changes,
    glauber_rates,
    label_score_matrix,
    liouvillian,
    quantum_jump_operators,
    quantum_population_transition_matrix,
    transverse_hamiltonian,
)


def test_target_patterns_are_strict_local_minima():
    problem = build_problem()
    target_indices = [
        np.flatnonzero(np.all(problem.states == target, axis=1))[0]
        for target in problem.targets
    ]
    for target_index in target_indices:
        assert np.all(
            problem.energies[problem.flip_indices[:, target_index]]
            > problem.energies[target_index]
        )


def test_glauber_rates_obey_local_detailed_balance():
    problem = build_problem()
    beta = 2.3
    rates = glauber_rates(problem, beta)
    delta = energy_changes(problem)
    for site in range(problem.targets.shape[1]):
        reverse = rates[site, problem.flip_indices[site]]
        np.testing.assert_allclose(
            rates[site] / reverse, np.exp(-beta * delta[site])
        )


def test_classical_generator_conserves_probability():
    problem = build_problem()
    generator = classical_generator(problem, glauber_rates(problem, 3.0))
    np.testing.assert_allclose(np.asarray(generator.sum(axis=0)), 0.0, atol=1e-13)
    transition = classical_transition_matrix(generator, 2.0)
    np.testing.assert_allclose(transition.sum(axis=0), 1.0, atol=1e-12)
    assert transition.min() > -1e-13


def test_quantum_zero_control_populations_equal_classical_glauber():
    problem = build_problem()
    rates = glauber_rates(problem, beta=3.0)
    time = 1.7
    classical = classical_transition_matrix(classical_generator(problem, rates), time)
    quantum_generator = liouvillian(
        transverse_hamiltonian(problem, omega=0.0),
        quantum_jump_operators(problem, rates, dephasing_rate=0.0),
    )
    quantum = quantum_population_transition_matrix(
        quantum_generator, len(problem.states), time
    )
    np.testing.assert_allclose(quantum, classical, atol=2e-11)


def test_dephasing_does_not_change_zero_control_basis_populations():
    problem = build_problem()
    rates = glauber_rates(problem, beta=3.0)
    transitions = []
    for kappa in (0.0, 0.2):
        generator = liouvillian(
            transverse_hamiltonian(problem, omega=0.0),
            quantum_jump_operators(problem, rates, dephasing_rate=kappa),
        )
        transitions.append(
            quantum_population_transition_matrix(generator, len(problem.states), 1.0)
        )
    np.testing.assert_allclose(transitions[0], transitions[1], atol=2e-11)


def test_decoder_scores_sum_to_one_for_every_output():
    decoder = label_score_matrix(build_problem())
    np.testing.assert_allclose(decoder.sum(axis=0), 1.0)


def test_liouvillian_preserves_trace():
    problem = build_problem()
    rates = glauber_rates(problem, beta=3.0)
    generator = liouvillian(
        transverse_hamiltonian(problem, omega=0.2),
        quantum_jump_operators(problem, rates, dephasing_rate=0.05),
    )
    dimension = len(problem.states)
    trace_vector = np.zeros(dimension * dimension, dtype=np.complex128)
    trace_vector[:: dimension + 1] = 1.0
    np.testing.assert_allclose(trace_vector @ generator.toarray(), 0.0, atol=1e-12)
