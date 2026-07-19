# Peer-review revision log

This file is the chronological, didactic record of the revision. Equations in Markdown use `$ ... $` inline and `$$ ... $$` on separate lines, as required by the project instructions.

## 2026-07-18 — Step 1: intake and triage

### What was done

1. Read both referee reports completely before changing the model or manuscript.
2. Split each report into individually traceable items: R1.1–R1.5 and R2.1–R2.30.
3. Classified requested changes into four evidence classes:
   - **theorem correction:** a statement is mathematically too broad or attached to the wrong code space;
   - **new exact computation:** the present four-qubit Hilbert space makes the requested diagnostic feasible;
   - **model specification/validation:** an existing numerical result needs enough detail to be independently reproduced;
   - **scope reduction:** a scalable or hardware claim cannot be supported honestly by the current finite model.
4. Established the revision rule: no response will be marked resolved merely by changing prose when a tractable calculation was requested. Conversely, no speculative calculation will be presented as a result when the current architecture does not define the required scalable family or device-level channel.

### Main scientific corrections identified before new calculations

- The thermal Davies dynamics is generically primitive in the implemented finite model. The stored cats are therefore finite-time or metastable labels, not asymptotic fixed-point attractors.
- At $t\Gamma_{\rm ret}=8$, controlled cue fidelity exceeds noisy uncontrolled fidelity but remains below the input cue fidelity. This endpoint is a **preservation/control gain**, not successful associative recall. Recall must be reported through

$$
\Delta_{\rm control}(t)=F_{\rm controlled}(t)-F_{\rm passive}(t)
$$

and

$$
\Delta_{\rm retrieval}(t)=F_{\rm controlled}(t)-F_{\rm input}
$$

as separate quantities.
- The existing $F_e=0.266120$ theorem belongs to the expanded four-cat $(N,M,d_L)=(4,4,4)$ channel diagnostic. It is not the optimum for the primary two-memory $(4,2,2)$ model.
- For isolated identical phase noise on the actual two-memory code, parity recovery induces a logical dephasing probability

$$
r=2q(1-q)=\frac{1-e^{-4\kappa_\phi t}}{2},
$$

so the terminal entanglement fidelity is

$$
F_e=1-r=\frac{1+e^{-4\kappa_\phi t}}{2}.
$$

At the previous endpoint this is approximately $0.510747$, subject to direct numerical verification in the new workstream.
- The existing optimality result concerns a terminal system-only recovery for a specified finite-time Pauli channel. It is not yet a theorem over arbitrary time-interleaved causal controls.

### Planned evidence streams

- **Theory:** actual two-memory recovery theorem, cadence proof, encoded/erasure-flagged channel definitions, and precise theorem domains.
- **Primary numerics:** exhaustive cue basins, process fidelity, complex coherence, timing phase, measurement/correction/sham ablations, leakage/label decomposition, and Liouvillian spectrum.
- **Generator and robustness audit:** explicit Bohr sectors/rates, noncommutativity tests, CPTP/Choi validation, rate and stabilizer sweeps, and controlled scope tests.
- **Integration:** point-by-point rebuttal, manuscript restructuring, parameter/notation tables, appendix relocation, and final reproducibility audit.

### Why this order is necessary

The theory fixes what should be measured; the numerical work then evaluates those quantities; only afterward can the abstract, title, and conclusions be rewritten without moving the goalposts.

## 2026-07-18 — Step 2: classical benchmark scope audit

### Action

Created `experiments/classical_scope_audit/` as a non-destructive audit of the existing six-spin baseline. The original experiment was not edited.

### Why

Reviewer 2 requested all seed patterns, the full Hebbian matrix, energy convention, decoder, and tie behavior. These are now emitted as machine-readable data rather than left implicit in code.

### Result

- The audit prints the two seed patterns, their complements, the complete $6\times6$ matrix, and the $64\times64$ stochastic transition matrix.
- Fractional-credit, ties-as-failure, and deterministic tie-breaking give identical curves for this exact target set because all 64 output strings have a unique nearest label.
- Three focused tests pass.
- The nonzero transverse-field scan is classified as an algorithmic perturbation of fixed $\Omega=0$ jumps, not a Davies model of $H(\Omega)$. It will be removed from the central physical argument unless a controlled-Hamiltonian Davies generator is actually constructed.

