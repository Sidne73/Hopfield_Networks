# Memory-compatible control: working theory note

![Three nested memory tasks](task-hierarchy.png)

The three tasks are nested in evidentiary strength. Successful associative
classification does not by itself prove retention of selected nonclassical
patterns, and high fidelity for every selected pattern does not prove that the
channel preserves arbitrary quantum information in their span.

## 1. Two notions of stored information

Let the intended memories be orthonormal states

$$
\{|\xi^\mu\rangle\}_{\mu=1}^{K}
$$

and let

$$
P_{\mathcal M}
=\sum_{\mu=1}^{K}|\xi^\mu\rangle\langle\xi^\mu|
$$

project onto their span.

A classical associative-memory benchmark probes only diagonal operators

$$
|\xi^\mu\rangle\langle\xi^\mu|.
$$

A quantum-memory benchmark must additionally probe

$$
|\xi^\mu\rangle\langle\xi^\nu|,
\qquad \mu\ne\nu.
$$

Therefore, high per-memory fidelity does not imply preservation of the quantum
memory manifold.

## 2. Exact correction condition

For an error set $\{E_a\}$, a recovery preserving every state in
$\mathcal M$ exists if

$$
P_{\mathcal M}E_a^\dagger E_bP_{\mathcal M}
=c_{ab}P_{\mathcal M}.
$$

If instead

$$
P_{\mathcal M}E_a^\dagger E_bP_{\mathcal M}
=\sum_\mu c_{ab}^{(\mu)}
|\xi^\mu\rangle\langle\xi^\mu|,
$$

then the stored basis projectors can remain fixed while superpositions acquire
memory-dependent phases or dephase after averaging over unknown errors.

This motivates the following terminology.

### Label-compatible recovery

A channel $\mathcal R\mathcal E$ is label compatible when

$$
\mathcal R\mathcal E
\left(|\xi^\mu\rangle\langle\xi^\mu|\right)
\approx|\xi^\mu\rangle\langle\xi^\mu|
$$

for every $\mu$.

### Coherence-compatible recovery

It is coherence compatible when

$$
\mathcal R\mathcal E
\left(|\xi^\mu\rangle\langle\xi^\nu|\right)
\approx|\xi^\mu\rangle\langle\xi^\nu|
$$

for every pair $(\mu,\nu)$.

Coherence compatibility implies label compatibility, but not conversely.

## 3. Associative retrieval adds another constraint

Ordinary quantum error correction begins with a state already inside a code
space. Associative memory begins with a corrupted input outside the memory
manifold and must contract it toward one of several attractors.

Write the total generator as

$$
\mathcal L
=\mathcal L_{\mathrm{retrieve}}
+\mathcal L_{\mathrm{noise}}
+\mathcal L_{\mathrm{control}}.
$$

A compatible controller should be approximately dark on the memory manifold,

$$
\mathcal L_{\mathrm{control}}(\rho)\approx0
$$

for all $\rho=P_{\mathcal M}\rho P_{\mathcal M}$, while still driving the
relevant error spaces back toward $\mathcal M$.

At the same time, $\mathcal L_{\mathrm{retrieve}}$ must not mix the basins so
strongly that all inputs converge to the same stationary mixture. This creates
a three-way design problem:

1. basin contraction;
2. memory-label discrimination;
3. coherence preservation inside $\mathcal M$.

## 4. Metrics required to distinguish these functions

For corrupted inputs $\rho_{\mu,r}(0)$ generated from memory $\mu$ at
corruption level $r$, define the memory-population matrix

$$
Q_{\nu|\mu}(t,r)
=\langle\xi^\nu|\rho_{\mu,r}(t)|\xi^\nu\rangle.
$$

For orthogonal memories, include an outside outcome

$$
Q_{\perp|\mu}=1-\sum_\nu Q_{\nu|\mu}.
$$

This enlarged matrix is a normalized confusion matrix. Nonorthogonal targets
instead require a specified decoder POVM.

Useful label metrics are

$$
F_{\mathrm{avg}}(t,r)
=\frac1K\sum_\mu Q_{\mu|\mu}(t,r)
$$

and

$$
F_{\mathrm{worst}}(t,r)
=\min_\mu Q_{\mu|\mu}(t,r).
$$

For coherent storage, propagate the operator

$$
O_{\mu\nu}(0)=|\xi^\mu\rangle\langle\xi^\nu|
$$

and measure the transfer coefficient

