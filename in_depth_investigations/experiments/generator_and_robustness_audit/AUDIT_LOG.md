# Didactic audit log: generator specification, noncommutativity, and robustness

## Purpose and immutable boundary

This audit addresses Reviewer 1 items 2 and 5 and Reviewer 2 items 3, 7, 8,
16, 19, 21, and 22. The original `multi_memory_quantum` code was imported
read-only. Every script, table, test, and plot created for this audit lives in
this directory.

The work proceeded in the following order:

1. Reconstructed the Hamiltonian and every Davies jump from the original code.
2. Exported the Hamiltonian, generator, jumps, spectrum, and transition lists.
3. Verified the Gibbs fixed point and numerical nullity.
4. Measured the commutator of the retrieval and added-dephasing generators.
5. Compared exact combined propagation with Lie and Strang splitting.
6. Swept the stabilizer strength and independently ablated the $X$, $Y$, and $Z$ bath sectors.
7. Tested fixed and noise-adapted parity recoveries under asymmetric, correlated, and coherent phase errors.
8. Added a logical splitting and compared a local bath with an exactly sector-preserving two-body bath.
9. Rebuilt the Davies generator for each transverse field and compared it with the old frozen-generator convention.
10. Ran analytic dephasing, dense-versus-sparse propagation, Gibbs, and Choi/CPTP checks.

## 1. What Hamiltonian is actually being studied?

For the two stored patterns, the Hebbian term reduces to

$$
H_{\mathrm{Hebb}}=-(Z_1Z_2+Z_3Z_4).
$$

The coherence-generating term is a four-body stabilizer,

$$
H_{\mathrm{stab}}=-X_1X_2X_3X_4.
$$

The audited family is therefore

$$
H(\lambda)=H_{\mathrm{Hebb}}+\lambda H_{\mathrm{stab}}
=-(Z_1Z_2+Z_3Z_4)-\lambda X_1X_2X_3X_4.
$$

This equation resolves Reviewer 2's terminology objection. For $\lambda>0$
the model is a **stabilizer-assisted Hopfield toy Hamiltonian**. It is not a
pure Hebbian Hamiltonian. At $\lambda=0$ it retains the classical Hebbian
energy landscape but has no energetic preference for the positive cat phase.

### Spectrum at the primary point $\lambda=1$

All three terms in $H(1)$ commute. Let $s_{12}$ and $s_{34}$ be the
eigenvalues of $Z_1Z_2$ and $Z_3Z_4$, and let $x$ be the eigenvalue of
$X_1X_2X_3X_4$. Then

$$
E(s_{12},s_{34},x)=-s_{12}-s_{34}-x.
$$

Collecting equal energies gives:

| Energy $E$ | Degeneracy |
|---:|---:|
| $-3$ | 2 |
| $-1$ | 6 |
| $+1$ | 6 |
| $+3$ | 2 |

The two stored cats are the two ground states. This degeneracy is also why the
thermal generator cannot have two distinct stationary memories when it is
primitive: it relaxes to one Gibbs mixture, not two attractors.

## 2. Fully specified Davies-type generator

For site $i$, axis $a\in\{X,Y,Z\}$, and spectral projectors $\Pi_E$ of
$H$, the energy-resolved coupling is

$$
A_{i,a}(\Delta)=\sum_{E'-E=\Delta}\Pi_{E'}\sigma_i^a\Pi_E.
$$

The weighted jump is

$$
L_{i,a,\Delta}=\sqrt{G_a(\Delta)}A_{i,a}(\Delta),
$$

and the generator is

$$
\mathcal{L}_{\mathrm{ret}}(\rho)
=-i[H,\rho]
+\sum_{i,a,\Delta}
\left(
L_{i,a,\Delta}\rho L_{i,a,\Delta}^{\dagger}
-\frac12\{L_{i,a,\Delta}^{\dagger}L_{i,a,\Delta},\rho\}
\right).
$$

The exact rate convention used by the code is

$$
G_a(\Delta)=\frac{\Gamma_a}{1+e^{\beta\Delta}}.
$$

It obeys

$$
\frac{G_a(\Delta)}{G_a(-\Delta)}=e^{-\beta\Delta},
\qquad
G_a(0)=\frac{\Gamma_a}{2}.
$$

The reported calculations use $\beta=4$ and
$\Gamma_X=\Gamma_Y=\Gamma_Z=1$. These are **per-site, per-axis prefactors**;
$\Gamma=1$ is not the sum over all bath channels. The relative sector weights
are therefore $1:1:1$. The bounded Fermi-like function is a phenomenological
KMS-compatible bath spectrum, not a hardware-derived bosonic spectral density.

