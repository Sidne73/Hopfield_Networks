"""Reproducible physical random density matrices for the control rerun."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray


ComplexArray = NDArray[np.complex128]
RealArray = NDArray[np.float64]


@dataclass(frozen=True)
class RandomNoiseRealization:
    """One pair of corresponding random noise matrices."""

    realization: int
    seed_16: int
    seed_32: int
    rho_16: ComplexArray
    rho_32: ComplexArray


def wishart_density_matrix(dimension: int, seed: int) -> ComplexArray:
    """Draw a full-rank Hilbert--Schmidt random density matrix.

    If ``A`` is a square complex Ginibre matrix, ``A A^dagger / Tr(A A^dagger)``
    is Hermitian, positive semidefinite, and trace one.  The distribution is
    unitarily invariant, so drawing it in the joint stabilizer basis does not
    privilege that basis.
    """

    if dimension < 1:
        raise ValueError("dimension must be positive")
    rng = np.random.default_rng(seed)
    ginibre = (
        rng.standard_normal((dimension, dimension))
        + 1.0j * rng.standard_normal((dimension, dimension))
    ) / np.sqrt(2.0)
    unnormalized = ginibre @ ginibre.conj().T
    density = unnormalized / np.trace(unnormalized)
    return np.asarray(0.5 * (density + density.conj().T), dtype=np.complex128)


def generate_realizations(
    seeds_16: tuple[int, ...], seeds_32: tuple[int, ...]
) -> tuple[RandomNoiseRealization, ...]:
    """Generate paired 16- and 32-dimensional random density matrices."""

    if len(seeds_16) != len(seeds_32):
        raise ValueError("the 16- and 32-dimensional seed lists must have equal length")
    return tuple(
        RandomNoiseRealization(
            realization=index,
            seed_16=seed_16,
            seed_32=seed_32,
            rho_16=wishart_density_matrix(16, seed_16),
            rho_32=wishart_density_matrix(32, seed_32),
        )
        for index, (seed_16, seed_32) in enumerate(
            zip(seeds_16, seeds_32), start=1
        )
    )


def density_diagnostics(density: ComplexArray) -> dict[str, float]:
    """Return numerical checks and basic mixedness diagnostics."""

    eigenvalues = np.linalg.eigvalsh(density)
    return {
        "trace_real": float(np.trace(density).real),
        "trace_imag_abs": float(abs(np.trace(density).imag)),
        "hermiticity_error": float(np.max(np.abs(density - density.conj().T))),
        "minimum_eigenvalue": float(eigenvalues.min()),
        "maximum_eigenvalue": float(eigenvalues.max()),
        "purity": float(np.trace(density @ density).real),
        "maximum_off_diagonal_abs": float(
            np.max(np.abs(density - np.diag(np.diag(density))))
        ),
    }


def stabilizer_population(density: ComplexArray) -> RealArray:
    """Return the joint-stabilizer-basis diagonal used by population dynamics."""

    diagonal = np.real(np.diag(density)).astype(float)
    diagonal[np.abs(diagonal) < 1.0e-15] = 0.0
    if np.any(diagonal < 0.0):
        raise ValueError("density matrix has a negative diagonal population")
    return diagonal / diagonal.sum()


def noise_population_for_model(
    model_key: str, realization: RandomNoiseRealization
) -> RealArray:
    """Map a random matrix to the noise support of one of the four models."""

    if model_key == "no_ancilla":
        return stabilizer_population(realization.rho_16)
    if model_key == "fully_protected_ancilla":
        population = np.zeros(32, dtype=float)
        # Basis bit 4 is the Z5 tag.  Indices 0--15 have the correct +1 tag.
        population[:16] = stabilizer_population(realization.rho_16)
        return population
    if model_key in {"protected_noisy_ancilla", "unprotected_noisy_ancilla"}:
        return stabilizer_population(realization.rho_32)
    raise KeyError(f"unknown model {model_key!r}")
