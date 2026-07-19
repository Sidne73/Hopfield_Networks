# Lossy-ancilla control of the four-qubit cat memory

## 1. Objective

The stored state considered here is

$$
|C_+\rangle=\frac{|0011\rangle+|1100\rangle}{\sqrt 2}.
$$

The ambient noise in the original simulation consists of independent
computational-basis dephasing channels,

$$
L_{\phi,i}=\sqrt{\gamma_\phi}\,Z_i,
\qquad i=1,\ldots,4.
$$

The previous open-loop Hamiltonian control could rotate the system but could
not remove the entropy deposited by this Markovian bath. The lossy-ancilla
protocol adds both a coherent, error-selective coupling and a controlled
entropy sink. Its purpose is to continually convert the phase-error cat state
back into the target state.

The code performs an exact simulation of the combined four-qubit system and a
two-level ancilla. No effective correction jump is inserted into the numerical
model: it emerges from the coherent coupling and explicit ancilla decay.

## 2. How local dephasing damages the cat memory

Define the orthogonal phase-error state

$$
|C_-\rangle=\frac{|0011\rangle-|1100\rangle}{\sqrt 2}.
$$

Every physical phase error maps the target into this same state, up to an
irrelevant global sign:

$$
Z_i|C_+\rangle=\pm|C_-\rangle,
\qquad
Z_i|C_-\rangle=\pm|C_+\rangle.
$$

Consequently, four independent local dephasing channels act as a logical
two-state randomization between $|C_+\rangle$ and $|C_-\rangle$. If the
state is initially $|C_+\rangle$, their direct contribution to the target
fidelity satisfies

$$
\left.\frac{dF}{dt}\right|_{t=0}
=\sum_{i=1}^4\gamma_\phi
\left(
|\langle C_+|Z_i|C_+\rangle|^2-1
\right)
=-4\gamma_\phi.
$$

The individual density-matrix coherence
$\rho_{0011,1100}$ decays at rate $8\gamma_\phi$, because each Lindblad
term contributes $-2\gamma_\phi\rho_{0011,1100}$.

## 3. Relevant energy gap

The cat-memory stabilizer Hamiltonian used by the project is

$$
H_{\mathrm{mem}}
=-J\left(
Z_1Z_2-Z_2Z_3+Z_3Z_4+X_1X_2X_3X_4
\right).
$$

The first three stabilizers have the desired eigenvalues for both cat states.
The two states differ only in their eigenvalue under
$S_X=X_1X_2X_3X_4$:

$$
S_X|C_+\rangle=+|C_+\rangle,
\qquad
S_X|C_-\rangle=-|C_-\rangle.
$$

It follows that

$$
E_+=-4J,
\qquad
E_-=-2J,
\qquad
E_--E_+=2J.
$$

The ancilla transition frequency is therefore chosen as

$$
\omega_a=2J.
$$

This makes the states $|C_-,g\rangle$ and $|C_+,e\rangle$ resonant:

$$
E_-+0=E_++\omega_a=-2J.
$$

The numerical convention is $J=\gamma=1$, where $\gamma$ is the
engineered retrieval rate, so the implementation uses $\omega_a=2$.

## 4. Joint system-ancilla Hamiltonian

Let $|g\rangle$ and $|e\rangle$ be the ground and excited ancilla states,
and define

$$
\sigma_+=|e\rangle\langle g|,
\qquad
\sigma_-=|g\rangle\langle e|,
\qquad
\tau_-=|C_+\rangle\langle C_-|.
$$

The complete controlled Hamiltonian is

$$
H_{\mathrm{tot}}
=H_{\mathrm{mem}}\otimes I_a
+\omega_a I_s\otimes|e\rangle\langle e|
+g\left(
\tau_-\otimes\sigma_+
+\tau_-^\dagger\otimes\sigma_-
\right).
$$

Only the last line distinguishes the controlled and uncontrolled simulations.
The coupling is Hermitian and implements the resonant exchange

$$
|C_-,g\rangle
\overset{g}{\longleftrightarrow}
|C_+,e\rangle.
$$

The target with a ground-state ancilla is dark under this interaction:

$$
H_{\mathrm{int}}|C_+,g\rangle=0.
$$

Thus the controller does not continually drive the correctly stored state out
of the target subspace.

## 5. Ancilla loss makes the correction irreversible

The ancilla is coupled to a cold, lossy reservoir through

