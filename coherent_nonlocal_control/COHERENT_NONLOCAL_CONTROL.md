# Direct coherent nonlocal stabilizer control

## 1. Control proposal

This experiment tests the simplest system-only nonlocal control proposed for
the four-qubit cat memory:

$$
H_c=-uX_1X_2X_3X_4.
$$

It has only one control parameter, the constant amplitude $u$. The numerical
test uses $u=2\gamma$ and compares:

1. no phase-decoherence term and no external control;
2. Markovian phase dephasing without external control;
3. the same dephasing with the coherent $XXXX$ control.

The result is a controlled negative result: within the fixed white-noise
Lindblad model, this Hamiltonian produces no fidelity improvement. The
controlled and uncontrolled noisy trajectories agree to numerical precision.

## 2. Cat states and the controlled stabilizer

Define

$$
|C_+\rangle
=\frac{|0011\rangle+|1100\rangle}{\sqrt{2}},
\qquad
|C_-\rangle
=\frac{|0011\rangle-|1100\rangle}{\sqrt{2}}.
$$

For

$$
S_X=X_1X_2X_3X_4,
$$

the two states satisfy

$$
S_X|C_+\rangle=+|C_+\rangle,
\qquad
S_X|C_-\rangle=-|C_-\rangle.
$$

Consequently,

$$
H_c|C_+\rangle=-u|C_+\rangle,
\qquad
H_c|C_-\rangle=+u|C_-\rangle.
$$

The external control increases the coherent energy separation between the
target and phase-error states by

$$
\Delta_c=2u.
$$

This is the reason the proposal initially appears attractive: a phase error
would need to cross a larger energy gap.

## 3. Relation to the memory Hamiltonian

The existing stabilizer memory Hamiltonian is

$$
H_{\mathrm{mem}}
=-J\left(
Z_1Z_2-Z_2Z_3+Z_3Z_4+S_X
\right).
$$

The control commutes with every term in $H_{\mathrm{mem}}$:

$$
[H_c,H_{\mathrm{mem}}]=0.
$$

It therefore changes stabilizer-sector energies but does not rotate population
between them. In particular, the target remains an exact eigenstate of the
controlled Hamiltonian.

The complete coherent part of the noisy controlled simulation is

$$
H_{\mathrm{tot}}=H_{\mathrm{mem}}-uS_X.
$$

## 4. Why an energy gap does not help white Markovian dephasing

The ambient noise is represented by fixed jumps

$$
L_{\phi,i}=\sqrt{\gamma_\phi}Z_i.
$$

Its dissipator is

$$
\mathcal D[L_{\phi,i}]\rho
=\gamma_\phi(Z_i\rho Z_i-\rho).
$$

There is no dependence on the transition energy. The jump occurs at the same
rate whether the $|C_+\rangle$ to $|C_-\rangle$ gap is zero, $2J$, or
$2J+2u$.

Inside the logical cat subspace, each $Z_i$ acts as a bit flip between the
$S_X$ eigenstates. Let

$$
p_+=\langle C_+|\rho|C_+\rangle,
\qquad
p_-=\langle C_-|\rho|C_-\rangle.
$$

The four dephasing channels contribute

$$
\dot p_+=4\gamma_\phi(p_--p_+),
\qquad
\dot p_-=4\gamma_\phi(p_+-p_-).
$$

The coherent control contributes zero to these population equations because
$H_c$ is diagonal in the same basis:

$$
-i\langle C_+|[H_c,\rho]|C_+\rangle=0.
$$

It can change the phase of a coherence
$\langle C_+|\rho|C_-\rangle$, but target fidelity is a population in this
basis. A faster relative phase cannot reconstruct information already removed
by the Lindblad channel.

## 5. When the same Hamiltonian could work

For a microscopic bath with frequency-dependent spectral density $G(\omega)$,
one would derive energy-resolved phase-error rates such as

$$
\Gamma_{+\rightarrow-}
\propto G(E_--E_+).
$$

Then increasing the gap could reduce the error rate if the bath has limited
bandwidth or if the upward transition is thermally suppressed. In that model,
the dissipator must be re-derived after adding $H_c$.

That is deliberately not done here. The engineered retrieval jumps and
ambient $Z_i$ jumps remain those of the original simulation. This isolates
the effect of a purely coherent external Hamiltonian under the stated
Markovian assumptions.

