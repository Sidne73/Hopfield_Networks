# Naive uniform-field control of the cat memory

This experiment asks whether a spatially uniform, time-dependent one-qubit
field can improve retrieval of the coherent cat memory in the presence of
computational-basis Markovian dephasing. The engineered retrieval bath is
retained, while the ambient relaxation/excitation channel is turned off:

$$
\kappa_1=0,
\qquad
\kappa_\phi=0.12\gamma,
\qquad
\beta_c=2.
$$

The initial condition used for optimization is the average of 24 fixed
Haar-random pure density matrices. Because Lindblad evolution and fidelity to
a pure target are linear in the density matrix, evolving this average is
exactly equivalent to maximizing the mean fidelity of that training ensemble.

## Uniform control ansatz

The same three-component field is applied to every qubit:

$$
\boxed{
H_{\mathrm{ext}}(t)
=\sum_{q=1}^{4}
\left[
\Omega_x(t)X_q
+\Omega_y(t)Y_q
+\Omega_z(t)Z_q
\right]
}.
$$

Each component is piecewise constant over 24 equal time intervals spanning
$0\le t\le8/\gamma$. The amplitudes obey

$$
\lvert\Omega_\alpha(t)\rvert\le2\gamma.
$$

This is intentionally a restrictive and experimentally simple ansatz: the
optimizer cannot address individual sites and cannot directly apply the
four-body stabilizers of the cat state.

## Gradient-descent objective

The algorithm minimizes the negative of a weighted fidelity objective,
including weak amplitude and smoothness penalties:

$$
\mathcal J(\boldsymbol\Omega)
=w_f F(T)
+\frac{w_t}{T}\int_0^T F(t)\,dt
-\lambda_\Omega
\frac{1}{3N_s}\sum_{k,\alpha}\Omega_{\alpha,k}^2
-\lambda_s
\frac{1}{3(N_s-1)}
\sum_{k,\alpha}
\left(
\Omega_{\alpha,k+1}-\Omega_{\alpha,k}
\right)^2.
$$

The numerical values are

$$
w_f=0.9,\qquad
w_t=0.1,\qquad
\lambda_\Omega=2\times10^{-4},\qquad
\lambda_s=10^{-3}.
$$

During optimization, the master equation is discretized into 16 fine Euler
steps inside every control interval. A discrete adjoint state is propagated
backward to evaluate all control derivatives in one pass. The update is
projected gradient descent on the loss $-\mathcal J$:

$$
\Omega_{\alpha,k}^{(n+1)}
=\operatorname{clip}
\left[
\Omega_{\alpha,k}^{(n)}
+\eta_n
\frac{\partial\mathcal J}
{\partial\Omega_{\alpha,k}},
-\Omega_{\max},
+\Omega_{\max}
\right],
$$

with $\eta_n=20/\sqrt{n+1}$. The optimization uses 220 iterations and begins
with a small reproducible random field to avoid symmetry-related zero
gradients.

The Euler discretization is used only to obtain gradients. All fidelities
reported below are recalculated after optimization with matrix-exponential
propagation of the full density matrix. The adjoint gradient is also checked
against central finite differences in the automated tests.

## Optimized cat-state field

![Optimized uniform control components for the cat memory](figures/optimized-cat-control-fields.png)

The optimizer uses very little $Y$ control. Most of the late-time correction
is placed in the global $Z$ field, with smaller early $X$ and $Z$ components.
The largest amplitude is

$$
\max_{t,\alpha}\lvert\Omega_\alpha(t)\rvert
=0.316300\gamma,
$$

well below the imposed $2\gamma$ bound.

## Fidelity with and without control

![Cat-memory fidelity with and without optimized control](figures/cat-fidelity-control-comparison.png)

The upper panel shows the mean fidelity for the same 24 random initial states.
Because the two curves are visually close, the lower panel shows
$10^3\Delta F$, where

$$
\Delta F(t)=F_{\mathrm{controlled}}(t)-F_{\mathrm{uncontrolled}}(t).
$$

