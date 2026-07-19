# Research roadmap toward a PRX-level study

## Central thesis under investigation

A controller for a quantum associative memory must do more than improve the
fidelity of one target. It must preserve the whole memory manifold while the
retrieval dynamics contracts corrupted states toward distinguishable stored
memories.

Let

$$
\mathcal M=\operatorname{span}\{|\xi^1\rangle,\ldots,|\xi^p\rangle\}
$$

be the stored-memory manifold. The project separates two levels of success:

1. **Classical-label protection:** each projector
   $|\xi^\mu\rangle\langle\xi^\mu|$ remains retrievable.
2. **Quantum-manifold protection:** every operator
   $|\xi^\mu\rangle\langle\xi^\nu|$, including $\mu\ne\nu$, is preserved
   against the corrected noise.

The second requirement is strictly stronger.

## Work packages

### WP1: Simultaneous multi-memory construction

- Construct one common Hebbian/stabilizer Hamiltonian containing at least two
  complement-symmetric cat memories.
- Determine its spectrum, intended and spurious minima, degeneracies and
  symmetry sectors.
- Evaluate retrieval from controlled corruptions rather than only Haar-random
  inputs.
- Report the full memory-confusion matrix.

### WP2: Controller compatibility

- Test parity feedback on individual memories and coherent superpositions.
- Derive the residual logical channel when the syndrome reveals parity but not
  the physical error location.
- Compare no correction, parity-only correction, the optimal system-only CPTP
  recovery, and an environment-record oracle. The last curve is an upper
  bound with access to the realized phase-error branch, not a syndrome
  obtainable from the four data qubits after the noise.
- Formulate memory-space error-correction conditions.

### WP3: Autonomous control

- Replace exact state-projector interactions by stabilizer-selective ancilla
  couplings.
- Add ancilla temperature, detuning, loss, dephasing and finite selectivity.
- Compare autonomous and measurement-based correction using equal-rate and
  equal-resource conventions.

### WP4: Classical-versus-quantum comparison

- Use the same stored binary patterns and Hebbian couplings.
- Compare recall probability, basin size, retrieval time and robustness.
- Separate coherent quantum effects from differences caused only by update
  rules or bath engineering.
- Avoid an advantage claim unless the resource model is explicit.

### WP5: Scaling and robustness

- Progress from exact $N=4$ density matrices to larger systems using quantum
  trajectories or tensor-network methods.
- Sweep phase noise, relaxation, correlated noise, controller error and
  feedback latency.
- Report worst-memory as well as average performance.
- Seek a finite parameter region in which the improvement survives overhead.

### WP6: Experimental design

- Select a primary platform: superconducting circuits or trapped ions.
- Decompose parity maps and ancilla couplings into native gates and resets.
- Use published parameter ranges for a pulse-level error budget.
- Identify a five- to eight-qubit demonstration that distinguishes the central
  claim from ordinary single-state stabilization.

## Publication gates

A high-impact submission requires all of the following:

- one common network stores and retrieves multiple memories;
- protection is evaluated for every memory and for inter-memory coherence;
- controller imperfections are included;
- at least one nontrivial scaling trend is established;
- the classical comparison is operationally fair;
- the proposed control is decomposable into realistic operations;
- all figures are reproduced from versioned scripts and data;
- negative results and scope limitations are explicit.

## Current baseline: what this phase actually established

| Question | Current answer | Evidence level |
|---|---|---|
| Does one common four-qubit device contain two intended cats? | Yes; both are exact degenerate ground states of one Hamiltonian | Exact diagonalization |
| Does the common bath improve corrupted-cue fidelity for both labels? | Yes over a finite window for the declared cue ensemble | Exact finite-size dynamics |
| Does parity feedback improve both stored-label populations? | Yes, symmetrically, with ideal instantaneous operations | Exact finite-size dynamics |
| Does parity feedback protect arbitrary quantum information in the memory span? | No; the tested coherence decays at the uncontrolled rate | Analytic channel law and exact dynamics |
| Can a richer post-noise syndrome on the same four qubits locate $Z_i$? | No; the four-cat span is the $[[4,2,2]]$ code and all $Z_i$ share one syndrome subspace | Exact stabilizer and Knill--Laflamme algebra |
| Does the current coherent field beat the classical dynamics? | No; the declared scan selects zero field | Exact population embedding and finite grid |
| Is the protocol at experimental break-even? | Unknown | Device-level model still required |
| Is there a scalable capacity advantage? | Unknown | No large-$N$, finite-load evidence yet |

The present work is therefore a diagnostic counterexample and design study,
not yet a demonstration of protected quantum associative recall.

### Execution status after this investigation round

- **Stage A: completed for equal independent phase dephasing.** The exact
  system-only optimum, logical channel, KL residual, and external-record oracle
  are implemented. Unequal and correlated channels remain open.
- **Stage B: partially completed.** The four-way control/noise ablation is
  complete, but the end-to-end retrieval model still lacks a controller that
  improves logical entanglement fidelity.
- **Stage C: open.** No multi-size or random-codebook scaling is claimed.
- **Stage D: baseline completed, fair advantage test open.** The exact
  classical population embedding is validated; matched controller resources
  and memory semantics remain to be built.
- **Stage E: sensitivity model completed, device validation open.** A
  five-transmon protocol and break-even map exist, but are not a pulse-level
  device prediction.
- **Stage F: draft assembled, submission gates not met.** The current TeX file
  is an honest working manuscript around the finite-size counterexample.

## Dependency-ordered execution plan

### Stage A: close the four-qubit channel problem

**Purpose:** turn the qualitative coherence failure into a complete logical
channel statement.