### Allowed frequencies and actual rates

| Sector | $\Delta$ | $G(\Delta)$ | Resolved components |
|---|---:|---:|---:|
| $X$ | $-2$ | $0.999664650$ | 4 |
| $X$ | $+2$ | $0.000335350$ | 4 |
| $Y$ | $-4$ | $0.999999887$ | 4 |
| $Y$ | $0$ | $0.5$ | 4 |
| $Y$ | $+4$ | $1.12535\times10^{-7}$ | 4 |
| $Z$ | $-2$ | $0.999664650$ | 4 |
| $Z$ | $+2$ | $0.000335350$ | 4 |

There are 28 weighted jumps in total: 8 from $X$, 12 from $Y$, and 8 from
$Z$. The complete table is `data/bohr_frequencies_and_rates.csv`.

### One explicit jump

For the upward $Z_1$ component at $\Delta=+2$,

$$
L_{1,Z,+2}=\sqrt{G(+2)}
\sum_E\Pi_{E+2}Z_1\Pi_E.
$$

Its bare component has Frobenius norm $2\sqrt{2}$ and its weighted matrix has
32 nonzero entries in the computational basis. For example,

$$
\langle0000|L_{1,Z,+2}|0000\rangle
=\langle0000|L_{1,Z,+2}|1111\rangle
=0.00915628378.
$$

All nonzero entries are in `data/explicit_jump_Z1_delta_plus2.csv`. A separate
canonical cat-eigenbasis list for $X_1$, $Y_1$, and $Z_1$ is in
`data/explicit_site1_transition_list.csv`; it avoids arbitrary rotations within
degenerate eigenspaces.

### Stationarity, nullity, and primitivity evidence

The target Gibbs state is

$$
\rho_\beta=\frac{e^{-\beta H}}{\operatorname{Tr}(e^{-\beta H})}.
$$

The direct residual was

$$
\|\mathcal{L}_{\mathrm{ret}}(\rho_\beta)\|_2
=6.89\times10^{-16}.
$$

The smallest singular values of the $256\times256$ Liouvillian were

$$
3.18\times10^{-16},\quad
1.23493\times10^{-3},\quad
1.48893\times10^{-3},\quad
2.68325\times10^{-3},\ldots
$$

The numerical nullity is one at absolute thresholds $10^{-8}$, $10^{-10}$,
and $10^{-12}$. In addition, local $X$, $Y$, and $Z$ couplings generate the
full physical matrix algebra, so their common commutant is scalar. At finite
temperature all upward and downward rates are positive. Together these are
numerical and algebraic evidence of primitivity and a unique Gibbs fixed point.
Consequently, any memory retention in this model is finite-time metastability,
not asymptotic associative attraction.

### Assumptions that must be stated in the paper

This construction assumes:

- weak system-bath coupling, so the Born expansion is controlled;
- a stationary bath whose state is not appreciably changed by the system;
- a Markov limit with bath correlation time much shorter than relaxation time;
- full secularization, so distinct Bohr-frequency blocks are discarded when their separation is large compared with dissipative linewidths;
- exact grouping of degenerate eigenspaces before resolving the couplings;
- a flat sector prefactor multiplied by the stated bounded KMS rate;
- no Lamb-shift term, no frequency-dependent hardware filter, and no non-Markovian memory.

These assumptions delimit the claims. In particular, the full-secular
assumption becomes delicate in the transverse-field scan below.

## 3. The retrieval and phase generators do not commute

The added phase channel is

$$
\mathcal{L}_{\phi}(\rho)
=\kappa_\phi\sum_{i=1}^4(Z_i\rho Z_i-\rho),
\qquad \kappa_\phi=0.12.
$$

Direct construction of both $256\times256$ superoperators gives

$$
\|[\mathcal{L}_{\mathrm{ret}},\mathcal{L}_{\phi}]\|_F=21.5441,
$$

$$
\|[\mathcal{L}_{\mathrm{ret}},\mathcal{L}_{\phi}]\|_2=5.75742,
$$

and the normalized Frobenius ratio is $0.0219067$. It is therefore incorrect
to extend an isolated-dephasing cadence theorem to the combined model without
an additional argument.

For one time step $h$, the exact propagator is

$$
T_{\mathrm{exact}}(h)=e^{h(\mathcal{L}_{\mathrm{ret}}+\mathcal{L}_\phi)}.
$$

The first-order and Strang approximations are

