# Smooth optimal control of the simple ancilla models

## Summary

Time-dependent, bounded controls capture and retain substantially more target fidelity than the constant-parameter reference in the transient-retrieval models. The optimization treats $T=1/\beta$ as the thermal control, avoiding an unbounded inverse-temperature variable, and penalizes both the slope and curvature of all control schedules.

![Final-fidelity summary](figures/final_fidelity_summary.png)

The largest final-time gain is 0.323 for No ancilla at $\eta=0.25$. All 16 optimizations converged: yes. High-accuracy validation conserved total probability to 8.88e-16; the smallest numerical population was -1.26e-12.

## System Hamiltonians

For the four data qubits, with $J=1$, the controlled Hamiltonian is

$$
H_4(t)=-J(Z_1Z_2+Z_3Z_4)-K(t)X_1X_2X_3X_4.
$$

The three tagged models add a fifth qubit and the label-matching term

$$
H_5(t)=H_4(t)-g(t)Z_1Z_3Z_5.
$$

The target is the joint $+1$ stabilizer state at population index zero. The four variants differ only in preparation support and which qubits are bath-coupled:

| Model | Noise endpoint | Local Pauli bath sites | Active controls |
|---|---|---|---|
| No ancilla | Maximally mixed four-qubit state | 1--4 | $T(t),K(t)$ |
| Fully protected ancilla | Maximally mixed data, correct tag | 1--4 | $T(t),K(t),g(t)$ |
| Protected noisy ancilla | Maximally mixed five-qubit state | 1--4 | $T(t),K(t),g(t)$ |
| Unprotected noisy ancilla | Maximally mixed five-qubit state | 1--5 | $T(t),K(t),g(t)$ |

The initial state is the same convex noise model as in `simple_ancilla_model`,

$$
\rho_\eta(0)=(1-\eta)|G\rangle\langle G|+\eta\,\rho_{\mathrm{noise}},
$$

with $\eta\in\{0.25,0.50,0.75,1.00\}$.

## Bath and Lindblad dynamics

Every bath site has local $X$, $Y$, and $Z$ couplings resolved into the instantaneous Bohr-frequency sectors of $H(t)$. The Lindblad equation is

$$
\dot\rho=-i[H(t),\rho]+\sum_{q,\alpha,\omega}\gamma_{T(t)}(\omega)\left[A_{q\alpha}(\omega;t)\rho A_{q\alpha}^{\dagger}(\omega;t)-\frac12\left\{A_{q\alpha}^{\dagger}(\omega;t)A_{q\alpha}(\omega;t),\rho\right\}\right].
$$

For a transition with $\Delta E=E_f-E_i$, the bounded detailed-balance rate is

$$
W_{i\rightarrow f}(t)=\frac{\Gamma}{1+\exp[\Delta E(t)/T(t)]},\qquad \Gamma=1.
$$

All stabilizers commute and the chosen inputs are diagonal in their joint eigenbasis. Energy-resolved Pauli jumps permute that basis, so the full Lindblad equation reduces exactly to $\dot p=Q[T(t),K(t),g(t)]p$ on 16 or 32 populations, and the target fidelity is $F(t)=p_0(t)$.

## Optimal-control procedure

Each active control is specified at 9 equally spaced knots and linearly interpolated, making it continuous in time. The bounds are $T\in[0.15,1.50]$, $K\in[0.25,4.00]$, and $g\in[0.25,4.00]$. The no-ancilla Hamiltonian has no $g$ term, so optimizing $g$ there would be meaningless and it is omitted.

The regularized maximization objective is the discrete counterpart of

$$
\Phi=0.55F(t_f)+\frac{0.35}{0.25t_f}\int_{0.75t_f}^{t_f}F(t)\,dt+\frac{0.10}{t_f}\int_0^{t_f}F(t)\,dt-\mathcal R[u].
$$

The final-quarter average rewards freezing rather than a narrow terminal spike. For controls normalized by their allowed ranges, the smoothness term is

$$
\mathcal R[u]=0.020\,\langle|\Delta u|^2\rangle+0.010\,\langle|\Delta^2u|^2\rangle.
$$

Bound-constrained L-BFGS-B uses an analytic discrete-adjoint gradient on 480 time steps over $t_f=16/\Gamma$. Two deterministic starts are used for every case (constant controls and a retrieval-to-freeze ramp), plus the neighboring-$\eta$ solution as a warm start when available. All plotted trajectories are then recomputed with the adaptive eighth-order DOP853 integrator at relative tolerance $2\times10^{-10}$.

The constant reference is $T=0.5$ ($\beta=2$), $K=1$, and $g=1$ when present.

## Results

### No ancilla

| $\eta$ | Initial $F$ | Baseline peak | Baseline final | Controlled final | Controlled hold mean | Final gain |
|---:|---:|---:|---:|---:|---:|---:|
| 0.25 | 0.766 | 0.803 | 0.552 | 0.875 | 0.875 | +0.323 |
| 0.50 | 0.531 | 0.683 | 0.526 | 0.750 | 0.750 | +0.224 |
| 0.75 | 0.297 | 0.573 | 0.500 | 0.625 | 0.625 | +0.125 |
| 1.00 | 0.062 | 0.474 | 0.474 | 0.500 | 0.500 | +0.026 |

![No ancilla fidelity](figures/fidelity_no_ancilla.png)

