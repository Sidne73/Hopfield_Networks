"""Exact population-sector optimal control with redundant tag ancillas.

For ``n`` tag ancillas the Hamiltonian is

    H = -(Z1 Z2 + Z3 Z4) - K(t) X1 X2 X3 X4
        - g(t) sum_a Z1 Z3 Z_(4+a).

The stabilizers commute, so the energy-resolved local-Pauli Lindblad equation
again reduces exactly to a classical master equation.  This module extends the
single-tag optimizer while streaming transition rates during the adjoint pass;
that avoids an O(time steps x transitions) rate tensor as the Hilbert space
grows exponentially with the ancilla count.
"""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from time import perf_counter

import numpy as np
from numpy.typing import NDArray
from scipy.special import expit

from simple_ancilla_model.model import (
    MODEL_SPECS,
    anticommutes,
    bath_paulis,
    endpoint_populations,
    single_site_pauli,
    state_bits,
    transition_generator,
)
from simple_ancilla_model_control.optimal_control import (
    ControlProblem,
    ControlSettings,
    _linear_interpolation_basis,
)


RealArray = NDArray[np.float64]


FAMILY_TITLES = {
    "fully_protected_ancilla": "Fully protected ancillas (always right)",
    "protected_noisy_ancilla": "Protected ancillas (initially noisy)",
    "unprotected_noisy_ancilla": "Unprotected ancillas (noisy and bath-coupled)",
}


class RuntimeBudgetExceeded(RuntimeError):
    """Raised when the wall-clock budget for an ancilla-count batch expires."""


@dataclass(frozen=True)
class MultiAncillaSpec:
    key: str
    title: str
    ancilla_count: int
    n_qubits: int
    basis_operators: tuple[str, ...]
    bath_sites: tuple[int, ...]
    target_index: int = 0


def multi_ancilla_basis_operators(ancilla_count: int) -> tuple[str, ...]:
    """Independent commuting stabilizer basis for four data qubits plus tags."""

    if ancilla_count < 1:
        raise ValueError("ancilla_count must be at least one")
    suffix = "I" * ancilla_count
    operators = ["ZZII" + suffix, "IIZZ" + suffix, "XXXX" + suffix]
    for ancilla in range(ancilla_count):
        label = ["I"] * (4 + ancilla_count)
        label[0] = "Z"
        label[2] = "Z"
        label[4 + ancilla] = "Z"
        operators.append("".join(label))
    first_tag = ["I"] * (4 + ancilla_count)
    first_tag[4] = "Z"
    operators.append("".join(first_tag))
    return tuple(operators)


def build_multi_ancilla_spec(family_key: str, ancilla_count: int) -> MultiAncillaSpec:
    if family_key not in FAMILY_TITLES:
        raise KeyError(f"unknown tagged family {family_key!r}")
    n_qubits = 4 + ancilla_count
    if family_key == "unprotected_noisy_ancilla":
        bath_sites = tuple(range(n_qubits))
    else:
        bath_sites = (0, 1, 2, 3)
    return MultiAncillaSpec(
        key=family_key,
        title=FAMILY_TITLES[family_key],
        ancilla_count=ancilla_count,
        n_qubits=n_qubits,
        basis_operators=multi_ancilla_basis_operators(ancilla_count),
        bath_sites=bath_sites,
    )


def correct_tag_indices(spec: MultiAncillaSpec) -> RealArray:
    """Indices whose physical tag qubits all have Z=+1."""

    count = spec.ancilla_count
    dimension = 2 ** spec.n_qubits
    indices: list[int] = []
    first_label_bit = 3
    first_tag_z_bit = 3 + count
    for index in range(dimension):
        bits = state_bits(index, len(spec.basis_operators))
        if bits[first_tag_z_bit]:
            continue
        first_label = bits[first_label_bit]
        # Z_a = L_a L_1 Z_1. With Z_1=+1, every correct tag requires
        # the corresponding label stabilizer to equal L_1.
        if all(bits[first_label_bit + ancilla] == first_label for ancilla in range(1, count)):
            indices.append(index)
    return np.asarray(indices, dtype=np.intp)