The optimized control gives a positive improvement over almost the entire
trajectory, but the effect is small:

| Quantity | No control | Optimized control | Change |
|---|---:|---:|---:|
| Initial mean fidelity | 0.0598406 | 0.0598406 | 0 |
| Final mean fidelity at $8/\gamma$ | 0.7906060 | 0.7912656 | $+6.60\times10^{-4}$ |
| Time-averaged mean fidelity | 0.6939547 | 0.6948127 | $+8.58\times10^{-4}$ |

The discretized optimization objective increases from $0.780438$ to
$0.781851$.

## Site-dependent control

The control family was then enlarged so every site has independent Cartesian
fields:

$$
\boxed{
H_{\mathrm{ext}}^{\mathrm{site}}(t)
=\sum_{q=1}^{4}\sum_{\alpha\in\{x,y,z\}}
\Omega_{\alpha,q}(t)\sigma_q^\alpha
}.
$$

This produces 12 independently optimized control channels instead of three.
The time grid, amplitude bound, dephasing strength, training ensemble, and
fidelity objective are unchanged, so the comparison with uniform control is
direct.

The site-dependent search is initialized by copying the previously optimized
uniform field onto all four sites:

$$
\Omega_{\alpha,q}^{(0)}(t)=\Omega_\alpha^{\mathrm{uniform}}(t).
$$

This warm start lies exactly inside the larger control family and prevents the
extra degrees of freedom from initially degrading the known solution. Starting
from it, projected gradient descent performs another 150 iterations with
learning-rate schedule $\eta_n=5/\sqrt{n+1}$.

### Optimized field on every site

![Optimized site-dependent fields on all four qubits](figures/optimized-cat-site-dependent-fields.png)

Each panel shows the three Cartesian fields on one qubit. The optimized fields
remain similar across the lattice, but they are not constrained to be
identical. The largest site-dependent amplitude is

$$
\max_{t,\alpha,q}\lvert\Omega_{\alpha,q}(t)\rvert
=0.357586\gamma.
$$

The near-uniform result is consistent with the symmetry of the local
dephasing, the symmetric use of all sites in the control cost, and optimization
over an ensemble rather than over a specially chosen input state.

### Fidelity with and without site-dependent control

![Cat-memory fidelity with and without site-dependent control](figures/cat-fidelity-site-dependent-comparison.png)

As before, the lower panel magnifies the difference by displaying
$10^3(F_{\mathrm{site}}-F_{\mathrm{uncontrolled}})$. The site-dependent field
produces a positive improvement over the plotted interval:

| Quantity | No control | Uniform control | Site-dependent control |
|---|---:|---:|---:|
| Final mean fidelity at $8/\gamma$ | 0.7906060 | 0.7912656 | 0.7914252 |
| Time-averaged mean fidelity | 0.6939547 | 0.6948127 | 0.6949055 |

Relative to no control, the site-dependent changes are

$$
\Delta F_{\mathrm{final}}=+8.19\times10^{-4},
\qquad
\Delta\overline F=+9.51\times10^{-4}.
$$

Relative to the already optimized uniform field, the additional gains are only
$1.60\times10^{-4}$ in final fidelity and $9.28\times10^{-5}$ in
time-averaged fidelity. The site-dependent discretized objective increases
from $0.781857$ at the warm start to $0.782009$.

## Removing amplitude and smoothness regularization

To test whether the two regularizers were suppressing a better control
solution, the optimizations were repeated with

$$
\lambda_\Omega=\lambda_s=0.
$$

All physical and numerical settings were otherwise unchanged: the same 24
training states and random seed were used, the uniform optimization retained
its 220 iterations and learning-rate schedule, and the site-dependent
optimization retained its 150 iterations and was warm-started by replicating
the newly optimized unregularized uniform field across the four sites. The
amplitude constraint $\lvert\Omega\rvert\le2\gamma$ was also retained. Exact
matrix-exponential propagation, rather than the Euler gradient model, was used
to calculate the reported fidelities.

### Unregularized control fields