### Environment note

The default MSYS Python and the bundled document runtime lacked the complete scientific test stack. The successful run used `C:\Users\sidne\anaconda3\python.exe`; this path and package versions will be captured in the final environment record.

## 2026-07-18 — Step 3: claim surgery before manuscript integration

### Action

Created `SCOPE_AND_CLAIM_DECISIONS.md` and the first complete point-by-point response structure in `RESPONSE_TO_REVIEWERS.md`. Revised the manuscript title, abstract, contribution statement, and the leading notation definitions.

### Decisions fixed before seeing new numerical outcomes

- The model is called a **four-qubit stabilizer-assisted Hopfield toy model**.
- The $t\Gamma_{\rm ret}=8$ cue endpoint is controlled preservation, because it does not beat the input cue.
- The primary and expanded code spaces are labeled $(4,2,2)$ and $(4,4,4)$.
- The isolated recovery theorem is not described as a bound on arbitrary interleaved control or on the noncommuting full generator.
- The primitive finite Davies model has no distinct asymptotic label attractors.
- The six-spin nonzero-field scan is demoted to an algorithmic fixed-bath perturbation.
- The phenomenological cross-platform heatmap is not hardware break-even evidence and will leave the central argument.
- No scalable architecture or associative-capacity theorem is claimed.

### Important correction to one referee suggestion

The nonlinear jump written in Reviewer 1's report is identically zero for orthogonal stored states. This is shown explicitly in `SCOPE_AND_CLAIM_DECISIONS.md`. The response accepts the need for sector-preserving non-equilibrium dissipation but does not present a zero operator as a solution.

### Reason for writing the rebuttal structure now

Every requested calculation now has a named destination in the response letter. Numerical language will be tightened again after the three independent workstreams return their data; no item will be marked resolved based only on an intended calculation.

## 2026-07-18 — Step 4: corrected theorem for the actual stored-state span

### Action

Completed an independent analytic and exhaustive-branch treatment under `theory_corrections/`. Inserted the corrected theorem into the manuscript before the expanded four-cat diagnostic and added the missing terminal-recovery proof reductions to the Appendix.

### Derivation result

For the primary $[[4,1,2]]$ code, independent phase noise followed by ideal fixed-$Z_1$ parity recovery induces

$$
\Lambda_{2,t}(\rho_L)=(1-r)\rho_L+rZ_L\rho_LZ_L,
\qquad
r=\frac{1-e^{-4\kappa_\phi t}}2.
$$

The terminal system-only optimum is

$$
F_{e,2}^{\rm terminal,opt}=1-r.
$$

At $\kappa_\phi/\Gamma_{\rm ret}=0.12$ and $t\Gamma_{\rm ret}=8$,

$$
F_e=0.5107468006725449,
\qquad
F_{\rm avg}=0.6738312004483632.
$$

The previously reported $0.266120201008818$ remains valid only for the expanded $[[4,2,2]]$ four-cat diagnostic.

### Independent checks

- all 16 physical phase-error branches were enumerated without importing the main simulation;
- all $16^2=256$ two-interval cadence identities passed;
- branch/formula error was $2.22\times10^{-16}$;
- four focused tests passed.

### State-dependent question

A known-state-only objective is trivial because replacement preparation reaches unit fidelity. Under exact preservation of both label projectors, the selected-superposition optimum is solved analytically and equals $1-r$. For approximate label preservation, the Pareto SDP is formulated and an achievable segment is given, but the complete intermediate frontier is explicitly left unsolved.

### Proof-scope correction

The Appendix now states the syndrome-pinching, code-valued-output, logical trace-preservation, and Parseval steps. The theorem is terminal and system only; it is not an arbitrary active-control or quantum-comb bound.

## 2026-07-18 — Step 5: exhaustive cues and full primary logical process

### Action

Created `experiments/reviewer_primary_diagnostics/` without modifying the original simulation. The new workstream enumerates every physical $X$-error subset, constructs the complete encoded reference-system channel, resolves correction phase, separates measurement from actuation, decomposes leakage and wrong-label gain, and diagonalizes both relevant Liouvillians.

### Basin result

At the standardized post-hoc readout $t\Gamma_{\rm ret}=1$, every radius-one cue gives