$$
L_a=\sqrt{\kappa_a}\,I_s\otimes\sigma_-.
$$

After the coherent exchange creates $|C_+,e\rangle$, the decay step is

$$
|C_+,e\rangle
\overset{\kappa_a}{\longrightarrow}
|C_+,g\rangle.
$$

Combining the two stages gives the autonomous cycle

$$
|C_+,g\rangle
\overset{Z_i}{\longrightarrow}
|C_-,g\rangle
\overset{g}{\longrightarrow}
|C_+,e\rangle
\overset{\kappa_a}{\longrightarrow}
|C_+,g\rangle.
$$

The emitted ancilla excitation carries away the error entropy. This is the
ingredient absent from an unconditional system-only Hamiltonian.

## 6. Adiabatic-elimination derivation

The code retains the ancilla exactly, but eliminating a rapidly damped ancilla
explains the effective correction rate. On resonance, write the amplitudes in
the active two-state sector as $c_-(t)$ for $|C_-,g\rangle$ and
$c_e(t)$ for $|C_+,e\rangle$. Ignoring the other baths momentarily,

$$
\dot c_-=-igc_e,
\qquad
\dot c_e=-igc_- -\frac{\kappa_a}{2}c_e.
$$

When the ancilla relaxes faster than its population changes,
$\dot c_e\simeq0$, so

$$
c_e\simeq-\frac{2ig}{\kappa_a}c_-.
$$

Substitution gives

$$
\dot c_-\simeq-\frac{2g^2}{\kappa_a}c_-.
$$

The error-state population therefore decays at the effective rate

$$
\Gamma_{\mathrm{corr}}\simeq\frac{4g^2}{\kappa_a},
$$

corresponding to the reduced-system jump operator

$$
L_{\mathrm{corr}}
=\sqrt{\Gamma_{\mathrm{corr}}}
|C_+\rangle\langle C_-|.
$$

For the parameters used below, $g=2\gamma$ and
$\kappa_a=8\gamma$, this estimate gives
$\Gamma_{\mathrm{corr}}\simeq2\gamma$. The exact simulation is retained
because finite ancilla population, the retrieval bath, and all other system
levels are omitted by the reduced estimate.

As an additional consistency check, suppose only the logical dephasing and
effective correction are retained. With $q=4\gamma_\phi$, the target
population follows

$$
\dot p_+=(q+\Gamma_{\mathrm{corr}})p_- -qp_+,
$$

and hence

$$
p_+^{(\mathrm{ss})}
=\frac{\Gamma_{\mathrm{corr}}+4\gamma_\phi}
{\Gamma_{\mathrm{corr}}+8\gamma_\phi}.
$$

This formula is only a two-state guide; the reported numbers below come from
the full 32-dimensional Hilbert space.

## 7. Full master equation simulated in the code

The joint density matrix obeys

$$
\dot\rho=-i[H_{\mathrm{tot}},\rho]
+\sum_\mu\mathcal D[L_{\mathrm{th},\mu}\otimes I_a]\rho
+\sum_{i=1}^4\mathcal D[\sqrt{\gamma_\phi}Z_i\otimes I_a]\rho
+\mathcal D[L_a]\rho,
$$

where

$$
\mathcal D[L]\rho
=L\rho L^\dagger
-\frac12\{L^\dagger L,\rho\}.
$$

The energy-resolved operators $L_{\mathrm{th},\mu}$ are exactly the same
engineered retrieval bath used in the first simulation. Ambient relaxation is
disabled, matching the naive-control comparison; ambient pure dephasing is
retained.

The four-qubit Hilbert-space dimension is 16 and the ancilla dimension is 2,
so the joint density matrix is $32\times32$. Its vectorized Liouvillian has
dimension $1024\times1024$. Time evolution is evaluated with sparse matrix
exponentials (`scipy.sparse.linalg.expm_multiply`), not Euler integration.

The reported system fidelity ignores the ancilla state:

$$
F(t)=\operatorname{Tr}
\left[
(|C_+\rangle\langle C_+|\otimes I_a)\rho(t)
\right].
$$

The initial four-qubit state is the mean of the same 24 Haar-random pure states
with seed 17 used in the naive-control experiment. The ancilla starts in
$|g\rangle$. Both trajectories use precisely the same initial density
matrix and baths. In the uncontrolled case, only $g$ is set effectively to
zero; the decoupled ground-state ancilla cannot affect the system.

## 8. Parameters

