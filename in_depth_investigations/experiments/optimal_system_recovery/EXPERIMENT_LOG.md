# Experiment log: optimal system-only recovery for the four-cat code

## Executive result

This experiment red-teams the claim that a more sophisticated state-independent controller might protect arbitrary quantum information stored across several cat memories better than the simple $XXXX$-parity protocol.

For independent Markovian phase dephasing on the four-cat $[[4,2,2]]$ code, the answer is negative:

> Measuring $XXXX$ and applying a fixed $Z_1$ after the negative syndrome already achieves the exact optimal entanglement fidelity among all state-independent system-only CPTP recoveries.

The result is not based on a local optimizer. `cvxpy` and standalone SDP solvers are not installed in the available Python environment, so the recovery problem was reduced exactly using stabilizer and logical-Pauli symmetry. A constructive lower bound and a maximum-likelihood upper bound coincide:

$$
F_e^{\rm system,opt}=a_0+a_1.
$$

At the reference cycle $\tau\gamma=0.25$ with $\gamma_\phi=0.12\gamma$,

$$
F_e^{\rm no}=0.888519,
$$

$$
F_e^{\rm parity}
=F_e^{\rm system,opt}
=0.915190,
$$

while an environment-record oracle has

$$
F_e^{\rm oracle}=1.
$$

The oracle is not a system-only recovery. It receives the hidden physical error branch from an external classical record and therefore solves a different information problem.

At total time $t\gamma=8$, ideal repetition of the optimal system-only recovery gives

$$
F_e^{\rm system,opt}=0.266120,
$$

independently of recovery cadence, whereas the branch-record oracle remains at unity. Parity recovery removes physical leakage but leaves a logical two-qubit dephasing channel.

## 1. The four-cat $[[4,2,2]]$ code

### 1.1 Logical basis

Use the four mutually orthogonal complement-symmetric cats

$$
|C_{00}\rangle
=
\frac{|0000\rangle+|1111\rangle}{\sqrt{2}},
$$

$$
|C_{01}\rangle
=
\frac{|0011\rangle+|1100\rangle}{\sqrt{2}},
$$

$$
|C_{10}\rangle
=
\frac{|0101\rangle+|1010\rangle}{\sqrt{2}},
$$

$$
|C_{11}\rangle
=
\frac{|0110\rangle+|1001\rangle}{\sqrt{2}}.
$$

They encode a four-dimensional logical system, or two logical qubits, into four physical qubits. Define the isometry

$$
V
=
\sum_{u,v\in\{0,1\}}
|C_{uv}\rangle\langle uv|,
$$

and the code projector

$$
P=VV^\dagger.
$$

### 1.2 Stabilizers and distance

Every codeword is a $+1$ eigenstate of

$$
S_X=X_1X_2X_3X_4
$$

and

$$
S_Z=Z_1Z_2Z_3Z_4.
$$

Two independent stabilizers on four physical qubits leave

$$
2^{4-2}=4
$$

code dimensions. Thus

$$
P=\frac{(I+S_X)(I+S_Z)}{4}.
$$

The code detects every single-qubit Pauli error but has distance two, so it does not correct an arbitrary unknown single-qubit error. That distinction will become visible in the exact recovery bound.

### 1.3 Logical $Z$ operators

On the ordered basis

$$
\{|C_{00}\rangle,|C_{01}\rangle,|C_{10}\rangle,|C_{11}\rangle\},
$$

the physical pair operators act as

$$
Z_1Z_2\big|_{\mathcal C}
=
Z_{L1}
=
\operatorname{diag}(1,1,-1,-1),
$$

$$
Z_1Z_3\big|_{\mathcal C}
=
Z_{L2}
=
\operatorname{diag}(1,-1,1,-1),
$$

and

$$
Z_1Z_4\big|_{\mathcal C}
=
Z_{L1}Z_{L2}
=
\operatorname{diag}(1,-1,-1,1).
$$

The complementary pairs are equivalent because $Z_1Z_2Z_3Z_4$ is a stabilizer:

$$
Z_3Z_4\sim Z_1Z_2,
\qquad
Z_2Z_4\sim Z_1Z_3,
\qquad
Z_2Z_3\sim Z_1Z_4.
$$

