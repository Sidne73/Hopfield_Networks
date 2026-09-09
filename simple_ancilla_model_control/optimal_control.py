"""Smooth optimal control for the exact simple-ancilla population model.

The parent ``simple_ancilla_model`` is diagonal in a joint stabilizer basis.
Energy-resolved Pauli Davies jumps therefore reduce its Lindblad equation to a
small continuous-time Markov equation.  This module makes temperature T=1/beta,
the cat-stabilizer strength K, and (when present) the tag coupling g continuous
piecewise-linear functions of time.

Optimization uses a probability-preserving forward Euler discretization and an
analytic discrete-adjoint gradient.  Reported trajectories are recomputed with
SciPy's high-accuracy DOP853 integrator, independently of that discretization.
"""

from __future__ import annotations

from dataclasses import dataclass
from itertools import product
from pathlib import Path
import sys
from typing import Iterable

import numpy as np
from numpy.typing import NDArray
from scipy.integrate import solve_ivp
from scipy.optimize import OptimizeResult, minimize
from scipy.special import expit


PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from simple_ancilla_model.model import (  # noqa: E402
    MODEL_SPECS,
    ModelSpec,
    anticommutes,
    bath_paulis,
    endpoint_populations,
    single_site_pauli,
    state_bits,
)


RealArray = NDArray[np.float64]


@dataclass(frozen=True)
class ControlSettings:
    """Physical bounds and numerical objective in units with J=Gamma=1."""

    total_time: float = 16.0
    n_knots: int = 9
    n_steps: int = 480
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
    max_iterations: int = 110
    optimizer_tolerance: float = 2.0e-8

    def __post_init__(self) -> None:
        if self.total_time <= 0.0:
            raise ValueError("total_time must be positive")
        if self.n_knots < 3:
            raise ValueError("n_knots must be at least three")
        if self.n_steps < self.n_knots or self.n_steps % (self.n_knots - 1):
            raise ValueError("n_steps must be divisible by n_knots - 1")
        if not 0.0 < self.retention_fraction <= 1.0:
            raise ValueError("retention_fraction must lie in (0, 1]")
        fidelity_weight = (
            self.terminal_weight + self.retention_weight + self.trajectory_weight
        )
        if not np.isclose(fidelity_weight, 1.0):
            raise ValueError("fidelity objective weights must sum to one")


@dataclass(frozen=True)
class Trajectory:
    times: RealArray
    fidelities: RealArray
    controls: RealArray
    populations: RealArray


@dataclass(frozen=True)
class OptimizedControl:
    knots: RealArray
    objective: float
    fidelity_objective: float
    regularization: float
    optimizer_success: bool
    optimizer_message: str
    iterations: int
    evaluations: int
    initial_objectives: tuple[float, ...]


def _control_names(spec: ModelSpec) -> tuple[str, ...]:
    return ("T", "K") if spec.n_qubits == 4 else ("T", "K", "g")


def _control_bounds(spec: ModelSpec, settings: ControlSettings) -> tuple[tuple[float, float], ...]:
    bounds = (settings.temperature_bounds, settings.k_bounds)
    if spec.n_qubits == 5:
        bounds += (settings.g_bounds,)
    return bounds


def _linear_interpolation_basis(times: RealArray, knot_times: RealArray) -> RealArray:
    """Matrix mapping knot values to continuous piecewise-linear samples."""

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


