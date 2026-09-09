# Ultralow-temperature no-ancilla two-memory scaling

## Executive summary

This rerun keeps the arbitrary-pattern two-memory Hamiltonian, cue ensembles, robust objective, optimization budget, two separation families, and independent DOP853 validation of the preceding scaling study. The only physical control change is

$$
10^{-6}\leq T(t)/\Gamma\leq1.50,
$$

and only the memory-blind no-ancilla model is simulated.

The study contains 5 optimized schedules and 520 validated memory/cue/protocol cases. Runtime: 67.1 s.

For $q=0.20$, optimized low-separation fidelity changes from 0.5000 at $N=4$ to 0.7800 at $N=12$; balanced-separation fidelity changes from 0.6799 to 0.8909.

![Temperature-bound comparison](figures/poster_temperature_bound_comparison.png)

## Model held fixed

For two bipolar patterns $\boldsymbol\xi^0,\boldsymbol\xi^1$,

$$
J_{ij}=\frac{J_0}{N}\left(\xi_i^0\xi_j^0+\xi_i^1\xi_j^1\right),\qquad H(t)=-\sum_{i<j}J_{ij}Z_iZ_j-K(t)X^{\otimes N}.
$$

The local $X$, $Y$, and $Z$ bath channels use

$$
w(\Delta E,T)=\frac{1}{1+\exp(\Delta E/T)}.
$$

At $T/\Gamma=10^{-6}$ this is numerically evaluated as a stable logistic function and approaches downhill-only relaxation, with half-rate transitions at exact degeneracy.

The robust cost is 55% terminal fidelity, 35% last-quarter retention, and 10% whole-trajectory fidelity, minus normalized slope and curvature penalties. One seven-knot schedule is trained jointly over both separations and both cue families for each $N$.

## Poster-ready results

![Four-qubit benchmark](figures/poster_n4_retrieval.png)

![Independent-noise scaling](figures/poster_independent_noise_scaling.png)

![Exact-radius scaling](figures/poster_exact_radius_scaling.png)

![Optimized controls](figures/poster_control_schedules.png)

![Fidelity heat map](figures/poster_fidelity_heatmap.png)

## Numerical audit

Maximum probability-normalization error: $3.442e-15$. Minimum validated population: $-3.716e-118$, a negligible integrator-level undershoot. The largest difference between the discrete-adjoint training fidelity objective and the independently reconstructed DOP853 objective was $1.67\times10^{-4}$.

The full memory-resolved values are stored in `results/metrics.csv`; `results/poster_summary.csv` averages only the two exactly symmetric target labels. The optimized knot controls and dense piecewise-linear schedules are stored separately.

## Reproduction

From the repository root, with the project scientific dependencies available:

```powershell
python -m generic_two_memory_scaling_ultracold_no_ancilla.run_study
```