$$
(p_{\rm target},p_{\rm wrong},p_{\rm outside})
=(0.459892,0.459892,0.080215).
$$

The target and wrong labels tie exactly, so label mutual information is zero. At radius two the wrong label is modal. No nonzero radius passes the declared criterion requiring unique correct decoding and improvement over both input and passive baselines. The model is therefore no longer described as demonstrating an associative basin.

### Leakage explanation

At radius one, control changes target, wrong-label, and outside probabilities by

$$
(+0.051858,+0.051858,-0.103716).
$$

The apparent target gain is exactly paired with a wrong-label gain and comes from manifold repopulation.

### Full logical process

At $t\Gamma_{\rm ret}=8$, control changes

$$
F_e:0.305971\to0.391474,
$$

code survival

$$
s:0.878190\to0.972510,
$$

and leakage $0.121810\to0.027490$. The controlled code-block Pauli-transfer diagonal is

$$
(0.972510,0.021182,0.021037,0.551167)
$$

in $(I,X,Y,Z)$ order. Feedback improves survival and logical $Z$ retention but leaves logical $X/Y$ information almost erased.

### Red-team correction made during the run

The first diagnostic draft incorrectly used the trace-preserving relation $(2F_e+1)/3$ despite leakage. The independent audit caught this before acceptance. For a trace-decreasing code block, the unconditioned six-state average is

$$
F_{\rm avg}^{\rm uncond}=\frac{2F_e+s}{3}.
$$

The corrected values are $0.496710\to0.585153$, independently matched by direct averaging over the six Pauli eigenstates to residual $2.22\times10^{-16}$.

### Timing, coherence, and ablations

- Pre-, post-, cycle-averaged, and random-phase retention are $0.716652$, $0.761838$, $0.737315$, and $0.738129\pm0.001235$.
- $\chi_{AB}=0.01059093352+2.32\times10^{-21}i$ and $\chi_{AB}^{\rm cond}=0.0217806+4.78\times10^{-21}i$.
- Measurement only equals passive evolution; syndrome-conditioned recovery improves retention, while an equally frequent syndrome-independent sham is detrimental.
- Retrieval-only label decay $558.966/\Gamma_{\rm ret}$ matches the former fit. With phase noise the target-bearing decay time is $7.01646/\Gamma_{\rm ret}$. Both generators have one stationary state.
- Six focused tests pass after the corrections.

## 2026-07-18 — Step 6: generator, noncommutativity, and robustness audit

### Generator specification

Created `experiments/generator_and_robustness_audit/`. The Hamiltonian spectrum is $(-3,-1,+1,+3)$ with degeneracies $(2,6,6,2)$. The implemented heat-bath rate is

$$
G_a(\Delta)=\frac{\Gamma_a}{1+e^{\beta\Delta}},
$$

with $G_a(0)=\Gamma_a/2$ and detailed balance. All 28 jump matrices, the Hamiltonian, the $256\times256$ Liouvillian, an explicit $Z_1(\Delta=+2)$ matrix, and transition lists are archived. The Gibbs residual is $6.89\times10^{-16}$ and numerical nullity is one.

### Noncommuting evolution

$$
\|[\mathcal L_{\rm ret},\mathcal L_\phi]\|_F=21.5441.
$$

At interval $0.25$, Lie and Strang representative-state errors are $0.04929$ and $0.01091$. The production trajectories already use the exact combined propagator, so the isolated cadence theorem is now explicitly separated from the full-model numerical result.

### Stabilizer and bath-sector separation

- At $\lambda=0$, peak label population reaches $0.850710$ but cat fidelity does not beat its $0.716434$ input and ends at $0.422487$.
- At $\lambda=1$, peak cat fidelity is $0.850328$.
- The $X$ bath sector alone produces the population effect. $Y$ and $Z$ rates are reported separately because they alter coherence and label mixing.

### Robustness and partial closures

- For right-pair-dominant noise, fixed-$Z_1$ gives $F_e=0.501144$ while finite maximum likelihood gives $0.663140$ after 32 cycles.
- No arbitrary-CPTP recovery SDP or disorder ensemble was completed; R2.19 remains partial.
- A $Z_L$-preserving bath retains either initialized label but improves corrupted-cue correct population only $0.716434\to0.727268$, exposing a preservation–contraction trade-off.
- Rebuilding the Davies generator at every transverse field restores Gibbs stationarity; frozen jumps already have residual $0.0764$ at $\Omega=0.05$.
- Eleven focused tests pass.