These weight-two logical operators are the obstruction to correcting independent phase errors on the full four-dimensional code.

## 2. Exact finite-time dephasing channel

### 2.1 One physical qubit

Each qubit has the Lindblad jump

$$
L_i=\sqrt{\gamma_\phi}Z_i.
$$

The single-qubit master equation is

$$
\dot\rho
=
\gamma_\phi(Z\rho Z-\rho).
$$

After a finite interval $t$, it is exactly the phase-flip channel

$$
\mathcal N_t^{(1)}(\rho)
=
(1-q)\rho+qZ\rho Z,
$$

where

$$
q(t)=\frac{1-e^{-2\gamma_\phi t}}{2}.
$$

### 2.2 Four independent qubits

For a subset $S\subseteq\{1,2,3,4\}$, define

$$
Z_S=\prod_{i\in S}Z_i.
$$

The complete four-qubit channel is

$$
\mathcal N_t(\rho)
=
\sum_S K_S\rho K_S^\dagger,
$$

with Kraus operators

$$
K_S
=
\sqrt{p_S}Z_S,
$$

and branch probabilities

$$
p_S=q^{|S|}(1-q)^{4-|S|}.
$$

The implementation explicitly constructs all sixteen Kraus operators and verifies

$$
\sum_S K_S^\dagger K_S=I
$$

to numerical error below $9\times10^{-16}$.

## 3. Which information is available inside the system?

### 3.1 The parity syndrome

A $Z_S$ error has $XXXX$ syndrome

$$
s_X(S)=(-1)^{|S|}.
$$

Therefore the system can distinguish only even from odd error weight using the available stabilizer. The projectors are

$$
P_+=\frac{I+XXXX}{2},
\qquad
P_-=\frac{I-XXXX}{2}.
$$

Errors $S$ and its complement $\overline S$ act identically on the code up to the $ZZZZ$ stabilizer:

$$
Z_{\overline S}=Z_SZZZZ\sim Z_S.
$$

The sixteen physical branches consequently form eight code-relevant classes.

### 3.2 Error-class table

For independent equal-rate dephasing, define

$$
a_0=(1-q)^4+q^4,
$$

$$
a_1=q(1-q)^3+q^3(1-q),
$$

and

$$
a_2=2q^2(1-q)^2.
$$

The full classification is:

| Syndrome | Equivalent physical errors | Class probability | Logical action after fixed-$Z_1$ recovery |
|---|---|---:|---|
| even | $I$, $Z_1Z_2Z_3Z_4$ | $a_0$ | $I_L$ |
| even | $Z_1Z_2$, $Z_3Z_4$ | $a_2$ | $Z_{L1}$ |
| even | $Z_1Z_3$, $Z_2Z_4$ | $a_2$ | $Z_{L2}$ |
| even | $Z_1Z_4$, $Z_2Z_3$ | $a_2$ | $Z_{L1}Z_{L2}$ |
| odd | $Z_1$, $Z_2Z_3Z_4$ | $a_1$ | $I_L$ |
| odd | $Z_2$, $Z_1Z_3Z_4$ | $a_1$ | $Z_{L1}$ |
| odd | $Z_3$, $Z_1Z_2Z_4$ | $a_1$ | $Z_{L2}$ |
| odd | $Z_4$, $Z_1Z_2Z_3$ | $a_1$ | $Z_{L1}Z_{L2}$ |

The normalization identity is

$$
a_0+4a_1+3a_2=1.
$$

The important fact is that all four odd classes are equally likely. The negative parity syndrome says that an odd error occurred, but the post-noise system contains no additional state-independent syndrome that distinguishes which logical class occurred.

## 4. The fixed-$Z_1$ parity recovery

### 4.1 CPTP map

The recovery has Kraus operators

$$
R_0=P_+,
\qquad
R_1=Z_1P_-.
$$

It acts as

$$
\mathcal R_{Z_1}(\rho)
=
P_+\rho P_+
+
Z_1P_-\rho P_-Z_1.
$$

Since

$$
R_0^\dagger R_0+R_1^\dagger R_1=P_++P_-=I,
$$

this is a state-independent CPTP map on the four-qubit system.

