# Hostile PRX referee report

**Recommendation in the present form: reject, with encouragement to rebuild around a narrower and more rigorous central result.**

The project contains a valuable observation: a parity-feedback protocol can preserve every selected cat-memory projector while destroying coherence across their span. The simulations also honestly show that the common thermal retrieval bath eventually mixes the memory labels and that the best transverse-control amplitude in the matched population benchmark is zero. These are useful negative results.

They are not yet a PRX paper. The present evidence does not demonstrate a protected quantum associative memory, a quantum advantage, a scalable capacity law, or a physically realizable multi-memory recovery. Several current interpretations go beyond what the models establish. Most seriously, the “location-resolved upper bound” assumes access to the realized environment error branch even though the four-qubit encoding does not contain a system syndrome capable of identifying that branch.

This review covers the files currently present under `in_depth_investigations/`, especially the theory note, the control-compatibility experiment, the two-memory dynamics, the classical--quantum comparison, the claim register, and the literature review. The numerical tests are healthy: all 19 available regression and physics tests pass in the documented Anaconda environment. The objections below are therefore principally about physics, inference, benchmarking, and publication scope rather than simple coding mistakes.

## Bottom-line assessment

The defensible result today is:

> In a structured four-qubit cat-memory example, measuring only the global $XXXX$ parity and applying a fixed $Z_1$ correction can improve or even perfectly preserve selected memory populations while failing to protect an arbitrary state in the memory span. In a two-memory thermalization model, the same feedback improves finite-time label retention but leaves the tested inter-memory coherence essentially unprotected.

The following stronger claims are not supported today:

- that complete error-location information is extractable as a larger syndrome from the same four data qubits;
- that the protocol protects quantum information stored across several associative memories;
- that a general trade-off between associative capacity and protection has been established;
- that the current quantum memory outperforms a classical memory;
- that the controller is experimentally feasible at useful break-even parameters;
- that any favorable effect survives increasing $N$ or the load $p/N$.

The project can still become high impact, but it needs a theorem or bound, an end-to-end protected retrieval protocol, process-level certification, and scaling. A collection of small favorable fidelity curves will not survive PRX review.

## Fatal issues

“Fatal” means fatal to the present PRX claim package, not necessarily fatal to the research program.

### F1. The location-resolved oracle is not a realizable system-syndrome recovery for the chosen encoding

The four stored cats are not merely an arbitrary set. Their span is exactly the four-dimensional stabilizer code space

$$
\mathcal M
=\{|ψ\rangle:XXXX|ψ\rangle=|ψ\rangle,
\quad ZZZZ|ψ\rangle=|ψ\rangle\},
$$

which is a $[[4,2,2]]$ code. Every single phase error $Z_i$ produces the same stabilizer syndrome: it anticommutes with $XXXX$ and commutes with $ZZZZ$. More strongly, for every pair $i,j$,

$$
Z_i\mathcal M=Z_j\mathcal M,
$$

because $Z_iZ_j$ preserves $\mathcal M$ and acts as a nontrivial logical operator there. Thus the four error locations do not occupy four orthogonal error subspaces that could be distinguished by adding a more detailed post-error system measurement. They occupy the same physical syndrome subspace.

The direct Knill--Laflamme obstruction is

$$
P_{\mathcal M}Z_i^\dagger Z_jP_{\mathcal M}
=P_{\mathcal M}Z_iZ_jP_{\mathcal M},
$$

which is not proportional to $P_{\mathcal M}$ for $i\ne j$. Therefore no recovery channel acting only after the noise on the four-qubit system can exactly correct the set $\{I,Z_1,Z_2,Z_3,Z_4\}$ while preserving an arbitrary state in $\mathcal M$.

The oracle in `control_compatibility.py` does something different: it conditions the inverse on the actual Pauli branch $S$ used by the simulation. That is exact **environment-assisted error-trajectory reversal**, not ordinary syndrome recovery. It can be physical only if an external record becomes correlated with the error location while the noise occurs and that record is monitored with sufficient efficiency. Calling it what becomes possible when “a larger syndrome set identifies the error” is materially misleading for this code.

