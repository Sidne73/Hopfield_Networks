# Scientific presentation audit of `paper/draft.tex`

## Editorial verdict

The draft has a clear and potentially memorable finite-size result, but its
title and several front-facing sentences still imply a successful
memory-compatible controller. The demonstrated result is narrower and more
interesting: **parity feedback protects stored labels while failing as a
quantum channel on their span**. The manuscript should be organized around
that counterexample.

The two non-negotiable corrections are:

1. The four-cat manifold is the $[[4,2,2]]$ code stabilized by $XXXX$ and
   $ZZZZ$. All $Z_i$ errors have the same system syndrome, and
   $P_{\mathcal M}Z_iZ_jP_{\mathcal M}$ is non-scalar. The unit-fidelity curve
   is therefore an **environment-record oracle supplied with the realized
   Pauli branch**, not a richer post-noise syndrome recovery on the four data
   qubits.
2. The six-spin section is an **exact quantum embedding of classical Glauber
   populations plus a transverse-field negative control**. It is not a
   resource-matched quantum-advantage benchmark and does not use the same
   memory semantics as the four-qubit cat model.

## Copy-ready title and abstract

### Recommended title

> **Parity Feedback Protects Associative Labels but Not Their Quantum Coherence in a Dissipative Hopfield Analog**

This is more accurate than “Memory-Compatible Control,” because the tested
controller is label compatible but not coherence compatible. “Analog” is
preferable to “network”: the main Hamiltonian is a hand-designed four-qubit
stabilizer model with two disconnected Ising bonds, not a demonstrated generic
Hopfield architecture.

### Recommended replacement abstract

> Associative recall and quantum-state protection impose different invariance
> requirements: a controller may preserve every stored label while corrupting
> superpositions of labels. We expose this distinction in an exactly simulated
> four-qubit dissipative Hopfield analog whose common Hamiltonian stores two
> orthogonal cat states in a degenerate ground manifold. Under independent
> phase noise, ideal $XXXX$-parity measurement followed by fixed $Z_1$
> feedback increases fixed-time memory retention from $0.591$ to $0.762$ and,
> for the specified bit-flip cue ensemble, increases fixed-time recall from
> $0.546$ to $0.681$ at $t\gamma=8$. The same feedback leaves the magnitude of
> the tested inter-memory coherence at $0.021$, indistinguishable from the
> uncontrolled value. An isolated four-cat calculation identifies the
> obstruction: the memory span is a $[[4,2,2]]$ code, all single-$Z$ errors
> share one system syndrome, and their pairwise products act nontrivially on
> the logical space. Consequently, no post-noise recovery using only this
> system syndrome can exactly correct arbitrary states in the manifold. An
> environment-record oracle supplied with the complete realized Pauli branch
> restores unit fidelity, but is not a realizable system-only recovery for this
> encoding. A separate six-spin construction exactly reproduces classical
> Glauber population dynamics at zero coherent drive; a small static
> transverse-field scan selects zero drive. These finite-size results provide
> a counterexample to using stored-state fidelity as evidence of protected
> quantum associative memory; they do not establish quantum advantage,
> scalable capacity, or experimental break-even.

This replacement also removes an unfair abstract comparison between maxima at
different readout times. The common-time recall values are the experiment-log
values $0.546160$ and $0.680707$ at $t\gamma=8$; the current $0.726753$ and
$0.806598$ maxima occur at $t\gamma=0.65$ and $1.00$, respectively.

## Recommended story and section order

1. **Introduction: three nested tasks.** Distinguish classical-label recall,
   preparation/retention of selected quantum patterns, and identity-channel
   preservation on a memory space. State at once that only the first two
   improve here.
2. **Exact algebraic obstruction.** Introduce the four-cat $[[4,2,2]]$ space,
   its stabilizers, the common syndrome of all $Z_i$, and the residual logical
   operators $Z_1Z_i$. This should precede the numerical success curves because
   it is the paper's clearest result.
3. **End-to-end two-memory model.** Present the common Hamiltonian, retrieval
   bath, corruption ensemble, and fixed-time four-condition ablation. Show
   label gain and coherence failure together.
4. **Finite storage window.** Present bath-induced label mixing and the long
   time scale as a finite-time observation, not a spectrally established
   metastable phase.
5. **Recovery-channel comparison.** After computing it, compare no recovery,
   parity feedback, optimal system-only CPTP recovery, and the visually
   separated environment-record oracle. Until the optimal recovery exists,
   call the present four-cat calculation a diagnostic, not a constructive
   recovery result.