class MultiAncillaControlProblem(ControlProblem):
    """Smooth-control problem for one tagged family and ancilla count."""

    def __init__(
        self,
        family_key: str,
        ancilla_count: int,
        settings: ControlSettings,
    ) -> None:
        self.model_key = family_key
        self.spec = build_multi_ancilla_spec(family_key, ancilla_count)
        self.settings = settings
        self.control_names = ("T", "K", "g")
        self.bounds = (
            settings.temperature_bounds,
            settings.k_bounds,
            settings.g_bounds,
        )
        self.knot_times = np.linspace(0.0, settings.total_time, settings.n_knots)
        self.dt = settings.total_time / settings.n_steps
        midpoint_times = (np.arange(settings.n_steps, dtype=float) + 0.5) * self.dt
        self.interpolation_basis = _linear_interpolation_basis(
            midpoint_times, self.knot_times
        )
        self.objective_weights = self._objective_weights()
        self.runtime_deadline: float | None = None

        dimension = 2 ** self.spec.n_qubits
        signs = np.empty((dimension, len(self.spec.basis_operators)), dtype=float)
        for index in range(dimension):
            signs[index] = 1.0 - 2.0 * np.asarray(
                state_bits(index, len(self.spec.basis_operators)), dtype=float
            )

        mask_counts: Counter[int] = Counter()
        for site in self.spec.bath_sites:
            for axis in "XYZ":
                pauli = single_site_pauli(self.spec.n_qubits, site, axis)
                mask = 0
                for bit, basis_operator in enumerate(self.spec.basis_operators):
                    if anticommutes(pauli, basis_operator):
                        mask |= 1 << bit
                if mask:
                    mask_counts[mask] += 1

        initial_indices: list[int] = []
        final_indices: list[int] = []
        multiplicities: list[float] = []
        for mask, multiplicity in sorted(mask_counts.items()):
            for initial in range(dimension):
                initial_indices.append(initial)
                final_indices.append(initial ^ mask)
                multiplicities.append(float(multiplicity))
        self.initial_indices = np.asarray(initial_indices, dtype=np.intp)
        self.final_indices = np.asarray(final_indices, dtype=np.intp)
        self.transition_multiplicities = np.asarray(multiplicities, dtype=float)

        initial_signs = signs[self.initial_indices]
        final_signs = signs[self.final_indices]
        self.delta_constant = -(
            final_signs[:, 0] + final_signs[:, 1]
        ) + (initial_signs[:, 0] + initial_signs[:, 1])
        self.delta_k = -final_signs[:, 2] + initial_signs[:, 2]
        label_slice = slice(3, 3 + ancilla_count)
        self.delta_g = -np.sum(final_signs[:, label_slice], axis=1) + np.sum(
            initial_signs[:, label_slice], axis=1
        )

        self.target_population = np.zeros(dimension, dtype=float)
        self.target_population[0] = 1.0
        if family_key == "fully_protected_ancilla":
            support = correct_tag_indices(self.spec)
            self.noise_population = np.zeros(dimension, dtype=float)
            self.noise_population[support] = 1.0 / support.size
        else:
            self.noise_population = np.full(dimension, 1.0 / dimension, dtype=float)
        self.target_vector = self.target_population.copy()
        self.dimension = dimension

    @property
    def ancilla_count(self) -> int:
        return self.spec.ancilla_count

    @property
    def unique_jump_masks(self) -> int:
        return self.initial_indices.size // self.dimension

    def _check_deadline(self) -> None:
        if self.runtime_deadline is not None and perf_counter() >= self.runtime_deadline:
            raise RuntimeBudgetExceeded(
                f"runtime budget expired for {self.model_key}, n_a={self.ancilla_count}"
            )

    def baseline_knots(self) -> RealArray:
        values = np.asarray(
            [
                self.settings.baseline_temperature,
                self.settings.baseline_k,
                self.settings.baseline_g,
            ],
            dtype=float,
        )
        return np.tile(values, (self.settings.n_knots, 1))

    def retrieval_freeze_knots(self, eta: float) -> RealArray:
        x = self.knot_times / self.settings.total_time
        switch = 1.0 / (1.0 + np.exp(-10.0 * (x - 0.42)))
        hot_temperature = 0.55 + 0.55 * eta
        lower_temperature = self.settings.temperature_bounds[0]
        temperature = hot_temperature + (lower_temperature - hot_temperature) * switch
        k_values = 0.70 + (3.60 - 0.70) * switch
        g_values = 0.65 + (3.70 - 0.65) * switch
        return np.column_stack((temperature, k_values, g_values))

    def rates_and_derivatives(self, controls: RealArray) -> tuple[RealArray, RealArray]:
        self._check_deadline()
        controls = np.asarray(controls, dtype=float)
        temperatures = controls[:, 0, np.newaxis]
        delta = (
            self.delta_constant[np.newaxis, :]
            + controls[:, 1, np.newaxis] * self.delta_k[np.newaxis, :]
            + controls[:, 2, np.newaxis] * self.delta_g[np.newaxis, :]
        )
        probabilities = expit(-delta / temperatures)
        slope = probabilities * (1.0 - probabilities)
        rates = probabilities * self.transition_multiplicities[np.newaxis, :]
        derivatives = np.empty(
            (controls.shape[0], self.initial_indices.size, 3), dtype=float
        )
        derivatives[:, :, 0] = slope * delta / temperatures**2
        derivatives[:, :, 1] = -slope * self.delta_k[np.newaxis, :] / temperatures
        derivatives[:, :, 2] = -slope * self.delta_g[np.newaxis, :] / temperatures
        derivatives *= self.transition_multiplicities[np.newaxis, :, np.newaxis]
        return rates, derivatives

    def rates_only(self, control: RealArray) -> RealArray:
        """Effective transition rates without allocating derivative tensors."""

        self._check_deadline()
        control = np.asarray(control, dtype=float)
        temperature, k_value, g_value = control
        delta = self.delta_constant + k_value * self.delta_k + g_value * self.delta_g
        return expit(-delta / temperature) * self.transition_multiplicities

    def _rates_at_control(self, control: RealArray) -> RealArray:
        # The parent high-accuracy simulator needs rates only. Overriding this
        # avoids a three-channel derivative allocation at every ODE evaluation.
        return self.rates_only(control)

    def objective_and_gradient(
        self, knots: RealArray, eta: float
    ) -> tuple[float, RealArray, float, float]:
        """Streaming discrete-adjoint objective with bounded memory use."""

        knots = np.asarray(knots, dtype=float)
        self._validate_knots(knots)
        controls = self.controls_from_knots(knots)
        states = np.empty((self.settings.n_steps + 1, self.dimension), dtype=float)
        states[0] = self.initial_population(eta)

        for step in range(self.settings.n_steps):
            if step % 16 == 0:
                self._check_deadline()
            rates = self.rates_only(controls[step])
            flows = rates * states[step, self.initial_indices]
            derivative = np.bincount(
                self.final_indices, weights=flows, minlength=self.dimension
            ) - np.bincount(
                self.initial_indices, weights=flows, minlength=self.dimension
            )
            states[step + 1] = states[step] + self.dt * derivative

        fidelities = states[:, self.spec.target_index]
        fidelity_objective = float(self.objective_weights @ fidelities)
        fine_gradient = np.zeros((self.settings.n_steps, 3), dtype=float)
        costate = self.objective_weights[-1] * self.target_vector

        for step in range(self.settings.n_steps - 1, -1, -1):
            if step % 16 == 0:
                self._check_deadline()
            rates, rate_derivatives = self.rates_and_derivatives(
                controls[step : step + 1]
            )
            rates = rates[0]
            rate_derivatives = rate_derivatives[0]
            costate_difference = (
                costate[self.final_indices] - costate[self.initial_indices]
            )
            weighted_difference = (
                states[step, self.initial_indices] * costate_difference
            )
            fine_gradient[step] = self.dt * np.sum(
                rate_derivatives * weighted_difference[:, np.newaxis], axis=0
            )
            costate = costate + self.dt * np.bincount(
                self.initial_indices,
                weights=rates * costate_difference,
                minlength=self.dimension,
            )
            costate += self.objective_weights[step] * self.target_vector

        knot_gradient = self.interpolation_basis.T @ fine_gradient
        regularization, regularization_gradient = self._regularization(knots)
        objective = fidelity_objective - regularization
        return (
            float(objective),
            knot_gradient - regularization_gradient,
            fidelity_objective,
            regularization,
        )

    def dense_generator(self, temperature: float, k: float, g: float) -> RealArray:
        """Dense generator used only for small-model validation tests."""

        control = np.asarray([[temperature, k, g]], dtype=float)
        rates = self.rates_and_derivatives(control)[0][0]
        generator = np.zeros((self.dimension, self.dimension), dtype=float)
        np.add.at(
            generator,
            (self.final_indices, self.initial_indices),
            rates,
        )
        np.add.at(
            generator,
            (self.initial_indices, self.initial_indices),
            -rates,
        )
        return generator


def single_ancilla_parent_generator(
    family_key: str, *, temperature: float, k: float, g: float
) -> RealArray:
    """Parent generator helper for n_a=1 regression tests."""

    spec = MODEL_SPECS[family_key]
    return transition_generator(
        spec, j=1.0, k=k, g=g, beta=1.0 / temperature
    )[0]


def single_ancilla_parent_noise(family_key: str) -> RealArray:
    return endpoint_populations(MODEL_SPECS[family_key])[1]