![Uniform control field with both regularizers set to zero](figures/zero-regularization-uniform-control-fields.png)

The uniform field has three channels $\Omega_x(t)$, $\Omega_y(t)$, and
$\Omega_z(t)$ shared by every site.

![Site-dependent control fields with both regularizers set to zero](figures/zero-regularization-site-dependent-control-fields.png)

The site-dependent field has twelve channels $\Omega_{\alpha,q}(t)$, shown as
three Cartesian components for each qubit. Removing the regularizers permits
slightly larger and less smooth fields, although neither optimization comes
close to the hard amplitude bound.

### Fidelity over time

![Regularized and unregularized fidelity trajectories for uniform and site-dependent control](figures/zero-regularization-fidelity-comparison.png)

The upper panels compare the uncontrolled, regularized, and unregularized
trajectories. Because the curves nearly coincide, the lower panels plot
$10^3\Delta F$, with

$$
\Delta F(t)=F_{\lambda_\Omega=\lambda_s=0}(t)
-F_{\mathrm{regularized}}(t).
$$

The achieved fidelities are:

| Control | Regularization | Final fidelity at $8/\gamma$ | Time-averaged fidelity |
|---|---:|---:|---:|
| None | -- | 0.790605959 | 0.693954740 |
| Uniform | Original | 0.791265648 | 0.694812717 |
| Uniform | $\lambda_\Omega=\lambda_s=0$ | 0.791279952 | 0.694822571 |
| Site-dependent | Original | 0.791425214 | 0.694905480 |
| Site-dependent | $\lambda_\Omega=\lambda_s=0$ | 0.791440663 | 0.694916522 |

Thus removing regularization does yield better fidelity, but the gain is very
small. Relative to the original regularized solutions, the final fidelity
increases by $1.43\times10^{-5}$ for uniform control and
$1.54\times10^{-5}$ for site-dependent control. The corresponding increases
in time-averaged fidelity are $9.85\times10^{-6}$ and
$1.10\times10^{-5}$. The maximum field magnitude rises from
$0.316300\gamma$ to $0.322486\gamma$ for uniform control and from
$0.357586\gamma$ to $0.364524\gamma$ for site-dependent control. These
results show that the original weak penalties are not responsible for the
small overall control improvement.

## Interpretation

Both control families produce only modest enhancements. Site-dependent
addressing improves upon uniform control, but by much less than the original
uniform-versus-uncontrolled improvement. Removing the amplitude and smoothness
penalties improves both solutions only in the fifth decimal place. This is an
informative result rather than a numerical failure.

Computational-basis dephasing in this simulation is strictly Markovian. A
Hamiltonian pulse can refocus a deterministic or slowly varying phase, but it
cannot reverse information that an ideal memoryless Lindblad bath has already
removed. Moreover, a product of identical one-qubit rotations cannot transform
the entangled cat memory into a decoherence-free product state. The engineered
dissipator already performs most of the retrieval, leaving the uniform field
little room for improvement.

The result therefore does not show that quantum control is generally
ineffective. Larger gains may require at least one of the following:

- two-qubit or stabilizer control Hamiltonians;
- a non-Markovian or finite-correlation-time ambient noise model, for which
  dynamical decoupling can refocus phase accumulation;
- feedback or measurement-based control;
- optimization for a particular known input state instead of an ensemble.

## Reproducing the experiment

From this folder, run:

    C:\Users\sidne\anaconda3\python.exe run_control_experiment.py

Run the control-specific tests with:

    C:\Users\sidne\anaconda3\python.exe -m pytest -q test_naive_control.py

Generate the site-dependent controls and figures with:

    C:\Users\sidne\anaconda3\python.exe run_site_dependent_experiment.py

Repeat both optimizations with $\lambda_\Omega=\lambda_s=0$ and regenerate
the comparison figures with:

    C:\Users\sidne\anaconda3\python.exe run_zero_regularization_experiment.py

The experiment is deterministic: the training ensemble, initial control field,
and optimizer use fixed random seeds.