6. **Exact classical population embedding.** Move this late in the paper or to
   the Supplemental Material. It is a validation/negative-control result, not
   evidence for the main controller.
7. **Discussion and limitations.** Merge “Experimental route,” “What is not
   established,” and “Publication roadmap.” A submission should not contain a
   section explaining what future work is required to become publishable.

## Figure order and missing figures

1. **New Fig. 1 — task hierarchy:** cue basins $\rightarrow$ retrieval,
   memory-label retention, and reference-entangled identity-channel retention.
2. **New Fig. 2 — $[[4,2,2]]$ obstruction:** stabilizer/error table, common
   syndrome subspace, residual logical $Z_1Z_i$, and
   $\|P E_a^\dagger E_bP-c_{ab}P\|$ heat map.
3. **Rebuilt Fig. 3 — end-to-end result:** fixed-time recall/retention and a
   channel-level quantum metric for four ablations: no added noise/no control,
   noise/no control, no added noise/control, and noise/control.
4. **Fig. 4 — finite storage window:** promote the bath-induced label-mixing
   curve from the experiment log; do not rely only on the fitted number
   $558.97/\gamma$ without Liouvillian-spectrum support.
5. **Fig. 5 — recovery diagnosis:** parity, optimal system-only recovery, and
   environment-record oracle. The current “syndrome-resolution sweep” must be
   relabeled as an oracle-record-efficiency interpolation.
6. **Classical figure:** place last or in the supplement. Replace the three
   coincident curves with one curve plus a numerical-difference inset; keep the
   $\Omega=0.20\gamma$ confusion plot explicitly labeled as a mechanism
   illustration, since the selected optimum is zero.

The current matched-recall PNG already contains two internal panels, and the
transverse-scan PNG contains two more. Placing both at $0.49\textwidth$ creates
four undersized panels. Give each image full `figure*` width or split the
material.

## Exact claim corrections