$$
T_{\mathrm{Lie}}(h)=e^{h\mathcal{L}_\phi}e^{h\mathcal{L}_{\mathrm{ret}}},
$$

$$
T_{\mathrm{Strang}}(h)
=e^{h\mathcal{L}_\phi/2}e^{h\mathcal{L}_{\mathrm{ret}}}
e^{h\mathcal{L}_\phi/2}.
$$

For the balanced stored-memory superposition, the one-step trace-distance
errors were:

| $h$ | Lie | Strang |
|---:|---:|---:|
| $0.5$ | $0.121970$ | $0.0430995$ |
| $0.25$ | $0.0492897$ | $0.0109082$ |
| $0.125$ | $0.0163578$ | $0.00204675$ |
| $0.0625$ | $0.00477273$ | $0.000317973$ |

![Splitting audit](figures/splitting-error.png)

The production simulation already exponentiates the **combined** generator
between feedback operations, which is the correct numerical convention. The
necessary manuscript revision is to narrow the analytic cadence theorem to
isolated dephasing and treat the combined-model cadence as a numerical result.

The exact one-cycle map

$$
\mathcal{E}_{\mathrm{cyc}}
=\mathcal{R}_{Z_1}\circ
e^{0.25(\mathcal{L}_{\mathrm{ret}}+\mathcal{L}_\phi)}
$$

has trace-preservation residual $2.11\times10^{-15}$, minimum Choi eigenvalue
$-4.39\times10^{-16}$, and unnormalized Choi trace 16. Thus the negative
eigenvalue is roundoff, not a CP violation.

## 4. Stabilizer-strength sweep

The input is memory $A$ after independent bit flips with $p_X=0.08$. Its cat
fidelity and correct classical-label population are both $0.716434$.

| $\lambda$ | Peak cat fidelity | Final cat fidelity | Peak label population | Final cat-manifold population |
|---:|---:|---:|---:|---:|
| $0$ | $0.716434$ | $0.422487$ | $0.850710$ | $0.499665$ |
| $0.5$ | $0.835273$ | $0.830113$ | $0.850792$ | $0.981355$ |
| $1$ | $0.850328$ | $0.847232$ | $0.850638$ | $0.998994$ |
| $2$ | $0.850710$ | $0.848698$ | $0.850710$ | $0.999329$ |

At $\lambda=0$, the bath retrieves the **classical label** but does not improve
cat fidelity. Quantum-state improvement begins only after the stabilizer is
added and saturates near $\lambda\simeq1$. This is direct evidence for the
revised name “stabilizer-assisted Hopfield toy model.”

## 5. What do the $X$, $Y$, and $Z$ bath sectors do?

A bath-sector ablation at $\lambda=1$, with no separately added phase channel,
gives:

| Bath | Peak correct-label population | Peak cat fidelity | Final cat fidelity |
|---|---:|---:|---:|
| $X$ only | $0.850710$ | $0.850710$ | $0.848699$ |
| $X+Z$ | $0.850710$ | $0.850424$ | $0.848414$ |
| $X+Y$ | $0.849829$ | $0.849336$ | $0.848499$ |
| $X+Y+Z$ | $0.850638$ | $0.850328$ | $0.847232$ |
| $Z$ only | $0.716434$ | $0.716434$ | $0.716194$ |

The mechanistic interpretation is now explicit:

- $X$ jumps change computational populations and perform the basic label retrieval.
- $Z$ jumps change the $XXXX$ cat parity without changing computational labels.
- $Y=iXZ$ changes both and can also accelerate unwanted inter-label mixing.
- a $Z$-only bath cannot retrieve a bit-flip-corrupted population.

With the external dephasing rate $\kappa_\phi=0.12$ restored, $X$-only
dynamics still reach label population $0.850710$, but cat fidelity never exceeds
its input value and falls to $0.424546$ at $t=8$. Adding the $Z$ sector with
$\Gamma_Z=1$ raises the peak cat fidelity to $0.768153$ while leaving the peak
label population unchanged. In contrast, setting all three sectors to one
gives peak cat fidelity $0.726734$ and peak label population $0.787670$ because
the $Y$ sector increases label mixing. Therefore “retrieval” and “phase repair”
must not be represented by a single undifferentiated $\Gamma_{\mathrm{ret}}$.

![Stabilizer and bath-sector audit](figures/lambda-and-sector-audit.png)

![Bath-sector rate sweep with external dephasing](figures/sector-rate-sweep.png)

## 6. Asymmetric, correlated, and coherent phase noise

The primary code encoding is

$$
V|0_L\rangle=|C_A\rangle,
\qquad
V|1_L\rangle=|C_B\rangle.
$$