The problem is even sharper at finite cycle time. Independent dephasing has nonzero probability for every subset $Z_S$, not only the four single errors. Exact branch inversion in each cycle therefore assumes knowledge of the complete dephasing trajectory, including high-weight errors.

**Required fix:**

1. Relabel the curve “environment-record oracle” or “branch-aware reversal.” State explicitly that it is inaccessible to a post-noise system-only syndrome for this encoding.
2. Compute the optimal **state-independent CPTP recovery** available from the data system and any initialized ancilla that did not monitor the environment. For this small model, obtain it by semidefinite programming:

$$
F_e^\star(t)
=\max_{\mathcal R\;\mathrm{CPTP}}
F_e\!\left(\mathcal R\circ\mathcal E_t,
\operatorname{id}_{\mathcal M}\right).
$$

Plot parity feedback, the optimal system-only recovery, no recovery, and the environment-record oracle separately.
3. If exact location correction is a design goal, add redundancy. A concrete minimal direction is an asymmetric phase-error code encoding the two logical memory bits into more than four data qubits, for example two three-qubit phase-flip blocks as a transparent six-qubit baseline. Then derive and simulate the actual stabilizer measurement circuit.
4. If environment monitoring is instead the proposal, model detection efficiency, missed events, false events, latency, and the physical coupling that produces a location-resolved record. This becomes a monitored-open-system paper, not a standard QEC-syndrome paper.

### F2. The project does not yet demonstrate the simultaneous coexistence of associative retrieval and quantum protection

The control-compatibility experiment isolates a dephasing channel and intentionally omits retrieval. The two-memory experiment includes a common retrieval bath and parity feedback, but the controller does not protect the tested logical coherence:

| Metric at $t\gamma=8$ | No phase dephasing | Dephasing, uncontrolled | Dephasing + parity feedback |
|---|---:|---:|---:|
| Individual-memory retention fidelity | $0.9923$ | $0.5908$ | $0.7618$ |
| Logical coherence $C_{AB}$ | $0.9855$ | $0.02118$ | $0.02118$ |
| Superposition fidelity | $0.9922$ | $0.4497$ | $0.4968$ |

The feedback improves population retention and reduces leakage, but it leaves the reported inter-memory coherence decay essentially unchanged. This is evidence for classical-label protection, not quantum-manifold protection.

Moreover, the common thermal bath is not a permanent multi-label memory. Its Gibbs state places approximately $0.4995$ population in each ground-state memory, and a trajectory initialized in memory A approaches equal label populations with a fitted contrast time of roughly $559/\gamma$. The current device is at best a finite-time metastable memory. That may be scientifically legitimate, but it must be the explicit framework.

**Required fix:** construct and evaluate one end-to-end generator in which corrupted cues are retrieved while an independent noise channel and a physically specified controller act. Every main result must contain these four ablations under the same timing convention:

1. no added noise, no controller;
2. added noise, no controller;
3. no added noise, controller on;
4. added noise, controller on.

The third condition is missing from the present three-curve convention and is necessary to measure controller backaction on basins and coherent dynamics. Show that one controller improves both an associative metric and a process-level quantum metric over a nonzero parameter region. If this cannot be achieved, pivot the paper to a no-go or quantitative incompatibility theorem and make the negative result the contribution.

### F3. One equal superposition and coherence magnitudes do not certify a quantum memory

The current quantum tests use one balanced state and, in places, the magnitude

$$
|\chi_{\mu\nu}|
$$

of a coherence transfer coefficient. This is insufficient. Taking the magnitude discards coherent logical phase errors. A controller that deterministically applies a nontrivial diagonal logical unitary could yield $|\chi_{\mu\nu}|=1$ while being far from the identity channel. A single equal superposition can also be accidentally aligned with a preserved eigenvector of a wrong logical channel.

Basis-state fidelities are even weaker: a measure-and-prepare channel can achieve perfect values while being entanglement breaking. This is precisely the loophole the proposed paper claims to close, so its own certification standard must be channel level.

**Required fix:** for the complete memory space of dimension $K$, report:

