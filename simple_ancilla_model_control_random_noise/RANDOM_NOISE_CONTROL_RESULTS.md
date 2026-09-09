# Simple ancilla optimal control with random-matrix noise

## Summary

The four original one-ancilla control experiments were rerun three times after replacing each maximally mixed noise endpoint by a reproducible random physical density matrix. The target state, values of $\eta$, Hamiltonians, bath, control bounds, objective, and integration horizon are unchanged.

![Final-fidelity summary](figures/final_fidelity_summary.png)

All 48 optimizations converged: yes. The largest optimized-final spread across the three matrices was 0.0296 for Protected ancilla (initially noisy) at $\eta=1.00$. The mean absolute change of the random-matrix mean from the earlier identity-noise result was 0.0037. Total optimization and validation time was 145.2 seconds.

## Random density matrices

For each realization $r$, a complex Ginibre matrix $A_r$ was sampled and converted to a Hilbert--Schmidt random density matrix

$$
\rho_{r,d}=\frac{A_rA_r^\dagger}{\operatorname{Tr}(A_rA_r^\dagger)},\qquad d\in\{16,32\}.
$$

This produces a Hermitian, positive-semidefinite, trace-one matrix with genuine off-diagonal coherences. It is not a randomly rescaled identity. The three 16-dimensional matrices use seeds 20260801--20260803 and the three 32-dimensional matrices use seeds 20261801--20261803. The matrices are saved in `results/random_density_matrices.npz`.

The same 16-dimensional realization is used for the no-ancilla model and, embedded in the correct-$Z_5$ sector, for the fully protected tag. The same 32-dimensional realization is shared by the protected-noisy and unprotected-noisy models. This pairing makes comparisons between bath protections use identical initial noise.

![Random noise populations](figures/random_noise_populations.png)

Across all six matrices, the smallest eigenvalue was 5.42e-06 and the largest Hermiticity error was 0.00e+00. Their purities and other checks are listed in `results/noise_diagnostics.csv`.

## Initial and target states

For each matrix and each noise weight, the initial state remains

$$
\rho_{\eta,r}(0)=(1-\eta)|G_0\rangle\langle G_0|+\eta\rho_{r,d},
$$

with $\eta\in\{0.25,0.50,0.75,1.00\}$. The target is the same joint-$+1$ stabilizer state $|G_0\rangle$ and $F(t)=\langle G_0|\rho(t)|G_0\rangle$.

Unlike the identity, each random matrix generally assigns different initial populations to the target and its degenerate ground-state partner. Those values are recorded in `results/metrics.csv` as `noise_target_population` and `noise_competing_ground_population`.

## Why the population solver remains exact

The random matrices contain coherences in the joint stabilizer basis, whereas the original identity input did not. Nevertheless, the target populations are closed under the dynamics used here. The Hamiltonian is diagonal in this basis, so its commutator does not change diagonal populations. Each energy-resolved local Pauli jump maps any basis vector to one unique basis vector; consequently $\dot p_i$ depends only on the populations $p_j=\rho_{jj}$, not on off-diagonal elements. The optimized fidelity can therefore be obtained exactly from the stabilizer-basis diagonal of each full random matrix without discarding a feedback from coherences into $F(t)$.

## Control procedure

The four- and five-qubit Hamiltonians are unchanged:

$$
H_4(t)=-(Z_1Z_2+Z_3Z_4)-K(t)X_1X_2X_3X_4,
$$

$$
H_5(t)=H_4(t)-g(t)Z_1Z_3Z_5.
$$

The controls have 9 linearly interpolated knots over $t_f=16/\Gamma$, with $T\in[0.15,1.50]$, $K\in[0.25,4.00]$, and $g\in[0.25,4.00]$. The same slope and curvature penalties, bounded L-BFGS-B optimizer, 480-step discrete adjoint, and high-accuracy DOP853 validation as the original study are used.

The constant reference remains $T=0.5$, $K=1$, and $g=1$ when present.

## Results

Each R1--R3 column below is an independent random density matrix. The final column reproduces the earlier identity-noise result for direct comparison.

### No ancilla

| $\eta$ | Initial $F$, mean $\pm$ SD | Constant final, mean | R1 optimized | R2 optimized | R3 optimized | Random mean $\pm$ SD | Identity-noise optimized |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 0.25 | 0.7634 $\pm$ 0.0020 | 0.5517 | 0.8730 | 0.8716 | 0.8803 | 0.8750 $\pm$ 0.0046 | 0.8750 |
| 0.50 | 0.5268 $\pm$ 0.0040 | 0.5255 | 0.7461 | 0.7433 | 0.7606 | 0.7500 $\pm$ 0.0093 | 0.7500 |
| 0.75 | 0.2901 $\pm$ 0.0060 | 0.4993 | 0.6191 | 0.6150 | 0.6409 | 0.6250 $\pm$ 0.0139 | 0.6250 |
| 1.00 | 0.0535 $\pm$ 0.0080 | 0.4730 | 0.4986 | 0.4988 | 0.5213 | 0.5062 $\pm$ 0.0130 | 0.5000 |

![No ancilla fidelity](figures/fidelity_no_ancilla.png)

![No ancilla controls](figures/controls_no_ancilla.png)

