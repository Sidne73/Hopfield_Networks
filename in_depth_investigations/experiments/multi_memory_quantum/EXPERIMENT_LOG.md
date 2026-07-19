# Experiment log: simultaneous control of two quantum associative memories

## Executive conclusion

This experiment asks a stricter question than the earlier single-target calculations:

> Can one shared four-qubit Hamiltonian and one memory-independent control protocol simultaneously retain and recall two distinct quantum cat memories under local phase decoherence?

The answer depends on what “quantum memory” means.

- **Individual memory labels:** yes, imperfectly. At $t\gamma=8$, ideal $XXXX$-parity feedback increases the fidelity of either stored cat from $0.590832$ to $0.761838$ under local phase dephasing.
- **Recall from corrupted inputs:** yes, over a finite time window. For independent bit flips with $p_X=0.08$, feedback raises the best noisy recall fidelity from $0.726753$ to $0.806598$.
- **A coherent superposition of different memories:** no. The inter-memory coherence at $t\gamma=8$ is $0.021182$ both with and without parity feedback. The protocol corrects the cat phase inside each memory but does not learn which physical qubit dephased, so it converts half of the corrected events into an undetected logical phase error between memory labels.
- **Asymptotic label storage:** no for the present common thermal bath. It cools to the two-dimensional memory manifold with population $0.998994$, but its unique Gibbs limit assigns fidelity $0.499497$ to each memory. A long-time simulation directly shows label randomization.

This distinction between protecting a **memory manifold**, an **individual classical label**, and **quantum coherence between labels** is the main scientific result.

## 1. What is genuinely simultaneous in this experiment?

Earlier state-specific simulations selected a different stabilizer Hamiltonian for each target. That proves controllable state stabilization, but it does not prove that one physical device stores multiple states.

Here both memories are ground states of the same Hamiltonian, the bath is identical for both, and the controller never receives the memory label. The stored cats are

$$
|C_A\rangle
=
\frac{|0000\rangle+|1111\rangle}{\sqrt{2}},
$$

and

$$
|C_B\rangle
=
\frac{|0011\rangle+|1100\rangle}{\sqrt{2}}.
$$

They are orthogonal:

$$
\langle C_A|C_B\rangle=0.
$$

Their span defines the logical memory manifold

$$
\mathcal M=\operatorname{span}\{|C_A\rangle,|C_B\rangle\},
\qquad
P_{\mathcal M}=|C_A\rangle\langle C_A|+|C_B\rangle\langle C_B|.
$$

## 2. Step-by-step construction of the shared Hamiltonian

### 2.1 Convert the patterns to Ising spins

Use the convention $0\mapsto+1$ and $1\mapsto-1$. One representative from each complement pair is

$$
\boldsymbol\xi^A=(+1,+1,+1,+1),
$$

$$
\boldsymbol\xi^B=(+1,+1,-1,-1).
$$

Their bitwise complements describe the other computational component of each cat and give the same pair products.

### 2.2 Hebbian coupling matrix

For $N=4$ and two patterns, use

$$
J_{ij}=\frac{1}{N}\sum_{\mu=A,B}\xi_i^\mu\xi_j^\mu,
\qquad J_{ii}=0.
$$

Substitution gives

$$
J=
\begin{pmatrix}
0 & 1/2 & 0 & 0\\
1/2 & 0 & 0 & 0\\
0 & 0 & 0 & 1/2\\
0 & 0 & 1/2 & 0
\end{pmatrix}.
$$

The cross-pair interactions cancel because the two memories disagree on their signs. With the scale $\lambda=2$, the classical Ising part is

$$
H_{\rm Ising}
=
-\lambda\sum_{i<j}J_{ij}Z_iZ_j
=
-Z_1Z_2-Z_3Z_4.
$$

This expression is written with an explicit leading minus sign in the code; equivalently,

$$
H_{\rm Ising}=-(Z_1Z_2+Z_3Z_4).
$$