| Quantity | Symbol | Value |
|---|---:|---:|
| Stabilizer energy scale | $J$ | $1\gamma$ |
| Retrieval inverse temperature | $\beta_c$ | 2 |
| Engineered retrieval rate | $\gamma$ | 1 |
| Local dephasing rate | $\gamma_\phi$ | $0.12\gamma$ |
| Ancilla frequency | $\omega_a$ | $2\gamma$ |
| Coherent correction coupling | $g$ | $2\gamma$ |
| Ancilla decay rate | $\kappa_a$ | $8\gamma$ |
| Evolution time | $T$ | $8/\gamma$ |
| Stored time points |  | 161 |
| Random initial states |  | 24 |

The choice $\kappa_a=4g$ keeps the ancilla appreciably faster than the
coherent exchange while producing a visible correction rate. No numerical
control optimization was used.

## 9. Fidelity evolution

![Fidelity comparison and ancilla excitation](figures/lossy-ancilla-fidelity-comparison.png)

The upper panel compares the system fidelity with and without the correction
coupling. The lower panel shows that the ancilla excited-state population
remains below one percent. The lossy mode is therefore acting as a rapidly
emptied entropy channel rather than storing a large part of the system state.

## 10. Numerical results

| Metric | No ancilla coupling | Lossy-ancilla control | Absolute change |
|---|---:|---:|---:|
| Initial mean fidelity | 0.0598406 | 0.0598406 | 0 |
| Final fidelity at $8/\gamma$ | 0.7906060 | 0.8145522 | **+0.0239463** |
| Time-averaged fidelity | 0.6939488 | 0.7145546 | **+0.0206059** |
| Peak ancilla excitation | 0 | 0.0094482 | +0.0094482 |

The final fidelity increases by about 3.03% relative to the uncontrolled final
value. The absolute gain is approximately 36 times the
$6.60\times10^{-4}$ final-fidelity improvement reported for the earlier
optimized uniform one-qubit Hamiltonian control.

## 11. Experimental interpretation

The operator $\tau_-=|C_+\rangle\langle C_-|$ should be interpreted as an
effective, error-selective sideband interaction rather than necessarily as a
single native four-body circuit element. Two practical routes are:

1. **Trapped ions.** A Mølmer-Sørensen entangling operation maps the
   $X_1X_2X_3X_4$ stabilizer onto an auxiliary ion. A conditional correction
   maps the negative stabilizer sector to the positive sector, after which
   optical pumping resets the auxiliary ion. Repeating this sequence realizes
   digital stabilizer pumping.
2. **Superconducting circuits.** A readout resonator or deliberately lossy
   transmon supplies the ancilla. Multitone parametric drives generate a
   sideband resonant between $|C_-,g\rangle$ and $|C_+,e\rangle$, while
   the resonator linewidth supplies $\kappa_a$. The resonance frequency and
   drive phase select the desired correction direction.

Because the simulated ambient noise contains only phase errors, a single
stabilizer syndrome is sufficient after the retrieval bath has brought the
state into the cat codespace. A model including bit flips or leakage would
need additional syndrome-selective correction channels.

Important experimental imperfections not included here are finite-temperature
ancilla excitation, dephasing of the ancilla, drive detuning, imperfect
selectivity of $\tau_-$, and additional system decay introduced by the
coupler. These are natural parameters for a follow-up robustness study.

Relevant laboratory precedents for the required ingredients include
[four-qubit stabilizer pumping and coherent four-body interactions with
trapped ions](https://www.nature.com/articles/nature09801),
[autonomous entanglement stabilization with superconducting qubits and a
lossy reservoir](https://www.nature.com/articles/nature12802), and
[weight-four joint parity measurement in a tunable superconducting
circuit](https://www.nature.com/articles/s41467-024-47379-1). These experiments
do not implement this exact four-qubit Hopfield memory, but they separately
demonstrate the principal control, reset, and syndrome-selectivity ingredients
assumed by the model.

## 12. Reproducing the calculation

From this directory, run

```powershell
C:\Users\sidne\anaconda3\python.exe run_experiment.py
```

This regenerates
`figures/lossy-ancilla-fidelity-comparison.png` and prints all table values.

Run the focused verification suite with

```powershell
C:\Users\sidne\anaconda3\python.exe -m pytest -q
```

The tests check the direction of the correction transition, physicality of
the joint initial state, trace preservation, exact equivalence at zero
coupling, and improvement of both final and time-averaged fidelity.
