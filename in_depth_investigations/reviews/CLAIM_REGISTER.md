# Claim register and evidence status

This document prevents preliminary finite-size observations from becoming
overstated paper claims.

| Candidate claim | Status | Evidence required before submission |
|---|---|---|
| Parity feedback protects one four-qubit cat against the modeled dephasing | Established | Existing exact Lindblad and channel simulations |
| Parity-only feedback protects several stored cat labels individually | Established for the isolated four-cat manifold | Confirm inside the common retrieval Hamiltonian |
| Parity-only feedback preserves a multidimensional quantum memory | Refuted for the tested four-cat manifold | The manifold is the $[[4,2,2]]$ code; no system-only recovery can correct all single-$Z_i$ errors. Add redundancy or a monitored environment record |
| Fixed-$Z_1$ parity feedback is optimal for the symmetric four-cat phase channel | Established for state-independent system-only CPTP recovery | Exact maximum-class upper bound equals the constructive recovery; retest for unequal or correlated rates |
| Faster ideal parity cycles restore the missing four-cat quantum coherence | Refuted at fixed total time for the symmetric phase channel | $F_e=0.266120$ is invariant from 1 to 128 cycles to numerical precision |
| A lossy ancilla improves one-cat fidelity | Established for an ideal state-selective coupling | Replace projector coupling by native stabilizer interactions |
| Hamiltonian-only $XXXX$ control suppresses fixed white dephasing | Refuted in the tested model | It may work only after deriving frequency-dependent bath rates |
| Static pair-$XX$ control helps retrieval | Not supported | Current implementation causes leakage and lowers fidelity |
| Quantum retrieval outperforms classical Hopfield retrieval | Open | Matched task, couplings, corruptions, timing and uncertainty |
| Control increases multi-memory capacity | Open | Scaling in both system size $N$ and memory number $p$ |
| Proposed architecture is experimentally feasible | Partially supported | Native-gate decomposition and realistic error budget |

## Non-negotiable distinctions

1. **Post-correction fidelity versus cycle-average fidelity.** A value sampled
   immediately after feedback is an upper point in a sawtooth trajectory.
2. **State stabilization versus associative recall.** Convergence from a Haar
   ensemble is not a basin-of-attraction benchmark.
3. **Classical-label preservation versus quantum coherence preservation.** A
   diagonal confusion matrix cannot certify a quantum memory.
4. **Finite-size improvement versus scaling advantage.** Four-qubit results do
   not establish capacity or asymptotic protection.
5. **Control availability versus nonzero-control performance.** If zero
   amplitude is allowed, an optimized control family cannot be worse than the
   uncontrolled system under the same objective.
