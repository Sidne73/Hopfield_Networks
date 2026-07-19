# Publication-readiness audit after the repair experiments

## Verdict

The project now supports a strong finite-size diagnostic paper and a rigorous
channel-specific optimality result. It is still **not ready for PRX
submission** because it does not yet demonstrate protected quantum associative
recall, typical scaling, or experimental break-even. The paper draft states
those limits explicitly.

## Red-team issues closed in this round

| Original issue | Repair | Status |
|---|---|---|
| The branch-aware curve was described like a richer system syndrome | Relabeled everywhere as an environment-record oracle; the $[[4,2,2]]$ common-syndrome obstruction is explicit | Closed |
| No optimal system-only recovery | Exact maximum-class upper bound and constructive fixed-$Z_1$ lower bound coincide | Closed for equal independent dephasing |
| Basis fidelities were the main quantum witness | Entanglement fidelity and Haar-averaged logical fidelity are now primary in the isolated channel study | Closed for the four-cat channel |
| Controller-on/no-noise ablation missing | Complete four-way fixed-time ablation implemented | Closed for the two-memory model |
| Best recall values used different readout times | Draft abstract and primary comparison use the common endpoint $t\gamma=8$ | Closed |
| “Syndrome-resolution” plot was physically misleading | Axis, derivation, captions, and paper interpretation now refer to external error-branch availability | Closed |
| Classical comparison sounded like an advantage benchmark | Reframed as an exact population embedding and transverse-field negative control | Closed |
| Experimental feasibility was only asserted from primitives | Five-transmon protocol and phenomenological parity-fidelity/latency stress map added | Partially closed |
| Figure story was diffuse | Added task-hierarchy schematic, split undersized composite figures, and consolidated provenance | Closed |

## Fatal PRX gaps that remain

1. **No positive end-to-end quantum protection.** The common retrieval model
   improves label fidelity but not the tested coherence. Its logical Choi
   matrix and entanglement fidelity have not been reconstructed under the
   retrieval bath.
2. **No retrieval-compatibility theorem.** The exact optimum concerns a
   dephasing channel inside the code. A new theorem must also constrain basin
   contraction outside the memory manifold.
3. **No constructive redundant controller.** The present data establish why
   four qubits are insufficient, but do not yet show a six- or eight-qubit
   design that improves both recall and logical channel fidelity.
4. **No scaling or typicality.** Results use structured $N=4$ and $N=6$
   examples. Random codebooks, increasing load, uncertainty across instances,
   and resource scaling remain absent.
5. **No fair advantage test.** The classical embedding is a valuable negative
   control, but memory semantics and controller budgets are not yet common
   across the central quantum and classical tasks.
6. **No device-level break-even.** The hardware map is phenomenological and
   deliberately combines stress anchors from separate experiments. It omits
   amplitude damping, leakage, correlated faults, drift, and pulse-level
   calibration.

## Strongest current claim

> In an exact four-qubit Hopfield analog, ideal parity feedback improves
> finite-time associative-label fidelity but fails to protect quantum
> information across the stored-label span. For equal independent phase
> dephasing on the corresponding four-cat $[[4,2,2]]$ space, fixed-$Z_1$
> parity recovery already attains the global state-independent system-only
> entanglement-fidelity optimum, while perfect reversal requires an external
> record of the realized error branch.

## Submission decision rule

Reassess PRX only after one of two paths succeeds:

- **Constructive path:** a redundant or monitored controller improves both
  fixed-time basin recall and logical entanglement fidelity over a finite,
  hardware-relevant parameter region and shows a trend beyond one codebook.
- **No-go path:** a theorem quantitatively links retrieval-basin geometry,
  correctable error algebra, memory-space dimension, and controller resources,
  with the current model as a saturating or diagnostic example.

Without one of those advances, a specialized quantum-information or open
systems journal is a more realistic target for the present finite-size result.