For commuting Pauli-$Z$ jump channels, a jump $Z_E$ at rate $\kappa_E$ over a
cycle $\tau$ is exactly a binary Pauli channel with

$$
p_E(\tau)=\frac{1-e^{-2\kappa_E\tau}}{2}.
$$

Multiple independent and correlated jump mechanisms are combined by XOR
convolution of their error masks. Coherent drift is included as

$$
U_d(\tau)=\exp\left(-i\tau\sum_i\delta_i Z_i\right).
$$

For an odd-parity correction $C$, the recovery is

$$
\mathcal{R}_C(\rho)=P_+\rho P_++CP_-\rho P_-C^\dagger,
\qquad
P_\pm=\frac{I\pm XXXX}{2}.
$$

The encoded logical channel is

$$
\Lambda_C=V^\dagger\mathcal{R}_C\circ\mathcal{N}\circ V.
$$

All eight odd $Z$ masks were enumerated. For Pauli noise, choosing the mask
with maximum entanglement fidelity is the finite maximum-likelihood coset
decision. For coherent drift it is more accurately called the best member of
the same finite recovery class; it is not an arbitrary CPTP optimum.

The table reports $F_e$ after 32 cycles of length $\tau=0.25$, so the total
time is $t=8$. A mask `1000` denotes $Z_1$, and `0001` denotes $Z_4$.

| Noise scenario | Fixed $Z_1$ | Best finite recovery | Best mask |
|---|---:|---:|---:|
| Symmetric local, all rates $0.12$ | $0.510747$ | $0.510747$ | degenerate |
| Left pair dominant | $0.691446$ | $0.691446$ | `0100` |
| Right pair dominant | $0.501144$ | $0.663140$ | `0001` |
| Undetected logical correlation | $0.510747$ | $0.510747$ | degenerate |
| Coherent right-pair drift | $0.537902$ | $0.538652$ | `0001` |
| Mixed nonuniform noise | $0.519240$ | $0.519240$ | `0100` |

The symmetric result exactly reproduces the isolated two-memory formula

$$
F_e(t)=\frac{1+e^{-4\kappa_\phi t}}{2}=0.5107468
$$

at $\kappa_\phi=0.12$ and $t=8$.

The right-pair-dominant case is the decisive robustness example: fixed $Z_1$
is poorly matched to the noise, while the finite ML choice raises $F_e$ by
$0.161996$. Correlated logical errors remain invisible to the one-bit parity
record, and coherent errors are not generally reducible to an ML Pauli
decision.

Every logical channel has trace-preservation error below $1.5\times10^{-15}$,
minimum Choi eigenvalue no smaller than $-3.4\times10^{-31}$, and code leakage
below $3\times10^{-16}$.

![Recovery robustness](figures/recovery-robustness.png)

No semidefinite program was run. The present environment has no dedicated
channel-SDP dependency, and an arbitrary interleaved CPTP optimum is a different
optimization problem from the finite Pauli decision tested here. This omission
is explicit rather than silently equating finite ML with global optimality.
Likewise, the seven listed noise cases are targeted stress tests, not a sampled
fabrication-disorder ensemble and not a disorder-averaged robustness claim.

## 7. Logical splitting and a sector-preserving dissipator

Define the primary logical operator

$$
Z_L=Z_1Z_3,
$$

which has eigenvalue $+1$ on memory $A$ and $-1$ on memory $B$. We added

$$
H_\delta=H+\delta Z_L.
$$

The original local $X/Y/Z$ bath mixes the two $Z_L$ sectors and, because
$\delta>0$ makes memory $B$ lower in energy, drives the population toward $B$.
Both initial labels are propagated so this thermodynamic bias is not confused
with retrieval. The exact two-label numbers are recorded in
`data/logical_splitting_and_symmetry.csv`.

As a control, we constructed energy-resolved jumps from

$$
\{Z_1,Z_2,Z_3,Z_4,X_1X_3,X_2X_4,Y_1Y_3,Y_2Y_4\}.
$$

Every coupling commutes with $Z_L$, so the resulting dissipator preserves the
logical sector exactly. Starting from either exact memory, it retains
correct-minus-wrong contrast $0.999665$ for all tested
$\delta\in\{0,0.02,0.05,0.1\}$, with the small deficit entirely from thermal
population outside the two cat states.