## 2026-07-18 — Step 7: manuscript restructuring and scope removal

### Central narrative changes

- Replaced recall claims by finite-time retention, control gain, and manifold repopulation where appropriate.
- Added the exhaustive no-basin result and full encoded process as the principal evidence.
- Added the actual two-label theorem before the expanded four-cat diagnostic.
- Added erasure-flagged logical-channel definitions, $\epsilon_{\rm label}$, and $\epsilon_\diamond$.
- Added pre/post/cycle/random-phase figures, measurement/correction/sham ablations, the $\lambda$/bath-sector figure, robustness figure, and transverse-generator consistency figure.
- Added explicit Davies spectrum/rate tables and a worked jump component.

### Material removed or demoted

- Removed the ad hoc environment-resolution interpolation from central evidence; the oracle is now tied to one explicit dilation.
- Removed the phenomenological cross-platform hardware heatmap from the manuscript evidence because it is not a break-even model.
- Moved the six-spin classical population identity to the Appendix and removed any inference about coherent control at large $N$.
- Restricted the packing inequality to nondegenerate exact phase-error correction and stated that it is not an associative-capacity bound.
- Stated that the four-qubit construction does not define a validated scalable architecture.

### Notation and presentation

Standardized the manuscript to $N$, $M$, $d_L$, $\Gamma_{\rm ret}$, $\kappa_\phi$, $\Gamma_{\rm G}$, and $\Omega$. A figure-group parameter table now records time and rate conventions. The title, abstract, popular summary, discussion, and conclusion are rewritten to match the no-basin and no-quantum-channel-protection result.

## 2026-07-18 — Step 8: reproducibility and adversarial audit

### Reproduction entry point

Updated `reproduce_all.ps1` to execute the primary diagnostics, generator audit, classical scope audit, independent theory verification, and each test directory separately. Separate invocation avoids pytest basename collisions between multiple `test_audit.py` files.

### Independent audit corrections

The red-team agent checked every referee item against actual artifacts rather than intended work. It caught and triggered correction of:

1. the leaky-channel average-fidelity formula;
2. false “predeclared” wording for the known $t=1$ readout;
3. missing retrieval-only spectral comparison;
4. incomplete two-label corrupted-cue testing for the symmetry-resolved bath;
5. inconsistent generator convention omitting $-i[H,\rho]$ from the written $\mathcal L_{\rm ret}$;
6. central retention of the ad hoc environment-resolution and hardware figures;
7. missing new-workstream reproduction commands;
8. one Markdown control-character escaping defect.

All eight were corrected before the final validation pass.

## 2026-07-18 - Step 9: final end-to-end regeneration

The final check regenerated every available experiment through `reproduce_all.ps1`, then ran each test directory independently. The first invocation was blocked by the machine-wide Windows script policy. It was restarted with a process-local `-ExecutionPolicy Bypass`; no system policy was changed.

The complete run succeeded:

- control compatibility: 5 tests passed;
- multi-memory quantum model: 12 tests passed;
- classical/quantum comparison: 7 tests passed;
- optimal system recovery: 8 tests passed;
- reviewer primary diagnostics: 6 tests passed;
- generator and robustness audit: 11 tests passed;
- classical scope audit: 3 tests passed;
- independent two-memory theorem: 4 tests passed.

Thus all 56 available regression tests passed after fresh artifact generation. The source validator also passed with 28 citation keys, 58 labels, 22 references, 16 included figures, and balanced environments/braces. Six author-metadata TODO markers intentionally remain for names, affiliations, and related submission metadata.

The issue ledger was synchronized with the final evidence. The only presentation-level blocker is TeX compilation and visual inspection: no TeX engine is installed in the current environment, and the existing PDF predates this revision. Scientific extensions left deliberately open are listed in the ledger rather than silently claimed as completed.

A final fixed-string scan also confirmed that the revision workstreams contain no parenthesis-style or bracket-style LaTeX math delimiters. Markdown equations consistently use `$ ... $` or `$$ ... $$`, matching `AGENTS.md`.