$$
\chi_{\mu\nu}(t)
=\langle\xi^\mu|O_{\mu\nu}(t)|\xi^\nu\rangle.
$$

The complex matrix $\chi_{\mu\nu}$ exposes both memory-dependent logical
dephasing and coherent logical phases that are invisible in the population
matrix. Its magnitude alone is not a complete quantum-memory certificate; a
logical Choi matrix and entanglement fidelity are required for that purpose.

## 5. Nondegenerate code-space packing illustration

Suppose $\dim\mathcal M=K$ and the controller must distinguish the identity
from every phase-error subset of weight at most $w$. For a nondegenerate code,
the error spaces must fit orthogonally inside the $2^N$-dimensional physical
Hilbert space:

$$
K\sum_{j=0}^{w}\binom Nj\le2^N.
$$

For correction of one independent phase error,

$$
K(N+1)\le2^N.
$$

The four-memory experiment has $N=4$ and $K=4$, which would require

$$
K(N+1)=20>16.
$$

Thus a nondegenerate recovery that resolves all four single-$Z$ errors cannot
fit in the same four-qubit Hilbert space. Degenerate correction can evade this
simple counting only when physical errors sharing a syndrome are logically
degenerate. In the tested encoding the errors are syndrome-degenerate but not
logically degenerate: they act identically on each basis projector but not on
inter-memory coherences.

In fact, the tested four-cat manifold is exactly the $[[4,2,2]]$ stabilizer
code

$$
\mathcal M
=\{|\psi\rangle:XXXX|\psi\rangle=|\psi\rangle,
\;ZZZZ|\psi\rangle=|\psi\rangle\}.
$$

All single phase errors $Z_i$ share the same system syndrome, and
$Z_i\mathcal M=Z_j\mathcal M$ for every $i,j$. The direct obstruction is

$$
P_{\mathcal M}Z_iZ_jP_{\mathcal M}
\not\propto P_{\mathcal M}
$$

for $i\ne j$: $Z_iZ_j$ is a nontrivial logical operator. Therefore no
post-noise recovery acting only on these four data qubits (with an ancilla
that did not monitor the bath) can exactly correct all $Z_i$ while preserving
an arbitrary state in $\mathcal M$. The branch-aware numerical upper bound is
environment-assisted trajectory reversal, not a more detailed syndrome of
this code.

This provides a resource interpretation of the numerical result: preserving
classical memory labels can require less error information and redundancy than
preserving a $K$-dimensional quantum memory. The plotted inequality is only a
nondegenerate code-space packing illustration; it is not an associative
capacity theorem.

![Nondegenerate code-space packing illustration](capacity_protection_bound.png)

The figure is generated by `capacity_protection_bound.py` and shows the
nondegenerate upper bound for correction of one and two phase errors.

## 6. Exact system-only optimum for the symmetric phase channel

For equal independent phase dephasing on the four-cat $[[4,2,2]]$ code, the
recovery problem reduces exactly to maximum-likelihood selection among four
logical phase classes in each parity sector. If

$$
a_0=(1-q)^4+q^4,
$$

$$
a_1=q(1-q)^3+q^3(1-q),
$$

and

$$
a_2=2q^2(1-q)^2,
$$

then Bessel's inequality gives the state-independent CPTP upper bound

$$
F_e^{\mathrm{system,opt}}\le a_0+a_1.
$$

Fixed-$Z_1$ parity recovery attains that bound, hence

$$
F_e^{\mathrm{system,opt}}
=F_e^{\mathrm{parity}+Z_1}
=a_0+a_1.
$$

At $t\gamma=8$ this is $0.266120$. Repeating the ideal recovery from one to
128 cycles at fixed total time leaves the result invariant to
$7.2\times10^{-15}$. The full proof, logical channel, and diagnostics are in
`../experiments/optimal_system_recovery/EXPERIMENT_LOG.md`.

## 7. Working publication hypothesis

The current evidence supports the hypothesis that simple parity feedback can
substantially improve classical-label retrieval while failing to preserve a
multidimensional quantum memory manifold. A high-impact contribution would
either:

- construct a scalable syndrome/controller architecture satisfying both
  requirements; or
- establish a quantitative trade-off between associative capacity, syndrome
  resources and inter-memory coherence.

This note now contains an exact channel-specific optimality result. A theorem
that also constrains basin contraction outside $\mathcal M$, approximate
correction for generic codebooks, and scaling with $N$ and pattern count remain
open work packages.