This conservation has a cost. Independent $X$ corruption changes $Z_L$ for a
subset of errors, and a $Z_L$-preserving bath cannot return those components to
the original sector. We therefore also propagated corrupted cues for both
labels at $p_X=0.08$. Symmetrically for $A$ and $B$, correct-label population
rises only from $0.716434$ to $0.727268$ and cat fidelity rises to $0.727024$;
wrong-label population is $0.021668$ and total cat-manifold population is
$0.748684$ at $t=8$. The improvement is real but much smaller than the
unconstrained $X/Y/Z$ bath because cross-sector cue components are conserved.
The complete results are in `data/symmetry_preserving_corrupted_cues.csv`.
This is a bounded tradeoff check, not a claim that the sector-preserving bath
corrects arbitrary cues.

This control proves sector conservation, but it changes the physics: it uses
two-body couplings, makes the full dynamics nonprimitive across logical
sectors, and cannot repair cue components that cross those sectors. It is
therefore a useful symmetry control, not evidence that the original local bath
has scalable associative basins or that protected-sector cooling solves recall.

![Logical splitting and symmetry-preserving control](figures/logical-splitting-symmetry.png)

## 8. Transverse field: frozen versus rebuilt Davies generator

For

$$
H_\Omega=H-\Omega\sum_iX_i,
$$

the Davies operators must be rebuilt from the spectral projectors of
$H_\Omega$. Reusing the $\Omega=0$ jumps while changing only the coherent
Hamiltonian is an algorithmic perturbation, not a thermal Davies model.

The audit compares both conventions:

| $\Omega$ | Convention | Jump count | Gibbs residual | Peak cat fidelity |
|---:|---|---:|---:|---:|
| $0$ | either | 28 | $9.23\times10^{-16}$ | $0.850328$ |
| $0.001$ | frozen | 28 | $1.50\times10^{-3}$ | $0.850326$ |
| $0.001$ | rebuilt full secular | 168 | $2.06\times10^{-14}$ | $0.849577$ |
| $0.05$ | frozen | 28 | $7.64\times10^{-2}$ | $0.844963$ |
| $0.05$ | rebuilt full secular | 84 | $1.18\times10^{-13}$ | $0.839275$ |
| $0.2$ | frozen | 28 | $0.383327$ | $0.794646$ |
| $0.2$ | rebuilt full secular | 84 | $8.93\times10^{-14}$ | $0.749221$ |

![Transverse-generator audit](figures/transverse-generator-consistency.png)

Rebuilding is computationally easy for four qubits and restores Gibbs
stationarity. However, the jump count changes discontinuously from 28 at
$\Omega=0$ to 168 at $\Omega=0.001$ because exact degeneracies and nearly equal
Bohr frequencies are split. When those splittings are comparable to linewidths,
full secularization itself is not uniformly valid. A defensible revision is:

1. remove the frozen-generator transverse scan from the main evidence;
2. report rebuilt-generator results only where frequency separations exceed dissipative linewidths;
3. use a partial-secular or coarse-grained master equation in the small-$\Omega$ crossover;
4. describe any frozen-generator scan only as an algorithmic control, not a thermal model.

## 9. Independent numerical validation

The following checks were executed:

- Pure four-site dephasing predicts complementary-cat coherence

$$
\frac{|\rho_{0000,1111}(t)|}{|\rho_{0000,1111}(0)|}
=e^{-8\kappa_\phi t}.
$$

The maximum numerical error over 21 time points was $1.67\times10^{-16}$.

- Dense `expm` and sparse `expm_multiply` agreed on a combined-generator state
  after $t=0.25$ to vector norm $1.53\times10^{-16}$.
- A separately diagonalized Liouvillian propagator was also compared with the
  sparse Krylov result. The error was $1.71\times10^{-15}$ and the eigenvector
  matrix condition number was $8.76$, so the agreement is not an artifact of an
  unreported ill-conditioned basis.
- The exact feedback cycle passed a full $16$-dimensional Choi/CPTP check.
- All finite logical recovery channels passed $2$-dimensional Choi/CPTP and leakage checks.
- The Gibbs residual and nullity were evaluated directly from the exported matrix.
- Eleven automated tests pass.
- Python, OS, NumPy, SciPy, and Matplotlib versions are archived in `data/environment.json`.

The exact generator artifacts are machine-readable:

- `data/hamiltonian_lambda1.npy`;
- `data/retrieval_liouvillian_lambda1.npz`;
- `data/davies_jump_operators_lambda1.npz`;
- `data/machine_readable_model.json`.

## 10. Reproduction record

The final commands were:

```powershell
python -m pytest -q
python run_audit.py
```

The test result was `11 passed`. All displayed numbers are regenerated from
`data/summary.json`; no values were entered into the simulation by hand.
