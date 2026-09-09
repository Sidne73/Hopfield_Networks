# Shape-preserving analytic controls

## Why the fitting method changed

A constant temperature selected by aggressive small-sample model penalties can reproduce terminal fidelity while visibly failing to represent the obtained seven-knot schedule. This study therefore uses a shape-preserving piecewise cubic Hermite interpolant (PCHIP) for both controls. It passes exactly through every optimized knot, introduces no oscillatory overshoot, preserves positive temperature, and remains analytic within each knot interval.

For interval $t_k\leq t\leq t_{k+1}$,

$$
u(t)=c_{3,k}(t-t_k)^3+c_{2,k}(t-t_k)^2+c_{1,k}(t-t_k)+c_{0,k}.
$$

Every interval coefficient is exported in `results/analytic_piecewise_coefficients.csv`.

The temperature panel is shown on a linear scale over the realized schedules so their separation remains visible. The numerical floor $T_{\min}/\Gamma=10^{-6}$ is annotated but lies below the plot resolution.

![Analytic controls](figures/analytic_controls.png)

## Direct dynamic validation

Across 20 balanced-separation propagations, the mean and worst terminal-fidelity changes relative to the optimized piecewise-linear schedules are $1.065e-04$ and $5.252e-04$. The maximum trajectory difference is $1.574e-03$ and the worst weighted-objective difference is $5.214e-04$.

Probability is conserved to $1.998e-15$; the minimum population is $0.000e+00$.

![Validation](figures/analytic_validation.png)

PCHIP is a faithful analytic representation of the obtained controls, not a universal law in $N$. The coefficient table is intended for symbolic interval analysis and direct continuous-control propagation.