- the projected logical Choi matrix, with leakage represented by an explicit erasure flag;
- entanglement fidelity to the identity using a $K$-dimensional reference;
- worst-case pure-state fidelity, obtained exactly or by a justified optimization;
- the complex logical transfer matrix, not only magnitudes;
- a distance to the identity channel, preferably the diamond norm for the small systems;
- leakage and trace-preservation diagnostics after projection;
- a two-design or tomographically complete set of logical inputs;
- syndrome-record mutual information with the memory label.

At minimum, define

$$
F_e
=\langle\Phi|
(\mathcal I_R\otimes\mathcal E_{mathrm{logical}})
(|\Phi\rangle\langle\Phi|)
|\Phi\rangle,
$$

and use it as the primary quantum-storage metric. Add a measure-and-prepare baseline that optimizes label identification and then recreates the target. A claimed quantum memory must exceed this entanglement-breaking baseline on a task that actually rewards coherence.

### F4. The “capacity--protection bound” is neither a general associative-capacity bound nor the explanation currently claimed

The inequality

$$
K\sum_{j=0}^t\binom Nj\le 2^N
$$

is a nondegenerate quantum Hamming packing bound for the selected phase-error set. It is not a new bound, it does not include associative basin geometry, and it is not a bound on Hopfield pattern capacity. Degenerate and channel-adapted codes require separate treatment. In the present four-qubit example, the direct Knill--Laflamme calculation is stronger and cleaner than the packing argument.

The notation also conflates two capacities. For a classical associative memory, $p$ is the number of distinguishable patterns. For a coherent quantum memory, $K=\dim\mathcal M$ is the Hilbert-space dimension whose arbitrary superpositions are protected. These are related only after the operational task and encoding are fixed. A plot of $K$ versus $N$ for nondegenerate phase-error correction is not by itself a trade-off between Hopfield capacity and protection.

**Required fix:**

1. Present the current plot, if retained, only as a “nondegenerate code-space packing illustration.”
2. Identify the current code explicitly as $[[4,2,2]]$ and evaluate the exact Knill--Laflamme residual

$$
D_{ab}
=P E_a^\dagger E_bP
-\frac{\operatorname{Tr}(P E_a^\dagger E_bP)}{K}P.
$$

Plot $\|D_{ab}\|$ for the complete finite-cycle error set.
3. For approximate correction, compute the best recovery fidelity rather than infer it from syndrome counting.
4. A publishable capacity--protection result must jointly involve $N$, load $p/N$, basin volume or recall error, noise strength, target lifetime, and controller resources. Derive such a bound or remove “capacity trade-off” from the main claim.

### F5. The classical--quantum comparison is an exact embedding, not a quantum-advantage benchmark

At $\Omega=0$, the quantum population dynamics is deliberately constructed to equal the classical Glauber master equation. The reported maximum population discrepancy is $4.4\times10^{-16}$. The best scanned transverse field is $\Omega=0$. Thus the main recall plot contains three coincident curves: the classical chain, its exact quantum embedding, and the optimized family whose optimum is the same zero-field point.

This is a useful implementation check and a negative control. It cannot support a quantum advantage or even a substantive performance comparison. Local dephasing has no effect on computational-basis populations at $\Omega=0$, so including it does not create a matched classical-versus-quantum robustness question.

There is also a task mismatch with the central cat-memory study. The six-spin benchmark treats $A$, $B$, $-A$, and $-B$ as four classical labels, while the cat construction identifies each pattern and its inverse within one quantum state. The number and meaning of memories are therefore different. The main controlled model uses four qubits and two cats, while the comparison uses six spins and four operational classical configurations.

Finally, “equal couplings, temperature, and time” is not an adequate resource match. The quantum simulator uses a $64^2$-dimensional density operator, coherent Hamiltonian control, engineered Lindblad operators, and potentially syndrome ancillas. Controller operations, connectivity, measurement/reset time, and energy must be costed.

**Required fix:** define one operational task before choosing models. Use the same $N$, intended labels, pattern ensemble, corruption distribution, observation-time rule, interaction norm, connectivity, and physical noise affecting the common observable. Compare:

1. classical Glauber/Hopfield retrieval;
2. the diagonal quantum embedding;
3. the controlled coherent model;
4. a classical error-corrected or feedback-assisted memory with a comparable controller budget;
5. a measure-and-prepare quantum baseline;
6. an ordinary encoded quantum memory without associative retrieval.