class ControlProblem:
    """Precomputed transition graph for one of the four ancilla variants."""

    def __init__(
        self,
        model_key: str,
        settings: ControlSettings = ControlSettings(),
        *,
        noise_population: RealArray | None = None,
    ):
        if model_key not in MODEL_SPECS:
            raise KeyError(f"unknown model {model_key!r}")
        self.model_key = model_key
        self.spec = MODEL_SPECS[model_key]
        self.settings = settings
        self.control_names = _control_names(self.spec)
        self.bounds = _control_bounds(self.spec, settings)
        self.knot_times = np.linspace(0.0, settings.total_time, settings.n_knots)
        self.dt = settings.total_time / settings.n_steps
        midpoint_times = (np.arange(settings.n_steps, dtype=float) + 0.5) * self.dt
        self.interpolation_basis = _linear_interpolation_basis(
            midpoint_times, self.knot_times
        )
        self.objective_weights = self._objective_weights()

        dimension = 2 ** self.spec.n_qubits
        signs = np.empty((dimension, len(self.spec.basis_operators)), dtype=float)
        for index in range(dimension):
            signs[index] = 1.0 - 2.0 * np.asarray(
                state_bits(index, len(self.spec.basis_operators)), dtype=float
            )

        initial_indices: list[int] = []
        final_indices: list[int] = []
        for pauli in bath_paulis(self.spec):
            mask = 0
            for bit, basis_operator in enumerate(self.spec.basis_operators):
                if anticommutes(pauli, basis_operator):
                    mask |= 1 << bit
            if mask:
                for initial in range(dimension):
                    initial_indices.append(initial)
                    final_indices.append(initial ^ mask)
        self.initial_indices = np.asarray(initial_indices, dtype=np.intp)
        self.final_indices = np.asarray(final_indices, dtype=np.intp)

        initial_signs = signs[self.initial_indices]
        final_signs = signs[self.final_indices]
        # E=-J(s_1+s_2)-K s_3[-g s_4], with fixed J=1.
        self.delta_constant = -(
            final_signs[:, 0] + final_signs[:, 1]
        ) + (initial_signs[:, 0] + initial_signs[:, 1])
        self.delta_k = -final_signs[:, 2] + initial_signs[:, 2]
        if self.spec.n_qubits == 5:
            self.delta_g = -final_signs[:, 3] + initial_signs[:, 3]
        else:
            self.delta_g = np.zeros_like(self.delta_k)

        self.target_population, default_noise_population = endpoint_populations(self.spec)
        if noise_population is None:
            self.noise_population = default_noise_population
        else:
            candidate = np.asarray(noise_population, dtype=float)
            if candidate.shape != (dimension,):
                raise ValueError(
                    f"noise_population must have shape {(dimension,)}, "
                    f"not {candidate.shape}"
                )
            if not np.all(np.isfinite(candidate)):
                raise ValueError("noise_population must contain only finite values")
            if np.any(candidate < 0.0):
                raise ValueError("noise_population must be nonnegative")
            if not np.isclose(candidate.sum(), 1.0, rtol=0.0, atol=1.0e-12):
                raise ValueError("noise_population must sum to one")
            self.noise_population = candidate.copy()
        self.target_vector = np.zeros(dimension, dtype=float)
        self.target_vector[self.spec.target_index] = 1.0
        self.dimension = dimension

    def _objective_weights(self) -> RealArray:
        settings = self.settings
        weights = np.zeros(settings.n_steps + 1, dtype=float)
        weights[1:] += settings.trajectory_weight / settings.n_steps
        retention_start = int(np.ceil((1.0 - settings.retention_fraction) * settings.n_steps))
        retention_indices = np.arange(retention_start, settings.n_steps + 1)
        weights[retention_indices] += settings.retention_weight / retention_indices.size
        weights[-1] += settings.terminal_weight
        return weights

    def initial_population(self, eta: float) -> RealArray:
        if not 0.0 <= eta <= 1.0:
            raise ValueError("eta must lie in [0, 1]")
        return (1.0 - eta) * self.target_population + eta * self.noise_population

    def baseline_knots(self) -> RealArray:
        settings = self.settings
        values = [settings.baseline_temperature, settings.baseline_k]
        if self.spec.n_qubits == 5:
            values.append(settings.baseline_g)
        return np.tile(np.asarray(values, dtype=float), (settings.n_knots, 1))

    def retrieval_freeze_knots(self, eta: float) -> RealArray:
        """A deterministic warm start: retrieve first, raise barriers later."""

        x = self.knot_times / self.settings.total_time
        switch = 1.0 / (1.0 + np.exp(-10.0 * (x - 0.42)))
        hot_temperature = 0.55 + 0.55 * eta
        temperature = hot_temperature + (0.17 - hot_temperature) * switch
        k_values = 0.70 + (3.60 - 0.70) * switch
        columns = [temperature, k_values]
        if self.spec.n_qubits == 5:
            # A modest tag penalty permits early correction; a large final
            # penalty suppresses subsequent label transfer.
            g_values = 0.65 + (3.70 - 0.65) * switch
            columns.append(g_values)
        return np.column_stack(columns)

    def controls_from_knots(self, knots: RealArray) -> RealArray:
        self._validate_knots(knots)
        return self.interpolation_basis @ knots

    def _validate_knots(self, knots: RealArray) -> None:
        expected = (self.settings.n_knots, len(self.control_names))
        if np.asarray(knots).shape != expected:
            raise ValueError(f"knots must have shape {expected}")

    def rates_and_derivatives(self, controls: RealArray) -> tuple[RealArray, RealArray]:
        """Return rates and derivatives with respect to active controls."""

        controls = np.asarray(controls, dtype=float)
        temperatures = controls[:, 0, np.newaxis]
        k_values = controls[:, 1, np.newaxis]
        delta = self.delta_constant[np.newaxis, :] + k_values * self.delta_k[np.newaxis, :]
        if self.spec.n_qubits == 5:
            delta = delta + controls[:, 2, np.newaxis] * self.delta_g[np.newaxis, :]
        rates = expit(-delta / temperatures)
        logistic_slope = rates * (1.0 - rates)

        derivatives = np.empty(
            (controls.shape[0], self.initial_indices.size, len(self.control_names)),
            dtype=float,
        )
        derivatives[:, :, 0] = logistic_slope * delta / temperatures**2
        derivatives[:, :, 1] = -logistic_slope * self.delta_k[np.newaxis, :] / temperatures
        if self.spec.n_qubits == 5:
            derivatives[:, :, 2] = -logistic_slope * self.delta_g[np.newaxis, :] / temperatures
        return rates, derivatives

    def _regularization(self, knots: RealArray) -> tuple[float, RealArray]:
        spans = np.asarray([upper - lower for lower, upper in self.bounds], dtype=float)
        normalized = knots / spans[np.newaxis, :]
        gradient_normalized = np.zeros_like(normalized)

        first = np.diff(normalized, axis=0)
        first_scale = max(first.size, 1)
        slope_cost = self.settings.slope_penalty * np.sum(first**2) / first_scale
        coefficient = 2.0 * self.settings.slope_penalty / first_scale
        gradient_normalized[:-1] += coefficient * (normalized[:-1] - normalized[1:])
        gradient_normalized[1:] += coefficient * (normalized[1:] - normalized[:-1])

        second = np.diff(normalized, n=2, axis=0)
        second_scale = max(second.size, 1)
        curvature_cost = (
            self.settings.curvature_penalty * np.sum(second**2) / second_scale
        )
        coefficient = 2.0 * self.settings.curvature_penalty / second_scale
        gradient_normalized[:-2] += coefficient * second
        gradient_normalized[1:-1] -= 2.0 * coefficient * second
        gradient_normalized[2:] += coefficient * second
        return float(slope_cost + curvature_cost), gradient_normalized / spans[np.newaxis, :]

    def objective_and_gradient(
        self, knots: RealArray, eta: float
    ) -> tuple[float, RealArray, float, float]:
        """Return regularized objective and its exact discrete-adjoint gradient."""

        knots = np.asarray(knots, dtype=float)
        self._validate_knots(knots)
        controls = self.controls_from_knots(knots)
        rates, rate_derivatives = self.rates_and_derivatives(controls)
        states = np.empty((self.settings.n_steps + 1, self.dimension), dtype=float)
        states[0] = self.initial_population(eta)

        for step in range(self.settings.n_steps):
            flows = rates[step] * states[step, self.initial_indices]
            derivative = np.bincount(
                self.final_indices, weights=flows, minlength=self.dimension
            ) - np.bincount(
                self.initial_indices, weights=flows, minlength=self.dimension
            )
            states[step + 1] = states[step] + self.dt * derivative

        fidelities = states[:, self.spec.target_index]
        fidelity_objective = float(self.objective_weights @ fidelities)

        fine_gradient = np.zeros((self.settings.n_steps, len(self.control_names)), dtype=float)
        costate = self.objective_weights[-1] * self.target_vector
        for step in range(self.settings.n_steps - 1, -1, -1):
            costate_difference = (
                costate[self.final_indices] - costate[self.initial_indices]
            )
            weighted_difference = (
                states[step, self.initial_indices] * costate_difference
            )
            fine_gradient[step] = self.dt * np.sum(
                rate_derivatives[step] * weighted_difference[:, np.newaxis], axis=0
            )
            adjoint_flow = rates[step] * costate_difference
            costate = costate + self.dt * np.bincount(
                self.initial_indices, weights=adjoint_flow, minlength=self.dimension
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

    def _minimize_start(self, start: RealArray, eta: float) -> OptimizeResult:
        flat_bounds = [bound for _ in range(self.settings.n_knots) for bound in self.bounds]

        def loss_and_gradient(flat_values: RealArray) -> tuple[float, RealArray]:
            knots = flat_values.reshape(self.settings.n_knots, len(self.control_names))
            objective, gradient, _, _ = self.objective_and_gradient(knots, eta)
            return -objective, -gradient.ravel()

        return minimize(
            loss_and_gradient,
            np.asarray(start, dtype=float).ravel(),
            method="L-BFGS-B",
            jac=True,
            bounds=flat_bounds,
            options={
                "maxiter": self.settings.max_iterations,
                "ftol": self.settings.optimizer_tolerance,
                "gtol": 1.0e-6,
                "maxls": 30,
            },
        )

    def optimize(
        self,
        eta: float,
        additional_starts: Iterable[RealArray] = (),
    ) -> OptimizedControl:
        """Run deterministic multistart L-BFGS-B and retain the best schedule."""

        starts = [self.baseline_knots(), self.retrieval_freeze_knots(eta)]
        starts.extend(np.asarray(start, dtype=float) for start in additional_starts)
        start_objectives = tuple(
            self.objective_and_gradient(start, eta)[0] for start in starts
        )
        results = [self._minimize_start(start, eta) for start in starts]
        best = min(results, key=lambda result: float(result.fun))
        knots = np.asarray(best.x, dtype=float).reshape(
            self.settings.n_knots, len(self.control_names)
        )
        objective, _, fidelity_objective, regularization = self.objective_and_gradient(
            knots, eta
        )
        return OptimizedControl(
            knots=knots,
            objective=objective,
            fidelity_objective=fidelity_objective,
            regularization=regularization,
            optimizer_success=bool(best.success),
            optimizer_message=str(best.message),
            iterations=int(best.nit),
            evaluations=int(best.nfev),
            initial_objectives=start_objectives,
        )

    def _rates_at_control(self, control: RealArray) -> RealArray:
        return self.rates_and_derivatives(np.asarray(control, dtype=float)[np.newaxis, :])[0][0]

    def simulate(
        self,
        knots: RealArray,
        eta: float,
        n_times: int = 321,
        *,
        rtol: float = 2.0e-10,
        atol: float = 2.0e-12,
    ) -> Trajectory:
        """Integrate the continuous controlled master equation accurately."""

        knots = np.asarray(knots, dtype=float)
        self._validate_knots(knots)
        times = np.linspace(0.0, self.settings.total_time, n_times)

        def control_at(time: float) -> RealArray:
            return np.asarray(
                [
                    np.interp(time, self.knot_times, knots[:, channel])
                    for channel in range(knots.shape[1])
                ],
                dtype=float,
            )

        def right_hand_side(time: float, population: RealArray) -> RealArray:
            rates = self._rates_at_control(control_at(time))
            flows = rates * population[self.initial_indices]
            return np.bincount(
                self.final_indices, weights=flows, minlength=self.dimension
            ) - np.bincount(
                self.initial_indices, weights=flows, minlength=self.dimension
            )

        solution = solve_ivp(
            right_hand_side,
            (0.0, self.settings.total_time),
            self.initial_population(eta),
            method="DOP853",
            t_eval=times,
            rtol=rtol,
            atol=atol,
        )
        if not solution.success:
            raise RuntimeError(f"controlled integration failed: {solution.message}")
        populations = np.asarray(solution.y.T, dtype=float)
        controls = np.column_stack(
            [np.interp(times, self.knot_times, knots[:, channel]) for channel in range(knots.shape[1])]
        )
        return Trajectory(
            times=times,
            fidelities=np.clip(populations[:, self.spec.target_index], 0.0, 1.0),
            controls=controls,
            populations=populations,
        )


def trajectory_metrics(trajectory: Trajectory, retention_fraction: float) -> dict[str, float]:
    """Return the peak, terminal, retained-window, and integration diagnostics."""

    peak_index = int(np.argmax(trajectory.fidelities))
    retention_start = (1.0 - retention_fraction) * trajectory.times[-1]
    retain = trajectory.times >= retention_start
    hold_duration = trajectory.times[retain][-1] - trajectory.times[retain][0]
    if hold_duration > 0.0:
        hold_mean = float(
            np.trapezoid(trajectory.fidelities[retain], trajectory.times[retain])
            / hold_duration
        )
    else:
        hold_mean = float(trajectory.fidelities[-1])
    total_average = float(
        np.trapezoid(trajectory.fidelities, trajectory.times) / trajectory.times[-1]
    )
    probability_error = float(np.max(np.abs(trajectory.populations.sum(axis=1) - 1.0)))
    return {
        "initial_fidelity": float(trajectory.fidelities[0]),
        "peak_fidelity": float(trajectory.fidelities[peak_index]),
        "peak_time": float(trajectory.times[peak_index]),
        "final_fidelity": float(trajectory.fidelities[-1]),
        "hold_mean_fidelity": hold_mean,
        "time_average_fidelity": total_average,
        "maximum_probability_error": probability_error,
        "minimum_population": float(trajectory.populations.min()),
    }
