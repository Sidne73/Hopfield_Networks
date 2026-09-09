# Redundant-tag ancilla optimal-control study

## Summary

This study repeats the smooth optimal-control experiment with $n_a=1,2,\ldots,5$ redundant tag ancillas. The attempted $n_a=6$ batch crossed the ten-minute wall-clock limit and was stopped.

Adding tags does not improve the optimized target fidelity in any family. Fully protected tags already achieve $F_f=1$ with one tag; protected noisy tags worsen as $F_f=1-\eta+\eta/2^{n_a}$; and unprotected noisy tags remain at $F_f=1-\eta/2$, independent of tag count.

![Runtime scaling](figures/runtime_scaling.png)

All retained optimizations converged: yes. High-accuracy validation conserved probability to 1.67e-15, and the smallest numerical population was -2.66e-08. The smallest realized control temperature was 1.00e-05.

## Multi-ancilla system

With four data qubits and $n_a$ tag ancillas, the controlled Hamiltonian is

$$
H_{4+n_a}(t)=-J(Z_1Z_2+Z_3Z_4)-K(t)X_1X_2X_3X_4-g(t)\sum_{a=1}^{n_a}Z_1Z_3Z_{4+a},
$$

where $J=1$. The reported $g(t)$ is the coupling per tag, so the maximum total tag energy scale grows as $n_ag(t)$. This is the natural resource-scaling question—whether adding identically controlled tags helps—but it is not a fixed-total-coupling comparison.

The three tagged families retain the original preparation and bath rules:

| Family | Initial tag state | Bath-coupled sites |
|---|---|---|
| Fully protected | Every tag fixed in the correct $Z=+1$ state | Data qubits 1--4 |
| Protected noisy | All tags initially maximally mixed | Data qubits 1--4 |
| Unprotected noisy | All tags initially maximally mixed | Data and every tag qubit |

The no-ancilla model is retained as the $n_a=0$ reference. Adding a tag necessarily changes that Hamiltonian into one of the tagged families, so it is not represented as a fourth redundant-tag family.

The noisy initial state remains

$$
\rho_\eta(0)=(1-\eta)|G\rangle\langle G|+\eta\rho_{\mathrm{noise}},\qquad \eta\in\{0.25,0.50,0.75,1.00\}.
$$

For the fully protected family, $\rho_{\mathrm{noise}}$ is maximally mixed on the 16-dimensional data sector with every physical tag correct. In the two noisy families it is maximally mixed on all $2^{4+n_a}$ joint states.

## Lindblad dynamics

Local $X$, $Y$, and $Z$ bath couplings are resolved into the instantaneous energy sectors. A transition with $\Delta E=E_f-E_i$ has rate

$$
W_{i\rightarrow f}(t)=\frac{\Gamma}{1+\exp[\Delta E(t)/T(t)]},\qquad \Gamma=1.
$$

Because every Hamiltonian term is a commuting stabilizer and the inputs are diagonal in the joint basis, the Lindblad equation reduces exactly to $\dot p=Q(t)p$ on $2^{4+n_a}$ populations. Repeated jump masks are aggregated with their exact multiplicities; no mean-field or permutation-symmetry approximation is used.

## Control and numerical procedure

The control objective and smoothness regularization are the same as in `simple_ancilla_model_control`: 55% terminal fidelity, 35% mean fidelity in the last quarter of the trajectory, 10% whole-trajectory mean, plus normalized slope and curvature penalties of 0.020 and 0.010. Nine linearly interpolated knots define each continuous control.

The bounds are

$$
10^{-5}\le T(t)\le1.5,\qquad0.25\le K(t)\le4,\qquad0.25\le g(t)\le4.
$$

Thus $\beta=1/T$ remains finite but may reach $10^5$. Bound-constrained L-BFGS-B uses the analytic discrete-adjoint gradient. The protected families use 480 optimization steps. For the unprotected family the step count is $96(4+n_a)$ so the Euler adjoint remains stable as three bath channels are added per tag. Every reported trajectory is independently recomputed using DOP853 with relative tolerance $2\times10^{-10}$.

