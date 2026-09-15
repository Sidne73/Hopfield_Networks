# Publication assessment: the current poster results

Prepared September 2026. Scope: the two-memory, no-ancilla, balanced-separation poster and its supporting data at repository commit `d6d3a06a0b92aef8309de24e666de317004d89aa`. This is an editorial and scientific assessment, not a prediction of a journal decision.

## Recommendation

**Yes: these results are worth developing into a short, carefully bounded first preprint. I would not publish the poster's claims unchanged, or present the work as a demonstration of globally optimal control, scalable quantum memory, or quantum advantage.** The useful standalone contribution is an exact and reproducible finite-size benchmark for dissipative retrieval of two cat-state labels, including the distinction between recovering the memory manifold and recovering the intended memory.

The case for an arXiv preprint is stronger than the case for immediate journal acceptance. The current evidence is internally consistent, but the novelty is modest and the optimal-control comparison needs strengthening. My preferred course is a focused validation pass, then a concise preprint using the scope and title of the accompanying draft. The more advanced research can remain a later paper; it does not all need to be completed before this first result is made public.

The new draft already incorporates the principal corrections and a revealing constant-control check. It is an author-review draft, not a claim that every submission-readiness item is complete. Nothing has been submitted, posted, or sent to anyone.

## What has actually been established

The manuscript uses `output/pdf/poster_a0_notebook_burgundy/poster.tex` as its primary poster source. Its main figures point to `generic_two_memory_balanced_unbounded_temperature`, and its confusion figure points to `confusion_leakage_scaling`. Earlier bounded-temperature runs, ancilla studies, the older feedback manuscript, and the existing multi-memory transfer study are not merged into this paper's results.

| Result | Evidence and interpretation |
| --- | --- |
| Exact two-pattern reduction | Gauging one pattern leaves agreement and disagreement blocks. The relevant cat-basis population chain has 4 times the product of the two block sizes as its dimension; balanced instances require N squared populations. This is a concrete methodological result under the stated symmetry assumptions. |
| Finite-time reconstruction | At q=0.20, the selected-control fidelity rises from 0.669936 at N=4 to 0.890741 at N=12, while input fidelity falls from 0.411200 to 0.068719. This is reconstruction, not just retention of an initially correct component. |
| Improvement over a specified reference | Relative to constant T/Gamma=0.50 and K/Gamma=1, the absolute fidelity gains at q=0.20 range from 0.075699 to 0.158825. At N=12 the gain is 0.090079. The baseline is one fixed choice, not the best achievable static control. |
| Residual error identified | At q=0.20 the controlled leakage is below 2e-8 for every studied size, but wrong-label probability remains 0.330064 to 0.109259. The key failure mechanism after control is confusion within the memory span. |
| Exact-shell retrieval | Nonzero tested radii start at zero target fidelity. This removes a retention loophole, but the four-qubit one-flip cue is identical for the two labels and cannot identify the intended label better than 1/2 on average. |
| Reproducible numerical evidence | All 260 frozen poster cases were replayed, with zero measured difference in stored terminal fidelities. Fifteen existing tests passed. This is same-code reproduction plus existing checks, not an independent implementation. |

The effect is substantial when measured against the raw corrupted cue. The additional effect of the selected schedules is smaller and must be evaluated against stronger controls. These are different scientific claims and should remain separate in the abstract, figures, and discussion.

## A material finding from the publication audit

I evaluated one additional admissible protocol with constant T/Gamma=0.05 and K/Gamma=4, using the same bath, both labels, all cue ensembles, and the same final time. There was no static optimization. This generated 130 additional validation cases, stored separately from the original results.

| N | Poster F at q=0.20 | Constant F at q=0.20 | Poster full fidelity objective | Constant full fidelity objective |
| --- | --- | --- | --- | --- |
| 4 | 0.669936 | 0.680000 | 0.656382 | 0.665658 |
| 6 | 0.706699 | 0.680000 | 0.764687 | 0.719581 |
| 8 | 0.812816 | 0.813632 | 0.882012 | 0.880759 |
| 10 | 0.833007 | 0.813632 | 0.919905 | 0.900278 |
| 12 | 0.890741 | 0.890869 | 0.953877 | 0.950335 |