Changing the dissipator together with $H_c$ would test a different proposal:
Hamiltonian-assisted reservoir engineering rather than Hamiltonian-only
control.

## 6. Exact numerical model

The three simulated master equations have the common form

$$
\dot\rho
=-i[H,\rho]
+\sum_\mu\mathcal D[L_{\mathrm{th},\mu}]\rho
+\eta_\phi
\sum_{i=1}^4\mathcal D[\sqrt{\gamma_\phi}Z_i]\rho,
$$

where $\eta_\phi=0$ for the ideal curve and $\eta_\phi=1$ for both noisy
curves. The Hamiltonians are

$$
H=H_{\mathrm{mem}}
$$

for the ideal and noisy uncontrolled cases, and

$$
H=H_{\mathrm{mem}}-uS_X
$$

for the controlled case.

The density matrix is propagated with a sparse matrix exponential. All curves
use the mean of the same 24 Haar-random pure initial states with seed 17.

## 7. Parameters

| Quantity | Symbol | Value |
|---|---:|---:|
| Retrieval inverse temperature | $\beta_c$ | 2 |
| Engineered retrieval rate | $\gamma$ | 1 |
| Phase-dephasing rate | $\gamma_\phi$ | $0.12\gamma$ |
| Nonlocal control strength | $u$ | $2\gamma$ |
| Total time | $T$ | $8/\gamma$ |
| Time points |  | 161 |
| Initial states |  | 24 Haar-random pure states |
| Random seed |  | 17 |

## 8. Fidelity evolution

![Direct XXXX-control fidelity comparison](figures/coherent-xxxx-fidelity.png)

The dashed controlled curve lies directly on top of the noisy uncontrolled
curve. The lower panel displays only floating-point propagation differences,
of order $10^{-15}$.

## 9. Numerical results

| Metric | No phase dephasing | Dephasing, uncontrolled | Dephasing with $-uXXXX$ |
|---|---:|---:|---:|
| Initial mean fidelity | 0.059840627862 | 0.059840627862 | 0.059840627862 |
| Final fidelity at $8/\gamma$ | 0.926810706845 | 0.790605958757 | 0.790605958757 |
| Time-averaged fidelity | 0.795235975465 | 0.693948757542 | 0.693948757542 |

The measured differences are

$$
\Delta F(8/\gamma)=-4.44\times10^{-16},
$$

$$
\Delta\overline F=-3.33\times10^{-16},
$$

and the largest absolute separation anywhere on the trajectory is

$$
\max_t|F_c(t)-F_0(t)|=1.44\times10^{-15}.
$$

These numbers are numerical roundoff, not a physical improvement or loss.

## 10. Experimental realization

The Hamiltonian has one scalar drive amplitude, but its four-body operator is
not usually a native analog interaction. Practical implementations include:

1. a digital sequence that conjugates a single-qubit rotation by collective
   entangling gates;
2. an ancilla-mediated perturbative interaction;
3. a Floquet sequence whose cycle-average Hamiltonian contains $XXXX$;
4. parametrically driven multiqubit interactions in circuit QED.

Coherent four-body spin interactions and four-qubit stabilizer dynamics were
experimentally demonstrated with trapped ions in
[Nature 470, 486–491 (2011)](https://www.nature.com/articles/nature09801).

The present result does not question the feasibility of synthesizing the
operator. It shows that synthesizing it is not enough under a frequency-flat
Markovian dephasing model.

## 11. Interpretation

This test cleanly separates two statements:

- **Coherent gap statement:** $-uXXXX$ separates the target and phase-error
  cat states. This is true.
- **Protection statement:** the larger gap suppresses the simulated phase
  jumps. This is false because their rates are fixed and energy independent.

To turn this proposal into a meaningful protection study, replace the
phenomenological $\mathcal D[Z_i]$ channel with a finite-bandwidth or
frequency-resolved bath and derive its rates from the controlled Hamiltonian.
The no-dephasing reference in the figure shows the maximum fidelity available
if that noise were completely suppressed.

## 12. Reproducing the experiment

From this folder, run

```powershell
C:\Users\sidne\anaconda3\python.exe run_experiment.py
```

Run its verification tests with

```powershell
C:\Users\sidne\anaconda3\python.exe -m pytest -q
```