Optimize hyperparameters on one pattern/cue ensemble and report performance on held-out ensembles. If the best coherent control remains zero, state the valid negative conclusion: this restricted transverse-field family supplies no recall advantage under the tested resource convention.

### F6. The results are entirely finite size and mostly hand picked

The strongest multi-memory dynamics uses $N=4$ and $p=2$ specially chosen patterns. Their Hebbian matrix reduces to two disconnected pairs, and the added $XXXX$ term is selected so that the desired cats are exactly the two ground states. The isolated compatibility example uses a specially structured four-state $[[4,2,2]]$ code. The classical comparison uses one symmetric six-spin pattern set. There are no random pattern ensembles, error bars across instances, or scaling in $N$ and $p$.

This prevents claims about capacity, typical memories, scalable protection, or generic incompatibility. A codebook may have exceptional algebraic compatibility that disappears for generic patterns; conversely, the present incompatibility may be an artifact of using a distance-two code.

**Required fix:**

- vary $N$, $p$, and $\Gamma_{\mathrm{control}}/\gamma$ independently;
- report load $\alpha=p/N$, not only raw $p$;
- use random, correlated, and deliberately structured pattern ensembles;
- provide median, interquartile range, worst instance, and bootstrap confidence intervals across codebooks;
- separate typical capacity from a designed-code construction;
- use quantum trajectories, symmetries, tensor networks, or sparse-Liouvillian methods beyond exact dense $N=4$ calculations;
- report lifetime and basin volume versus controller and ancilla resources.

