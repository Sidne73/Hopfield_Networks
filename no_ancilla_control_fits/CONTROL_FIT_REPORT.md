# Analytic fits to the optimized no-ancilla controls

## Executive summary

The seven-knot schedules from the two-memory scaling experiment admit compact analytic approximations. Temperature is an active-bound solution: it is exactly $T=0.15\Gamma$ for $N=6,8,10,12$, while $N=4$ is described by a clipped cooling ramp that reaches the same floor early. The parity control $K$ requires only constant, affine, cosine-ramp, or quadratic descriptions depending on $N$; no high-order interpolation is justified by seven knots.

Across 40 representative propagations (both memories, all available separations, $q=0.20$, and the training-like exact-radius cue), the mean absolute terminal-fidelity change is 4.260e-08 and the worst absolute change is 6.222e-07. The largest pointwise fidelity-trajectory difference is 1.892e-03; the worst change in the original weighted fidelity functional is 1.135e-06. These errors quantify replacement of the piecewise-linear schedule by the continuous formulas, not uncertainty in the original optimum.

There is no defensible universal coefficient law in $N$ from five independently optimized schedules. The mean $K$ level has a broad upward tendency, but endpoints and ramp directions are non-monotone. Extrapolation beyond $N=4$--$12$ would therefore be an unsupported model assumption.

## 1. Source schedules and units

The source is `../generic_two_memory_scaling/results/control_schedules.csv`, restricted to `model=no_ancilla`. At each $N$, one schedule was optimized jointly across the two cue ensembles and the available low/balanced memory separations. There are seven equally spaced knots on $0\leq\Gamma t\leq16$. Units use the bath rate $\Gamma=1$, with bounds $0.15\leq T/\Gamma\leq1.50$ and $0.25\leq K/\Gamma\leq4.00$.

Define normalized time

$$
s=\frac{t}{t_f}=\frac{\Gamma t}{16},\qquad 0\leq s\leq1.
$$

All coefficients below are dimensionless in the $\Gamma=1$ convention.

## 2. Candidate families and selection

The candidates were constant, affine, quadratic, a fixed-shape cosine ramp, a three-parameter exponential relaxation, and a clipped affine ramp. Temperature also included an exponential relaxation to the known lower bound. These families encode flat driving, a constant-rate ramp, one smooth curvature, a smooth finite-time anneal, and the projected optimizer's active control bound.

For every candidate the analysis reports knot RMSE, maximum absolute knot error, $R^2$, small-sample corrected Akaike information criterion (AICc), leave-one-knot-out RMSE, and a dense-grid bound check. Selection is restricted to physically bounded curves whose leave-one-out error is within a conservative factor of the best predictive error; AICc then penalizes unnecessary parameters. Complete diagnostics are in `results/candidate_fit_diagnostics.csv`.

With $n=7$, AICc strongly penalizes three-parameter curves. A polynomial of degree six could interpolate the data exactly but would have zero residual degrees of freedom, uncontrolled between-knot behavior, and no physical interpretation; it was deliberately excluded.

## 3. Selected analytic controls

| $N$ | Control | Family and formula | Coefficients | RMSE | Max error | $R^2$ | LOO RMSE |
|---:|:---:|---|---|---:|---:|---:|---:|
| 4 | T | clipped_affine; $u(s)=\operatorname{clip}(a+bs,0.15,1.5)$ | $a=0.202379$, $b=-0.1648948$ | 0.000e+00 | 0.000e+00 | 1.000000 | 1.093e-03 |
| 4 | K | affine; $u(s)=a+bs$ | $a=1.929215$, $b=1.427849$ | 5.925e-02 | 1.125e-01 | 0.984741 | 8.769e-02 |
| 6 | T | constant; $u(s)=c$ | $c=0.15$ | 0.000e+00 | 0.000e+00 | 1.000000 | 0.000e+00 |
| 6 | K | quadratic; $u(s)=a+bs+cs^2$ | $a=3.201972$, $b=0.008894279$, $c=-0.5225846$ | 1.941e-02 | 3.652e-02 | 0.988310 | 4.801e-02 |
| 8 | T | constant; $u(s)=c$ | $c=0.15$ | 0.000e+00 | 0.000e+00 | 1.000000 | 0.000e+00 |
| 8 | K | affine; $u(s)=a+bs$ | $a=3.217154$, $b=-0.3067606$ | 1.819e-02 | 3.245e-02 | 0.969332 | 2.371e-02 |
| 10 | T | constant; $u(s)=c$ | $c=0.15$ | 0.000e+00 | 0.000e+00 | 1.000000 | 0.000e+00 |
| 10 | K | cosine_ramp; $u(s)=a+b[1-\cos(\pi s)]/2$ | $a=3.614381$, $b=-0.5602604$ | 2.081e-02 | 3.785e-02 | 0.990434 | 3.136e-02 |
| 12 | T | constant; $u(s)=c$ | $c=0.15$ | 0.000e+00 | 0.000e+00 | 1.000000 | 0.000e+00 |
| 12 | K | constant; $u(s)=c$ | $c=3.466499$ | 1.456e-02 | 2.480e-02 | 0.000000 | 1.698e-02 |

The clipping operator is $\operatorname{clip}(x,l,u)=\min[u,\max(l,x)]$. It is continuous but has slope discontinuities where a bound becomes active. If a differentiable control is required for symbolic work, it should be replaced by a separately validated smooth approximation rather than silently dropping the bound.

![Analytic control fits](figures/analytic_control_fits.png)

![Fit residuals](figures/fit_residuals.png)

## 4. Physical interpretation