Its ground space contains four computational patterns: $0000$, $0011$, $1100$, and $1111$. It stores the two complement classes, but it does not choose coherent plus cats over incoherent mixtures.

### 2.3 Add one common coherence term

The global flip operator

$$
S_X=X_1X_2X_3X_4
$$

interchanges every pattern with its complement. The full common Hamiltonian is

$$
H_M
=
-(Z_1Z_2+Z_3Z_4)-KX_1X_2X_3X_4,
$$

with $K=1$ in the numerical experiment. The three operators commute, so eigenstates can be labelled by

$$
s_{12},s_{34},s_X\in\{-1,+1\}.
$$

The energy is

$$
E(s_{12},s_{34},s_X)=-s_{12}-s_{34}-Ks_X.
$$

For $K=1$, the ground conditions are

$$
s_{12}=s_{34}=s_X=+1,
$$

and the ground energy is $E_0=-3$. Three independent stabilizers on four qubits leave a two-dimensional ground space. Direct diagonalization verifies

$$
\operatorname{ker}(H_M+3I)=\mathcal M,
$$

with a gap $\Delta=2$ and exactly two ground states. No target label appears anywhere in $H_M$.

The full spectrum is

$$
\{-3^{(2)},-1^{(6)},+1^{(6)},+3^{(2)}\},
$$

where superscripts denote degeneracy.

## 3. The common retrieval bath

### 3.1 Energy-resolved local couplings

The same local operators $X_i$, $Y_i$, and $Z_i$ couple every qubit to a cold engineered bath. For each local operator $S$ and Bohr energy $\omega$, form

$$
A_S(\omega)
=
\sum_{E_f-E_i=\omega}
\Pi_{E_f}S\Pi_{E_i},
$$

where $\Pi_E$ projects onto an eigenspace of the shared Hamiltonian.

The jump operator is

$$
L_{S,\omega}
=
\sqrt{r_\beta(\omega)}A_S(\omega),
$$

with the bounded detailed-balance rate

$$
r_\beta(\omega)
=
\frac{\gamma}{1+e^{\beta\omega}}.
$$

It obeys

$$
\frac{r_\beta(\omega)}{r_\beta(-\omega)}=e^{-\beta\omega}.
$$

The parameters are $\beta=4/\gamma$, engineered rate $\gamma=1$, and all displayed times are $t\gamma$.

### 3.2 Open-system equation

The exact $16\times16$ density matrix obeys

$$
\dot\rho
=
-i[H_M,\rho]
+
\sum_k
\left(
L_k\rho L_k^\dagger
-\frac{1}{2}\{L_k^\dagger L_k,\rho\}
\right).
$$

Local phase decoherence is added through

$$
L_i^{(\phi)}=\sqrt{\gamma_\phi}Z_i,
\qquad
\gamma_\phi=0.12\gamma.
$$

The “no phase dephasing” reference keeps the engineered retrieval bath but removes $L_i^{(\phi)}$. It is therefore a retrieval reference, not a completely closed system.

### 3.3 Why a common thermal bath can still erase a label

The Gibbs state is

$$
\rho_\beta=\frac{e^{-\beta H_M}}{\operatorname{Tr}(e^{-\beta H_M})}.
$$

Because $|C_A\rangle$ and $|C_B\rangle$ have exactly the same energy and no label-selecting field exists,

$$
\langle C_A|\rho_\beta|C_A\rangle
=
\langle C_B|\rho_\beta|C_B\rangle
=0.499497.
$$

The total equilibrium memory-manifold population is excellent,

$$
\operatorname{Tr}(P_{\mathcal M}\rho_\beta)=0.998994,
$$

but this does not mean the input label survives. Individual local jumps do not directly connect the two ground states, yet sequences of local jumps pass through excited states and eventually mix them.

![Long-time label mixing caused by the common bath](figures/bath-induced-label-mixing.png)

Starting from $|C_A\rangle$, a long no-dephasing run gives at $t\gamma=1500$

