# Response to reviewers

We thank both reviewers for identifying a central mismatch between the strength of the original claims and the evidence supplied by a finite primitive thermal model. We have treated this as a major scientific revision, not a cosmetic rewrite. The revised manuscript separates finite-time control gain, cue-to-label retrieval, and quantum-channel storage; distinguishes the actual two-label code from the expanded four-cat diagnostic; and removes scalable, transverse-field, and hardware break-even implications that the model cannot support.

This response uses the issue identifiers in `ISSUE_LEDGER.md`. Numerical values and artifact paths are included so every response can be audited.

## Global changes

1. The title is now model specific: *Finite-Time Label Preservation Without Quantum-Manifold Protection in a Four-Qubit Stabilizer-Assisted Hopfield Model*.
2. We use $N$ for physical qubits, $M$ for operational labels, and $d_L$ for encoded dimension. The primary model is $(N,M,d_L)=(4,2,2)$; the expanded diagnostic is $(4,4,4)$.
3. We no longer call the $t\Gamma_{\rm ret}=8$ cue endpoint recall improvement over the input. We separately report $\Delta_{\rm control}$ and $\Delta_{\rm retrieval}$.
4. We state that a unique-Gibbs-state finite Davies process has no distinct asymptotic label attractors. Any use of “metastable” is conditioned on spectral evidence.
5. The recovery theorem is restricted to a terminal system-only recovery of a declared isolated Pauli channel. It is not a theorem over the combined retrieval generator or arbitrary interleaved causal controls.
6. The transverse-field result and phenomenological hardware heatmap are removed from the central evidence. They cannot support large-$N$ or break-even claims.

# Reviewer 1

## R1.1 — Ergodicity and absence of true asymptotic attractors

**Response.** We agree with the conceptual criticism. The revised text describes finite-time contraction and label preservation before thermal mixing, not asymptotic associative storage. We now report the generator nullity, stationary residual, leading Liouvillian modes, and overlap of the label contrast with any slow mode.

We do not implement the jump proposed in the report because, for orthogonal memories,

$$
|\xi^\mu\rangle\langle\xi^\mu|
\sum_{\nu\ne\mu}|\xi^\nu\rangle\langle\xi^\nu|=0.
$$

It is therefore the zero operator and produces no contraction. We instead explain the form a valid sector-preserving pump would require, such as $L_{\mu,a}=\sqrt{\kappa_{\mu,a}}|\xi^\mu\rangle\langle e_{\mu,a}|$, while emphasizing that a hand-assigned map from each excited sector to a label is engineered decoding rather than a generic Hopfield mechanism.

## R1.2 — Noncommuting retrieval and phase generators

**Response.** We agree that the isolated Pauli-channel cadence proof cannot be imported into the full model. The revision explicitly computes $[\mathcal L_{\rm ret},\mathcal L_\phi]$, uses $\exp[(\mathcal L_{\rm ret}+\mathcal L_\phi)\tau]$ for the primary trajectories, and compares first-order and Strang products only as error diagnostics. The isolated theorem is now confined to independent Pauli-$Z$ increments. Results for the full model are numerical channel results, not consequences of that theorem.

## R1.3 — Actual two-label subspace and state dependence

**Response.** We agree that the original $F_e=0.266120$ result was attached too closely to the primary task. The revision derives the exact isolated-dephasing result on the actual $(4,2,2)$ span and relabels the $(4,4,4)$ result as an expanded diagnostic.

A recovery optimized for one *known* input superposition is not a memory benchmark because a constant preparation channel can attain unit state fidelity. The meaningful optimization requires one CPTP map that preserves both unknown label projectors while maximizing their coherence. We solve the exact-label endpoint analytically: no terminal recovery can exceed $F_+=1-r$, and parity recovery attains it. For approximate label preservation we formulate the Pareto SDP and give a constructive achievable segment, but we do not claim that the complete intermediate frontier has been solved.

## R1.4 — Finite-size transverse-field result