![No ancilla controls](figures/controls_no_ancilla.png)

### Fully protected ancilla (always right)

| $\eta$ | Initial $F$ | Baseline peak | Baseline final | Controlled final | Controlled hold mean | Final gain |
|---:|---:|---:|---:|---:|---:|---:|
| 0.25 | 0.766 | 0.930 | 0.930 | 1.000 | 1.000 | +0.070 |
| 0.50 | 0.531 | 0.930 | 0.930 | 1.000 | 1.000 | +0.070 |
| 0.75 | 0.297 | 0.930 | 0.930 | 1.000 | 1.000 | +0.070 |
| 1.00 | 0.062 | 0.930 | 0.930 | 1.000 | 1.000 | +0.070 |

![Fully protected ancilla (always right) fidelity](figures/fidelity_fully_protected_ancilla.png)

![Fully protected ancilla (always right) controls](figures/controls_fully_protected_ancilla.png)

### Protected ancilla (initially noisy)

| $\eta$ | Initial $F$ | Baseline peak | Baseline final | Controlled final | Controlled hold mean | Final gain |
|---:|---:|---:|---:|---:|---:|---:|
| 0.25 | 0.758 | 0.814 | 0.814 | 0.875 | 0.875 | +0.061 |
| 0.50 | 0.516 | 0.697 | 0.697 | 0.750 | 0.750 | +0.053 |
| 0.75 | 0.273 | 0.581 | 0.581 | 0.625 | 0.625 | +0.044 |
| 1.00 | 0.031 | 0.465 | 0.465 | 0.500 | 0.500 | +0.035 |

![Protected ancilla (initially noisy) fidelity](figures/fidelity_protected_noisy_ancilla.png)

![Protected ancilla (initially noisy) controls](figures/controls_protected_noisy_ancilla.png)

### Unprotected ancilla (initially noisy and bath-coupled)

| $\eta$ | Initial $F$ | Baseline peak | Baseline final | Controlled final | Controlled hold mean | Final gain |
|---:|---:|---:|---:|---:|---:|---:|
| 0.25 | 0.758 | 0.797 | 0.651 | 0.875 | 0.875 | +0.224 |
| 0.50 | 0.516 | 0.679 | 0.589 | 0.750 | 0.750 | +0.161 |
| 0.75 | 0.273 | 0.569 | 0.527 | 0.625 | 0.625 | +0.098 |
| 1.00 | 0.031 | 0.465 | 0.465 | 0.500 | 0.500 | +0.035 |

![Unprotected ancilla (initially noisy and bath-coupled) fidelity](figures/fidelity_unprotected_noisy_ancilla.png)

![Unprotected ancilla (initially noisy and bath-coupled) controls](figures/controls_unprotected_noisy_ancilla.png)

## Interpretation

- In the transient-retrieval cases, the optimized schedule converts a temporary fidelity peak into a high late-time plateau. The terminal and final-quarter fidelities are nearly identical when freezing succeeds.
- Every optimum places $T(t)$ at its lower bound, $T=0.15$ ($\beta=6.67$), throughout the horizon. Thus the concern about inverse-temperature blow-up is real in this idealized model: changing variables keeps the optimization numerically bounded, but a physical lower-temperature bound is still essential. The nontrivial time dependence is carried by the smooth $K(t)$ and $g(t)$ schedules.
- The fully protected ancilla has a unique target within its invariant correct-tag sector and can approach unit fidelity. A protected but initially noisy tag retains a strict ceiling because wrong-tag population cannot be repaired.
- The unprotected tag can transfer population early and then suppress later tag flips by lowering $T$ and reshaping $K$ and $g$. This is finite-horizon kinetic trapping, not a change to the eventual fixed-control Gibbs degeneracy.
- The no-ancilla model has no label-selective $g$ term. $T(t)$ and $K(t)$ can retain a biased target population, but cannot break the symmetry between the two degenerate cats for a fully mixed input.

## Assumptions and limitations

The control assumes that the bath temperature and Hamiltonian coefficients can be changed on the retrieval timescale and that the Davies generator follows those changes instantaneously. Very rapid experimental temperature control may violate that adiabatic-bath assumption. Piecewise-linear controls are continuous but have slope changes at the knots; the curvature penalty suppresses these changes without imposing a hardware-specific slew-rate constraint. The population reduction does not cover initial stabilizer-basis coherences, non-Pauli bath operators, control calibration noise, or measurement feedback. Bounds are essential: without the lower bound on $T$, the optimizer can reproduce the inverse-temperature blow-up by driving $T$ toward zero.

## Reproduction and data

- `optimal_control.py`: controlled generator, analytic adjoint, optimizer, and high-accuracy simulator.
- `run_control_study.py`: regenerates all data, figures, and this report.
- `results/metrics.csv`: scalar results and optimizer diagnostics for all 16 cases.
- `results/control_schedules.csv`: sampled optimized $T(t)$, $K(t)$, and $g(t)$.
- `results/trajectories.csv`: baseline and controlled fidelity trajectories.
- `results/metadata.json`: bounds, objective weights, and numerical settings.
- `test_optimal_control.py`: gradient, conservation, parent-model agreement, and bound tests.
- Run `python -m simple_ancilla_model_control.run_control_study` from the repository root after installing `requirements.txt`.
