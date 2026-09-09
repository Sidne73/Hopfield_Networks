# Balanced two-memory scaling with unbounded temperature

## Summary

This study uses only balanced memory separation, $d_{\mathrm{eff}}=N/2$, and parameterizes temperature as

$$
T(t)=10^{-6}\Gamma+1.5\Gamma\,\operatorname{softplus}[z(t)].
$$

The softplus coordinate is not projected and has no upper bound. The factor $1.5\Gamma$ is a coordinate and smoothness-reference scale, not a constraint. The bounded parity control remains $0.25\leq K/\Gamma\leq4$.

Five optimizations and 260 validated cue/memory/protocol cases completed in 63.1 s. The largest optimized temperature knot was $0.361318\Gamma$.

At $q=0.20$, optimized fidelity changes from 0.6699 at $N=4$ to 0.8907 at $N=12$.

## Figures

![Scaling](figures/balanced_noise_scaling.png)

![Controls](figures/optimal_controls.png)

![Noise map](figures/noise_tolerance_map.png)

![Exact radius](figures/balanced_exact_radius.png)

## Control-plot visibility

Exact coincident schedules: none. Every $N$ is assigned its own color, dash pattern, and marker. When curves coincide, a dashed/dotted overlay leaves the underlying solid curve visible and the figure explicitly identifies the overlap. The temperature panel uses a linear scale over the realized controls; the much smaller $10^{-6}\Gamma$ numerical floor is annotated instead of reserving six empty logarithmic decades.

## Context for the previous-run comparison

The comparison figure is contextual rather than a controlled ablation: the previous run used the temperature ceiling and joint low/balanced-separation training, whereas this run uses an unbounded temperature coordinate and balanced-only training. The direct evidence about the ceiling is that an explicit hot start explored temperatures above $1.5\Gamma$, yet every selected optimum remained below $0.362\Gamma$; the removed ceiling was therefore inactive at the reported optima.

## Numerical audit

Maximum probability error: $3.442e-15$. Minimum population: $0.000e+00$. The largest memory-label symmetry difference was $1.221e-15$, and the largest discrete-optimization versus continuous-validation objective gap was $1.758e-04$.

`results/metrics.csv` retains every memory-resolved fidelity case; `results/poster_summary.csv` averages only the two exactly symmetric target labels. Both optimized knot controls and dense piecewise-linear schedules are exported.