**Response.** We agree that the original six-spin result could not support a large-$N$ tunneling conclusion. It is removed from the central argument. In a separate four-qubit consistency audit we rebuild the full-secular Davies generator from $H(\Omega)$ at every tested field and show quantitatively that the frozen and rebuilt generators differ even near zero. Nonzero fields do not improve the selected objective in this structured finite audit, but we explicitly state that this says nothing about macroscopic barriers, other pattern sets or temperatures, or tunneling-assisted retrieval.

## R1.5 — Davies spectrum and rates

**Response.** We agree. The revision provides the exact energy/degeneracy table, all Bohr sectors, the implemented rate function including $G(0)$, relative $X/Y/Z$ coupling weights, the weak-coupling/Markov/full-secular assumptions, stationary-state residual and nullity, and an explicit transition representation for a local frequency-resolved operator. Machine-readable tables are included with the audit.

# Reviewer 2

## R2.1 — Operational basin

**Response.** We now enumerate all $16$ physical $X$-error subsets for each of the two labels and group them by exact radius $r=0,\ldots,4$. For every cue we record the input score, passive and controlled label-confusion outcomes, wrong-label probability, leakage, and tie rule. We use $t\Gamma_{\rm ret}=1$ as a standardized one-relaxation-time readout chosen after the earlier timing study; we do not describe it as independently preregistered. The operational basin is defined by an explicit improvement and unique-decoding criterion rather than visual convergence. No nonzero radius passes it.

## R2.2 — Preservation versus recall

**Response.** We agree. At $t\Gamma_{\rm ret}=8$, the input cue fidelity is $0.716434$, passive noisy fidelity is $0.546160$, and controlled fidelity is $0.680707$. Thus

$$
\Delta_{\rm control}=+0.134547,
\qquad
\Delta_{\rm retrieval}=-0.035727.
$$

The endpoint is now called controlled preservation. The exhaustive cue calculation uses $t\Gamma_{\rm ret}=1$ as a standardized post-hoc readout held fixed across all cues and conditions; it is not described as an outcome-blind preregistration.

## R2.3 — Stabilizer-assisted rather than purely Hebbian

**Response.** We agree. We write $H(\lambda)=H_{\rm Hebb}+\lambda H_{\rm stab}$, identify the different roles of the two terms, sweep $\lambda/\Gamma_{\rm ret}$, and use “stabilizer-assisted Hopfield toy model” throughout.

## R2.4 — Quantitative compatibility definition

**Response.** The revision gives an encoding isometry $V$, an erasure-flagged decoded logical channel, a worst-label error $\epsilon_{\rm label}$, and an identity-channel error based on the diamond norm. It states how tolerances and a time/noise domain must be declared for any future approximate-compatibility claim. The present work does not compute $\epsilon_\diamond$ or certify a threshold region, so this item is only partially closed and we do not call the present controller approximately compatible.

## R2.5 — Two-label versus four-cat theorem

**Response.** Corrected. The primary isolated channel acts on $(4,2,2)$ and has its own theorem. The former $0.266120$ endpoint belongs only to the expanded $(4,4,4)$ test. The two are shown in separate sections and figures.

## R2.6 — Proposition–evidence structure

**Response.** The revised manuscript is organized around a proposition–evidence map: finite-time label effect, actual logical-channel failure, isolated mechanism theorem, and bounded scope checks. The six-spin identity and hardware sensitivity material are moved out of the central argument.

## R2.7 — Complete Davies definition

**Response.** Addressed together with R1.5. The new audit archives all energies, projectors/sectors, frequencies, rates, assumptions, nullity, and stationary residuals.

## R2.8 — $X/Y/Z$ bath decomposition

**Response.** We decompose the generator as

$$
\Gamma_X\mathcal L_X+\Gamma_Z\mathcal L_Z+\Gamma_Y\mathcal L_Y
+\mathcal L_\phi
$$

and compare the full model with $X$-only population retrieval and rate sweeps. This prevents the engineered bath’s own $Z/Y$ sectors from being silently counted as independent phase protection.

## R2.9 — Missing steps in the expanded recovery proof

**Response.** The revised proof explicitly justifies syndrome pinching, code-valued replacement of leakage outputs, trace-preserving normalization, and the Hilbert–Schmidt/Parseval bound. The theorem statement names the channel, code, terminal timing, and admissible recovery class.

