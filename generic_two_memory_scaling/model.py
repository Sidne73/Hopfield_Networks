"""Exact symmetry-reduced optimal control for two arbitrary Hopfield cats.

Two bipolar patterns divide the physical sites into an agreement block and a
disagreement block.  After a pattern-dependent gauge transformation, their
Hebbian Ising Hamiltonian is a pair of permutation-symmetric ferromagnets.
The common eigenbasis of that Hamiltonian and the global-X cat stabilizer can
therefore be lumped exactly by the two block syndrome weights, cat parity,
memory label, and (when present) tag sector.

The reduced Markov chain retains the exact multiplicities of every local
Pauli bath channel.  No mean-field closure is used.
"""

from __future__ import annotations

from dataclasses import dataclass
from math import comb
from time import perf_counter
from typing import Iterable, Sequence

import numpy as np
from numpy.typing import NDArray
from scipy.integrate import solve_ivp
from scipy.special import expit


RealArray = NDArray[np.float64]
IntArray = NDArray[np.int64]


FAMILY_TITLES = {
    "no_ancilla": "No ancilla",
    "fully_protected_ancilla": "Protected addressed tag",
    "protected_noisy_ancilla": "Protected maximally mixed tag",
    "unprotected_noisy_ancilla": "Bath-coupled maximally mixed tag",
}


@dataclass(frozen=True)
class PatternPair:
    """Two bipolar patterns, considered modulo simultaneous site gauges."""

    first: IntArray
    second: IntArray
    seed: int | None = None

    def __post_init__(self) -> None:
        first = np.asarray(self.first, dtype=np.int8)
        second = np.asarray(self.second, dtype=np.int8)
        if first.ndim != 1 or second.shape != first.shape:
            raise ValueError("patterns must be one-dimensional and have equal shape")
        if first.size < 2:
            raise ValueError("at least two qubits are required")
        if not np.all(np.isin(first, (-1, 1))) or not np.all(
            np.isin(second, (-1, 1))
        ):
            raise ValueError("patterns must contain only -1 and +1")
        distance = int(np.count_nonzero(first != second))
        if distance in (0, first.size):
            raise ValueError("the two cat memories must be distinct modulo inversion")
        object.__setattr__(self, "first", first)
        object.__setattr__(self, "second", second)

    @property
    def n_qubits(self) -> int:
        return int(self.first.size)

    @property
    def distance(self) -> int:
        return int(np.count_nonzero(self.first != self.second))

    @property
    def effective_distance(self) -> int:
        return min(self.distance, self.n_qubits - self.distance)

    @property
    def agreement_sites(self) -> IntArray:
        return np.flatnonzero(self.first == self.second).astype(np.int64)

    @property
    def disagreement_sites(self) -> IntArray:
        return np.flatnonzero(self.first != self.second).astype(np.int64)

    @property
    def agreement_count(self) -> int:
        return int(self.agreement_sites.size)

    @property
    def disagreement_count(self) -> int:
        return int(self.disagreement_sites.size)

    def hebbian_weights(self) -> RealArray:
        patterns = np.vstack((self.first, self.second)).astype(float)
        weights = patterns.T @ patterns / self.n_qubits
        np.fill_diagonal(weights, 0.0)
        return weights

    def bitstrings(self) -> tuple[str, str]:
        def encode(pattern: IntArray) -> str:
            return "".join("0" if value == 1 else "1" for value in pattern)

        return encode(self.first), encode(self.second)


def random_pattern_pair(n_qubits: int, distance: int, seed: int) -> PatternPair:
    """Draw a reproducible pattern and flip exactly ``distance`` sites."""

    if not 0 < distance < n_qubits:
        raise ValueError("distance must lie strictly between zero and N")
    rng = np.random.default_rng(seed)
    first = rng.choice(np.asarray([-1, 1], dtype=np.int8), size=n_qubits)
    second = first.copy()
    flipped = rng.choice(n_qubits, size=distance, replace=False)
    second[flipped] *= -1
    return PatternPair(first, second, seed=seed)