| Quantity | Value |
|---|---:|
| Correct label $C_A$ | 0.533653 |
| Wrong label $C_B$ | 0.465341 |
| Total memory-manifold population | 0.998994 |
| Fitted decay time of $F_A-F_B$ | $558.97/\gamma$ |

This is an explicit negative result: cooling into a degenerate associative-memory manifold is not sufficient for indefinite information storage.

## 4. Parity measurement and feedback

### 4.1 The channel

Measure the common stabilizer $S_X=XXXX$ with projectors

$$
P_\pm=\frac{I\pm S_X}{2}.
$$

If the result is negative, apply $Z_1$. If it is positive, do nothing. After discarding the classical measurement record, one feedback step is

$$
\mathcal E_{\rm fb}(\rho)
=
P_+\rho P_+
+
Z_1P_-\rho P_-Z_1.
$$

The Kraus operators are $M_0=P_+$ and $M_1=Z_1P_-$, so

$$
M_0^\dagger M_0+M_1^\dagger M_1=P_++P_-=I.
$$

The map is therefore completely positive and trace preserving. It is applied every

$$
\tau_{\rm fb}=0.25/\gamma.
$$

All feedback is ideal here: there is no measurement error, delay, pulse error, or ancilla reset cost.

### 4.2 Why it fixes either stored cat projector

Write $z_i^\mu\in\{-1,+1\}$ for the computational $Z_i$ eigenvalue of the representative pattern $\boldsymbol\xi^\mu$. A phase flip takes the plus cat to its minus partner:

$$
Z_i|C_\mu^+\rangle=z_i^\mu|C_\mu^-\rangle.
$$

The syndrome is negative, and the fixed correction produces

$$
Z_1Z_i|C_\mu^+\rangle
=
z_1^\mu z_i^\mu |C_\mu^+\rangle.
$$

The remaining factor is only a global sign for each individual ket. Consequently,

$$
\mathcal R_i
\left(
|C_\mu\rangle\langle C_\mu|
\right)
=
|C_\mu\rangle\langle C_\mu|
$$

for every site $i$ and for both $\mu=A,B$. This explains why the same parity controller can improve both diagonal memory fidelities without measuring the label.

### 4.3 Why it fails for coherence between memory labels

The signs for the two representatives are

$$
\boldsymbol z^A=(+,+,+,+),
\qquad
\boldsymbol z^B=(+,+,-,-).
$$

For a cross-memory operator $|C_A\rangle\langle C_B|$, the corrected phase factor is

$$
\eta_i
=
(z_1^Az_i^A)(z_1^Bz_i^B)
=
\begin{cases}
+1,&i=1,2,\\
-1,&i=3,4.
\end{cases}
$$

Thus two physical error locations act trivially on the logical memory qubit, while two act as the logical phase operator

$$
Z_L=|C_A\rangle\langle C_A|-|C_B\rangle\langle C_B|.
$$

In the fast-feedback limit, sites 3 and 4 induce the effective logical generator

$$
\dot\rho_L
=
2\gamma_\phi\mathcal D[Z_L]\rho_L.
$$

Its off-diagonal element satisfies

$$
\frac{d}{dt}\rho_{AB}=-4\gamma_\phi\rho_{AB},
$$

so

$$
C_{AB}(t)
=
2|\rho_{AB}(t)|
\simeq
e^{-4\gamma_\phi t}C_{AB}^{(0)}(t),
$$

where $C_{AB}^{(0)}(t)$ includes the weak engineered-bath mixing. For $\gamma_\phi=0.12\gamma$ and $t\gamma=8$,

$$
e^{-4\gamma_\phi t}=e^{-3.84}=0.021494.
$$

Multiplying by the no-dephasing coherence $0.985496$ predicts $0.021182$, exactly matching the numerical result. This is not a numerical accident: parity-only feedback cannot distinguish the error locations that act differently on the logical memory degree of freedom.

## 5. Metrics

### 5.1 Individual-memory fidelity