## R2.10 — Terminal versus active recovery

**Response.** We agree and narrow the theorem. It is a terminal CPTP recovery bound for the stated finite-time Pauli channel. We do not claim optimality over arbitrary interleaved quantum combs.

## R2.11 — Analytic cadence proof

**Response.** Added. For independent Pauli-$Z$ increments and identical fixed-$Z_1$ parity recovery,

$$
f(E)=Z_1^{|E|\bmod2}Z_E,
\qquad
f(E_2)f(E_1)=f(E_1\triangle E_2)
$$

up to phase. We list unequal recovery rules, non-Pauli noise, latency, and noncommuting Hamiltonian/retrieval dynamics as explicit failure conditions.

## R2.12 — Process metric for the full primary model

**Response.** The revision propagates half of $|\Phi_2\rangle$ through the complete reference-plus-system channel and reports $F_e$, leakage, and a Pauli-transfer/erasure-flag representation. Because the decoded code block is trace decreasing, we use the unconditioned relation $F_{\rm avg}^{\rm uncond}=(2F_e+s)/3$, where $s$ is mean code survival, rather than the trace-preserving formula $(2F_e+1)/3$. At $t\Gamma_{\rm ret}=8$, control changes $F_e$ from $0.305971$ to $0.391474$, $s$ from $0.878190$ to $0.972510$, and $F_{\rm avg}^{\rm uncond}$ from $0.496710$ to $0.585153$. These results replace the coherence magnitude as the principal quantum-memory diagnostic.

## R2.13 — Complex and conditional coherence

**Response.** We now report $\operatorname{Re}\chi_{AB}$, $\operatorname{Im}\chi_{AB}$, its magnitude, and the requested complex conditional quantity $\chi_{AB}^{\rm cond}=\chi_{AB}/\sqrt{p_Ap_B}$. At the final controlled boundary, $\chi_{AB}=0.01059093352+2.32\times10^{-21}i$ and $\chi_{AB}^{\rm cond}=0.0217806+4.78\times10^{-21}i$. These are shown beside, not instead of, the process metric.

## R2.14 — Correction-phase synchronization

**Response.** Controlled results now distinguish $F_{\rm pre}$, $F_{\rm post}$, cycle average, and uniform random-phase average. The ideal instantaneous protocol remains synchronized by definition; the revised claim explicitly says so.

## R2.15 — Spectral support for label mixing

**Response.** We diagonalize both the retrieval-only and retrieval-plus-phase-noise $256\times256$ Liouvillians. For retrieval only, the label-bearing eigenvalue is $-0.001789017429\Gamma_{\rm ret}$, its normalized label-operator overlap is $0.999999975$, and its decay time $558.966/\Gamma_{\rm ret}$ matches the old fit. For the full noisy generator, the target-bearing eigenvalue is $-0.1425220963\Gamma_{\rm ret}$, overlap $0.997128099$, and decay time $7.01646/\Gamma_{\rm ret}$. Each generator has one zero eigenvalue; both label signals are transient. We do not call the old fit a metastable lifetime because the retrieval-only slow sector is not sharply isolated.

## R2.16 — Independent numerical validation

**Response.** Each new experiment includes an analytic isolated-dephasing check, a second propagation route where numerically stable, Choi positivity and trace-preservation checks for cycle maps, and machine-readable confusion/channel matrices. We also archive the Python executable and dependency versions. “Exact” is restricted to deterministic finite-dimensional propagation within the declared model.

## R2.17 — Measurement versus correction

**Response.** We add equal-cadence measurement-only, syndrome-conditioned correction, and syndrome-independent sham-$Z_1$ channels. This separates projection backaction from information-conditioned actuation.

## R2.18 — Leakage suppression versus label discrimination

**Response.** We report the complete $(A,B,\perp)$ output matrix, decompose every target gain as reduced wrong-label probability plus reduced leakage, and calculate label mutual information with leakage as a third decoder outcome.

## R2.19 — Asymmetric/correlated noise

