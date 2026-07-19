# Primary four-qubit reviewer diagnostics: complete experiment log

## Purpose and status

This experiment answers the reviewer's primary-model requests concerning exhaustive recall basins, honest retrieval gains, process-level quantum-memory metrics, complex coherence, feedback-cycle synchronization, Liouvillian modes, numerical validation, control ablations, and decoder information.

The main conclusion is stricter than the original manuscript claim:

> The parity controller improves finite-time retention and suppresses leakage, but the present symmetric four-qubit model does **not** demonstrate a nonzero operational associative-recall basin. For every one-error cue, the output assigns exactly equal weight to the two stored labels.

That distinction is visible only after separating three questions:

1. Does control outperform passive evolution?
2. Does the final state improve on the corrupted input?
3. Does the dynamics recover the *correct label*, rather than merely repopulate the two-memory manifold?

The answer is yes to the first question for the tested conditions, sometimes yes to the second, and no to the third for every nontrivial exact error radius.

## Chronological work log

### Step 1: freeze the original model

I imported the validated code in `../multi_memory_quantum` without modifying it. This prevents a reviewer-specific diagnostic from silently changing the model that generated the submitted results.

The physical code words are

$$
|C_A\rangle=\frac{|0000\rangle+|1111\rangle}{\sqrt{2}},
\qquad
|C_B\rangle=\frac{|0011\rangle+|1100\rangle}{\sqrt{2}}.
$$

They span the encoding isometry

$$
V=|C_A\rangle\langle 0|+|C_B\rangle\langle 1|,
\qquad
V^\dagger V=I_2.
$$

The common Hamiltonian is

$$
H=-\left(Z_1Z_2+Z_3Z_4\right)-X_1X_2X_3X_4.
$$

All energies are in the same units as the engineered rate $\gamma=1$. The remaining parameters are

| Parameter | Value |
|---|---:|
| Inverse temperature $\beta$ | $4$ |
| Engineered bath scale $\gamma$ | $1$ |
| Added phase-dephasing rate $\kappa_\phi$ | $0.12$ |
| Feedback cycle $\tau_{\rm fb}\gamma$ | $0.25$ |
| Long process-analysis time $t\gamma$ | $8$ |
| Standardized post-hoc basin readout $t_*\gamma$ | $1$ |

### Step 2: reconstruct the exact open-system channel

For each local coupling $\sigma_i^\alpha$, with $\alpha\in\{X,Y,Z\}$, the original implementation resolves the operator into Bohr-frequency components,