For input label $\mu$,

$$
F_\mu(t)=\langle C_\mu|\rho_\mu(t)|C_\mu\rangle.
$$

This tests retention or recall of a classical alternative encoded in a quantum cat.

### 5.2 Confusion and leakage

For input $\mu$ and output label $\nu$,

$$
Q_{\mu\nu}(t)
=
\langle C_\nu|\rho_\mu(t)|C_\nu\rangle.
$$

The population outside the stored manifold is

$$
\ell_\mu(t)=1-Q_{\mu A}(t)-Q_{\mu B}(t).
$$

This separates three physically different failures: wrong label, leakage, and loss of coherence.

### 5.3 Inter-memory coherence

For the balanced logical superposition

$$
|+_L\rangle
=
\frac{|C_A\rangle+|C_B\rangle}{\sqrt{2}},
$$

we track

$$
C_{AB}(t)
=
2|\langle C_A|\rho(t)|C_B\rangle|
$$

and

$$
F_{+_L}(t)=\langle+_L|\rho(t)|+_L\rangle.
$$

$C_{AB}$ is the decisive quantum-memory metric. High values of $F_A$ and $F_B$ on separate trials do not imply that a superposition of labels is preserved.

### 5.4 Corrupted-memory recall

Each physical qubit is independently flipped with probability $p_X$:

$$
\mathcal B_{p_X}(\rho)
=
\sum_{S\subseteq\{1,2,3,4\}}
p_X^{|S|}(1-p_X)^{4-|S|}
X_S\rho X_S,
$$

where

$$
X_S=\prod_{i\in S}X_i.
$$

Because $XXXX$ fixes either plus cat, the initial target fidelity is

$$
F_\mu(0)=(1-p_X)^4+p_X^4.
$$

At $p_X=0.08$, this gives

$$
F_\mu(0)=0.71643392.
$$

The two complement classes have quotient Hamming distance two. Therefore a one-bit-corrupted word is equidistant from the two memories for some errors, and perfect one-error associative recall is impossible without more redundancy or additional information. This is a finite-size coding limitation, not an optimizer failure.

## 6. Numerical results

### 6.1 Retention of either individual memory

The symmetry of the Hamiltonian makes the two panels numerically identical within $4\times10^{-15}$.

![Retention of both memories under the shared dynamics](figures/two-memory-retention.png)

| Metric for either $C_A$ or $C_B$ | No phase dephasing | Dephasing, no feedback | Dephasing + feedback |
|---|---:|---:|---:|
| Initial fidelity | 1.000000 | 1.000000 | 1.000000 |
| Final fidelity at $t\gamma=8$ | 0.992319 | 0.590832 | **0.761838** |
| Time-averaged fidelity | 0.995889 | 0.724985 | **0.838382** |
| Final wrong-label population | 0.006676 | 0.287358 | **0.210671** |
| Final leakage | 0.001006 | 0.121810 | **0.027490** |

The final controlled gain over noisy uncontrolled evolution is

$$
\Delta F_{\rm final}=0.171007,
$$

and the time-average gain is

$$
\Delta\overline F=0.113397.
$$

Feedback primarily repairs leakage from the $XXXX=+1$ sector. It also reduces, but does not eliminate, label mixing.

### 6.2 Recall from $p_X=0.08$ corrupted memories

![Recall of both memories from bit-flip-corrupted inputs](figures/two-memory-recall.png)

| Metric for either input label | No phase dephasing | Dephasing, no feedback | Dephasing + feedback |
|---|---:|---:|---:|
| Initial fidelity | 0.716434 | 0.716434 | 0.716434 |
| Maximum fidelity | 0.850329 | 0.726753 | **0.806598** |
| Time of maximum $t\gamma$ | 2.65 | 0.65 | 1.00 |
| Final fidelity at $t\gamma=8$ | 0.847232 | 0.546160 | **0.680707** |
| Time-averaged fidelity | 0.842071 | 0.634865 | **0.724363** |