@dataclass(frozen=True)
class ControlSettings:
    """Physical and numerical settings in units with Gamma=1."""

    total_time: float = 16.0
    n_knots: int = 7
    n_steps: int = 480
    ising_scale: float = 2.0
    temperature_bounds: tuple[float, float] = (0.15, 1.50)
    k_bounds: tuple[float, float] = (0.25, 4.00)
    g_bounds: tuple[float, float] = (0.25, 4.00)
    baseline_temperature: float = 0.50
    baseline_k: float = 1.00
    baseline_g: float = 1.00
    terminal_weight: float = 0.55
    retention_weight: float = 0.35
    trajectory_weight: float = 0.10
    retention_fraction: float = 0.25
    slope_penalty: float = 0.020
    curvature_penalty: float = 0.010
    max_iterations: int = 20
    optimizer_tolerance: float = 1.0e-6

    def __post_init__(self) -> None:
        if self.total_time <= 0 or self.ising_scale <= 0:
            raise ValueError("time and Ising scale must be positive")
        if self.n_knots < 3:
            raise ValueError("at least three control knots are required")
        if self.n_steps % (self.n_knots - 1):
            raise ValueError("n_steps must be divisible by n_knots - 1")
        total_weight = (
            self.terminal_weight + self.retention_weight + self.trajectory_weight
        )
        if not np.isclose(total_weight, 1.0):
            raise ValueError("fidelity weights must sum to one")


@dataclass(frozen=True)
class CueTask:
    """One intended memory and one local-corruption ensemble."""

    memory: int
    input_family: str
    noise_value: float
    initial: RealArray
    data_target: RealArray
    joint_target: RealArray
    competitor: RealArray
    manifold: RealArray


@dataclass(frozen=True)
class BatchTrajectory:
    times: RealArray
    populations: RealArray
    controls: RealArray


@dataclass(frozen=True)
class OptimizedControl:
    knots: RealArray
    objective: float
    fidelity_objective: float
    regularization: float
    success: bool
    message: str
    iterations: int
    evaluations: int
    start_objectives: tuple[float, ...]


def _linear_interpolation_basis(times: RealArray, knot_times: RealArray) -> RealArray:
    times = np.asarray(times, dtype=float)
    knot_times = np.asarray(knot_times, dtype=float)
    basis = np.zeros((times.size, knot_times.size), dtype=float)
    right = np.searchsorted(knot_times, times, side="right")
    left = np.clip(right - 1, 0, knot_times.size - 2)
    right = left + 1
    fraction = (times - knot_times[left]) / (knot_times[right] - knot_times[left])
    fraction = np.clip(fraction, 0.0, 1.0)
    rows = np.arange(times.size)
    basis[rows, left] = 1.0 - fraction
    basis[rows, right] += fraction
    return basis