| Draft location | Problem | Replacement or action |
|---|---|---|
| Title, line 27 | “Memory-Compatible Control” implies success on the full memory space. | Use the recommended title above. |
| Abstract, lines 37–40 | “formalize” suggests a theorem beyond standard channel/QEC distinctions. | Replace with “operationally distinguish label retention from identity-channel preservation on the memory span.” |
| Abstract, lines 44–49 | Compares best values at different times. | Use the common-time $t\gamma=8$ recall change $0.546\rightarrow0.681$, or predeclare one shared stopping rule. |
| Abstract, lines 50–53 | “resolving the physical error location restores unit fidelity” sounds like a realizable system syndrome. | Use “an environment-record oracle supplied with the complete realized Pauli branch reverses the channel and restores unit fidelity; this information is unavailable from a post-noise system-only syndrome for the $[[4,2,2]]$ encoding.” |
| Abstract, lines 56–60 | “memory-compatible syndrome extraction” and “finite-dimensional bounds” overstate the result. | End with the finite-size counterexample and explicit nonclaims, as in the replacement abstract. |
| Contributions, lines 94–102 | “controls against overclaiming” is meta-commentary, not a scientific contribution. | State: “We give an exact label/coherence counterexample, test it in a common two-memory open-system model, and construct an exact classical population embedding as a negative control.” |
| Operational section, lines 108–110 | $p$ conflates pattern count, Hilbert-space dimension, corruption probability, and later packing dimension. | Use $p$ for classical pattern count and $K=\dim\mathcal M$ for quantum code dimension. Here $K=2$ or $4$. |
| Eq. (confusion), lines 117–126 | The displayed block is not generally a normalized confusion matrix without an outside outcome or decoder POVM. | Call it the “memory-population matrix” $Q_{\nu|\mu}$ and define $Q_{\perp|\mu}=1-\sum_\nu Q_{\nu|\mu}$. Reserve “confusion matrix” for the resulting stochastic matrix including $\perp$. |
| Coherence metric, lines 128–139 | One coefficient, especially its magnitude, is not equivalent to channel certification. | Replace “Equivalently” with “A complete certification instead requires the logical Choi matrix or entanglement fidelity. The scalar coherence used below is a failure witness, not a certification metric.” |
| Model title, line 172 | “Hopfield Hamiltonian” is too categorical for two disconnected pairs plus a hand-added stabilizer. | Use “A common two-memory Hopfield analog.” |
| Lines 198–202 | “This is stronger” sounds comparative and obscures the structured construction. | Use “This removes target-dependent Hamiltonian selection, while remaining a specially structured two-memory stabilizer construction.” |
| Lines 206–224 | “Associative relaxation” is asserted before basin evidence and the bath is phenomenological. | Use “We model engineered ground-space thermalization and test whether it produces finite-time cue-to-target improvement.” State the chosen bounded rate and that no microscopic spectral density is derived. |
| Lines 269–295 | “Recall” maxima use different post-selected readout times. | Make the fixed-time values primary. Label the maxima as exploratory latency–fidelity points, not a controlled comparison. |
| Lines 297–301 | One fitted contrast trajectory is described as a label lifetime/metastability result. | Say “a descriptive single-trajectory exponential fit gives $558.97/\gamma$”; reserve “metastable” for a Liouvillian spectral hierarchy. |
| Line 307 | $|C_+\rangle$ is easily confused with each plus cat $|C_x^+\rangle$. | Rename it $|+_L\rangle=(|C_A\rangle+|C_B\rangle)/\sqrt2$. |
| Lines 311–325 | $\mathcal C_{AB}$ discards the logical phase. | State explicitly that it is a magnitude-only diagnostic; report the complex transfer coefficient before making channel claims. |
| Start of four-cat section, lines 343–352 | The decisive code structure is omitted. | Add: “These four cats are exactly the joint $+1$ eigenspace of $XXXX$ and $ZZZZ$, hence a $[[4,2,2]]$ code. All $Z_i$ share syndrome $(-,+)$ and $Z_i\mathcal M=Z_j\mathcal M$.” |
| Lines 359–379 | “Oracle upper bound” is insufficiently explicit and the figure frames $r$ as syndrome resolution. | Rename throughout to “environment-record oracle” and replace $r$ by $\eta_{\rm env}$, the probability that the complete realized error subset is externally supplied. |
| Lines 383–387 | “lacks the required degeneracy” is physically wrong. | Replace with “the errors are syndrome-degenerate but not logically degenerate: $PZ_iZ_jP$ is non-scalar, so Knill–Laflamme fails.” |
| Packing bound, lines 389–398 | $p$ conflates capacities; the inequality is a standard nondegenerate Hamming packing bound, not an associative-capacity theorem. | Use $K\sum_{j=0}^{w}{N\choose j}\le2^N$, call it a “nondegenerate code-space packing illustration,” move it to the appendix, and make the direct Knill–Laflamme obstruction primary. |
| Benchmark title, line 400 | “Matched classical--quantum benchmark” suggests resource and task matching to the four-qubit study. | Use “Exact classical population embedding and transverse-field negative control.” |
| Lines 406–409 | The draft lists only $r=0,1,2$ and does not explain selection. | State that all $r=0,\ldots,6$ are enumerated; $d_{\min}=3$ gives guaranteed radius one; the field is selected by mean decoded-label success over $r=0,1$. |
| Eq. (matched jump), lines 416–420 | It does not match the implemented operator. The code uses one coherent sum per site, not separate $L_{i,s}$. | Replace with $L_i=\sum_s\sqrt{w_i(s)}|s^{(i)}\rangle\langle s|$. Note that for $\Omega\ne0$ this is not a Davies bath of the full controlled Hamiltonian. |
| Lines 441–450 | Reports decoded-label values while the experiment summary designates exact-attractor recall as primary; “every drive is detrimental” is underqualified. | Report both: exact recall $(0.818545,0.551792,0.340069)$ and decoded-label success $(0.880307,0.606186,0.383279)$ for $r=(0,1,2)$. Say only that every nonzero point in the declared six-value grid lowers the predeclared decoded-label objective for this one pattern set, temperature, and time. |
| Lines 454–462 | Demonstrated primitives are treated as protocol feasibility. | Add “These demonstrations establish primitive availability, not break-even feasibility of the present end-to-end protocol.” |
| Lines 471–476 | “Location-resolved syndrome extraction should improve both” is impossible on the current data system. | Replace with “Improving both requires either an external monitor correlated with the error trajectory or a redesigned redundant encoding satisfying Knill–Laflamme; no richer post-noise syndrome on the present four qubits distinguishes the $Z_i$ branches.” |
| Experimental controls, line 482 | Missing controller-on/no-added-noise condition. | Require four interleaved conditions, adding “no added noise, controller on.” |
| Lines 522–529 | Claims memories consume syndrome space generally “according to” a nondegenerate bound. | Restrict to nondegenerate exact phase-error codes and state that no associative capacity–protection law has been derived. |
| “Publication roadmap,” lines 531–549 | Reads as an internal project memo and advertises incompleteness. | Move to the project roadmap or compress into one Outlook paragraph. |
| Conclusion, lines 557–563 | “Full error information … at a syndrome-resource cost” again conflates an oracle record with a system syndrome. | Use “An oracle supplied with the complete environment error branch reverses the test channel, but that record is unavailable to system-only recovery in the present $[[4,2,2]]$ encoding.” |