The last two columns use the same training tasks and the 55% terminal, 35% late-time, 10% whole-trajectory fidelity objective, evaluated by continuous-time propagation. The constant schedule has zero smoothness penalty. At N=4 it also exceeds the poster solution in the original discrete regularized objective: **0.665724868 versus 0.656420027**.

This is a direct counterexample to global optimality of the selected four-qubit schedule. It does not show that all static protocols are better. At N=6, 8, 10, and 12 the poster schedule has a better full fidelity objective than this particular constant choice, even when its terminal q=0.20 fidelity is slightly lower. Conversely, beating this one constant choice would not establish superiority to the best static schedule.

The practical consequence is to use “numerically optimized” or “selected finite-budget schedule,” state the optimizer budget, include the constant-control table, and avoid attributing the full retrieval improvement to time dependence. The accompanying manuscript does this explicitly. The audit is in `evidence/constant_control_summary.csv`, and `audit_results.py` reproduces it without modifying the source studies.

## Comprehensive literature assessment, updated 9 September 2026

The bibliography was expanded from 12 to 54 primary references after tracing the reference chains of the open quantum Hopfield, quantum associative-memory, dissipative-recovery, and recent experimental literature. The accompanying `reference_report.md` describes and grades every included item. The search changes the positioning in an important way: a finite-size predecessor closer than the papers listed in the earlier assessment must be confronted directly.

| Literature line | Closest evidence | Implication for this paper |
| --- | --- | --- |
| Classical Hopfield and capacity | Hopfield (1982); Amit, Gutfreund, and Sompolinsky (1985); McEliece et al. (1987); Gardner (1988) | Hebbian attractor retrieval and rigorous/extensive capacity are mature concepts. A two-memory size sweep is a redundancy-and-geometry study, not capacity. |
| Algorithmic and circuit QAM | Ventura and Martinez (2000); Trugenberger (2001); Rebentrost et al. (2018); Miller and Mukhopadhyay (2021) | “Quantum associative memory” covers search, postselection, amplitude encoding, and circuit neurons. The present work cannot claim the first QAM or first hardware-oriented QHAM. |
| Open quantum Hopfield lineage | Rotondo et al. (2018); Fiorelli et al. (2019, 2022–2024); Bödeker et al. (2023); Kimura and Kato (2025) | Open-system Hopfield dynamics, quantum-modified retrieval, rigorous mean-field limits, fluctuations, higher-order interactions, and capacity have all been studied. The novelty must be finite-size, cat-label, and diagnostic-specific. |
| **Closest finite-size comparison** | **Torres and Manzano (2024)** | This paper already performs extensive finite-size simulations of the dissipative quantum Hopfield network. It finds stochastic damping of mean-field oscillations and a transverse field that can both reduce capacity and help escape spurious states. The present differentiators are the exact two-pattern population quotient, entangled cat labels, common label-independent control, and conditional target/confusion/leakage accounting—not finite-size simulation itself. |
| Dissipative/oscillator QAM | Labay-Mora, Zambrini, and Giorgi (2023, 2024); Labay-Mora et al. (2025) | Dissipative recall of coherent, squeezed, and cat-like states and a general QAM framework already exist. The framework makes the finite-time restriction here scientifically consequential. |
| Metastability and recovery | Macieszczak et al. (2016, 2021); Lieu, Liu, and Gorshkov (2020); Botzung and Fiorelli (2025) | Dissipative state engineering, long-time error correction, and finite-time recovery in metastable decoherence-free subspaces are precedents. The distinctive error in this paper is associative wrong-label confusion, not leakage alone. |
| Cavity and photonic associative systems | Fiorelli et al. (2020); Marsh et al. (2021, 2025); Zanfardino et al. (2026); Giordani et al. (2026) | Physical and experimental associative-memory implementations, including high capacity and higher-body interactions, are active. Their stored outputs are classical spin configurations rather than two orthogonal cat-state labels. |
| Current quantum Hopfield theory | Barney et al. (2026); Rosenhahn, Osborne, and Hirche (2026) | Quantum-enhanced vector-spin phases and circuit implementations appeared in 2026. They reinforce the need to avoid a generic “quantum-enhanced Hopfield” claim. |
| Exact reduction | Ball and Yeo (1993), together with the manuscript’s transition construction | The exact reduced model is correctly described as a strongly lumpable continuous-time Markov quotient. No prior Hopfield paper was found deriving this particular two-pattern cat-population quotient. |
| Quantum-memory criterion | Knill and Laflamme (1997); Nielsen (1996); Marconi et al. (2022); Labay-Mora et al. (2025) | Recovering two basis labels is not evidence that the channel preserves their unknown superpositions or reference entanglement. “Quantum memory” must remain qualified. |