class LumpedTwoMemoryProblem:
    """Exact two-block population model for one pattern pair and tag family."""

    def __init__(
        self,
        patterns: PatternPair,
        family_key: str,
        settings: ControlSettings = ControlSettings(),
    ) -> None:
        if family_key not in FAMILY_TITLES:
            raise KeyError(f"unknown family {family_key!r}")
        self.patterns = patterns
        self.family_key = family_key
        self.settings = settings
        self.n_a = patterns.agreement_count
        self.n_b = patterns.disagreement_count
        self.has_ancilla = family_key != "no_ancilla"
        self.ancilla_bath = family_key == "unprotected_noisy_ancilla"
        self.control_names = ("T", "K", "g") if self.has_ancilla else ("T", "K")
        self.bounds = (settings.temperature_bounds, settings.k_bounds)
        if self.has_ancilla:
            self.bounds += (settings.g_bounds,)
        self.knot_times = np.linspace(0.0, settings.total_time, settings.n_knots)
        self.dt = settings.total_time / settings.n_steps
        midpoint_times = (np.arange(settings.n_steps) + 0.5) * self.dt
        self.interpolation_basis = _linear_interpolation_basis(
            midpoint_times, self.knot_times
        )
        self.objective_weights = self._objective_weights()

        if self.has_ancilla:
            self.states = tuple(
                (k_a, k_b, parity, coupled_label, tag)
                for k_a in range(self.n_a)
                for k_b in range(self.n_b)
                for parity in range(2)
                for coupled_label in range(2)
                for tag in range(2)
            )
        else:
            self.states = tuple(
                (k_a, k_b, parity, label)
                for k_a in range(self.n_a)
                for k_b in range(self.n_b)
                for parity in range(2)
                for label in range(2)
            )
        self.state_to_index = {state: index for index, state in enumerate(self.states)}
        self.dimension = len(self.states)
        self.degeneracies = np.asarray(
            [comb(self.n_a - 1, state[0]) * comb(self.n_b - 1, state[1]) for state in self.states],
            dtype=float,
        )
        expected_dimension = 2 ** (
            patterns.n_qubits + (1 if self.has_ancilla else 0)
        )
        if int(round(self.degeneracies.sum())) != expected_dimension:
            raise RuntimeError("lumped-state degeneracies do not recover Hilbert dimension")

        self.energy_constant, self.energy_k, self.energy_g = self._energy_components()
        self.initial_indices, self.final_indices, self.multiplicities = (
            self._build_transition_graph()
        )
        self.delta_constant = (
            self.energy_constant[self.final_indices]
            - self.energy_constant[self.initial_indices]
        )
        self.delta_k = self.energy_k[self.final_indices] - self.energy_k[
            self.initial_indices
        ]
        self.delta_g = self.energy_g[self.final_indices] - self.energy_g[
            self.initial_indices
        ]

    @property
    def title(self) -> str:
        return FAMILY_TITLES[self.family_key]

    def _objective_weights(self) -> RealArray:
        settings = self.settings
        weights = np.zeros(settings.n_steps + 1, dtype=float)
        weights[1:] += settings.trajectory_weight / settings.n_steps
        start = int(
            np.ceil((1.0 - settings.retention_fraction) * settings.n_steps)
        )
        indices = np.arange(start, settings.n_steps + 1)
        weights[indices] += settings.retention_weight / indices.size
        weights[-1] += settings.terminal_weight
        return weights

    def _energy_components(self) -> tuple[RealArray, RealArray, RealArray]:
        constant = np.empty(self.dimension, dtype=float)
        k_part = np.empty(self.dimension, dtype=float)
        g_part = np.zeros(self.dimension, dtype=float)
        n_qubits = self.patterns.n_qubits
        for index, state in enumerate(self.states):
            k_a, k_b, parity = state[:3]
            magnetization_a = self.n_a - 2 * k_a
            magnetization_b = self.n_b - 2 * k_b
            constant[index] = -self.settings.ising_scale / n_qubits * (
                magnetization_a**2 + magnetization_b**2 - n_qubits
            )
            k_part[index] = -(1.0 - 2.0 * parity)
            if self.has_ancilla:
                coupled_label = state[3]
                g_part[index] = -(1.0 - 2.0 * coupled_label)
        return constant, k_part, g_part

    def _replace(self, state: tuple[int, ...], **changes: int) -> tuple[int, ...]:
        names = (
            ("k_a", "k_b", "parity", "coupled_label", "tag")
            if self.has_ancilla
            else ("k_a", "k_b", "parity", "label")
        )
        values = list(state)
        for name, value in changes.items():
            values[names.index(name)] = value
        return tuple(values)

    def _build_transition_graph(self) -> tuple[IntArray, IntArray, RealArray]:
        initial: list[int] = []
        final: list[int] = []
        multiplicities: list[float] = []

        def add(source: int, destination: tuple[int, ...], multiplicity: int) -> None:
            if multiplicity <= 0:
                return
            initial.append(source)
            final.append(self.state_to_index[destination])
            multiplicities.append(float(multiplicity))

        label_name = "coupled_label" if self.has_ancilla else "label"
        for source, state in enumerate(self.states):
            k_a, k_b, parity = state[:3]
            label = state[3]

            # X and Y on the agreement-block root complement every relative
            # syndrome in that block and flip the inter-block label.
            root_a = self._replace(
                state,
                k_a=self.n_a - 1 - k_a,
                **{label_name: label ^ 1},
            )
            add(source, root_a, 1)  # X
            add(source, self._replace(root_a, parity=parity ^ 1), 1)  # Y

            # X/Y on non-root agreement sites toggle one relative syndrome.
            if k_a < self.n_a - 1:
                raised = self._replace(state, k_a=k_a + 1)
                count = self.n_a - 1 - k_a
                add(source, raised, count)
                add(source, self._replace(raised, parity=parity ^ 1), count)
            if k_a > 0:
                lowered = self._replace(state, k_a=k_a - 1)
                add(source, lowered, k_a)
                add(source, self._replace(lowered, parity=parity ^ 1), k_a)

            root_b = self._replace(
                state,
                k_b=self.n_b - 1 - k_b,
                **{label_name: label ^ 1},
            )
            add(source, root_b, 1)
            add(source, self._replace(root_b, parity=parity ^ 1), 1)
            if k_b < self.n_b - 1:
                raised = self._replace(state, k_b=k_b + 1)
                count = self.n_b - 1 - k_b
                add(source, raised, count)
                add(source, self._replace(raised, parity=parity ^ 1), count)
            if k_b > 0:
                lowered = self._replace(state, k_b=k_b - 1)
                add(source, lowered, k_b)
                add(source, self._replace(lowered, parity=parity ^ 1), k_b)

            # Every physical Z channel toggles global cat parity.
            add(
                source,
                self._replace(state, parity=parity ^ 1),
                self.patterns.n_qubits,
            )

            # Ancilla X and Y both toggle Z_tag and L Z_tag. Ancilla Z is
            # diagonal and has no population effect in this basis.
            if self.ancilla_bath:
                tag = state[4]
                add(
                    source,
                    self._replace(
                        state, coupled_label=label ^ 1, tag=tag ^ 1
                    ),
                    2,
                )

        return (
            np.asarray(initial, dtype=np.int64),
            np.asarray(final, dtype=np.int64),
            np.asarray(multiplicities, dtype=float),
        )

    def energy(self, temperature: float, k_value: float, g_value: float = 1.0) -> RealArray:
        del temperature
        return self.energy_constant + k_value * self.energy_k + g_value * self.energy_g

    def rates_and_derivatives(self, controls: RealArray) -> tuple[RealArray, RealArray]:
        controls = np.asarray(controls, dtype=float)
        temperature = controls[:, 0, None]
        delta = self.delta_constant[None, :] + controls[:, 1, None] * self.delta_k[None, :]
        if self.has_ancilla:
            delta += controls[:, 2, None] * self.delta_g[None, :]
        probability = expit(-delta / temperature)
        slope = probability * (1.0 - probability)
        rates = probability * self.multiplicities[None, :]
        derivatives = np.empty(
            (controls.shape[0], self.initial_indices.size, len(self.control_names)),
            dtype=float,
        )
        derivatives[:, :, 0] = slope * delta / temperature**2
        derivatives[:, :, 1] = -slope * self.delta_k[None, :] / temperature
        if self.has_ancilla:
            derivatives[:, :, 2] = -slope * self.delta_g[None, :] / temperature
        derivatives *= self.multiplicities[None, :, None]
        return rates, derivatives

    def rates_only(self, control: RealArray) -> RealArray:
        control = np.asarray(control, dtype=float)
        delta = self.delta_constant + control[1] * self.delta_k
        if self.has_ancilla:
            delta = delta + control[2] * self.delta_g
        return expit(-delta / control[0]) * self.multiplicities

    def dense_generator(self, control: Sequence[float]) -> RealArray:
        rates = self.rates_only(np.asarray(control, dtype=float))
        generator = np.zeros((self.dimension, self.dimension), dtype=float)
        np.add.at(generator, (self.final_indices, self.initial_indices), rates)
        np.add.at(generator, (self.initial_indices, self.initial_indices), -rates)
        return generator

    def data_label(self, state: tuple[int, ...]) -> int:
        return (state[3] ^ state[4]) if self.has_ancilla else state[3]

    def target_vectors(self, memory: int) -> tuple[RealArray, RealArray, RealArray, RealArray]:
        if memory not in (0, 1):
            raise ValueError("memory must be zero or one")
        data = np.zeros(self.dimension, dtype=float)
        joint = np.zeros(self.dimension, dtype=float)
        competitor = np.zeros(self.dimension, dtype=float)
        manifold = np.zeros(self.dimension, dtype=float)
        for index, state in enumerate(self.states):
            k_a, k_b, parity = state[:3]
            if k_a or k_b or parity:
                continue
            label = self.data_label(state)
            manifold[index] = 1.0
            if label == memory:
                data[index] = 1.0
            else:
                competitor[index] = 1.0
            if not self.has_ancilla:
                if label == memory:
                    joint[index] = 1.0
            elif label == memory and state[4] == memory:
                joint[index] = 1.0
        return data, joint, competitor, manifold

    def _cue_population(
        self,
        memory: int,
        weights: Iterable[tuple[int, int, int, int, float]],
    ) -> RealArray:
        population = np.zeros(self.dimension, dtype=float)
        tag_errors = ((0, 1.0),) if self.family_key == "fully_protected_ancilla" else (
            ((0, 0.5), (1, 0.5)) if self.has_ancilla else ((0, 1.0),)
        )
        for root_a, rest_a, root_b, rest_b, weight in weights:
            k_a = rest_a if root_a == 0 else self.n_a - 1 - rest_a
            k_b = rest_b if root_b == 0 else self.n_b - 1 - rest_b
            label = memory ^ root_a ^ root_b
            for tag_error, tag_weight in tag_errors:
                if self.has_ancilla:
                    tag = memory ^ tag_error
                    coupled_label = label ^ tag
                    state = (k_a, k_b, 0, coupled_label, tag)
                else:
                    state = (k_a, k_b, 0, label)
                population[self.state_to_index[state]] += weight * tag_weight
        population /= population.sum()
        return population

    def independent_bit_flip_task(self, memory: int, probability: float) -> CueTask:
        if not 0.0 <= probability <= 1.0:
            raise ValueError("bit-flip probability must lie in [0, 1]")
        rows: list[tuple[int, int, int, int, float]] = []
        for root_a in (0, 1):
            for root_b in (0, 1):
                root_weight = (
                    (probability if root_a else 1.0 - probability)
                    * (probability if root_b else 1.0 - probability)
                )
                for rest_a in range(self.n_a):
                    weight_a = comb(self.n_a - 1, rest_a)
                    weight_a *= probability**rest_a
                    weight_a *= (1.0 - probability) ** (self.n_a - 1 - rest_a)
                    for rest_b in range(self.n_b):
                        weight_b = comb(self.n_b - 1, rest_b)
                        weight_b *= probability**rest_b
                        weight_b *= (1.0 - probability) ** (self.n_b - 1 - rest_b)
                        rows.append(
                            (root_a, rest_a, root_b, rest_b, root_weight * weight_a * weight_b)
                        )
        data, joint, competitor, manifold = self.target_vectors(memory)
        return CueTask(
            memory=memory,
            input_family="independent_q",
            noise_value=float(probability),
            initial=self._cue_population(memory, rows),
            data_target=data,
            joint_target=joint,
            competitor=competitor,
            manifold=manifold,
        )

    def exact_radius_task(self, memory: int, radius: int) -> CueTask:
        n_qubits = self.patterns.n_qubits
        if not 0 <= radius <= n_qubits:
            raise ValueError("radius must lie between zero and N")
        denominator = comb(n_qubits, radius)
        rows: list[tuple[int, int, int, int, float]] = []
        for root_a in (0, 1):
            for root_b in (0, 1):
                remaining = radius - root_a - root_b
                for rest_a in range(self.n_a):
                    rest_b = remaining - rest_a
                    if not 0 <= rest_b <= self.n_b - 1:
                        continue
                    count = comb(self.n_a - 1, rest_a) * comb(
                        self.n_b - 1, rest_b
                    )
                    if count:
                        rows.append(
                            (root_a, rest_a, root_b, rest_b, count / denominator)
                        )
        data, joint, competitor, manifold = self.target_vectors(memory)
        return CueTask(
            memory=memory,
            input_family="exact_r",
            noise_value=float(radius),
            initial=self._cue_population(memory, rows),
            data_target=data,
            joint_target=joint,
            competitor=competitor,
            manifold=manifold,
        )

    def controls_from_knots(self, knots: RealArray) -> RealArray:
        self._validate_knots(knots)
        return self.interpolation_basis @ knots

    def _validate_knots(self, knots: RealArray) -> None:
        expected = (self.settings.n_knots, len(self.control_names))
        if np.asarray(knots).shape != expected:
            raise ValueError(f"knots must have shape {expected}")

    def batch_fidelity_objective_and_gradient(
        self, knots: RealArray, tasks: Sequence[CueTask]
    ) -> tuple[float, RealArray]:
        """Return the sum of fidelity objectives and gradients over tasks."""

        knots = np.asarray(knots, dtype=float)
        self._validate_knots(knots)
        controls = self.controls_from_knots(knots)
        rates, rate_derivatives = self.rates_and_derivatives(controls)
        batch = len(tasks)
        batch_offsets = (
            np.arange(batch, dtype=np.int64)[:, None] * self.dimension
        )
        flat_initial = (
            batch_offsets + self.initial_indices[None, :]
        ).ravel()
        flat_final = (
            batch_offsets + self.final_indices[None, :]
        ).ravel()
        states = np.empty(
            (self.settings.n_steps + 1, batch, self.dimension), dtype=float
        )
        states[0] = np.asarray([task.initial for task in tasks])

        for step in range(self.settings.n_steps):
            flows = rates[step][None, :] * states[step][
                :, self.initial_indices
            ]
            derivative = np.bincount(
                flat_final,
                weights=flows.ravel(),
                minlength=batch * self.dimension,
            ) - np.bincount(
                flat_initial,
                weights=flows.ravel(),
                minlength=batch * self.dimension,
            )
            states[step + 1] = states[step] + self.dt * derivative.reshape(
                batch, self.dimension
            )

        targets = np.asarray([task.data_target for task in tasks])
        fidelities = np.einsum("tbd,bd->tb", states, targets, optimize=True)
        objective = float(np.sum(self.objective_weights[:, None] * fidelities))
        fine_gradient = np.zeros(
            (self.settings.n_steps, len(self.control_names)), dtype=float
        )
        costates = self.objective_weights[-1] * targets.copy()

        for step in range(self.settings.n_steps - 1, -1, -1):
            difference = (
                costates[:, self.final_indices]
                - costates[:, self.initial_indices]
            )
            weighted = states[step][:, self.initial_indices] * difference
            fine_gradient[step] = self.dt * (
                weighted.sum(axis=0) @ rate_derivatives[step]
            )
            increment = np.bincount(
                flat_initial,
                weights=(rates[step][None, :] * difference).ravel(),
                minlength=batch * self.dimension,
            ).reshape(batch, self.dimension)
            costates += self.dt * increment
            costates += self.objective_weights[step] * targets
        return objective, self.interpolation_basis.T @ fine_gradient

    def simulate_batch(
        self,
        knots: RealArray,
        tasks: Sequence[CueTask],
        *,
        n_times: int = 201,
        rtol: float = 2.0e-10,
        atol: float = 2.0e-12,
    ) -> BatchTrajectory:
        knots = np.asarray(knots, dtype=float)
        self._validate_knots(knots)
        times = np.linspace(0.0, self.settings.total_time, n_times)
        initial = np.asarray([task.initial for task in tasks], dtype=float)
        batch = len(tasks)

        def control_at(time: float) -> RealArray:
            return np.asarray(
                [
                    np.interp(time, self.knot_times, knots[:, channel])
                    for channel in range(knots.shape[1])
                ],
                dtype=float,
            )

        def rhs(time: float, flat_population: RealArray) -> RealArray:
            population = flat_population.reshape(batch, self.dimension)
            rates = self.rates_only(control_at(time))
            derivative = np.empty_like(population)
            for task_index in range(batch):
                flows = rates * population[task_index, self.initial_indices]
                derivative[task_index] = np.bincount(
                    self.final_indices, weights=flows, minlength=self.dimension
                ) - np.bincount(
                    self.initial_indices, weights=flows, minlength=self.dimension
                )
            return derivative.ravel()

        solution = solve_ivp(
            rhs,
            (0.0, self.settings.total_time),
            initial.ravel(),
            method="DOP853",
            t_eval=times,
            rtol=rtol,
            atol=atol,
            max_step=self.dt,
        )
        if not solution.success:
            raise RuntimeError(f"controlled integration failed: {solution.message}")
        populations = solution.y.T.reshape(n_times, batch, self.dimension)
        controls = np.column_stack(
            [
                np.interp(times, self.knot_times, knots[:, channel])
                for channel in range(knots.shape[1])
            ]
        )
        return BatchTrajectory(times, populations, controls)