### 4.2 Recovered logical channel

Using the error table, the recovered channel on two logical qubits is

$$
\mathcal E_L(\rho_L)
=
b_0\rho_L
+b\sum_{Q\in\{Z_{L1},Z_{L2},Z_{L1}Z_{L2}\}}
Q\rho_LQ,
$$

where

$$
b_0=a_0+a_1,
$$

and

$$
b=a_2+a_1.
$$

Normalization follows from

$$
b_0+3b=1.
$$

![Logical channel after the optimal system-only recovery](figures/recovered-logical-channel.png)

The channel has no physical leakage, but it retains three nontrivial logical phase-error branches. Restoring the stabilizer syndrome is therefore not equivalent to restoring arbitrary logical quantum information.

## 5. Why this recovery is globally optimal among system-only CPTP maps

### 5.1 The SDP that would ordinarily be solved

For a general recovery $\mathcal R$, the Choi matrix $J_{\mathcal R}$ obeys

$$
J_{\mathcal R}\succeq0,
$$

and

$$
\operatorname{Tr}_{\rm out}J_{\mathcal R}=I_{\rm in}.
$$

The entanglement fidelity

$$
F_e(\mathcal R\circ\mathcal N_t)
$$

is linear in $J_{\mathcal R}$, so maximizing it is a semidefinite program. The recovery maps a sixteen-dimensional physical input to a four-dimensional logical output, giving a $64\times64$ Hermitian Choi variable.

The local Python environment has no `cvxpy`, `cvxopt`, `scs`, or comparable SDP package. Rather than install an untracked dependency or substitute an uncontrolled nonlinear search, the special symmetry of this channel is used to solve the SDP exactly.

### 5.2 First reduction: measure the orthogonal syndrome

The even and odd syndrome subspaces are orthogonal. A recovery can measure $\{P_+,P_-\}$ first without decreasing fidelity, because the noise output already has no coherence between the two classical Pauli syndrome sectors.

The optimization therefore separates into independent even- and odd-syndrome recoveries.

### 5.3 Second reduction: logical-Pauli twirling

Within either syndrome, the induced logical channel is Pauli diagonal. Twirling a candidate recovery over the logical Pauli symmetry preserves its entanglement-fidelity objective and CPTP constraints. Hence an optimal recovery exists that randomly applies a logical Pauli correction.

For a Pauli-diagonal branch distribution, such a correction achieves identity exactly when its chosen correction matches the branch's logical class. The best contribution in each syndrome is therefore the largest class probability in that syndrome.

This upper bound can also be proved directly, without assuming that the recovery is Pauli diagonal. Let $B_{s,k}$ be arbitrary Kraus operators of the conditional recovery in syndrome $s$, and let $Q_\ell$ denote the four orthogonal logical $Z$ Paulis. The syndrome contribution is

$$
F_{e,s}
=
\frac{1}{d^2}
\sum_{k,\ell}
a_{s,\ell}
\left|
\operatorname{Tr}(B_{s,k}Q_\ell)
\right|^2.
$$

Since $a_{s,\ell}\le a_{s,\max}$ and the $Q_\ell/\sqrt d$ are orthonormal in the Hilbert-Schmidt inner product, Bessel's inequality gives

$$
\sum_\ell
\left|
\operatorname{Tr}(B_{s,k}Q_\ell)
\right|^2
\le
d\operatorname{Tr}(B_{s,k}^\dagger B_{s,k}).
$$

Trace preservation of the conditional recovery implies

$$
\sum_k B_{s,k}^\dagger B_{s,k}=I_d.
$$

Therefore

$$
F_{e,s}\le a_{s,\max}.
$$

This proves the maximum-class bound for every CPTP recovery, including nonunitary and non-Pauli recoveries.

### 5.4 Matching upper and lower bounds

For $0\le q\le1/2$,

$$
a_0-a_2=(1-2q)^2\ge0.
$$

Thus the even-syndrome maximum-likelihood class is the identity class with probability $a_0$.

All four odd classes tie at $a_1$, so no state-independent system-only recovery can contribute more than $a_1$ from the odd syndrome. Therefore

$$
F_e^{\rm system,opt}\le a_0+a_1.
$$