**Response.** The robustness audit studies declared examples with unequal $\kappa_{\phi,i}$, correlated $Z_iZ_j$ jumps, and coherent $Z$ drift. It compares fixed-$Z_1$ recovery with finite maximum-likelihood optimization over odd Pauli corrections. For a right-pair-dominant example, the 32-cycle entanglement fidelity changes from $0.501144$ to $0.663140$. We did not complete the requested general recovery SDP or a disorder ensemble, so this item is only partially closed and the symmetric theorem remains explicitly confined to equal independent rates.

## R2.20 — Oracle dilation

**Response.** The oracle is now defined only relative to the selected random-unitary dilation

$$
V|\psi\rangle=\sum_S\sqrt{p_S}Z_S|\psi\rangle|S\rangle_E.
$$

Unit recovery assumes an orthogonal, perfectly measured record in this dilation. It is not a representation-independent property of the reduced Lindbladian. The ad hoc interpolation is removed from the central evidence; a realistic monitored-jump model is identified as future work unless explicitly simulated.

## R2.21 — Model-specific thermal label mixing

**Response.** We agree. A small logical splitting biases thermal mixing rather than preserving an unknown label. A constructed $Z_L$-sector-preserving two-body cooling bath retains correct-minus-wrong contrast $0.999665$ for either initialized label. We also test $p_X=0.08$ corrupted cues for both labels: correct-label population rises only from $0.716434$ to $0.727268$. This exposes a trade-off because exact $Z_L$ preservation prevents repair of cue components that changed $Z_L$. The bath is a bounded symmetry control, not a completed associative architecture. The revision distinguishes avoidable model-specific mixing from the code-theoretic phase-noise obstruction.

## R2.22 — Inconsistent transverse-field dissipator

**Response.** Addressed with R1.4. The original fixed-jump six-spin run is demoted. Separately, the four-qubit audit chooses the reviewer’s first option and reconstructs the full-secular generator from $H(\Omega)$ at each field. This repair is used only to demonstrate the inconsistency of frozen jumps and to bound the finite structured example, not to infer a general open-system limitation.

## R2.23 — Restricted packing inequality

**Response.** The manuscript now states verbatim in substance that the inequality constrains only nondegenerate exact correction of all phase-error subsets through weight $w$ and is not an associative-capacity bound. No asymptotic conclusion is drawn.

## R2.24 — No scalable stabilizer family

**Response.** We agree. The revised manuscript states that the construction is a four-qubit counterexample and does not define a scalable associative-memory architecture. We do not invent unsupported resource scaling.

## R2.25 — Hardware heatmap

**Response.** We agree that the original heatmap is not a break-even analysis. It is removed from the main evidence and cannot be interpreted as a device prediction. The revision lists the complete equal-wall-clock CPTP cycle and error ingredients required for a future hardware claim.

## R2.26 — Title and conclusion

**Response.** Both are rewritten around the scope-limited four-qubit statement. The conclusion explicitly allows encodings with location-resolving, degenerate, subsystem, bosonic, or monitored-environment syndromes to behave differently.

## R2.27 — Notation

**Response.** Standardized to $N$, $M$, and $d_L$, with prominent labels $(4,2,2)$ and $(4,4,4)$.

## R2.28 — Rates and time

**Response.** Standardized to $\Gamma_{\rm ret}$, $\kappa_\phi$, $\Gamma_{\rm G}$, and $\Omega$. Every figure caption/table states its dimensionless time convention and parameters.

## R2.29 — Classical benchmark reproducibility

**Response.** The audit prints the two seeds, their complements, the complete $6\times6$ coupling matrix, energy convention, full transition matrix, and decoder. Fractional, ties-as-failure, and deterministic tie rules produce identical curves here because all 64 measured strings have a unique nearest operational target; this is verified rather than assumed.

## R2.30 — Figures and layout

**Response.** New timing plots distinguish pre- and post-correction samples and include cycle averages. Dense multi-panel diagnostics are split. The unsupported hardware map is removed from the main text. Source validation is run automatically; final compiled-page inspection remains required on a system with a TeX engine.
