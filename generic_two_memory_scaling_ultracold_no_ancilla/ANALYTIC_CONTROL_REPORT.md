# Analytic fits to the ultralow-temperature controls

## Summary

Low-complexity bounded curves were selected from constant, affine, quadratic, cosine-ramp, exponential-relaxation, clipped-affine, and temperature-floor-exponential candidates. Selection uses dense bound checks, leave-one-knot-out prediction, and AICc; the seven optimized knots do not justify a high-degree interpolant.

Across 40 direct DOP853 propagations, the mean and worst terminal-fidelity changes are $2.545e-07$ and $5.088e-06$. The maximum pointwise trajectory difference is $3.159e-03$ and the worst weighted-objective change is $1.890e-05$.

Define normalized time $s=\Gamma t/16$. Selected fits are:

| $N$ | Control | Family | Formula | Coefficients | RMSE | LOO RMSE |
|---:|:---:|---|---|---|---:|---:|
| 4 | T | `clipped_affine` | $u(s)=\operatorname{clip}(a+bs,1e-06,1.5)$ | $a=0.2236838$, $b=-0.4326071$ | 1.244e-02 | 3.276e-02 |
| 4 | K | `affine` | $u(s)=a+bs$ | $a=1.805381$, $b=1.617636$ | 5.528e-02 | 8.771e-02 |
| 6 | T | `constant` | $u(s)=c$ | $c=0.004982696$ | 5.150e-03 | 6.009e-03 |
| 6 | K | `cosine_ramp` | $u(s)=a+b[1-\cos(\pi s)]/2$ | $a=3.211705$, $b=-0.4904325$ | 4.462e-02 | 6.267e-02 |
| 8 | T | `constant` | $u(s)=c$ | $c=0.01432889$ | 6.991e-03 | 8.156e-03 |
| 8 | K | `constant` | $u(s)=c$ | $c=3.087617$ | 4.343e-02 | 5.066e-02 |
| 10 | T | `constant` | $u(s)=c$ | $c=0.01432889$ | 6.991e-03 | 8.156e-03 |
| 10 | K | `constant` | $u(s)=c$ | $c=3.087617$ | 4.343e-02 | 5.066e-02 |
| 12 | T | `clipped_affine` | $u(s)=\operatorname{clip}(a+bs,1e-06,1.5)$ | $a=-0.0001418762$, $b=0.0547519$ | 5.143e-03 | 7.023e-03 |
| 12 | K | `constant` | $u(s)=c$ | $c=3.174725$ | 4.852e-02 | 5.661e-02 |

![Analytic fits](figures/poster_analytic_control_fits.png)

![Dynamic validation](figures/poster_analytic_validation.png)

## Interpretation and limits

At an ultralow floor, very small changes in the fitted temperature can cross narrow energy resonances. Terminal fidelity is therefore the decisive validation metric; knot RMSE alone is insufficient. The fitted formulas approximate the obtained schedules rather than proving a continuum optimum or an asymptotic law in $N$.

Validation conserved probability to $1.776e-15$; the minimum population was $-1.439e-107$.

Use the fits as compact poster formulas or low-dimensional initializations. Repropagate them whenever the Hamiltonian, temperature floor, cue ensemble, or evolution time changes.