Primary sources for the closest comparisons include [Rotondo et al.](https://arxiv.org/abs/1701.01727), [Fiorelli et al.](https://arxiv.org/abs/1806.02747), [Torres and Manzano](https://arxiv.org/abs/2305.02681), [Bödeker et al.](https://arxiv.org/abs/2210.07894), [Labay-Mora et al.](https://arxiv.org/abs/2408.14272), [Botzung and Fiorelli](https://arxiv.org/abs/2506.19631), [Marsh et al.](https://arxiv.org/abs/2509.12202), [Zanfardino et al.](https://arxiv.org/abs/2504.00111), [Giordani et al.](https://arxiv.org/abs/2605.22922), and [Barney et al.](https://arxiv.org/abs/2606.06597).

## Revised gap and novelty judgment

Within the literature surveyed, I found no prior paper that simultaneously:

1. stores multiple orthogonal entangled cat/GHZ-like labels in a Hebbian spin Hamiltonian;
2. derives an exact finite-size population quotient for corrupted-cue dynamics rather than using a thermodynamic mean-field approximation or sampled full trajectories;
3. applies one label-independent time-dependent dissipative protocol; and
4. reports the intended label, competing memory, and out-of-memory probabilities conditionally on the input label.

That conjunction is the defensible gap. It should be stated as “to our knowledge” and as an intersection of features, because a literature search cannot prove a universal negative. It is not a first-open-QAM, first-finite-size, first-dissipative-recovery, first-cat-memory, or first-higher-body-Hopfield claim.

My judgment remains that the exact reduction and transparent conditional diagnosis offer a useful methods contribution, while the qualitative observation that a larger, more separated two-pattern code retrieves better is unlikely to carry a strong paper alone. The two-pattern factorization is mathematically simple once the gauge is chosen; its value is the complete transition construction, validation, and reusable benchmark, rather than complexity of the derivation.

The Labay-Mora et al. framework also implies a terminology correction. At positive temperature the reduced chain here is connected and has a unique stationary distribution, so it does not possess two distinct asymptotically stable memories. The strongest accurate description is **finite-time associative retrieval of individual entangled labels**. Calling it a quantum associative memory is acceptable only when this finite-time operational sense and the absence of logical-superposition tests are made explicit.

## Scientific corrections already incorporated

1. **Confusion and leakage are conditional on the input label.** Each input column has its own correct, wrong, and leakage partition. Subtracting the sum of all confusion-matrix entries from one is incorrect without a prior-weighted average. The target projector must be the cat-state projector, not a computational-basis pattern projector.
2. **The exact-radius zero-overlap statement has endpoints.** It holds for radii strictly between zero and N. Flipping every qubit preserves the cat memory. Only radii up to N/2 are used here.
3. **Zero-overlap reconstruction does not guarantee decoding.** The N=4, r=1 ensembles are identical for the two labels. The draft proves their 1/2 success bound and describes the observed value accordingly.
4. **The dynamics studied is a closed population sector.** The Hamiltonians commute at different times, the cue states are diagonal in the common cat basis, and local Pauli operators map basis states to basis states. The numerical reduction is exact in this sector. It is not a reduction of arbitrary density matrices or a demonstration of coherent tunneling.
5. **Quantum targets do not imply a protected logical qubit.** Cat-state projectors test coherence within each computational-string pair. Preservation of an unknown superposition of the two stored memories requires additional channel tests. The distinction is consistent with the operational conditions in [Knill and Laflamme](https://journals.aps.org/pra/abstract/10.1103/PhysRevA.55.900).
6. **Finite time is part of the claim.** The positive-temperature population chain is connected and has a unique equilibrium distribution. Large endpoint fidelity is not evidence of two different asymptotic attractors or an indefinite memory lifetime.
7. **The bath and parity interaction are idealized.** Energy-resolved jump operators use global Hamiltonian projectors, despite local system-bath couplings. An instantaneous Davies-type bath under temperature modulation is an assumption, not a device derivation. The N-body parity term has no implementation or resource-cost analysis here.
8. **Unfavorable cases are retained.** At N=4, r=2, control ends at about 0.3427 versus 0.4387 for the reference; clean four-qubit cues end below unit fidelity. An average training objective does not guarantee improvement on every cue.

## Minimum work before public release

The following is a focused completion pass on the current paper, not the advanced research program. The draft can be reviewed now.

| Priority | Action | Why it matters / completion criterion |
| --- | --- | --- |
| Essential | Authors review the derivation, claims, author order, affiliations, and bibliography; add any actual funding acknowledgments. | Names and affiliations were transcribed from the poster. No consent, funding, or contribution statement was invented. |
| Essential | Keep the new static counterexample in the public version and use the restricted title and claims. | The current optimizer does not establish global optimality. Removing the inconvenient audit while retaining strong optimization language would misrepresent the evidence. |
| Strongly recommended before arXiv | Optimize the two constant parameters for each size using the same training objective; include several starts and a documented temperature search interval. | Distinguish a waveform benefit from merely selecting a colder or stronger constant operating point. There is no upper temperature bound in the original model, so any finite search range must be stated. |
| Strongly recommended before arXiv | Add an independently constructed microscopic cat-basis generator check at N=6 or N=8 and a time-grid refinement check for representative schedules. | Existing full-parent comparison is at N=4. Replaying the same reduced simulator cannot detect a shared modeling error. The reduction argument is already in the draft. |
| Essential for reproducibility | Archive the reviewed source, controls, data, and audit as a versioned public release, then update the data-availability statement. | The added audit currently exists locally, not at the frozen GitHub commit. The draft says so. |

If the authors prefer to release sooner, the narrow benchmark interpretation with the included counterexample is defensible as a preliminary preprint after author review. I would explicitly defer the best-static comparison in that case. My preferred recommendation is to complete those two small numerical checks first. They are much more relevant to the current claim than adding many new physical ingredients.

For a journal submission centered on control, I would additionally require T-only and K-only ablations, a matched label-decoding baseline, and a small robustness study. Report both the training objective and held-out cue outcomes. If best-static controls reproduce essentially all useful performance, retitle and reorganize around exact reduction and thermal retrieval; do not treat that outcome as something to hide. I would not aim the present package at a broad-impact journal on the strength of the poster alone.

## How to leave room for the next paper

**Paper 1 can stand on its own:** two memories, fixed balanced geometry, exact population reduction, finite-time retrieval, the confusion/leakage diagnosis, and honest control baselines. Its question is whether a common dissipative protocol reconstructs either of two cat labels and what limits the outcome.

**A later paper should answer a different question.** Suitable directions include joint scaling in qubit number and memory count; recovery of logical superpositions and reference entanglement; an analytical distance or capacity bound; ancilla-assisted correction with realistic noise; or a microscopic implementation with restricted interactions and non-Markovian dynamics. These should not be promised as established by Paper 1.

The repository already contains a multi-memory transfer study and an older four-qubit feedback manuscript. They are different experiments. This draft neither republishes those results nor treats them as validation of the new poster model. In a later manuscript, cite the first preprint and identify the genuinely new model, question, data, and conclusions; avoid recycling the same figures as new evidence. If the next advance is imminent and the present benchmark has little independent use, combining the works may produce a stronger single paper. Otherwise the two-paper route is reasonable.

## Decision

**Proceed with a limited first preprint after the focused completion pass.** The strongest present story is exact, auditable dissipative reconstruction with a clear diagnosis of label confusion. The evidence is worth recording, and advanced results can follow separately. The present data do not support a claim of globally optimal schedules, broad superiority to static control, scalable quantum error correction, or quantum advantage.

An arXiv posting and a peer-reviewed journal article are different milestones. This recommendation concerns scientific scope and readiness; it is not a guarantee of moderation or acceptance. The supplied archive is a draft source package. The authors should inspect its compilation preview and metadata before submitting, following the official [arXiv TeX submission instructions](https://info.arxiv.org/help/submit_tex.html).