### Temperature

The Glauber-type transition probability in the reduced generator is $[1+\exp(\Delta E/T)]^{-1}$. Lowering $T$ suppresses energetically uphill errors while retaining downhill relaxation. The optimized solution pushes $T$ to its allowed minimum for almost the entire protocol, so the fit should preserve this active constraint. For $N\geq6$, a constant at the exact bound is both the simplest and exact description. The short $N=4$ cooling transient is represented by a clipped ramp rather than by oscillatory interpolation.

### Parity coupling

The term $-K(t)P$ splits the two global cat-parity sectors by $2K$. Large $K$ energetically favors the target parity and suppresses parity leakage, but it can also alter which $X/Y$-assisted syndrome-repair paths remain accessible. The $N=4$ rising ramp has the familiar retrieve-then-freeze interpretation. The mild falling or nearly flat schedules at larger $N$ show that this interpretation is not universal: $K$ is balancing parity protection, repair kinetics, and the objective's late-retention weighting.

The small non-monotonic knot deviations should not be overinterpreted. Every source schedule came from only 20 projected-Adam iterations with explicit slope/curvature penalties; it is a good bounded iterate, not a proof of the continuum optimum.

## 5. Dynamic validation

The formulas were inserted directly into the same time-dependent population master equation and integrated independently with DOP853. They were not resampled onto seven knots. Validation uses both memory labels, $q=0.20$, exact radius $r=\max[1,\operatorname{round}(0.4d_{\mathrm{eff}})]$, and every low/balanced separation present in the source study.

| $N$ | Cases | Mean source $F(t_f)$ | Mean analytic $F(t_f)$ | Mean signed change | Worst absolute change |
|---:|---:|---:|---:|---:|---:|
| 4 | 8 | 0.544981 | 0.544981 | +1.549e-07 | 6.222e-07 |
| 6 | 8 | 0.728691 | 0.728691 | +2.204e-10 | 6.555e-10 |
| 8 | 8 | 0.802327 | 0.802327 | -3.201e-09 | 3.279e-08 |
| 10 | 8 | 0.814559 | 0.814559 | +3.303e-08 | 8.304e-08 |
| 12 | 8 | 0.893560 | 0.893560 | +5.825e-09 | 3.220e-08 |

Probability conservation remained accurate to 2.220e-15; the minimum integrated population was 0.000e+00. Full task-level values and weighted-objective differences are in `results/dynamic_validation.csv`.

![Dynamic validation](figures/dynamic_validation.png)

A fitted control can occasionally yield a slightly higher terminal fidelity than the source because the original optimization maximized a regularized mixture of terminal, late-retention, and trajectory fidelity rather than terminal fidelity alone. Such a gain is not evidence that the curve is a re-optimized protocol.

## 6. Dependence on system size

Start, end, mean, and end-minus-start features were compared against a constant, a linear law in $N$, and an affine law in $1/N$, using leave-one-$N$-out prediction. The complete comparison is in `results/n_scaling_diagnostics.csv`.

The one reasonably stable descriptive trend is the knot-mean parity coupling

$$
\overline{K}_N/\Gamma\approx3.1051+0.09816(N-8),
$$

with in-sample RMSE $0.0639$ and leave-one-$N$-out RMSE $0.1142$. This summarizes the tested interval only. Ramp directions and endpoints do not follow the same law, so this is not a universal schedule $K_N(t)$.

| Feature | Predictively selected family | LOO RMSE |
|---|---|---:|
| `K_delta` | constant | 9.484e-01 |
| `K_end` | constant | 3.671e-01 |
| `K_mean` | linear_N | 1.142e-01 |
| `K_start` | affine_inverse_N | 4.630e-01 |
| `T_delta` | constant | 2.619e-02 |
| `T_end` | constant | 2.776e-17 |
| `T_mean` | constant | 5.520e-03 |
| `T_start` | constant | 2.619e-02 |

These feature fits are diagnostics, not scaling laws. Five $N$ values are too few to distinguish asymptotic behavior, and the selected temporal family itself changes with $N$. A genuine analytic scaling claim requires additional sizes, repeated optimizations or uncertainty estimates, and ideally controls re-optimized within one common parametric family.

## 7. Cautions for analytic use

1. The formulas approximate the obtained controls, not the globally optimal controls.
2. The fits are validated only on $0\leq\Gamma t\leq16$ and must not be extrapolated in time.
3. The $N$ dependence must not be extrapolated beyond the five simulated sizes.
4. Replacing a clipped ramp by a smooth function changes the generator near the active bound and requires new propagation checks.
5. For gradient-based follow-up work, the fitted coefficients should be used as a low-dimensional initialization and re-optimized against the physical objective.
6. Fidelity agreement on the representative tasks does not guarantee agreement for all $q$, all radii, or a modified memory Hamiltonian.

## 8. Reproducibility and artifacts

Run `python -m no_ancilla_control_fits.fit_controls` from the repository root. The script deterministically reads the original CSV, refits every candidate, propagates the validation ensemble, regenerates all tables, and creates the figures.

- `results/candidate_fit_diagnostics.csv`: all candidate scores and selected flags.
- `results/selected_fit_parameters.csv`: the ten selected formulas and coefficients.
- `results/selected_control_curves.csv`: dense samples of the selected formulas.
- `results/dynamic_validation.csv`: task-level propagation comparison.
- `results/n_scaling_diagnostics.csv`: limited coefficient/feature scaling tests.
- `results/summary.json`: machine-readable headline numerical checks.
- `test_fits.py`: formula, bounds, source-data, and generated-result checks.