class RobustControlOptimizer:
    """One control schedule shared across problems, memories, and cue types."""

    def __init__(
        self,
        problem_tasks: Sequence[tuple[LumpedTwoMemoryProblem, Sequence[CueTask]]],
    ) -> None:
        if not problem_tasks:
            raise ValueError("at least one problem is required")
        self.problem_tasks = tuple(
            (problem, tuple(tasks)) for problem, tasks in problem_tasks
        )
        self.settings = self.problem_tasks[0][0].settings
        self.control_names = self.problem_tasks[0][0].control_names
        self.bounds = self.problem_tasks[0][0].bounds
        for problem, tasks in self.problem_tasks:
            if problem.control_names != self.control_names:
                raise ValueError("all problems must have the same controls")
            if problem.settings != self.settings:
                raise ValueError("all problems must use identical settings")
            if not tasks:
                raise ValueError("each problem needs at least one task")
        self.task_count = sum(len(tasks) for _, tasks in self.problem_tasks)

    def baseline_knots(self) -> RealArray:
        values = [self.settings.baseline_temperature, self.settings.baseline_k]
        if "g" in self.control_names:
            values.append(self.settings.baseline_g)
        return np.tile(np.asarray(values, dtype=float), (self.settings.n_knots, 1))

    def retrieval_freeze_knots(self) -> RealArray:
        x = np.linspace(0.0, 1.0, self.settings.n_knots)
        switch = 1.0 / (1.0 + np.exp(-10.0 * (x - 0.42)))
        temperature = 0.72 + (0.17 - 0.72) * switch
        k_values = 0.70 + (3.60 - 0.70) * switch
        columns = [temperature, k_values]
        if "g" in self.control_names:
            g_values = 0.65 + (3.70 - 0.65) * switch
            columns.append(g_values)
        return np.column_stack(columns)

    def _regularization(self, knots: RealArray) -> tuple[float, RealArray]:
        spans = np.asarray([upper - lower for lower, upper in self.bounds])
        normalized = knots / spans[None, :]
        gradient = np.zeros_like(normalized)
        first = np.diff(normalized, axis=0)
        slope_scale = max(first.size, 1)
        slope_cost = self.settings.slope_penalty * np.sum(first**2) / slope_scale
        coefficient = 2.0 * self.settings.slope_penalty / slope_scale
        gradient[:-1] += coefficient * (normalized[:-1] - normalized[1:])
        gradient[1:] += coefficient * (normalized[1:] - normalized[:-1])
        second = np.diff(normalized, n=2, axis=0)
        curvature_scale = max(second.size, 1)
        curvature_cost = (
            self.settings.curvature_penalty * np.sum(second**2) / curvature_scale
        )
        coefficient = 2.0 * self.settings.curvature_penalty / curvature_scale
        gradient[:-2] += coefficient * second
        gradient[1:-1] -= 2.0 * coefficient * second
        gradient[2:] += coefficient * second
        return float(slope_cost + curvature_cost), gradient / spans[None, :]

    def objective_and_gradient(
        self, knots: RealArray
    ) -> tuple[float, RealArray, float, float]:
        fidelity = 0.0
        gradient = np.zeros_like(knots, dtype=float)
        for problem, tasks in self.problem_tasks:
            value, derivative = problem.batch_fidelity_objective_and_gradient(
                knots, tasks
            )
            fidelity += value
            gradient += derivative
        fidelity /= self.task_count
        gradient /= self.task_count
        regularization, regularization_gradient = self._regularization(knots)
        return (
            float(fidelity - regularization),
            gradient - regularization_gradient,
            float(fidelity),
            regularization,
        )

    def optimize(self, additional_starts: Iterable[RealArray] = ()) -> OptimizedControl:
        """Run fixed-budget projected Adam in normalized bounded coordinates."""

        inherited = [np.asarray(start, dtype=float) for start in additional_starts]
        start = inherited[-1] if inherited else self.retrieval_freeze_knots()
        baseline = self.baseline_knots()
        baseline_objective = self.objective_and_gradient(baseline)[0]
        start_objective = self.objective_and_gradient(start)[0]
        start_objectives = (baseline_objective, start_objective)

        lower = np.asarray([bound[0] for bound in self.bounds], dtype=float)
        span = np.asarray(
            [bound[1] - bound[0] for bound in self.bounds], dtype=float
        )
        normalized = np.clip((start - lower[None, :]) / span[None, :], 0.0, 1.0)
        first_moment = np.zeros_like(normalized)
        second_moment = np.zeros_like(normalized)
        best_knots = baseline.copy()
        best_objective = baseline_objective
        evaluations = 2
        started = perf_counter()

        for iteration in range(1, self.settings.max_iterations + 1):
            knots = lower[None, :] + span[None, :] * normalized
            objective, gradient, _, _ = self.objective_and_gradient(knots)
            evaluations += 1
            if objective > best_objective:
                best_objective = objective
                best_knots = knots.copy()
            normalized_gradient = gradient * span[None, :]
            first_moment = 0.9 * first_moment + 0.1 * normalized_gradient
            second_moment = 0.999 * second_moment + 0.001 * normalized_gradient**2
            corrected_first = first_moment / (1.0 - 0.9**iteration)
            corrected_second = second_moment / (1.0 - 0.999**iteration)
            learning_rate = 0.055 * 0.97 ** (iteration - 1)
            normalized = np.clip(
                normalized
                + learning_rate
                * corrected_first
                / (np.sqrt(corrected_second) + 1.0e-8),
                0.0,
                1.0,
            )

        final_knots = lower[None, :] + span[None, :] * normalized
        final_objective = self.objective_and_gradient(final_knots)[0]
        evaluations += 1
        if final_objective > best_objective:
            best_knots = final_knots
        objective, _, fidelity, regularization = self.objective_and_gradient(best_knots)
        evaluations += 1
        print(
            f"  projected Adam: iterations={self.settings.max_iterations} "
            f"evaluations={evaluations} elapsed={perf_counter() - started:.1f}s",
            flush=True,
        )
        return OptimizedControl(
            knots=best_knots,
            objective=objective,
            fidelity_objective=fidelity,
            regularization=regularization,
            success=True,
            message="fixed-budget projected Adam completed; best bounded iterate retained",
            iterations=self.settings.max_iterations,
            evaluations=evaluations,
            start_objectives=start_objectives,
        )


