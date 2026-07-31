import numpy as np

from model import (
    MODEL_SPECS,
    bit_flip_cue_population,
    endpoint_populations,
    propagate_custom_population,
    solve_model,
    transition_generator,
)


def test_markov_generators_conserve_probability_and_have_nonnegative_rates():
    for spec in MODEL_SPECS.values():
        generator, _ = transition_generator(spec, j=1.0, k=1.0, g=1.0, beta=2.0)
        assert np.max(np.abs(generator.sum(axis=0))) < 1e-12
        off_diagonal = generator.copy()
        np.fill_diagonal(off_diagonal, 0.0)
        assert off_diagonal.min() >= 0.0


def test_endpoint_populations_are_normalized_and_respect_tag_definition():
    for spec in MODEL_SPECS.values():
        target, noise = endpoint_populations(spec)
        assert np.isclose(target.sum(), 1.0)
        assert np.isclose(noise.sum(), 1.0)
        assert np.all(noise >= 0.0)
    _, protected_noise = endpoint_populations(MODEL_SPECS["fully_protected_ancilla"])
    assert np.isclose(protected_noise[16:].sum(), 0.0)


def test_eta_linearity_is_exact():
    solution = solve_model("unprotected_noisy_ancilla", j=1.0, k=0.7, g=1.3, beta=2.0)
    times = np.asarray([0.0, 0.2, 1.0, 10.0])
    middle = solution.fidelity(times, 0.4)
    endpoints = 0.6 * solution.fidelity(times, 0.0) + 0.4 * solution.fidelity(times, 1.0)
    assert np.max(np.abs(middle - endpoints)) < 1e-12


def test_known_four_qubit_retrieval_result_matches_parent_repository():
    cue = bit_flip_cue_population(0.08)
    times = np.linspace(0.0, 8.0, 161)
    fidelity = propagate_custom_population(
        MODEL_SPECS["no_ancilla"], cue, j=1.0, k=1.0, g=1.0, beta=4.0, times=times
    )
    assert np.isclose(fidelity[0], 0.716434, atol=1e-6)
    assert np.isclose(fidelity.max(), 0.850329, atol=2e-5)
    assert np.isclose(fidelity[-1], 0.847232, atol=2e-5)


def test_low_temperature_tagged_limits():
    fully = solve_model("fully_protected_ancilla", j=1.0, k=1.0, g=1.0, beta=4.0)
    unprotected = solve_model("unprotected_noisy_ancilla", j=1.0, k=1.0, g=1.0, beta=4.0)
    q = 1.0 / (1.0 + np.exp(-8.0))
    assert np.isclose(fully.equilibrium_fidelity(1.0), q**4, atol=1e-10)
    assert np.isclose(unprotected.equilibrium_fidelity(1.0), 0.5 * q**4, atol=1e-10)
