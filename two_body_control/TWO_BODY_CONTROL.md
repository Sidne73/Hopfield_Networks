# Two-body pair-flip realization

## 1. Control proposal

This experiment tests an experimentally easier two-body forcing intended to
produce a logical four-qubit coupling through virtual transitions:

$$
H_2=g_2(X_1X_2+X_3X_4).
$$

Only one external amplitude, $g_2$, is varied. Pair-$XX$ interactions are much
closer to the native interactions of trapped-ion and parametrically coupled
superconducting-qubit platforms than a direct $XXXX$ term.

The numerical comparison contains:

1. no phase-decoherence term and no external control;
2. Markovian phase dephasing without external control;
3. the same dephasing with the static pair-$XX$ control.

The tested perturbative coupling, $g_2=0.1\gamma$, decreases rather than
increases fidelity. The derivation below explains why the desired virtual
four-body term is accompanied by real leakage, while the desired term itself
cannot suppress the fixed Markovian dephasing channel.

## 2. Code subspace and Ising penalty

Use the logical basis

$$
|0_L\rangle=|0011\rangle,
\qquad
|1_L\rangle=|1100\rangle.
$$

The target is

$$
|C_+\rangle
=\frac{|0_L\rangle+|1_L\rangle}{\sqrt2}.
$$

The $Z$-type portion of the memory Hamiltonian is

$$
H_Z=-J(Z_1Z_2-Z_2Z_3+Z_3Z_4).
$$

Both logical basis states have energy

$$
E_L=-3J.
$$

Define the two pair flips

$$
A=X_1X_2,
\qquad
B=X_3X_4,
$$

so that

$$
H_2=g_2(A+B).
$$

Acting once on $|0_L\rangle$ produces

$$
A|0011\rangle=|1111\rangle,
\qquad
B|0011\rangle=|0000\rangle.
$$

Both intermediate states have $H_Z$ energy $-J$, and therefore lie

$$
\Delta_Z=2J
$$

above the logical subspace. The same two intermediate states connect back to
$|1_L\rangle$.

## 3. Second-order effective Hamiltonian

Let $P$ project onto
$\operatorname{span}\{|0_L\rangle,|1_L\rangle\}$ and let $Q=I-P$.
Because a single pair flip leaves the logical subspace,

$$
PH_2P=0.
$$

The leading logical action is second order:

$$
H_{\mathrm{eff}}^{(2)}
=PH_2Q
\frac{1}{E_L-QH_ZQ}
QH_2P.
$$

Each virtual path has denominator

$$
E_L-E_{\mathrm{int}}=-2J.
$$

There are two paths connecting the logical basis states:

$$
|0011\rangle
\xrightarrow{A}|1111\rangle
\xrightarrow{B}|1100\rangle,
$$

and

$$
|0011\rangle
\xrightarrow{B}|0000\rangle
\xrightarrow{A}|1100\rangle.
$$

Their off-diagonal amplitudes sum to

$$
2\frac{g_2^2}{-2J}=-\frac{g_2^2}{J}.
$$

Two return paths generate the same diagonal energy shift. Thus, within the
logical subspace,

$$
H_{\mathrm{eff}}^{(2)}
=-\frac{g_2^2}{J}(I_L+X_L),
$$

where

$$
X_L=|0_L\rangle\langle1_L|+|1_L\rangle\langle0_L|.
$$

Since the physical operator $X_1X_2X_3X_4$ acts as $X_L$ in this subspace,
discarding the irrelevant identity shift gives

$$
H_{\mathrm{eff}}^{(2)}
\simeq-\frac{g_2^2}{J}X_1X_2X_3X_4.
$$

This is the desired virtual four-body interaction.

## 4. Why the approximation is imperfect

The effective derivation assumes

$$
g_2\ll2J.
$$

Even in that regime, the exact eigenstates contain intermediate-state
admixtures of amplitude

$$
O\left(\frac{g_2}{2J}\right),
$$

and leakage population of order

$$
O\left(\frac{g_2^2}{4J^2}\right).
$$

This leakage is a first-order action of the physical Hamiltonian followed by a
second-order population penalty. It is absent from the ideal projected
Hamiltonian but present in the exact 16-dimensional simulation.

The full memory Hamiltonian already contains the direct term

$$
-JX_1X_2X_3X_4.
$$

Therefore, in this experiment the pair coupling adds a weak virtual
reinforcement to an existing logical stabilizer while also opening leakage
paths. This is the correct test of the pair coupling as an *external control*
for the existing simulation. A hardware construction that entirely replaces
the native $XXXX$ stabilizer would be a different memory-Hamiltonian model.

## 5. Interaction with Markovian dephasing

The ambient phase noise remains

$$
\sum_{i=1}^4
\mathcal D[\sqrt{\gamma_\phi}Z_i]\rho.
$$

Its rates do not depend on the virtual logical energy gap. As demonstrated by
the direct coherent-control experiment, an additional $XXXX$ Hamiltonian
cannot change target populations under this frequency-flat noise model.

Consequently, the effective part

$$
-\frac{g_2^2}{J}XXXX
$$

