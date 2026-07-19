# Draft response to assigned theory comments

This document is concise response-letter text. Detailed derivations and
assumptions are in `THEORY_LOG.md`.

## Reviewer 1, Comment 1: absence of true associative attractors

We agree with the central distinction. A finite primitive Davies generator has
a unique Gibbs fixed point, so our label retention is finite-time/metastable
and not evidence of multiple asymptotic attractors. We will replace broad
"basin stability" language with "finite-window contraction" or "controlled
preservation" and state the generator's fixed-point limitation explicitly.

We do not adopt the jump operator proposed in the report because, for
orthogonal memories, it is algebraically zero:

$$
|\xi^\mu\rangle\langle\xi^\mu|
\sum_{\nu\ne\mu}|\xi^\nu\rangle\langle\xi^\nu|=0.
$$

Instead, we give a valid non-equilibrium stabilizer-pumping construction

$$
L_j=\sqrt{\kappa_j}U_j(I-S_j)/2,
$$

which makes the full memory code a dark space. We emphasize that a
multidimensional dark space is not, by itself, a set of nonlinear
label-selecting attractors.

## Reviewer 1, Comment 3: two-memory versus global four-cat optimization

We agree that the expanded $d_L=4$ theorem cannot substitute for an analysis
of the actual $d_L=2$ memory. We now derive the exact primary result. For
isolated equal-rate phase noise and ideal fixed-$Z_1$ parity recovery,

$$
\Lambda_{2,t}(\rho)=(1-r)\rho+rZ_L\rho Z_L,
\qquad
r=\frac{1-e^{-4\kappa_\phi t}}2.
$$

We further prove that this recovery is terminal-CPTP optimal on the actual
$[[4,1,2]]$ space:

$$
F_{e,2}^{\rm terminal,opt}=1-r.
$$

At $t\Gamma_{\rm ret}=8$ and $\kappa_\phi=0.12\Gamma_{\rm ret}$, this is
$0.5107468007$, not $0.266120$. We relabel the latter value as an expanded-code
diagnostic.

The single-known-state optimization is trivial without label constraints
because a replacement channel prepares $|+_L\rangle$ with unit fidelity. With
exact preservation of both label projectors, we prove analytically that no
postprocessing can increase the surviving coherence. We also state the
well-posed approximate Pareto SDP and its two exact endpoints. To be explicit,
the exact-label point and the unconstrained replacement endpoint are solved;
the complete intermediate approximate Pareto frontier is **formulated but not
solved in this theory workstream**. It must be reported as future work unless a
separate numerical calculation completes it. No Pareto curve is inferred from
the four-cat theorem.

## Reviewer 2, Comment 4: quantitative compatibility

We introduce an encoding isometry $V$, an erasure-flagged logical channel
$\widetilde\Lambda_t$, worst-label error $\epsilon_{\rm label}$, and diamond
error $\epsilon_\diamond$. Compatibility is now a falsifiable thresholded
statement:

$$
\epsilon_{\rm label}\le\varepsilon_{\rm cl},
\qquad
\epsilon_\diamond\le\varepsilon_{\rm q},
$$

with tolerances declared before inspecting results. Leakage is an explicit
erasure outcome rather than being silently renormalized.

## Reviewer 2, Comment 5: code-space conflation

Corrected. We use $(N,M,d_L)=(4,2,2)$ for the primary two-cat $[[4,1,2]]$
model and $(4,4,4)$ for the expanded four-cat $[[4,2,2]]$ channel test. The
new two-memory theorem and endpoint are stated before the expanded diagnostic.

## Reviewer 2, Comment 9: missing WLOG steps

We supply the missing reductions. The noisy code output is block diagonal in
orthogonal syndrome copies; precomposing the recovery with syndrome pinching
therefore leaves the composite channel unchanged. Leakage output can be
replaced by a fixed code state without reducing entanglement fidelity. Each
syndrome then induces a normalized logical CPTP map with

$$
\sum_kB_{s,k}^\dagger B_{s,k}=I_d.
$$

Extending the commuting error Paulis to a complete logical Pauli basis makes
the Parseval/Bessel bound explicit and yields

$$
F_{e,s}\le\max_\ell a_{s\ell}.
$$

## Reviewer 2, Comment 10: terminal versus interleaved control

We narrow the theorem to its proven scope:

> No terminal CPTP recovery acting on the four-qubit output of the stated
> finite-time Pauli channel exceeds $a_0+a_1$ on the expanded four-cat code.

It does not bound arbitrary adaptive or Hamiltonian interventions. The cadence
result concerns only the specific ideal parity protocol and is stated
separately.

## Reviewer 2, Comment 11: cadence invariance

We now prove the result branch by branch. With

$$
f(E)=Z_1^{|E|\bmod2}Z_E,
$$

one has

$$
f(E_2)f(E_1)=f(E_1\triangle E_2).
$$

Thus repeated ideal fixed-$Z_1$ parity recovery is equivalent to one recovery
on the accumulated random-$Z$ subset. We explicitly list failure conditions,
including $X/Y$ transitions, non-Pauli noise, latency, measurement error, and
noncommuting retrieval evolution.

## Reviewer 2, Comment 20: dilation-dependent oracle

We agree and replace representation-independent wording by an explicit
Stinespring dilation

$$
W|\psi\rangle
=\sum_E\sqrt{p_E}Z_E|\psi\rangle|E\rangle_{\rm env}.
$$

Unit recovery assumes that this orthogonal branch record is physically
measurable. We call it a dilation-dependent benchmark. We also define an
outcome-confusion instrument $\mathcal J_y$ that can represent detection
efficiency, missed events, dark counts, and finite resolution, while reserving
continuous monitored-jump claims for a future microscopic model.

## Reviewer 2, Comment 23: packing bound

We add the requested limitation verbatim in substance: the inequality applies
only to nondegenerate exact correction of the declared finite-weight phase
errors and is not an associative-capacity bound. We state the additional data
needed for a genuine asymptotic claim, including a family $(N,M_N,d_{L,N})$ and
vanishing retrieval and diamond errors.

## Reviewer 2, Comment 24: scalable family and resource count

We give the formal pair-stabilizer extension

$$
H_N=-J\sum_{j=1}^{N/2}Z_{2j-1}Z_{2j}-\lambda X^{\otimes N}
$$

and count its $N/2+1$ terms, weight-$N$ global term, and serial or tree-parallel
parity-measurement resources. This exercise exposes the limitation: distance
remains two and the global operation grows with $N$. We therefore state that
the present work does not define a validated scalable associative-memory
architecture.

This is a resource-counted structural example, not evidence that
$\epsilon_{\rm rec}(N)$ or $\epsilon_\diamond(N)$ vanishes with size.

## Reviewer 2, Comment 27: notation

We adopt $N$ for physical qubits, $M$ for operational label count, and $d_L$
for logical Hilbert-space dimension. The primary and expanded systems are
labelled $(4,2,2)$ and $(4,4,4)$, respectively, in every theorem and table.
