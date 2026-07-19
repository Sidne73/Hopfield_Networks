# Scope and claim decisions after peer review

This document records decisions that cannot be repaired merely by adding another curve.

## 1. What the primary model is

The primary construction is a finite, stabilizer-assisted Hopfield toy model with

$$
(N,M,d_L)=(4,2,2),
$$

where $N$ is the number of physical qubits, $M$ is the number of operational labels, and $d_L$ is the dimension of their encoded span. Its Hamiltonian is

$$
H(\lambda)=H_{\rm Hebb}+\lambda H_{\rm stab}
=-(Z_1Z_2+Z_3Z_4)-\lambda X_1X_2X_3X_4.
$$

The Hebbian part supplies the classical low-energy strings; the stabilizer part selects coherent plus cats. Calling the complete Hamiltonian simply “Hopfield” obscures this distinction, so the revision will consistently use “stabilizer-assisted Hopfield toy model.”

## 2. Storage, preservation, and recall

Three differences will be reported separately:

$$
\Delta_{\rm control}(t)=F_{\rm controlled}(t)-F_{\rm noisy\ passive}(t),
$$

$$
\Delta_{\rm retrieval}(t)=F_{\rm controlled}(t)-F_{\rm input},
$$

and, for retention initialized exactly in a memory,

$$
\Delta_{\rm retention}(t)=F_{\rm controlled}(t)-F_{\rm noisy\ passive}(t).
$$

The previous $t\Gamma_{\rm ret}=8$ cue result has positive control gain but negative retrieval gain. It will not be called recall improvement over the cue.

## 3. Attractors and stationary states

The implemented Davies generator is linear and finite dimensional. If its stationary state is unique, neither stored cat is a distinct asymptotic attractor. The supported claim is finite-time contraction/preservation before thermal label mixing. A spectral hierarchy may justify the word “metastable,” but only after the spectrum and observable overlap are computed.

Reviewer 1 proposes

$$
L_\mu=\sqrt\kappa\,|\xi^\mu\rangle\langle\xi^\mu|
\sum_{\nu\ne\mu}|\xi^\nu\rangle\langle\xi^\nu|.
$$

For orthogonal memories, every product $|\xi^\mu\rangle\langle\xi^\mu|\xi^\nu\rangle\langle\xi^\nu|$ vanishes when $\nu\ne\mu$. Thus the displayed operator is identically zero and cannot contract a basin. We accept the conceptual request for non-equilibrium, label-sector-preserving dissipation but cannot implement this particular expression as written. A valid alternative needs jumps mapping states outside a target sector into that sector while annihilating every code state, for example operators of the form

$$
L_{\mu,a}=\sqrt{\kappa_{\mu,a}}\,|\xi^\mu\rangle\langle e_{\mu,a}|,
$$

with orthogonal excited states $|e_{\mu,a}\rangle$ and no cross-label action. Such a construction is model-designed dissipation, not evidence of a generic associative mechanism.

## 4. The recovery theorem

The theorem will be split into two results:

1. an isolated-dephasing theorem on the actual $(4,2,2)$ encoded label space;
2. an expanded $(4,4,4)$ channel diagnostic retained only to show how the obstruction worsens on a larger cat manifold.

Both are terminal system-only recovery statements for a declared Pauli channel. Neither is a bound over arbitrary interleaved quantum combs or over the noncommuting combined retrieval-plus-noise Liouvillian.

State-specific recovery of one known superposition is not a quantum-memory task: a constant state-preparation channel can achieve unit fidelity when the input is known. The meaningful constrained question is whether one CPTP recovery preserves both label projectors while maximizing coherence across their unknown superpositions. This constraint will be handled analytically or as a Pareto optimization by the theory workstream.

## 5. Cadence

Cadence invariance is an algebraic property of independent Pauli-$Z$ increments and repeated identical fixed-site parity recovery. It is not assumed for the complete model with $\mathcal L_{\rm ret}$, Hamiltonian noncommutation, unequal corrections, latency, or non-Pauli noise. The complete model will be evaluated through its exact combined propagator.

## 6. Classical comparison and coherent field

At $\Omega=0$, the quantum population dynamics is constructed to equal a six-spin classical Glauber process. This is a reproducibility identity, not a quantum advantage benchmark. For $\Omega\ne0$, the existing jumps are not rebuilt from $H(\Omega)$; the scan is only an algorithmic perturbation of a fixed classical Markov embedding.

The revision therefore removes the transverse-field scan from the central physical evidence. It cannot rule out tunneling-assisted retrieval at large $N$, in barrier geometries not present here, or under a controlled-Hamiltonian Davies bath.

## 7. Scaling

No scalable associative family is defined by the present four-qubit construction. The nondegenerate phase-error packing inequality constrains only exact correction of a restricted error set; it is not an associative capacity bound. The paper will state both limitations explicitly. A general scaling claim would require a family $(N,M_N,d_{L,N})$, a cue distribution, a noise family, resource counts, and asymptotic conditions such as

$$
\epsilon_{\rm rec}(N)\to0,
\qquad
\epsilon_\diamond(N)\to0.
$$

## 8. Hardware feasibility

The existing heatmap combines effective anchors from different devices and omits essential error channels. It is not a break-even analysis and will be removed from the main evidence. It may be retained only as a clearly labeled phenomenological sensitivity illustration in supplemental material.

A genuine device claim requires an explicit equal-wall-clock cycle

$$
\mathcal C
=\mathcal N_{\rm latency}\circ
\mathcal R_{\rm meas}\circ
\mathcal N_{\rm map}\circ
\mathcal U_{\rm parity},
$$

including at least $T_1$, dephasing, leakage, correlated faults, assignment error, reset failure, crosstalk/ancilla backaction, pulse compilation, and uncertainty intervals. That model is beyond what the current cross-platform parameter collection can support honestly.

## 9. Revised central claim

The strongest defensible central statement is:

> In a four-qubit stabilizer-assisted Hopfield toy model with independent Markovian phase noise, ideal $X^{\otimes4}$-parity feedback can improve finite-time label preservation while failing to preserve the identity channel on the two-dimensional stored-state span.

Other encodings with location-resolving, degenerate, subsystem, bosonic, or monitored-environment syndromes may protect both quantities; the current construction does not establish otherwise.