The controlled curve first retrieves information and later loses it through bath-induced label mixing. Therefore the readout time is part of the protocol; the asymptotic state is not the correct output.

### 6.3 Confusion matrices

![Final confusion matrices](figures/recall-confusion-matrices.png)

For the controlled noisy case, the final matrix is

$$
Q_{\rm controlled}
=
\begin{pmatrix}
0.680707 & 0.291803 & 0.027490\\
0.291803 & 0.680707 & 0.027490
\end{pmatrix},
$$

where columns are $C_A$, $C_B$, and outside $\mathcal M$. The controller treats both labels equally. The dominant remaining failure is wrong-label population, not leakage.

### 6.4 Inter-memory quantum coherence

![Inter-memory coherence and logical-superposition fidelity](figures/inter-memory-coherence.png)

| Metric at $t\gamma=8$ | No phase dephasing | Dephasing, no feedback | Dephasing + feedback |
|---|---:|---:|---:|
| $C_{AB}$ | 0.985496 | 0.021182 | **0.021182** |
| $F_{+_L}$ | 0.992245 | 0.449686 | 0.496846 |
| Time-averaged $C_{AB}$ | 0.992595 | 0.253900 | **0.253900** |
| Time-averaged $F_{+_L}$ | 0.995819 | 0.568355 | 0.599287 |

The small fidelity gain does not represent preservation of a quantum superposition. It comes from putting more population back into the plus-parity memory manifold. The off-diagonal logical information is unchanged.

### 6.5 Recall-basin proxy

For each $p_X$, the plot reports the best mean target fidelity achieved during $0\leq t\gamma\leq8$. Taking the best time is appropriate because the common bath eventually mixes labels.

![Finite-time recall basin sweep](figures/recall-basin-sweep.png)

At all sampled corruption levels, feedback improves the noisy best-time value. The curve approaches $1/2$ at $p_X=1/2$, as required when the input carries no information about its original complement class.

### 6.6 Feedback cadence

![Feedback cadence trade-off](figures/feedback-cadence-tradeoff.png)

| $\tau_{\rm fb}\gamma$ | Mean final individual fidelity | Final $C_{AB}$ |
|---:|---:|---:|
| 0.0625 | 0.896474 | 0.021182 |
| 0.1250 | 0.833917 | 0.021182 |
| 0.2500 | 0.761838 | 0.021182 |
| 0.5000 | 0.701287 | 0.021182 |
| 1.0000 | 0.665693 | 0.021182 |

More frequent parity correction increasingly protects each diagonal label but does nothing for $C_{AB}$. This is a clean operational demonstration that classical label retention and quantum information preservation are different objectives.

## 7. What the experiment establishes—and what it does not

### Established

1. Two orthogonal cat memories are exact degenerate ground states of one Hebbian-plus-coherence Hamiltonian.
2. One label-blind parity controller symmetrically improves the finite-time fidelity of both individual cats under local phase noise.
3. The same controller improves recall from physical bit-flip-corrupted inputs over a finite window.
4. Parity-only feedback does not protect superpositions of different stored memories.
5. A cold common bath can preserve memory-manifold population while erasing the stored label.
6. The loss of logical coherence has an exact sign-based explanation and agrees quantitatively with $e^{-4\gamma_\phi t}$.

### Not established

1. This four-qubit model does not demonstrate scalable capacity.
2. Ideal projective measurements and instantaneous corrections are not a hardware performance prediction.
3. The two memories have quotient distance two, so they cannot correct arbitrary one-bit corruption uniquely.
4. The present Davies bath is an engineered stabilizer-cooling model, not a microscopic model of one experimental platform.
5. No statistical error bars appear because the master-equation integration is deterministic; uncertainty analysis requires parameter or device-model ensembles.
6. The parity controller is not a full quantum error-correcting recovery on $\mathcal M$.

## 8. The next controller implied by the negative result

Exact quantum preservation on $\mathcal M$ requires error products to act as a scalar on the full memory space:

$$
P_{\mathcal M}E_a^\dagger E_bP_{\mathcal M}
=
c_{ab}P_{\mathcal M}.
$$

Parity alone only reports whether an odd number of phase flips occurred. It does not identify the subset whose residual action is $Z_L$. The direct next experiment is therefore one of:

1. measure enough commuting syndromes to distinguish the relevant phase-error equivalence classes without revealing $A$ versus $B$;
2. redesign the stored patterns as codewords with larger distance and memory-independent correctable errors;
3. construct autonomous dissipators whose dark space is the full logical memory space and whose jumps act identically on every logical state;
4. deliberately treat the memories as classical alternatives, report only label fidelity, and avoid claiming preservation of quantum superpositions.

For a PRX-level claim, option 1 or 2 should be developed into a general compatibility condition and tested beyond four qubits.

## 9. Reproducibility and code map

- `multi_memory_quantum.py`: Hamiltonian, Davies construction, dephasing, feedback map, exact propagation, corruption channel, and metrics.
- `run_experiments.py`: all simulations, plots, CSV exports, and `summary.json`.
- `test_multi_memory_quantum.py`: eight physics and numerical regression tests.
- `data/summary.json`: machine-readable parameters and all principal values.
- `data/*.csv`: plotted trajectories and parameter sweeps.
- `figures/*.png`: the six figures embedded above.

Run from this directory with

```powershell
C:\Users\sidne\anaconda3\python.exe run_experiments.py
C:\Users\sidne\anaconda3\python.exe -m pytest -q test_multi_memory_quantum.py
```

The tests verify orthonormal memories, the Hebbian matrix, the exact shared ground space, complete positivity and trace preservation of feedback, symmetry of the corruption channel, improvement of individual retention, the analytical $e^{-4\gamma_\phi t}$ logical-coherence decay, and density-matrix physicality.

## 10. Four-way controller-backaction ablation

### 10.1 Why the original three curves were insufficient

The original comparison contained:

1. no added phase noise and no feedback;
2. phase noise and no feedback;
3. phase noise with feedback.

It did not include feedback in the absence of the added phase channel. Without
that fourth arm, an increase in fidelity could partly be caused by the
controller changing the retrieval dynamics or repeatedly projecting population
into the $XXXX=+1$ sector, rather than correcting the added noise.

The additive ablation therefore evaluates the complete $2\times2$ factorial
design. Let $n\in\{0,1\}$ indicate whether the local phase channel is present
and let $c\in\{0,1\}$ indicate whether parity feedback is applied. The four
channels are

$$
\Phi_{00}=\Phi_{\rm ret},
$$

$$
\Phi_{01}=\mathcal R_{\rm par}\circ\Phi_{\rm ret},
$$

$$
\Phi_{10}=\Phi_{\rm ret+\phi},
$$

and

$$
\Phi_{11}=\mathcal R_{\rm par}\circ\Phi_{\rm ret+\phi},
$$

where the feedback composition is applied stroboscopically every
$\tau_{\rm fb}\gamma=0.25$. The engineered retrieval bath is present in all
four arms. Thus “no phase noise” means that only the independently added
$\sqrt{\gamma_\phi}Z_i$ jumps are removed; it does not mean closed-system
evolution.

Both stored memories are run separately for two tasks:

$$
\rho_{\mu}^{\rm retention}(0)=|C_\mu\rangle\langle C_\mu|,
$$

and

$$
\rho_{\mu}^{\rm recall}(0)
=\mathcal B_{p_X}
\left(|C_\mu\rangle\langle C_\mu|\right),
\qquad p_X=0.08.
$$

All arms use the same grid, Hamiltonian, bath parameters, corruption channel,
and fixed primary endpoint

$$
t_f\gamma=8.
$$

No maximum over readout time is used for the primary ablation.

### 10.2 Factorial effects

Let $F_{nc}$ be the mean final fidelity across memories $A$ and $B$. The
controller-only backaction in the clean model is

