"""Adam optimizer with a positive but genuinely unbounded temperature."""

from __future__ import annotations

from collections.abc import Iterable
from time import perf_counter

import numpy as np
from scipy.special import expit

from generic_two_memory_scaling.model import OptimizedControl, RobustControlOptimizer


T_MIN = 1.0e-6
T_REFERENCE_SCALE = 1.5


def softplus(value: np.ndarray) -> np.ndarray:
    return np.logaddexp(0.0, np.asarray(value, dtype=float))


def inverse_softplus(value: np.ndarray) -> np.ndarray:
    value = np.asarray(value, dtype=float)
    if np.any(value <= 0.0):
        raise ValueError("inverse softplus requires positive values")
    return value + np.log(-np.expm1(-value))


class UnboundedTemperatureOptimizer(RobustControlOptimizer):
    """Optimize T=T_min+scale*softplus(z), with bounded K only.

    The reference scale appears in the smoothness normalization and coordinate
    conditioning. It is not a bound: z is never projected or clipped.
    """

    def _regularization(self, knots: np.ndarray) -> tuple[float, np.ndarray]:
        k_lower, k_upper = self.settings.k_bounds
        scales = np.asarray([T_REFERENCE_SCALE, k_upper - k_lower], dtype=float)
        normalized = knots / scales[None, :]
        gradient = np.zeros_like(normalized)
        first = np.diff(normalized, axis=0)
        slope_scale = max(first.size, 1)
        slope_cost = self.settings.slope_penalty * np.sum(first**2) / slope_scale
        coefficient = 2.0 * self.settings.slope_penalty / slope_scale
        gradient[:-1] += coefficient * (normalized[:-1] - normalized[1:])
        gradient[1:] += coefficient * (normalized[1:] - normalized[:-1])
        second = np.diff(normalized, n=2, axis=0)
        curvature_scale = max(second.size, 1)
        curvature_cost = self.settings.curvature_penalty * np.sum(second**2) / curvature_scale
        coefficient = 2.0 * self.settings.curvature_penalty / curvature_scale
        gradient[:-2] += coefficient * second
        gradient[1:-1] -= 2.0 * coefficient * second
        gradient[2:] += coefficient * second
        return float(slope_cost + curvature_cost), gradient / scales[None, :]

    def encode(self, knots: np.ndarray) -> np.ndarray:
        knots = np.asarray(knots, dtype=float)
        k_lower, k_upper = self.settings.k_bounds
        parameters = np.empty_like(knots)
        scaled_temperature = np.maximum(
            (knots[:, 0] - T_MIN) / T_REFERENCE_SCALE,
            np.finfo(float).tiny,
        )
        parameters[:, 0] = inverse_softplus(scaled_temperature)
        parameters[:, 1] = np.clip(
            (knots[:, 1] - k_lower) / (k_upper - k_lower), 0.0, 1.0
        )
        return parameters

    def decode(self, parameters: np.ndarray) -> np.ndarray:
        parameters = np.asarray(parameters, dtype=float)
        k_lower, k_upper = self.settings.k_bounds
        knots = np.empty_like(parameters)
        knots[:, 0] = T_MIN + T_REFERENCE_SCALE * softplus(parameters[:, 0])
        knots[:, 1] = k_lower + (k_upper - k_lower) * parameters[:, 1]
        return knots

    def parameter_gradient(
        self, parameters: np.ndarray, physical_gradient: np.ndarray
    ) -> np.ndarray:
        k_lower, k_upper = self.settings.k_bounds
        result = np.empty_like(physical_gradient)
        result[:, 0] = (
            physical_gradient[:, 0]
            * T_REFERENCE_SCALE
            * expit(parameters[:, 0])
        )
        result[:, 1] = physical_gradient[:, 1] * (k_upper - k_lower)
        return result

    def hot_start_knots(self) -> np.ndarray:
        """Explicitly explore temperatures above the old 1.5 Gamma ceiling."""

        x = np.linspace(0.0, 1.0, self.settings.n_knots)
        temperature = 3.0 - 2.55 * x
        coupling = 0.9 + 2.4 * x
        return np.column_stack((temperature, coupling))

    def optimize(
        self, additional_starts: Iterable[np.ndarray] = ()
    ) -> OptimizedControl:
        inherited = [np.asarray(start, dtype=float) for start in additional_starts]
        starts = [self.retrieval_freeze_knots(), self.hot_start_knots()]
        if inherited:
            starts.append(inherited[-1])

        baseline = self.baseline_knots()
        baseline_objective = self.objective_and_gradient(baseline)[0]
        start_objectives = [baseline_objective]
        best_knots = baseline.copy()
        best_objective = baseline_objective
        evaluations = 1
        total_iterations = 0
        started = perf_counter()

        for start_index, start in enumerate(starts):
            parameters = self.encode(start)
            first_moment = np.zeros_like(parameters)
            second_moment = np.zeros_like(parameters)
            start_objective = self.objective_and_gradient(start)[0]
            start_objectives.append(start_objective)
            evaluations += 1
            if start_objective > best_objective:
                best_objective = start_objective
                best_knots = start.copy()

            for iteration in range(1, self.settings.max_iterations + 1):
                total_iterations += 1
                knots = self.decode(parameters)
                objective, gradient, _, _ = self.objective_and_gradient(knots)
                evaluations += 1
                if objective > best_objective:
                    best_objective = objective
                    best_knots = knots.copy()
                transformed = self.parameter_gradient(parameters, gradient)
                first_moment = 0.9 * first_moment + 0.1 * transformed
                second_moment = 0.999 * second_moment + 0.001 * transformed**2
                corrected_first = first_moment / (1.0 - 0.9**iteration)
                corrected_second = second_moment / (1.0 - 0.999**iteration)
                learning_rate = 0.055 * 0.97 ** (iteration - 1)
                parameters += (
                    learning_rate
                    * corrected_first
                    / (np.sqrt(corrected_second) + 1.0e-8)
                )
                parameters[:, 1] = np.clip(parameters[:, 1], 0.0, 1.0)

            final_knots = self.decode(parameters)
            final_objective = self.objective_and_gradient(final_knots)[0]
            evaluations += 1
            if final_objective > best_objective:
                best_objective = final_objective
                best_knots = final_knots.copy()
            print(
                f"  start {start_index + 1}/{len(starts)}: "
                f"objective={final_objective:.6f}",
                flush=True,
            )

        objective, _, fidelity, regularization = self.objective_and_gradient(best_knots)
        evaluations += 1
        print(
            f"  unbounded-temperature Adam: starts={len(starts)} "
            f"iterations={total_iterations} evaluations={evaluations} "
            f"elapsed={perf_counter() - started:.1f}s",
            flush=True,
        )
        return OptimizedControl(
            knots=best_knots,
            objective=objective,
            fidelity_objective=fidelity,
            regularization=regularization,
            success=True,
            message=(
                "multi-start Adam completed with softplus-positive unbounded "
                "temperature and projected K"
            ),
            iterations=total_iterations,
            evaluations=evaluations,
            start_objectives=tuple(float(value) for value in start_objectives),
        )