The fixed-$Z_1$ recovery selects the identity class in the even sector and one of the tied odd classes. It attains

$$
F_e(\mathcal R_{Z_1}\circ\mathcal N_t)=a_0+a_1.
$$

The constructive lower bound equals the symmetry-reduced upper bound:

$$
\boxed{
F_e^{\rm system,opt}
=
F_e^{\rm parity+fixed\ }Z_1
=
a_0+a_1
}.
$$

The direct sixteen-branch Kraus calculation and the bound differ by only $3.3\times10^{-16}$ at the reference cycle.

This result is specific to equal independent dephasing. Unequal site rates would break the odd-class tie; fixed $Z_1$ would then cease to be generally optimal, although maximum-likelihood syndrome recovery would remain the relevant symmetry-reduced solution.

## 6. The environment-record oracle is a different resource

### 6.1 Channel with a retained branch register

Suppose the environment supplies an orthogonal classical record $|S\rangle$ of the actual Kraus branch:

$$
\mathcal N_t^{\rm recorded}(\rho)
=
\sum_S
K_S\rho K_S^\dagger
\otimes
|S\rangle\langle S|.
$$

A controlled correction applies $Z_S$ conditioned on that record. Since

$$
Z_SK_S=\sqrt{p_S}I,
$$

the corrected state is

$$
\sum_S p_S\rho=\rho.
$$

Therefore

$$
F_e^{\rm oracle}=F_{\rm avg}^{\rm oracle}=1.
$$

### 6.2 Why the oracle is not a recovery on the reduced system state

If the record is discarded first, the system has only

$$
\mathcal N_t(\rho)=\sum_S K_S\rho K_S^\dagger.
$$

The different odd error classes occupy the same syndrome sector and differ by logical operations. No state-independent measurement of the system can reveal which logical operation occurred without also extracting information about the unknown encoded state.

The oracle curve is therefore an information-theoretic upper benchmark, not an experimentally fair system-only controller. It represents monitored-environment error tracking or an equivalent external flag.

The branch label is also tied to the chosen phase-flip Kraus unraveling. Different Stinespring representations of the same reduced dephasing channel need not expose the same classical record. The oracle claim is therefore conditional: if this physical error record is available, perfect correction is possible; the reduced system channel alone does not contain it.

## 7. Performance metrics

### 7.1 Entanglement fidelity

Let

$$
|\Phi\rangle
=
\frac{1}{2}\sum_{j=0}^3|j\rangle_R|j\rangle_L
$$

be maximally entangled between a reference and the two-logical-qubit input. For a recovered logical channel $\mathcal E_L$,

$$
F_e
=
\langle\Phi|
(I_R\otimes\mathcal E_L)(|\Phi\rangle\langle\Phi|)
|\Phi\rangle.
$$

For Kraus operators $A_k$ with physical encoded output, the implementation evaluates

$$
F_e
=
\frac{1}{d^2}
\sum_k
\left|
\operatorname{Tr}(V^\dagger A_kV)
\right|^2,
\qquad d=4.
$$

For a logical Pauli channel, $F_e$ is its identity-Pauli probability.

### 7.2 Haar-averaged logical fidelity

For a trace-preserving logical channel,

$$
F_{\rm avg}
=
\frac{dF_e+1}{d+1}
=
\frac{4F_e+1}{5}.
$$

Without recovery, odd-parity states lie outside the code. Define code survival

$$
s
=
\operatorname{Tr}
\left[
P\mathcal N_t(P/d)
\right].
$$

The Haar-averaged overlap with the original encoded state is then

$$
F_{\rm avg}^{\rm no}
=
\frac{dF_e^{\rm no}+s}{d+1}.
$$

It is an encoded-state overlap for a physical TP channel, not the average fidelity of a trace-preserving projected logical channel.

### 7.3 Leakage and logical TP defect

Without recovery,

$$
s_{\rm no}=a_0+3a_2,
$$

and

$$
\ell_{\rm no}=1-s_{\rm no}.
$$

Projecting the no-recovery output into the code gives a trace-decreasing logical block with TP defect

$$
\delta_{\rm TP}=1-s_{\rm no}.
$$