### Fully protected ancilla (always right)

| $\eta$ | Initial $F$, mean $\pm$ SD | Constant final, mean | R1 optimized | R2 optimized | R3 optimized | Random mean $\pm$ SD | Identity-noise optimized |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 0.25 | 0.7634 $\pm$ 0.0020 | 0.9300 | 1.0000 | 1.0000 | 1.0000 | 1.0000 $\pm$ 0.0000 | 1.0000 |
| 0.50 | 0.5268 $\pm$ 0.0040 | 0.9300 | 1.0000 | 1.0000 | 1.0000 | 1.0000 $\pm$ 0.0000 | 1.0000 |
| 0.75 | 0.2901 $\pm$ 0.0060 | 0.9300 | 1.0000 | 1.0000 | 1.0000 | 1.0000 $\pm$ 0.0000 | 1.0000 |
| 1.00 | 0.0535 $\pm$ 0.0080 | 0.9300 | 1.0000 | 1.0000 | 1.0000 | 1.0000 $\pm$ 0.0000 | 1.0000 |

![Fully protected ancilla (always right) fidelity](figures/fidelity_fully_protected_ancilla.png)

![Fully protected ancilla (always right) controls](figures/controls_fully_protected_ancilla.png)

### Protected ancilla (initially noisy)

| $\eta$ | Initial $F$, mean $\pm$ SD | Constant final, mean | R1 optimized | R2 optimized | R3 optimized | Random mean $\pm$ SD | Identity-noise optimized |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 0.25 | 0.7579 $\pm$ 0.0017 | 0.8161 | 0.8800 | 0.8801 | 0.8727 | 0.8776 $\pm$ 0.0043 | 0.8750 |
| 0.50 | 0.5157 $\pm$ 0.0035 | 0.7023 | 0.7601 | 0.7601 | 0.7453 | 0.7552 $\pm$ 0.0085 | 0.7500 |
| 0.75 | 0.2736 $\pm$ 0.0052 | 0.5885 | 0.6401 | 0.6402 | 0.6180 | 0.6328 $\pm$ 0.0128 | 0.6250 |
| 1.00 | 0.0314 $\pm$ 0.0069 | 0.4746 | 0.5202 | 0.5203 | 0.4906 | 0.5104 $\pm$ 0.0171 | 0.5000 |

![Protected ancilla (initially noisy) fidelity](figures/fidelity_protected_noisy_ancilla.png)

![Protected ancilla (initially noisy) controls](figures/controls_protected_noisy_ancilla.png)

### Unprotected ancilla (initially noisy and bath-coupled)

| $\eta$ | Initial $F$, mean $\pm$ SD | Constant final, mean | R1 optimized | R2 optimized | R3 optimized | Random mean $\pm$ SD | Identity-noise optimized |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 0.25 | 0.7579 $\pm$ 0.0017 | 0.6520 | 0.8801 | 0.8778 | 0.8751 | 0.8777 $\pm$ 0.0025 | 0.8750 |
| 0.50 | 0.5157 $\pm$ 0.0035 | 0.5904 | 0.7603 | 0.7555 | 0.7503 | 0.7554 $\pm$ 0.0050 | 0.7500 |
| 0.75 | 0.2736 $\pm$ 0.0052 | 0.5288 | 0.6404 | 0.6333 | 0.6255 | 0.6331 $\pm$ 0.0074 | 0.6250 |
| 1.00 | 0.0314 $\pm$ 0.0069 | 0.4672 | 0.5205 | 0.5111 | 0.5007 | 0.5108 $\pm$ 0.0099 | 0.5000 |

![Unprotected ancilla (initially noisy and bath-coupled) fidelity](figures/fidelity_unprotected_noisy_ancilla.png)

![Unprotected ancilla (initially noisy and bath-coupled) controls](figures/controls_unprotected_noisy_ancilla.png)

## Interpretation

Random density matrices remove the exact equality between the two degenerate ground-sector populations in the noise endpoint. Therefore the three realizations need not converge to precisely the previous identity-noise values, particularly at large $\eta$. The realization spread measures sensitivity to that randomly sampled population imbalance.

These runs still describe a target mixed with global random-state noise. They do not turn the preparation into a local corrupted memory cue: a cue-based retrieval study would instead apply specified local errors to $|G_0\rangle$.

## Numerical checks and reproduction

High-accuracy validation conserved total probability to 8.88e-16; the smallest numerical population was -2.48e-10.

- `random_noise.py`: Wishart sampling, physicality diagnostics, and model-support mapping.
- `run_random_noise_study.py`: all 48 optimizations, plots, data, and this report.
- `results/random_density_matrices.npz`: the six full complex density matrices.
- `results/noise_populations.csv`: their joint-stabilizer-basis diagonals.
- `results/noise_diagnostics.csv`: trace, positivity, purity, and coherence checks.
- `results/metrics.csv`: realization-level fidelity and optimizer results.
- `results/trajectories.csv`: constant and optimized fidelity trajectories.
- `results/control_schedules.csv`: optimized $T(t)$, $K(t)$, and $g(t)$ schedules.
- Run `python -m simple_ancilla_model_control_random_noise.run_random_noise_study` from the repository root.