## Caption corrections

### Current retention/recall figure

Use a caption that states the actual assumptions:

> **Finite-time label retention and recall in the two-memory model.** Exact
> deterministic four-qubit master-equation trajectories for $K=2$ stored cats.
> The no-phase-noise reference retains the engineered retrieval bath; noisy
> curves add independent jumps $\sqrt{0.12\gamma}Z_i$; feedback curves apply an
> instantaneous, error-free $XXXX$ measurement and conditional $Z_1$ every
> $\tau\gamma=0.25$. The recall cue is the stated independent-$X$ mixture with
> $p_X=0.08$. Values at feedback boundaries are post-correction values. A
> controller-on/no-added-noise ablation is not included and must be added to
> quantify controller backaction.

### Current coherence figure

> **Label fidelity does not certify a quantum memory.** For the single input
> $|+_L\rangle$, the plotted quantity is the magnitude
> $2|\langle C_A|\rho|C_B\rangle|$; it discards coherent logical phase errors
> and is therefore a failure diagnostic, not a complete channel certificate.
> Ideal parity feedback improves individual-label populations but does not
> change this magnitude under the specified local-$Z$ channel. Solid curves are
> exact simulations; the exponential is the isolated-noise analytic law.

### Current four-cat/oracle figure

Replace “How much syndrome information is enough?” with:

> **Parity recovery versus an environment-record oracle on the $[[4,2,2]]$
> memory space.** The four stored cats span the common $+1$ eigenspace of
> $XXXX$ and $ZZZZ$. Parity recovery preserves every stored projector but not
> their superpositions. The oracle is supplied with the complete realized
> Pauli error subset and applies its inverse; this information cannot be
> obtained from a post-noise syndrome measurement on the four data qubits. The
> interpolation parameter is oracle-record availability, not additional
> syndrome resolution of the present code.

### Classical population figure

> **Exact population embedding and static-field negative control.** All
> six-spin corrupted cues are exhaustively enumerated. At $\Omega=0$, the
> quantum computational-basis population channel is constructed to equal
> classical Glauber dynamics, with maximum numerical discrepancy
> $4.44\times10^{-16}$. The displayed field scan uses one structured pattern
> set, $\beta=3$, $t\gamma=4$, and a predeclared decoded-label objective over
> radii $r=0,1$; its selected point is $\Omega=0$. This is an implementation
> identity and negative control, not a resource-matched advantage comparison.

## Notation and readability pass

- Reserve $N$ for physical spins, $p$ for classical pattern count/load, and
  $K=\dim\mathcal M$ for quantum memory-space dimension.
- Replace the packing-bound error weight $t$ by $w$; $t$ already denotes time.
- Replace coherence transfer $K_{\mu\nu}$ by complex $\chi_{\mu\nu}$ so it does
  not collide with code dimension $K$.
- Replace $S_i\in\{X_i,Y_i,Z_i\}$ and the ambiguous sum over $i,S$ with
  $S_{i\alpha}$, $\alpha\in\{x,y,z\}$.
- Use $t\gamma$ everywhere for dimensionless time and $\Omega/\gamma$ for the
  field. Avoid bare “time 8” or “$t=4$.”
- Use “memory-population matrix” for projected populations and include an
  explicit outside/erasure outcome. Use “confusion matrix” only after defining
  a physical decoder.
- Use “label blind” only for the syndrome distribution. Describe the failure
  as **insufficient error discrimination followed by recovery-induced logical
  phase noise**, not label leakage by measurement.
- Replace “quantum memory” with one of three explicit terms: “classical label
  on quantum hardware,” “selected quantum-pattern retention,” or
  “identity-channel storage on $\mathcal M$.” The present positive result is
  the first; the third fails.
- Resolve the author, affiliation, funding, and computational-resource TODOs
  before circulating the manuscript.

## Bottom-line presentation claim

The strongest defensible one-sentence claim is:

> In an exact four-qubit Hopfield analog, ideal parity feedback improves
> finite-time associative-label fidelity but fails to protect quantum
> information across the stored-label span; the failure follows from the
> $[[4,2,2]]$ error algebra, while the apparent perfect-recovery comparator
> requires an external record of the realized error branch.

Do not call the current work a demonstration of protected quantum associative
recall, a quantum advantage, a capacity–protection law, or an experimentally
feasible recovery protocol.