provides no dephasing suppression here, while the exact unprojected pair terms
still move population out of the memory subspace. The expected balance is
therefore neutral at the projected level and negative once leakage is
included.

## 6. Full numerical dynamics

The controlled master equation is

$$
\dot\rho
=-i[H_{\mathrm{mem}}+H_2,\rho]
+\sum_\mu\mathcal D[L_{\mathrm{th},\mu}]\rho
+\sum_{i=1}^4
\mathcal D[\sqrt{\gamma_\phi}Z_i]\rho.
$$

The engineered retrieval jumps are constructed from the original memory
Hamiltonian and then kept fixed. This ensures the result measures the effect
of the external pair Hamiltonian rather than a simultaneous redesign of the
reservoir.

The ideal reference removes the $Z_i$ phase-dephasing jumps and sets
$H_2=0$. The noisy uncontrolled curve retains the jumps but also sets
$H_2=0$. All three curves use exactly the same initial ensemble and are
propagated with sparse matrix exponentials.

## 7. Parameters

| Quantity | Symbol | Value |
|---|---:|---:|
| Ising/stabilizer scale | $J$ | $1\gamma$ |
| Retrieval inverse temperature | $\beta_c$ | 2 |
| Engineered retrieval rate | $\gamma$ | 1 |
| Phase-dephasing rate | $\gamma_\phi$ | $0.12\gamma$ |
| Pair-control strength | $g_2$ | $0.1\gamma$ |
| Perturbative ratio | $g_2/(2J)$ | 0.05 |
| Estimated logical coupling | $g_2^2/J$ | $0.01\gamma$ |
| Total time | $T$ | $8/\gamma$ |
| Time points |  | 161 |
| Initial states |  | 24 Haar-random pure states |
| Random seed |  | 17 |

The value $g_2=0.1\gamma$ was chosen so the perturbative derivation is
well-controlled. No optimization was applied.

## 8. Fidelity evolution

![Two-body-control fidelity comparison](figures/two-body-fidelity.png)

The controlled trajectory falls slightly below the noisy uncontrolled curve.
The difference approaches a negative plateau rather than showing a transient
coherent advantage.

## 9. Numerical results

| Metric | No phase dephasing | Dephasing, uncontrolled | Dephasing with pair $XX$ |
|---|---:|---:|---:|
| Initial mean fidelity | 0.0598406 | 0.0598406 | 0.0598406 |
| Final fidelity at $8/\gamma$ | 0.9268107 | 0.7906060 | **0.7720684** |
| Time-averaged fidelity | 0.7952360 | 0.6939488 | **0.6797191** |

The control changes the final fidelity by

$$
\Delta F(8/\gamma)=-0.0185375
$$

and the time average by

$$
\Delta\overline F=-0.0142297.
$$

The maximum improvement at any stored time is zero, while the minimum
trajectory difference is $-0.0185375$. Thus the tested static two-body
forcing is consistently detrimental for this model.

## 10. Experimental implementation

Pair-$XX$ interactions are experimentally simpler than native four-body
operators:

- trapped-ion Mølmer-Sørensen interactions naturally generate collective
  pair couplings and can isolate selected pairs through pulse shaping;
- superconducting circuits can generate $XX$ or pair-creation interactions
  using tunable couplers and parametric modulation;
- Rydberg and neutral-atom platforms can synthesize effective pair flips with
  driven blockade interactions.

The collective entangling mechanism underlying trapped-ion pair interactions
was introduced in
[Physical Review Letters 82, 1835 (1999)](https://journals.aps.org/prl/abstract/10.1103/PhysRevLett.82.1835).
Coherent four-body dynamics assembled from multiqubit trapped-ion operations
was demonstrated in
[Nature 470, 486–491 (2011)](https://www.nature.com/articles/nature09801).

The negative numerical result is therefore not an experimental-feasibility
problem. It is a model-design problem: the available two-body interaction does
not provide an entropy-removal mechanism and introduces leakage.

## 11. How this proposal could become useful

There are three physically distinct modifications worth testing:

1. **Frequency-dependent ambient bath.** Re-derive the dephasing transition
   rates from the full controlled Hamiltonian. Then the virtual gap may
   suppress bath-induced transitions.
2. **Stronger code-space penalty.** Increase the fixed $H_Z$ scale relative to
   $g_2$, reducing leakage while holding the desired effective coupling fixed
   through a larger absolute drive. This requires separating the penalty scale
   from the original memory scale.
3. **Dissipative removal of leakage.** Combine pair control with a resettable
   ancilla or stabilizer pump. The pair interaction then supplies experimentally
   convenient coherent connectivity while the reservoir supplies direction
   and entropy removal.

Without one of these changes, weakening $g_2$ merely makes both the unwanted
leakage and desired virtual $XXXX$ effect vanish, while strengthening $g_2$
increases leakage.

## 12. Reproducing the experiment

From this folder, run

```powershell
C:\Users\sidne\anaconda3\python.exe run_experiment.py
```

Run its verification tests with

```powershell
C:\Users\sidne\anaconda3\python.exe -m pytest -q
```