One timed batch at fixed $n_a$ contains all three tagged families and all four $\eta$ values (12 optimized and validated cases). A shared 10-minute deadline is checked during the forward, adjoint, and validation dynamics. Partial results from the cutoff batch are discarded, so every retained ancilla count is directly comparable across all cases.

## Runtime cutoff

| Tags $n_a$ | Status | Completed cases | Largest dimension | Wall time |
|---:|---|---:|---:|---:|
| 1 | complete | 12/12 | 32 | 68.30 s (1.14 min) |
| 2 | complete | 12/12 | 64 | 96.90 s (1.62 min) |
| 3 | complete | 12/12 | 128 | 122.43 s (2.04 min) |
| 4 | complete | 12/12 | 256 | 309.84 s (5.16 min) |
| 5 | complete | 12/12 | 512 | 455.44 s (7.59 min) |
| 6 | cutoff_exceeded | 9/12 | 1,024 | 600.00 s (10.00 min) |

## Results

### Fully protected ancillas (always right)

| Tags $n_a$ | Dimension | $F_f(\eta=0.25)$ | $F_f(0.50)$ | $F_f(0.75)$ | $F_f(1.00)$ | Mean $F_f$ |
|---:|---:|---:|---:|---:|---:|---:|
| 1 | 32 | 1.000000 | 1.000000 | 1.000000 | 1.000000 | 1.000000 |
| 2 | 64 | 1.000000 | 1.000000 | 1.000000 | 1.000000 | 1.000000 |
| 3 | 128 | 1.000000 | 1.000000 | 1.000000 | 1.000000 | 1.000000 |
| 4 | 256 | 1.000000 | 1.000000 | 1.000000 | 1.000000 | 1.000000 |
| 5 | 512 | 1.000000 | 1.000000 | 1.000000 | 1.000000 | 1.000000 |

From one tag to 5 tags, the final-fidelity changes at $\eta=(0.25,0.50,0.75,1.00)$ are +0.000000, +0.000000, +0.000000, +0.000000.

![Fully protected ancillas (always right) fidelity by count](figures/fidelity_vs_ancillas_fully_protected_ancilla.png)

![Fully protected ancillas (always right) largest-count trajectories](figures/trajectories_max_ancillas_fully_protected_ancilla.png)

![Fully protected ancillas (always right) largest-count controls](figures/controls_max_ancillas_fully_protected_ancilla.png)

### Protected ancillas (initially noisy)

| Tags $n_a$ | Dimension | $F_f(\eta=0.25)$ | $F_f(0.50)$ | $F_f(0.75)$ | $F_f(1.00)$ | Mean $F_f$ |
|---:|---:|---:|---:|---:|---:|---:|
| 1 | 32 | 0.875000 | 0.750000 | 0.625000 | 0.500000 | 0.687500 |
| 2 | 64 | 0.812500 | 0.625000 | 0.437500 | 0.250000 | 0.531250 |
| 3 | 128 | 0.781250 | 0.562500 | 0.343750 | 0.125000 | 0.453125 |
| 4 | 256 | 0.765625 | 0.531250 | 0.296875 | 0.062500 | 0.414062 |
| 5 | 512 | 0.757812 | 0.515625 | 0.273437 | 0.031250 | 0.394531 |

From one tag to 5 tags, the final-fidelity changes at $\eta=(0.25,0.50,0.75,1.00)$ are -0.117187, -0.234375, -0.351562, -0.468750.

![Protected ancillas (initially noisy) fidelity by count](figures/fidelity_vs_ancillas_protected_noisy_ancilla.png)

![Protected ancillas (initially noisy) largest-count trajectories](figures/trajectories_max_ancillas_protected_noisy_ancilla.png)

![Protected ancillas (initially noisy) largest-count controls](figures/controls_max_ancillas_protected_noisy_ancilla.png)

### Unprotected ancillas (noisy and bath-coupled)

| Tags $n_a$ | Dimension | $F_f(\eta=0.25)$ | $F_f(0.50)$ | $F_f(0.75)$ | $F_f(1.00)$ | Mean $F_f$ |
|---:|---:|---:|---:|---:|---:|---:|
| 1 | 32 | 0.875000 | 0.750000 | 0.625000 | 0.500000 | 0.687500 |
| 2 | 64 | 0.875000 | 0.750000 | 0.625000 | 0.500000 | 0.687500 |
| 3 | 128 | 0.875000 | 0.750000 | 0.625000 | 0.500000 | 0.687500 |
| 4 | 256 | 0.875000 | 0.750000 | 0.625000 | 0.500000 | 0.687500 |
| 5 | 512 | 0.875000 | 0.750000 | 0.625000 | 0.500000 | 0.687500 |