$$
\Delta_{\rm clean}=F_{01}-F_{00}.
$$

The feedback gain in the noisy model is

$$
\Delta_{\rm noisy}=F_{11}-F_{10}.
$$

Their difference,

$$
\Delta_{n\times c}
=\Delta_{\rm noisy}-\Delta_{\rm clean},
$$

is the noise-by-controller interaction. It subtracts the change caused by
turning on the ideal controller even when the added phase channel is absent.
It is a descriptive factorial contrast, not a hardware-cost-adjusted causal
estimate.

### 10.3 Numerical results at the fixed endpoint

The two memories agree to numerical precision, so the table reports their
mean.

| Task | Condition | Final fidelity | Time average | Wrong label at $t_f$ | Outside $\mathcal M$ at $t_f$ |
|---|---|---:|---:|---:|---:|
| Retention | No phase noise, no feedback | 0.992319 | 0.995889 | 0.006676 | 0.001006 |
| Retention | No phase noise + feedback | 0.993530 | 0.996533 | 0.005912 | 0.000558 |
| Retention | Phase noise, no feedback | 0.590832 | 0.724985 | 0.287358 | 0.121810 |
| Retention | Phase noise + feedback | **0.761838** | **0.838382** | 0.210671 | **0.027490** |
| Recall | No phase noise, no feedback | 0.847232 | 0.842071 | 0.151762 | 0.001006 |
| Recall | No phase noise + feedback | 0.848153 | 0.843550 | 0.151289 | 0.000558 |
| Recall | Phase noise, no feedback | 0.546160 | 0.634865 | 0.332029 | 0.121810 |
| Recall | Phase noise + feedback | **0.680707** | **0.724363** | 0.291803 | **0.027490** |

The resulting contrasts are:

| Task | $\Delta_{\rm clean}$ | $\Delta_{\rm noisy}$ | $\Delta_{n\times c}$ |
|---|---:|---:|---:|
| Retention | +0.001211 | +0.171007 | +0.169795 |
| Recall | +0.000921 | +0.134546 | +0.133626 |

The ideal controller has a small positive effect even without the added phase
channel because the engineered retrieval bath can populate the negative-parity
sector. Nevertheless, this clean backaction is less than one percent of the
gain observed under phase noise for both tasks. Within this idealized model,
the noisy improvement is therefore not primarily a controller-only projection
artifact.

![Complete noise-by-feedback ablation for retention and recall](figures/four-way-control-ablation.png)

### 10.4 Post-correction sampling caveat

The endpoint $t_f\gamma=8$ is exactly the thirty-second feedback boundary. In
the two controlled arms, the stored state at that point is sampled immediately
**after** the ideal parity measurement and conditional $Z_1$ pulse. The
uncontrolled arms contain ordinary continuous-time samples at the same
physical time. This is a valid readout convention if measurement is scheduled
after the final correction, but it is an optimistic point on the controlled
sawtooth trajectory and must not be described as a cycle-average or
pre-correction fidelity.

The time averages use the full common grid, including intra-cycle points, but
the boundary points in the controlled arms remain post-correction. A hardware
comparison must additionally include measurement duration, latency, pulse
error, reset error, and the cost of $32$ feedback operations.

### 10.5 Reproduction and additive outputs

Run

```powershell
C:\Users\sidne\anaconda3\python.exe run_control_ablation.py
C:\Users\sidne\anaconda3\python.exe -m pytest -q test_control_ablation.py
```

The focused script creates only:

- `data/control_backaction_ablation.csv`, containing every time point,
  memory, task, condition, population, and a post-correction-boundary flag;
- `data/control_backaction_ablation_summary.json`, containing per-memory and
  averaged metrics plus the factorial contrasts;
- `figures/four-way-control-ablation.png`.

The pre-existing three-condition files and `data/summary.json` are not read or
overwritten. The focused tests also verify that the three legacy arms are
numerically identical to their counterparts in the new four-way helper.