The original physical noise channel remains exactly TP. The plotted TP defect belongs only to the projected logical block. Parity, optimal, and oracle recovery all return the state to the code and have zero logical TP defect.

## 8. Knill-Laflamme residual

### 8.1 Definition

Exact correction of Kraus operators $K_a$ requires

$$
PK_a^\dagger K_bP=c_{ab}P.
$$

For each pair, define

$$
c_{ab}
=
\frac{1}{d}
\operatorname{Tr}(PK_a^\dagger K_bP)
$$

and the normalized residual

$$
r_{ab}
=
\frac{
\left\|
PK_a^\dagger K_bP-c_{ab}P
\right\|_F
}{\sqrt d}.
$$

Because

$$
K_a^\dagger K_b\propto Z_{a\mathbin\triangle b},
$$

the residuals are aggregated by the symmetric-difference product $T=a\mathbin\triangle b$:

$$
\mathcal R_T
=
\sqrt{
\sum_a r_{a,a\mathbin\triangle T}^2
}.
$$

### 8.2 Why only weight-two products fail

There are three cases:

1. If $|T|$ is odd, then $Z_T$ changes the $XXXX$ syndrome and

   $$
   PZ_TP=0.
   $$

   The residual is zero because the error spaces are orthogonal.

2. If $T=\varnothing$ or $T=\{1,2,3,4\}$, then $Z_T$ is identity or the $ZZZZ$ stabilizer on the code. The residual is again zero.

3. If $|T|=2$, then $Z_T$ is a nontrivial logical $Z$ operator. It is not proportional to $P$, and the residual is nonzero.

![Weighted Knill-Laflamme residual over time](figures/kl-residual-heatmap.png)

The six bright rows are precisely

$$
Z_{12},Z_{13},Z_{14},Z_{23},Z_{24},Z_{34}.
$$

The maximum aggregated residual grows from $0.053343$ at $t\gamma=0.25$ to $0.249885$ at $t\gamma=8$. The heat map makes the structural problem visible: the uncorrectable terms are logical operators inside the code, not leakage between syndrome sectors.

## 9. Numerical results

### 9.1 Recovery curves

![Recovery performance](figures/recovery-performance.png)

| Storage interval | Metric | No recovery | Parity + fixed $Z_1$ | Optimal system-only | External-record oracle |
|---:|---|---:|---:|---:|---:|
| $t\gamma=0.25$ | $F_e$ | 0.888519 | **0.915190** | **0.915190** | 1.000000 |
| $t\gamma=0.25$ | $F_{\rm avg}$ | 0.889478 | **0.932152** | **0.932152** | 1.000000 |
| $t\gamma=8$ | $F_e$ | 0.141178 | **0.266120** | **0.266120** | 1.000000 |
| $t\gamma=8$ | $F_{\rm avg}$ | 0.212989 | **0.412896** | **0.412896** | 1.000000 |

At the reference cycle,

$$
q=0.0291177,
$$

and

$$
(a_0,a_1,a_2)
=
(0.888519,0.0266715,0.00159837).
$$

The recovered logical distribution is

$$
(b_0,b,b,b)
=
(0.915190,0.0282699,0.0282699,0.0282699).
$$

At $t\gamma=8$, it is nearly uniform:

$$
(b_0,b,b,b)
=
(0.266120,0.244627,0.244627,0.244627).
$$

The asymptotic limit is the completely dephased logical channel

$$
(b_0,b,b,b)\longrightarrow(1/4,1/4,1/4,1/4),
$$

with

$$
F_e\longrightarrow\frac14,
\qquad
F_{\rm avg}\longrightarrow\frac25.
$$

### 9.2 Leakage and trace preservation

![Leakage and trace-preservation diagnostics](figures/leakage-and-tp-diagnostics.png)

| Quantity | $t\gamma=0.25$ | $t\gamma=8$ |
|---|---:|---:|
| No-recovery code survival | 0.893314 | 0.500231 |
| No-recovery leakage | 0.106686 | 0.499769 |
| Parity/optimal leakage | $<10^{-14}$ | $<10^{-14}$ |
| Noise-channel TP error | $8.9\times10^{-16}$ | $8.9\times10^{-16}$ |
| Recovery-channel TP error | 0 | 0 |
| Constructive-bound optimality gap | $3.3\times10^{-16}$ | $5.6\times10^{-17}$ |