From one tag to 5 tags, the final-fidelity changes at $\eta=(0.25,0.50,0.75,1.00)$ are +0.000000, +0.000000, +0.000000, +0.000000.

![Unprotected ancillas (noisy and bath-coupled) fidelity by count](figures/fidelity_vs_ancillas_unprotected_noisy_ancilla.png)

![Unprotected ancillas (noisy and bath-coupled) largest-count trajectories](figures/trajectories_max_ancillas_unprotected_noisy_ancilla.png)

![Unprotected ancillas (noisy and bath-coupled) largest-count controls](figures/controls_max_ancillas_unprotected_noisy_ancilla.png)

### No-ancilla reference with the new temperature bound

| $\eta$ | Controlled final fidelity | Controlled hold mean |
|---:|---:|---:|
| 0.25 | 0.875000 | 0.875000 |
| 0.50 | 0.750000 | 0.750000 |
| 0.75 | 0.625000 | 0.625000 |
| 1.00 | 0.500000 | 0.500000 |

## Interpretation

No tagged family benefits from increasing $n_a$ in this model and control window. The fully protected family is already exactly at its $F_f=1$ ceiling with one tag, so extra correct tags are redundant. In the protected noisy family, every tag configuration is an invariant sector and only the all-correct configuration has the desired joint target. Its weight is $2^{-n_a}$ in the noisy component, giving the observed formula $F_f=1-\eta+\eta/2^{n_a}$; more protected-but-noisy tags therefore make retrieval strictly worse for every $\eta>0$.

For unprotected noisy tags, bath coupling can repair tag sectors, but adding tags also adds bath channels and does not break the residual target ambiguity. The optimized result is $F_f=1-\eta/2$ at every tested count, identical to the one-tag and no-ancilla zero-temperature ceilings. Thus the extra bath-coupled tags change the controls and computational cost but not the achieved target fidelity.

The very small temperature bound makes the optimal bath effectively zero-temperature whenever $T(t)$ reaches $10^{-5}$. This prevents the literal $\beta\rightarrow\infty$ divergence but does not make such cooling experimentally plausible. The multi-ancilla comparison is internally fair because every count uses the same bound, but numerical gains relative to the previous $T_{\min}=0.15$ report include the effect of colder allowed control and should not be attributed to ancilla number alone.

## Limitations

The model assumes identical tag couplings, independent local Pauli bath channels, instantaneous Davies generators under time-dependent parameters, and perfect knowledge of the noise level used for optimization. The target is the full joint target state, including all tags. Total tag coupling and the number of unprotected bath channels both grow with $n_a$. Hardware cost, calibration error, correlated tag noise, finite cooling power, and fixed-total-control-resource comparisons are outside this sweep. Exponential population-space growth, rather than an artificial dense-matrix solver, is what produces the reported runtime cutoff. The smallest negative population reported above is a $2.7\times10^{-8}$ adaptive-integration undershoot around an exact zero; the Markov generator itself is positivity preserving.

## Reproduction and data

- `multi_ancilla_control.py`: exact redundant-tag generator and streaming adjoint optimizer.
- `run_multi_ancilla_study.py`: timed sweep, checkpoints, plots, and this report.
- `results/metrics.csv`: fidelity, convergence, timing, and validation metrics.
- `results/runtimes.csv`: completed batches and the ten-minute cutoff attempt.
- `results/control_schedules.csv`: sampled optimized controls.
- `results/trajectories.csv`: controlled and constant-reference fidelities.
- `results/metadata.json`: bounds, objective, cutoff definition, and largest completed count.
- `test_multi_ancilla_control.py`: parent-model regression, gradient, sector, and conservation tests.
- Run `python -m simple_ancilla_model_multi_ancilla.run_multi_ancilla_study` from the repository root after installing `requirements.txt`.