def trajectory_metrics(
    trajectory: BatchTrajectory, task: CueTask, task_index: int, retention_fraction: float
) -> dict[str, float]:
    population = trajectory.populations[:, task_index]
    target = population @ task.data_target
    joint = population @ task.joint_target
    competitor = population @ task.competitor
    manifold = population @ task.manifold
    peak_index = int(np.argmax(target))
    retention_start = (1.0 - retention_fraction) * trajectory.times[-1]
    retained = trajectory.times >= retention_start
    hold_duration = trajectory.times[retained][-1] - trajectory.times[retained][0]
    hold_mean = float(
        np.trapezoid(target[retained], trajectory.times[retained]) / hold_duration
    )
    average = float(np.trapezoid(target, trajectory.times) / trajectory.times[-1])
    return {
        "initial_target_fidelity": float(target[0]),
        "peak_target_fidelity": float(target[peak_index]),
        "peak_time": float(trajectory.times[peak_index]),
        "final_target_fidelity": float(target[-1]),
        "hold_mean_target_fidelity": hold_mean,
        "time_average_target_fidelity": average,
        "retrieval_gain": float(target[-1] - target[0]),
        "final_joint_target_fidelity": float(joint[-1]),
        "final_competing_fidelity": float(competitor[-1]),
        "final_memory_manifold_population": float(manifold[-1]),
        "maximum_probability_error": float(
            np.max(np.abs(population.sum(axis=1) - 1.0))
        ),
        "minimum_population": float(population.min()),
    }