Parity recovery solves the leakage problem exactly in this ideal model. Its remaining infidelity is entirely logical.

## 10. Why faster repetition does not help

For one recovery cycle of duration $\tau$, the recovered logical Pauli distribution is symmetric. Its three nontrivial Fourier eigenvalues are all

$$
\lambda=b_0-b=a_0-a_2.
$$

Using the exact class probabilities,

$$
a_0-a_2=(1-2q)^2.
$$

Since

$$
1-2q=e^{-2\gamma_\phi\tau},
$$

we have

$$
\lambda=e^{-4\gamma_\phi\tau}.
$$

After $n=T/\tau$ identical recovery cycles, the identity probability is

$$
F_e^{(n)}
=
\frac{1+3\lambda^n}{4}
=
\frac{1+3e^{-4\gamma_\phi T}}{4}.
$$

The cycle duration cancels. Therefore ideal infinitely frequent parity correction removes repeated physical syndrome leakage but cannot suppress the accumulated logical dephasing.

![Cadence invariance](figures/cadence-invariance.png)

For $T\gamma=8$, cycle counts from $1$ to $128$ all give

$$
F_e=0.2661202010
$$

with numerical spread $7.2\times10^{-15}$.

This explains the earlier four-cat result near $0.266$: it is the exact optimal system-only limit for this code, noise model, and quantum-information objective—not a failure to search over enough feedback frequencies.

## 11. Scientific interpretation

### 11.1 What parity control can protect

The recovery can keep every individual computational logical basis state inside the four-cat code and can return negative-parity phase errors to the positive sector. If the memories are treated as classical labels, this can look highly successful.

### 11.2 What it cannot protect

An arbitrary quantum state of the two logical qubits contains relative phases between the four cat labels. Weight-two products of possible physical phase errors act as nontrivial logical $Z$ operators. The system syndrome does not identify them, and no state-independent system-only CPTP map can infer them from an unknown encoded state.

This is the operational content of the nonzero Knill-Laflamme residual and the gap

$$
F_e^{\rm oracle}-F_e^{\rm system,opt}.
$$

### 11.3 What would close the gap

At least one assumption must change:

1. **External monitoring:** retain a physical error record, as the oracle does.
2. **A larger-distance code:** embed the memory labels in a code that corrects the relevant phase errors.
3. **More redundancy:** add physical qubits and independent syndrome information without measuring the logical label.
4. **Restricted information objective:** protect only a classical ensemble of stored labels rather than arbitrary superpositions.
5. **Biased or correlated noise:** exploit structure that makes one error class distinguishably more likely, though this does not create exact correction of all branches.

The result therefore sharpens the publication claim. Quantum control can preserve the memory manifold and improve classical-label performance, but genuine multi-memory quantum preservation requires an error-correcting geometry compatible with the full stored subspace.

## 12. Reproducibility

- `optimal_system_recovery.py` constructs the code, exact dephasing Kraus channel, logical channels, parity recovery, external-record oracle, exact optimal bound, KL residual, and cumulative channel.
- `run_experiment.py` generates five figures, CSV tables, and `data/summary.json`.
- `test_optimal_system_recovery.py` contains eight physics and numerical regression tests.
- `data/metrics_over_time.csv` contains all fidelity, survival, and TP curves.
- `data/logical_channel_over_time.csv` contains the four recovered logical Pauli probabilities.
- `data/kl_residual_by_product.csv` contains the full time-dependent residual heat-map values.
- `data/cadence_sweep.csv` contains the repeated-cycle calculation.

Run from this directory with

```powershell
C:\Users\sidne\anaconda3\python.exe run_experiment.py
C:\Users\sidne\anaconda3\python.exe -m pytest -q test_optimal_system_recovery.py
```

The eight tests verify the four-dimensional stabilizer code, CPTP recovery, exact return to the code, agreement between the constructive recovery and analytical optimum, logical-channel trace preservation, exact oracle correction with branch access, the weight-two Knill-Laflamme obstruction, cadence invariance, and physical-noise trace preservation.