$$
A_{i,\alpha}(\omega)
=
\sum_{E'-E=\omega}
\Pi_{E'}\sigma_i^\alpha\Pi_E.
$$

The engineered retrieval generator and added dephasing generator are

$$
\mathcal L_{\rm ret}(\rho)
=
-i[H,\rho]
+
\sum_{i,\alpha,\omega}
\mathcal D\!\left[\sqrt{g(\omega)}A_{i,\alpha}(\omega)\right](\rho),
$$

$$
\mathcal L_\phi(\rho)
=
\kappa_\phi\sum_{i=1}^4\mathcal D[Z_i](\rho),
$$

where

$$
\mathcal D[L](\rho)=L\rho L^\dagger-\frac{1}{2}\{L^\dagger L,\rho\}.
$$

The full continuous segment is

$$
\mathcal U_\tau=\exp\!\left[\tau(\mathcal L_{\rm ret}+\mathcal L_\phi)\right].
$$

The measured stabilizer and its projectors are

$$
S_X=X_1X_2X_3X_4,
\qquad
P_\pm=\frac{I\pm S_X}{2}.
$$

The conditional correction map is

$$
\mathcal R(\rho)
=P_+\rho P_+
+Z_1P_-\rho P_-Z_1.
$$

It is a completely positive trace-preserving map with Kraus operators $P_+$ and $Z_1P_-$. A controlled run lasting $n$ cycles is therefore

$$
\mathcal N_{n\tau}
=
\left(\mathcal R\circ\mathcal U_\tau\right)^n.
$$

The code constructs this matrix exactly in column-vectorized Liouville space. It does not infer the output from sampled trajectories.

### Step 3: standardize the recall rule

The basin readout was fixed in source code before exhaustively enumerating the cues:

$$
t_*\gamma=1.
$$

This is one engineered-relaxation time. It is not the best point selected separately for each cue or controller. All reported basin comparisons use the same time and the same parameters. However, it is a standardized **post-hoc** early readout, not an outcome-blind preregistration: earlier exploratory trajectories were already available when this revision began.

For target $\mu\in\{A,B\}$ and a physical-error subset $E\subseteq\{1,2,3,4\}$, define

$$
X_E=\prod_{i\in E}X_i,
\qquad
\rho_{\mu,E}(0)=X_E|C_\mu\rangle\langle C_\mu|X_E.
$$

All $16$ subsets are enumerated for each target and grouped only afterward by exact radius

$$
r=|E|\in\{0,1,2,3,4\}.
$$

There are $1,4,6,4,1$ subsets at the five radii, respectively. The complete cue-level table is `data/basin_exhaustive.csv`.

### Step 4: define a decoder and a true operational basin

For every output state, the three decoder probabilities are

$$
p_A=\langle C_A|\rho|C_A\rangle,
\qquad
p_B=\langle C_B|\rho|C_B\rangle,
\qquad
p_\varnothing=1-p_A-p_B.
$$

The decoder selects the unique maximum of $(p_A,p_B,p_\varnothing)$. Equal maxima within $10^{-10}$ are recorded as ties rather than broken in favor of the intended target.

At a given exact radius, the operational criterion requires all three conditions:

1. every cue decodes uniquely to its intended label;
2. the controlled target probability exceeds passive evolution;
3. the controlled target probability exceeds the input cue.

The two gains are deliberately separate:

$$
\Delta_{\rm control}(r)
=
\overline{p_\mu^{\rm controlled}}(r)
-
\overline{p_\mu^{\rm passive}}(r),
$$

$$
\Delta_{\rm retrieval}(r)
=
\overline{p_\mu^{\rm controlled}}(r)
-
\overline{p_\mu^{\rm input}}(r).
$$

The bar denotes the uniform average over both target labels and every subset at the exact radius.

### Step 5: enumerate all cues and compute the full decoder matrices

The exhaustive results are:

| Exact radius $r$ | Input target | Passive target | Controlled target | $\Delta_{\rm control}$ | $\Delta_{\rm retrieval}$ | Controlled decoder success | Operational pass |
|---:|---:|---:|---:|---:|---:|---:|:---:|
| 0 | 1.000000 | 0.853475 | 0.951124 | 0.097649 | -0.048876 | 1.000 | no |
| 1 | 0.000000 | 0.408034 | 0.459892 | 0.051858 | 0.459892 | 0.000 | no |
| 2 | 0.000000 | 0.265808 | 0.299010 | 0.033202 | 0.299010 | 0.000 | no |
| 3 | 0.000000 | 0.408034 | 0.459892 | 0.051858 | 0.459892 | 0.000 | no |
| 4 | 1.000000 | 0.853475 | 0.951124 | 0.097649 | -0.048876 | 1.000 | no |

The endpoint radii $r=0$ and $r=4$ are the same logical code word because $X_1X_2X_3X_4|C_\mu\rangle=|C_\mu\rangle$. Their negative $\Delta_{\rm retrieval}$ is not a controller failure; it correctly records that an initially perfect state cannot be improved.

The scientifically decisive rows are $r=1$ and $r=2$. For a target-$A$ radius-one cue,

$$
Q^{\rm controlled}_{\nu|A}(r=1)
=
\begin{pmatrix}
0.459892 & 0.459892 & 0.080215
\end{pmatrix},
$$

and the target-$B$ row is identical. Every one-error cue is therefore an exact A/B tie. The controller repopulates the memory space without recovering which memory generated the cue.

At radius two,

$$
Q^{\rm controlled}(r=2)
=
\begin{pmatrix}
0.299010 & 0.608423 & 0.092567\\
0.608423 & 0.299010 & 0.092567
\end{pmatrix}.
$$

The most likely label is the wrong memory. Consequently, no nonzero radius satisfies the declared operational criterion.

![Exact basin and separated gains](figures/exact_basin_and_gains.png)

![Radius-one full decoder matrices](figures/confusion_radius_1.png)

### Step 6: separate leakage suppression from label information

Because each row sums to one,

$$
\Delta p_{\rm target}
=
-\Delta p_{\rm wrong}
-\Delta p_{\varnothing}.
$$

At radius one, control changes the passive row by

$$
(\Delta p_{\rm target},\Delta p_{\rm wrong},\Delta p_\varnothing)
=
(+0.051858,+0.051858,-0.103716).
$$

Thus the apparent target gain comes entirely from moving outside population equally into both memory labels. It is not associative label recovery.

For uniform input labels, the output-label mutual information is

$$
I(M;Y)
=
\sum_{\mu,y}p(\mu,y)
\log_2\frac{p(\mu,y)}{p(\mu)p(y)}.
$$

At radius one, $I(M;Y)=0$ for input, passive, and controlled channels. At radius zero, control raises the passive value from $0.692889$ to $0.817549$ bits, which is a retention improvement. At radius two, it raises $0.068731$ to only $0.077652$ bits while the modal decoder remains wrong. The full matrices and decompositions are in `data/confusion_and_gain_decomposition.csv`.

### Step 7: construct the reference-system process metric

State fidelities of $|C_A\rangle$ and $|C_B\rangle$ do not determine whether an arbitrary encoded qubit is preserved. I therefore prepared a logical reference-system Bell state,

$$
|\Phi_V\rangle
=
\frac{|0\rangle_R|C_A\rangle
+|1\rangle_R|C_B\rangle}{\sqrt{2}},
$$

and applied the complete physical map to the system half:

$$
\rho_{RS}'
=
(\mathcal I_R\otimes\mathcal N_S)
\left(|\Phi_V\rangle\langle\Phi_V|\right).
$$

The entanglement fidelity is

$$
F_e=\langle\Phi_V|\rho_{RS}'|\Phi_V\rangle.
$$

Leakage is explicitly retained:

$$
\ell
=
1-
\operatorname{Tr}\!\left[
(I_R\otimes VV^\dagger)\rho_{RS}'
\right].
$$

Let the decoded code block be

$$
\mathcal E'(\rho_L)
=
V^\dagger\mathcal N(V\rho_LV^\dagger)V,
$$

which is trace decreasing when the physical channel leaks out of the code. Its mean survival is

$$
s=\frac{1}{2}\operatorname{Tr}[\mathcal E'(I_2)]=1-\ell.
$$

Therefore the **unconditioned** Haar-average fidelity to the ideal encoded input is

$$
F_{\rm avg}^{\rm uncond}
=
\frac{2F_e+s}{3},
$$

not $(2F_e+1)/3$. The latter would incorrectly treat the decoded code block as trace preserving. As an independent check, the code directly averages the six Pauli eigenstates, an exact qubit state $2$-design; the two calculations agree within $2.22\times10^{-16}$ across both channels.

At $t\gamma=8$:

| Channel | $F_e$ | $F_{\rm avg}^{\rm uncond}$ | Code survival $s$ | Leakage |
|---|---:|---:|---:|---:|
| Passive noisy evolution | 0.305971 | 0.496710 | 0.878190 | 0.121810 |
| Noisy evolution + parity feedback | 0.391474 | 0.585153 | 0.972510 | 0.027490 |

Control improves the full process metric, but $F_e=0.391474$ remains far below high-quality quantum storage. The improvement is dominated by population survival and logical-$Z$ retention, not by logical transverse coherence.

To show this directly, define the subnormalized code-block Pauli-transfer matrix

$$
R_{ab}
=
\frac{1}{2}
\operatorname{Tr}\!\left[
\sigma_a V^\dagger
\mathcal N(V\sigma_bV^\dagger)
V
\right],
\qquad
a,b\in\{I,X,Y,Z\}.
$$

The controlled diagonal is

$$
\operatorname{diag}R^{\rm controlled}
=
(0.972510,0.021182,0.021037,0.551167).
$$

The $X$ and $Y$ components are nearly erased, whereas the identity and $Z$ components benefit substantially.

![Encoded process Pauli-transfer matrices](figures/encoded_process_ptm.png)

### Step 8: validate the corrected isolated-dephasing theorem

For a single qubit under $\kappa_\phi\mathcal D[Z]$, the equivalent phase-flip probability is

$$
q(t)=\frac{1-e^{-2\kappa_\phi t}}{2}.
$$

In the actual two-memory code, the fixed parity recovery leaves a logical dephasing probability

$$
r(t)=2q(t)[1-q(t)]
=
\frac{1-e^{-4\kappa_\phi t}}{2}.
$$

Hence

$$
\mathcal N_L(\rho_L)
=(1-r)\rho_L+rZ_L\rho_LZ_L,
$$

and

$$
F_e^{(K=2)}(t)
=1-r(t)
=
\frac{1+e^{-4\kappa_\phi t}}{2}.
$$

At $\kappa_\phi=0.12$ and $t=8$, the analytic value is

$$
F_e^{(K=2)}=0.510746800672545.
$$

The exact Liouville-space simulation returns $0.5107468006725445$, an absolute difference of $4.44\times10^{-16}$. This replaces the four-dimensional expanded-code number that had previously been applied to the primary two-memory experiment.

### Step 9: retain the complex coherence, not only its magnitude

For the balanced logical state, I recorded

$$
\chi_{AB}(t)=\langle C_A|\rho(t)|C_B\rangle
$$

as separate real and imaginary parts. I also report the requested **complex** coherence conditioned on the two label populations,

$$
\chi_{AB}^{\rm cond}
=
\frac{\chi_{AB}}{\sqrt{p_Ap_B}}.
$$

This normalization retains the conditional phase. For comparison with the older scalar plot, I keep the symmetric magnitude diagnostic

$$
C_{AB}^{\rm sym}=\frac{2|\chi_{AB}|}{p_A+p_B}.
$$

When $p_A=p_B$, as in the present symmetric simulation, $C_{AB}^{\rm sym}=|\chi_{AB}^{\rm cond}|$.

At the final cycle boundary:

| Readout | $\operatorname{Re}\chi_{AB}$ | $\operatorname{Im}\chi_{AB}$ | $\operatorname{Re}\chi_{AB}^{\rm cond}$ | $\operatorname{Im}\chi_{AB}^{\rm cond}$ | $C_{AB}^{\rm sym}$ |
|---|---:|---:|---:|---:|---:|
| Immediately before correction | 0.01059093345 | $8.97\times10^{-23}$ | 0.0231790 | $1.96\times10^{-22}$ | 0.0231790 |
| Immediately after correction | 0.01059093352 | $2.32\times10^{-21}$ | 0.0217806 | $4.78\times10^{-21}$ | 0.0217806 |
| Cycle average | -- | -- | -- | -- | 0.0240076 |
| Random phase in final cycle | -- | -- | archived samplewise | archived samplewise | 0.0240399 mean |

The imaginary parts are numerically zero because of this model's real and symmetric structure; the code nevertheless retains them and would detect coherent phase rotation in an asymmetric extension. The slightly smaller post-correction conditioned magnitude is expected: feedback adds mostly incoherent memory-space population to the normalization. The unconditioned cycle average of $2|\chi_{AB}|$ is separately stored as $0.0225104$.

### Step 10: remove feedback-cycle synchronization bias

The old trajectory stored controlled boundary points immediately after correction. I now distinguish

$$
F_{\rm pre}(n)=F(n\tau^-),
\qquad
F_{\rm post}(n)=F(n\tau^+),
$$

and the within-cycle average

$$
\overline F_n
=
\frac{1}{\tau}
\int_0^\tau
F((n-1)\tau+s)\,ds.
$$

For the last cycle at $t\gamma=8$:

| Statistic | Memory-A retention fidelity |
|---|---:|
| $F_{\rm pre}$ | 0.716652 |
| $F_{\rm post}$ | 0.761838 |
| Cycle average | 0.737315 |
| Random phase, 128 fixed-seed samples | $0.738129\pm0.001235$ standard error |

The post-correction endpoint overstates a phase-unsynchronized observation by about $0.0237$, but the phase-averaged value still exceeds passive retention $0.590832$ at the same total time.

The random-phase sampler varies only the phase in the final cycle. It does not randomize the cycle number, because that would conflate synchronization bias with the initial transient.

![Phase-resolved feedback readout](figures/phase_resolved_readout.png)

### Step 11: identify the slow modes of the same Liouvillians used in each trajectory

The original long-time label-mixing fit used the retrieval-only generator $\mathcal L_{\rm ret}$, so a spectrum of the full noisy generator would not be a valid check of that fit. I therefore diagonalized both exact $256\times256$ Liouvillians.

The label observable is

$$
O_L=|C_A\rangle\langle C_A|-|C_B\rangle\langle C_B|.
$$

For a right eigenmatrix $R_k$, I report the normalized Hilbert--Schmidt overlap

$$
\eta_k
=
\frac{|\operatorname{Tr}(O_L^\dagger R_k)|}
{\|O_L\|_F\|R_k\|_F}.
$$

I also biorthogonally decompose the actual initial deviation $\delta\rho_0=|C_A\rangle\langle C_A|-\rho_{\rm ss}$. If $L_k^\dagger R_j=\delta_{kj}$, the contribution of mode $k$ to the label-contrast trajectory is

$$
a_k
=
\langle\!\langle L_k|\delta\rho_0\rangle\!\rangle
\operatorname{Tr}(O_LR_k).
$$

This separates geometric operator overlap $\eta_k$ from the amplitude $a_k$ excited by the chosen initial state.

For retrieval-only evolution, the spectral gap is $0.00178895458\gamma$. The gap mode itself has negligible overlap with target-A population, while the nearly degenerate next mode is

$$
\lambda_{\rm label}/\gamma=-0.001789017429,
$$

with target-A contribution amplitude $0.499925$. For the requested label contrast, $\eta_{\rm label}=0.999999975$ and $|a_{\rm label}|=0.999850939$. Its decay time is

$$
\tau_{\rm label}\gamma=558.96605.
$$

This agrees with the old time-domain fit $558.97/\gamma$ to $0.004/\gamma$. The comparison is now made for exactly the same generator and observable.

For the full noisy generator $\mathcal L_{\rm ret}+\mathcal L_\phi$, the leading nonstationary eigenvalue is

$$
\lambda_1/\gamma=-0.1425220963,
$$

so its decay time is

$$
\tau_1\gamma=\frac{1}{|\operatorname{Re}\lambda_1|}=7.01646.
$$

Its target-A contribution amplitude is $0.474530$. Its label-contrast overlap and contribution are $\eta_1=0.997128099$ and $|a_1|=0.949059667$. Added phase dephasing therefore shortens the dominant observed transient from about $559/\gamma$ to about $7.02/\gamma$.

Both generators have one zero eigenvalue within tolerance $10^{-9}$, so both implemented semigroups have a unique stationary state. The retrieval-only stationary minimum eigenvalue is $1.89\times10^{-11}$; the full-noisy value is $7.59\times10^{-6}$. These spectra identify the memory signal as a slow label-bearing transient, rather than a true stationary attractor.

![Leading Liouvillian spectrum](figures/liouvillian_leading_spectrum.png)

### Step 12: separate measurement, feedback, and a syndrome-independent sham

Four arms were run at $t\gamma=8$:

1. passive noisy evolution;
2. nonselective parity measurement only;
3. parity measurement followed by the conditional $Z_1$ correction;
4. a syndrome-independent stochastic $Z_1$ sham.

The sham applies $Z_1$ with a fixed per-cycle probability $0.0597223$, calibrated to the mean negative-syndrome frequency in the conditional trajectory. It has the same average correction count but no syndrome information.

| Arm | Target A | Wrong B | Leakage | Conditional coherence of $|+_L\rangle$ |
|---|---:|---:|---:|---:|
| Passive | 0.590832 | 0.287358 | 0.121810 | 0.024120 |
| Measurement only | 0.590832 | 0.287358 | 0.121810 | 0.024120 |
| Conditional correction | 0.761838 | 0.210671 | 0.027490 | 0.021781 |
| Syndrome-independent sham | 0.491237 | 0.313391 | 0.195372 | 0.003876 |

Measurement alone is equal to passive evolution to numerical precision in this symmetric model. The matched-rate sham is detrimental. The observed population gain therefore requires correlation between the measured syndrome and the correction; it is not produced by measurement dephasing or by additional $Z_1$ pulses alone.

![Control ablation](figures/control_ablations.png)

### Step 13: perform independent numerical checks

Three independent checks were implemented.

First, dense matrix exponentiation and SciPy's Krylov `expm_multiply` agree on a fixed-seed random density matrix:

$$
\left\|
e^{t\mathcal L}_{\rm dense}|\rho\rangle\!\rangle
-
e^{t\mathcal L}_{\rm Krylov}|\rho\rangle\!\rangle
\right\|_2
=2.15\times10^{-16}.
$$

Second, the one-cycle physical channel has an explicitly constructed $256\times256$ Choi matrix. Its diagnostics are:

| Choi diagnostic | Error |
|---|---:|
| Minimum eigenvalue | $-3.02\times10^{-16}$ |
| Trace-preservation Frobenius error | $4.32\times10^{-15}$ |
| Hermiticity error | $3.14\times10^{-15}$ |

These are floating-point residuals consistent with a CPTP channel.

Third, the isolated two-memory dephasing formula agrees with the exact channel to $4.44\times10^{-16}$, as shown above.

Five regression tests pass:

```text
.....                                                                    [100%]
5 passed in 1.04s
```

### Step 14: archive all machine-readable outputs

The data directory contains:

- `basin_exhaustive.csv`: all $96$ target-mask-condition records;
- `basin_by_exact_radius.csv`: exact-radius averages, minima, decoder success, and ties;
- `confusion_and_gain_decomposition.csv`: every full $Q$ matrix, mutual information, and gain decomposition;
- `ptm_passive.csv` and `ptm_controlled.csv`: logical code-block transfer matrices;
- `phase_resolved_boundaries.csv`: every pre/post/cycle-average boundary;
- `random_phase_final_cycle.csv`: all $128$ fixed-seed random-phase samples;
- `control_ablations.csv`: population and complex-coherence observables for all arms;
- `liouvillian_leading_spectrum.csv`: full-noisy leading eigenvalues and target-mode overlaps;
- `liouvillian_retrieval_only_spectrum.csv`: the same analysis for the generator used in the old long-time fit;
- `summary.json`: parameters, definitions, key metrics, and validation residuals.

## What this experiment establishes

The evidence supports the following limited claims:

1. The controller increases individual-codeword retention at finite time.
2. The controller reduces leakage from the two-memory code space.
3. It improves encoded entanglement fidelity from $0.305971$ to $0.391474$ in the complete noisy model.
4. The gain requires syndrome-conditioned correction.
5. The controller does not protect logical $X/Y$ coherence appreciably.
6. The current symmetric retrieval dynamics does not recover the source label from any nontrivial exact-$X$ error radius.
7. The retrieval-only and full-noisy generators each have a unique stationary state. Their dominant target-overlap decay times are $558.966/\gamma$ and $7.016/\gamma$, respectively.

## What remains unresolved

This finite model does not establish a scalable associative quantum memory. The exact one-error tie shows what must be changed next: the retrieval dynamics needs cue-to-label discrimination, not only attraction toward a degenerate code manifold. Candidate extensions should break the damaging label symmetry while preserving the desired logical subspace, and should be judged by the same exhaustive decoder and reference-system metrics used here.

The present process calculation is an exact channel diagnostic, not a diamond-norm computation. A future recovery optimization can append an erasure flag and solve a worst-case or semidefinite-program metric, but the current raw channel already falsifies the stronger claim that target-fidelity gain alone demonstrates associative recall.

## Reproduction

From this directory:

```powershell
C:\Users\sidne\anaconda3\python.exe run_diagnostics.py
C:\Users\sidne\anaconda3\python.exe -m pytest -q
```

The successful environment used Python $3.12.4$, NumPy $1.26.4$, SciPy $1.13.1$, Matplotlib $3.8.4$, and pytest $7.4.4$ from `C:\Users\sidne\anaconda3\python.exe`.