1. Identify the logical Pauli representatives of the $[[4,2,2]]$ memory
   space and tabulate every physical phase-error branch.
2. Compute the complex logical transfer matrix and logical Choi state with an
   explicit erasure flag for leakage.
3. Optimize the best state-independent CPTP system-only recovery by
   semidefinite programming.
4. Compare no recovery, fixed-$Z_1$ parity recovery, optimal system-only
   recovery, and the environment-record oracle.
5. Report entanglement fidelity, worst-state fidelity, average fidelity,
   leakage, and a distance to the identity channel.

**Gate A:** the oracle is never described as a system syndrome, and every
quantum-protection statement is channel level rather than a single-state
fidelity.

### Stage B: co-design retrieval and correction

**Purpose:** find either a constructive controller or a rigorous obstruction
for simultaneous recall and quantum storage.

1. Add the missing four-way ablation under one timing convention:
   no added noise/no control, added noise/no control, no added noise/control,
   and added noise/control.
2. Use one predeclared readout time or stopping rule for all cues and
   conditions; retain latency--fidelity Pareto curves as secondary data.
3. Test incoherent $X$, $Y$, and $Z$ cue corruption, coherent rotations,
   correlated dephasing, and $T_1$ loss separately from noise accumulated
   during retrieval.
4. Compare three designs:
   the current $[[4,2,2]]$ diagnostic, a redundant six-qubit phase-error
   baseline, and an ancilla-monitored architecture with an explicit record.
5. Check that control does not create new dominant attractors or shrink other
   basins while improving one target.

**Gate B:** one memory-independent controller improves both fixed-time recall
and logical entanglement fidelity over a nonzero parameter region, or a formal
no-go/trade-off result explains why no controller in the declared class can.

### Stage C: establish typicality and scaling

**Purpose:** distinguish a structured stabilizer example from a general
associative-memory phenomenon.

1. Sweep physical size $N$, classical pattern count $p$, load
   $\alpha=p/N$, noise strength, and control rate independently.
2. Use random, correlated, sparse, and code-designed pattern ensembles.
3. Optimize on training codebooks and report held-out median, interquartile
   range, bootstrap interval, and worst instance.
4. Track basin volume, retrieval time, logical lifetime, spurious-attractor
   weight, ancilla count, and number of syndrome bits.
5. Move from dense exact Liouvillians to sparse trajectories, symmetry
   reduction, matrix-product operators, or stabilizer simulation as the model
   permits.

**Gate C:** at least one trend survives increasing both $N$ and $p$, and the
claimed regime is not supported only by a hand-picked codebook.

### Stage D: fair classical and quantum baselines

**Purpose:** make any advantage statement operational rather than semantic.

Define one task before selecting the implementation: the same physical spin
budget, stored labels, corruption ensemble, readout rule, interaction norm,
connectivity, temperature, and controller-information budget. Compare:

1. classical Glauber/Hopfield retrieval;
2. its exact diagonal quantum embedding;
3. the coherent controlled model;
4. a redundant or parity-assisted classical memory;
5. a quantum measure-and-prepare baseline; and
6. an ordinary encoded quantum memory without associative retrieval.

Report success per physical spin, wall-clock time, control operation,
syndrome bit, and integrated control strength. A quantum-advantage claim is
permitted only if the quantum protocol wins a predeclared metric on held-out
instances after this accounting.

**Gate D:** the comparison has identical memory semantics and an explicit
resource table; otherwise it remains a negative control rather than an
advantage benchmark.

### Stage E: hardware break-even study

**Primary platform:** superconducting circuits, with trapped ions retained as
an alternate route.

1. Compile $ZZ$ interactions, $XXXX$ parity mapping, conditional recovery,
   readout, and reset into native gates and measured durations.
2. Include parity assignment error, feedback latency, reset error, leakage,
   data dephasing during measurement, crosstalk, and ancilla temperature.
3. If using a lossy ancilla, derive the effective jump by adiabatic
   elimination and validate it against the full data-plus-ancilla model.
4. Plot break-even regions against parity fidelity and cycle time or against
   $g/\kappa$ and ancilla occupation; overlay ranges from primary experiments.
5. Design a five- to eight-qubit falsification experiment preparing two
   labels and their logical superpositions under one fixed controller.

**Gate E:** a nonempty improvement region remains after the controller's own
errors and the comparison uses equal physical elapsed time.

### Stage F: PRX claim package

The submission narrative should contain:

1. a broadly understandable task hierarchy;
2. an exact theorem, obstruction, or bound involving both code-space
   protection and retrieval outside the memory manifold;
3. a constructive end-to-end protocol or a quantitatively sharp no-go result;
4. channel-level certification and fixed-time associative metrics;
5. scaling across codebooks and loads;
6. fair baselines; and
7. a hardware break-even map or experimental demonstration.

APS currently describes PRX as highly selective and prioritizing innovation,
quality, long-term impact, and broad accessibility. The manuscript should be
submitted there only after Gates A--E are met. Before submission, also add the
required nontechnical Popular Summary, a Data Availability Statement, an
immutable archive, dependency lock, figure manifest, author contributions,
and a cover letter explaining the cross-field significance.

## Decision tree

- If a redundant or monitored controller improves both retrieval and logical
  channel fidelity, develop a constructive protected-memory paper.
- If every local/resource-bounded controller exhibits the same incompatibility,
  derive a tight theorem and develop a no-go/trade-off paper.
- If improvement exists only for ideal primitives and vanishes below present
  hardware error rates, target a theory journal first and present the
  experimental curve as a future threshold.
- If the result remains restricted to one hand-picked four-qubit code, do not
  frame it as a PRX-ready demonstration; publish the mechanism only after
  adding a general analytic result.