At least one trend must extend beyond a single exactly solvable code. A PRX scaling claim should also engage with known autonomous-decoder rate bounds, such as [Shtanko *et al.* (2025)](https://doi.org/10.22331/q-2025-07-22-1804).

### F7. The novelty claim collides with close prior work unless retrieval compatibility is made formal and central

The broad claims “store several quantum states,” “use dissipation or feedback to protect a cat,” and “recover information in a metastable quantum associative memory” are occupied. The most important collisions are:

- the general open-system framework for stable, metastable, orthogonal, and nonorthogonal quantum associative memories in [Labay-Mora *et al.* (2025)](https://doi.org/10.1088/2058-9565/ade184);
- passive error recovery in metastable decoherence-free subspaces, including a cat-state example, in [Botzung and Fiorelli (2025)](https://arxiv.org/abs/2506.19631);
- multi-pattern driven-dissipative quantum-optical associative memories in [Marsh *et al.* (2021)](https://doi.org/10.1103/PhysRevX.11.021048);
- mature parity-feedback and autonomous-QEC demonstrations, which make parity measurement or a lossy ancilla non-novel by themselves.

The literature review correctly identifies the remaining gap, but the current experiments do not yet fill it. “Memory-compatible control” risks being a renaming of Knill--Laflamme unless retrieval compatibility is formulated beyond code-space correction.

**Required fix:** prove a theorem or derive a quantitative bound that includes the basin map outside $\mathcal M$. A credible central result would specify conditions under which a controller simultaneously:

1. approximates the identity channel on all operators supported in $\mathcal M$;
2. does not reveal or bias the memory label;
3. preserves or improves contraction of each declared basin;
4. avoids introducing new dominant attractors;
5. remains implementable with local or explicitly costed interactions.

A necessary-condition restatement of Knill--Laflamme is insufficient. The new content must concern its coexistence with content-addressable retrieval.

### F8. Experimental feasibility is asserted at the primitive level, not established for the protocol

Weight-four parity measurement is experimentally credible, but the present simulations assume instantaneous, perfect, repeated projective feedback and a noiseless conditional correction. The multi-memory Hamiltonian contains a four-body $XXXX$ term. The engineered bath is built from globally energy-resolved components of local $X$, $Y$, and $Z$ couplings in an exact Davies-style construction. None of this is yet decomposed into a single hardware architecture with pulse times, coupling strengths, spectral crowding, reset, leakage, or measurement backaction.

Published superconducting-circuit demonstrations make the omitted overhead comparable to the proposed cycle time: [Huai *et al.* (2024)](https://doi.org/10.1038/s41467-024-47379-1) report about $90\%$ average weight-four parity fidelity and roughly $0.4\,\mu\mathrm{s}$ circuit duration, while [Andersen *et al.* (2019)](https://doi.org/10.1038/s41534-019-0185-4) identify feedback latency as a leading loss mechanism. Perfect feedback repeated more frequently at zero cost is therefore not an experimental prediction.

**Required fix:** choose one primary platform and provide:

- a native Hamiltonian and pulse sequence for $XXXX$ parity mapping;
- ancilla readout/reset or lossy-mode dynamics;
- finite parity fidelity, assignment errors, latency, data-qubit dephasing during measurement, reset errors, leakage, and correction-pulse error;
- explicit values of $g$, detuning $\Delta$, ancilla loss $\kappa$, temperature, $T_1$, and $T_2$;
- an adiabatic-elimination comparison between the full system--ancilla model and any effective jump operator;
- a break-even contour showing where controlled performance exceeds uncontrolled performance after all overhead;
- total ancilla count, measurement bits per cycle, operations, wall-clock time, and energy or drive-power proxy.

Without this, the work should be advertised as a conceptual finite-size model, not a near-term laboratory proposal.

## Major issues

### M1. The two-memory model is engineered ground-space thermalization, and its Hopfield character is not established

For the chosen patterns, the Hamiltonian reduces to

$$
H=-(Z_1Z_2+Z_3Z_4)-XXXX.
$$

This is a clean stabilizer-like model whose desired memories are exact degenerate ground states. It is not yet evidence that a general Hebbian quantum network retains associative behavior under control. The pairwise graph is disconnected, the pattern set is highly structured, and the four-body term is added specifically to select plus cats.

**Fix:** show the complete energy landscape, all stationary and metastable modes, and the overlap of every computational configuration with each basin. Repeat for generic Hebbian pattern sets with crosstalk and spurious minima. Explain which term constitutes the Hopfield analog and which term is an encoding/stabilizer resource.

### M2. Metastability is fitted from one trajectory rather than characterized spectrally

The long-time label-mixing plot is important, but one exponential fit to a chosen interval does not establish a metastable manifold or a time-scale separation.

**Fix:** compute the low-lying Liouvillian eigenvalues, left and right metastable modes, spectral gap hierarchy, and their dependence on $\beta$, $N$, and $p$. Compare the fitted contrast decay with the relevant eigenvalue and provide residuals or confidence intervals. Define a storage window before inspecting the curves.

### M3. The controller is not “memory-label leaking”; the present failure is recovery-induced logical noise

For code states, the $XXXX$ syndrome distribution itself is independent of the logical label. The measurement can be label blind while the fixed $Z_1$ recovery converts unresolved physical errors into different logical phases. These mechanisms should not be conflated.

**Fix:** report separately:

$$
I(\mu:S),
$$

the mutual information between memory label and syndrome record, and the conditional logical channel for each syndrome. The present example should be described as insufficient error discrimination followed by a recovery-induced logical operation, not automatically as measurement leakage of the label.

### M4. The “confusion matrix” definition is not generally a stochastic confusion matrix

For the current orthogonal memories plus an explicit outside bin, the population rows sum to one. In the theory note, however,

$$
C_{\mu\nu}=\langle\xi^\nu|\rho_\mu|\xi^\nu\rangle
$$

need not be normalized if the memory states are nonorthogonal or do not span the output support. Calling it a confusion matrix without a specified POVM obscures leakage and ambiguous decoding.

**Fix:** call it a memory-population matrix for orthogonal projectors, include a failure/leakage outcome, and define a physical decoder POVM for nonorthogonal patterns. Report both maximum-likelihood label success and quantum-state fidelity.

### M5. The basin metric is optimized in a way that inflates performance

The “basin proxy” takes the best target fidelity anywhere in $0\le t\gamma\le8$ separately for every corruption and condition. The interval includes $t=0$, making the zero-corruption point trivially one, and different conditions may be credited at different readout times. This does not define an operational basin.

**Fix:** predeclare one readout time or one stopping rule shared by all conditions. Alternatively plot a Pareto front of recall versus latency and use area under a fixed-time recall curve. A basin should be the set of cues meeting a threshold under a fixed protocol, not the maximum of a trajectory chosen after the fact.

### M6. Controller-on/no-noise and controller-cost ablations are missing

The controller may alter retrieval even when there is no added phase noise. The current plots cannot distinguish useful correction from a controller that merely changes the effective bath or projects population into the chosen sector.

**Fix:** add the four-condition ablation specified under F2, plus correction-only, measurement-only, and pulse-only channels. Keep the physical elapsed time and total operation budget fixed across feedback cadences.

### M7. The corruption model is too narrow

Recall is tested mainly with an incoherent independent $X$ channel applied to a stored cat. This probes one radial family of mixed cues. It does not test coherent rotations, phase-corrupted cues, correlated errors, amplitude damping, coherent superpositions of basins, or adversarial cues near basin boundaries.

**Fix:** include independent $X$, $Z$, and $Y$ noise, $T_1$ relaxation, correlated dephasing, coherent over-rotations, and a geometrically defined cue ensemble. Separate corruption used to query the associative memory from decoherence accrued during storage/retrieval.

### M8. The feedback-cadence scan gives free perfect measurements

Faster feedback improves basis retention because each additional ideal correction is costless. The logical coherence is nearly independent of cadence and remains poor. Calling this a protection “trade-off” is too generous: it is a resource-free basis-state gain accompanied by a complete failure of the quantum metric.

**Fix:** include a measurement-error and latency model whose accumulated damage grows with the number of cycles. Plot performance against both cadence and total number of syndrome operations. Identify an interior optimum and a physical break-even point.

### M9. The transverse-control conclusion is under-scanned and objective dependent

The field scan uses six amplitudes from $0$ to $0.5\gamma$, one $\beta$, one time, one pattern set, and an objective averaged only over radii zero and one. Selecting zero ensures the family cannot underperform the uncontrolled case on that objective, but it says little about other times, corruption radii, or coherence metrics.

**Fix:** show a phase diagram over $\Omega/\gamma$, $\beta$, readout time, dephasing, and load. Predeclare the primary metric, include a control-cost penalty, and validate the selected point on held-out pattern sets. If all optima remain at zero, make that robust negative result explicit.

### M10. The classical model needs an error-corrected classical competitor

The project compares controlled quantum dynamics with an uncontrolled classical Glauber process. A classical memory can also use redundancy, repeated parity checks, majority vote, error-aware updates, or a comparable dissipative controller.

**Fix:** give the classical baseline the same redundancy and syndrome-information budget. Compare performance per physical spin, per update attempt, per unit time, and per syndrome bit. Otherwise “quantum control” is receiving an unpriced side channel.

### M11. The engineered bath requires a microscopic derivation

The jump operators are spectral components of local Pauli couplings with a chosen bounded Fermi rate. This construction guarantees a convenient thermal tendency, but its relationship to a realizable bath spectrum, the secular approximation in degenerate sectors, and the independent added $Z$ dephasing channel is not derived.

**Fix:** specify the system--bath Hamiltonian and spectral densities, verify the KMS condition, explain treatment of degeneracies and zero-frequency transitions, and compare full versus partial secular dynamics. State which transitions must be spectrally addressed and how the number of required frequencies scales.

### M12. Exact numerical enumeration is not statistical evidence

The current computations are deterministic and, for the studied systems, exact up to numerical precision. This is good, but standard deviations across four symmetry-related targets are not uncertainty estimates and should not be presented as such.

**Fix:** distinguish numerical error, target-to-target heterogeneity, and disorder-ensemble uncertainty. Add convergence tests, versioned dependencies, and ensemble confidence intervals only where there is an actual sampled ensemble.

## Minor and presentation issues

1. `MEMORY_COMPATIBILITY_THEORY.md` contains duplicate “Working publication hypothesis” headings and inconsistent section numbering.
2. The theory note should explicitly identify the $[[4,2,2]]$ stabilizer structure. It currently uses a weaker generic counting argument where an exact algebraic diagnosis is available.
3. `multi_memory_quantum/README.md` points the reader to an experiment log that is not present. The classical--quantum comparison also lacks the requested didactic Markdown log. Each experiment needs assumptions, derivation, algorithm, validation, raw-data links, and limitations.
4. The main matched-recall figure plots three coincident curves, two of which are exactly the same “quantum” model at $\Omega=0$. Replace redundancy with a difference inset on a logarithmic numerical-error scale and use the main panel for a genuinely distinct benchmark.
5. The classical confusion figure deliberately uses $\Omega=0.20$ even though the optimized field is zero. This is acceptable only if labeled as a mechanism illustration and kept separate from performance claims.
6. Time units alternate between $t\gamma$, $1/\gamma$, and phrases such as “time 8.” Choose one dimensionless convention and define the physical mapping once.
7. Every fidelity plot should state whether values are sampled immediately before feedback, immediately after feedback, or continuously between cycles. Post-correction points are upper-envelope values in a sawtooth trajectory.
8. Tables should include initial, final, time-averaged, and worst-cycle values, together with leakage and controller operations. Reporting only final or maximum fidelity invites cherry-picking.
9. Figure captions need to state the number of memories, the code dimension, exact noise channel, controller assumptions, and whether curves are simulations, analytic expressions, or oracles.
10. The environment-record oracle should use a visually distinct style and a caption warning that it has access to information unavailable to the system-only protocol.
11. Dependency and environment files are missing. Add a locked environment, package versions, a single top-level reproduction command, and a manifest mapping every figure and table to its script and data file.
12. The code tests verify physicality and expected symmetries but do not test logical Choi matrices, complete-positivity of projected/erasure logical channels, the analytic stabilizer action, or agreement with an independent solver. Add these before relying on process metrics.
13. “Quantum memory,” “quantum associative memory,” “quantum pattern preparation,” and “classical label stored on quantum hardware” must be defined and used consistently.
14. The manuscript should state prominently that the no-phase-dephasing common bath still mixes labels asymptotically. Hiding this in a long-time appendix would be unacceptable.
15. The literature review is appropriately cautious. The paper must preserve that caution and avoid converting “no work found in a targeted search” into a priority claim.

## Exact analyses required before resubmission

The following is the minimum technical package I would expect to see in a serious resubmission.

### A. Algebraic and channel-level diagnosis

1. Stabilizer table for all memory states, physical errors, syndromes, and residual logical operators.
2. Heat map of $\|D_{ab}\|$ for all relevant $E_a^\dagger E_b$.
3. Optimal-recovery SDP versus parity recovery and environment-record oracle.
4. Logical Choi matrices and Pauli-transfer matrices for all controller conditions.
5. Entanglement fidelity, worst-case fidelity, diamond distance, and leakage versus time.
6. Complex pairwise transfer coefficients, including their phases.

### B. End-to-end associative function

1. One common model with retrieval, independent noise, and control active together.
2. Four-way noise/control ablation.
3. Fixed-time basin maps and full decoder confusion matrices including failure.
4. Basin-boundary tests using coherent and incoherent cue perturbations.
5. Liouvillian spectrum and metastable time-scale separation.
6. Controller-induced changes to spurious attractors and basin volumes.

### C. Fair benchmarks

1. Same pattern set and memory-label definition across classical, diagonal quantum, and coherent quantum models.
2. Measure-and-prepare baseline.
3. Encoded nonassociative quantum-memory baseline.
4. Controlled/redundant classical baseline.
5. Same interaction norm, time, connectivity, cue distribution, and controller-resource accounting.
6. Optimization on training instances and evaluation on held-out instances.

### D. Scaling and robustness

1. $N$--$p$--control-rate phase diagrams.
2. Random-pattern ensembles with uncertainty bands.
3. Structured versus generic codebooks.
4. Independent and correlated $X$, $Y$, $Z$, and $T_1$ noise.
5. Finite measurement fidelity, latency, reset, leakage, and ancilla temperature.
6. Lifetime and basin volume per qubit, ancilla, operation, and syndrome bit.

### E. Physical implementation

1. Full data-plus-ancilla Hamiltonian on one selected platform.
2. Native decomposition or pulse schedule.
3. Validation of adiabatic elimination or stroboscopic approximation.
4. Realistic parameter table tied to primary experimental sources.
5. Break-even region after overhead.
6. A five- to eight-qubit demonstration whose outcome distinguishes protected multi-memory coherence from ordinary single-state stabilization.

## Figures that would be needed for a PRX submission

### Figure 1: Task and invariance hierarchy

A schematic separating classical label recall, quantum-pattern preparation, and identity-channel preservation on $\mathcal M$. Show cue basins outside $\mathcal M$, retrieval flow, noise, controller, and reference-system entanglement. This is the conceptual figure that explains the new problem.

### Figure 2: Exact four-qubit obstruction

Show the $[[4,2,2]]$ stabilizer table, the fact that all $Z_i$ errors share one syndrome subspace, and the residual logical operators $Z_1Z_i$. Include a $\|D_{ab}\|$ heat map and distinguish system-only recovery from environment-record reversal.

### Figure 3: Logical process certification

Plot entanglement fidelity, worst-case fidelity, and leakage versus time for no recovery, parity feedback, optimal CPTP recovery, and the environment-record oracle. Include representative logical Choi matrices. This should replace reliance on one equal superposition.

### Figure 4: End-to-end recall and storage

For one common generator, show fixed-time basin maps and confusion matrices for all four noise/control ablations. In an adjacent panel, show the logical process metric. A favorable protocol must improve both, not just one.

### Figure 5: Metastability and controller backaction

Show the low-lying Liouvillian spectrum, memory contrast, basin volume, spurious-attractor weights, and retrieval time with and without control. Identify the useful time window and its scaling.

### Figure 6: Fair classical and quantum benchmark

Use matched labels and resources. Plot recall versus corruption, latency, and physical-operation budget for classical, diagonal quantum, coherent controlled quantum, measure-and-prepare, and nonassociative encoded-memory baselines. Do not call coincident embedded dynamics an advantage comparison.

### Figure 7: Scaling phase diagram

Show median and worst-case performance versus $N$, load $p/N$, noise, and controller rate, with uncertainty bands across pattern sets. Include controller-resource contours and the region, if any, where both associative and quantum metrics improve.

### Figure 8: Hardware break-even map

For the selected platform, plot improvement versus parity fidelity and latency or versus $g/\kappa$ and ancilla temperature. Mark present experimental parameter ranges from primary sources and show the full circuit or coupling graph.

## A viable revised paper narrative

The strongest path is not to claim that parity feedback already solves quantum associative-memory protection. It demonstrably does not. A more credible PRX narrative is:

1. **General question:** associative retrieval and quantum error correction impose different invariance requirements.
2. **Exact counterexample:** a controller can give perfect fidelity on every stored basis memory and still be a poor logical memory channel.
3. **Formal result:** derive a retrieval-compatibility theorem or a quantitative bound that goes beyond standard Knill--Laflamme conditions.
4. **Constructive resolution:** add sufficient redundancy or environment monitoring and implement a memory-blind controller that improves both basin recall and logical entanglement fidelity.
5. **Operational comparison:** show the gain relative to classical, measure-and-prepare, and ordinary encoded-memory baselines under a common resource budget.
6. **Scaling and hardware:** identify a nonzero break-even region and show how it changes with $N$ and $p$.

If the constructive step fails, a rigorous no-go/trade-off paper could still be important, but the no-go must be general and the bounds must be tight enough to predict when additional redundancy, syndrome information, or controller nonlocality becomes necessary.

## Publication gates

I would not recommend PRX review until all of the following are true:

- the oracle is correctly interpreted and an optimal system-only recovery is included;
- a channel-level quantum-memory metric replaces basis fidelity as the primary protection metric;
- retrieval, noise, and control are evaluated in one end-to-end model;
- at least one controller improves both recall and logical entanglement fidelity, or a genuine general no-go theorem explains why not;
- the classical comparison uses the same memory task and resource accounting;
- the results scale beyond a hand-picked four-qubit code and one six-spin pattern set;
- a native hardware model yields a nonempty break-even region after realistic imperfections;
- novelty is stated relative to Labay-Mora *et al.*, Botzung--Fiorelli, open Hopfield models, and established AQEC experiments;
- all requested didactic experiment logs, reproducibility metadata, and figure provenance are complete.

Until those gates are met, the current work is best viewed as a clear finite-size diagnostic of why classical-label fidelity is an inadequate witness of quantum associative memory—not as a demonstration of protected quantum associative recall.
