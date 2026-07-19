# Independent red-team audit of the peer-review revision

## Audit scope

This audit checks the two referee reports against the revised manuscript,
response letter, issue ledger, theory corrections, classical-scope audit,
primary-model diagnostics, generator/robustness audit, machine-readable data,
and automated tests.  It does not infer completion from future-tense prose.

The status vocabulary is:

- **closed:** the requested correction is supported by an inspected artifact;
- **partially closed:** substantial progress exists, but some requested evidence
  or manuscript integration is missing;
- **open:** the response is not yet supported;
- **rebutted-with-reason:** the broad requested calculation is not performed,
  but the associated claim is removed or the requested construction is shown
  to be invalid, with a defensible scope-limited replacement.

## Executive verdict

The revision has corrected the most serious scientific error: the four-cat
$F_e=0.266120$ result is no longer presented as the process fidelity of the
actual two-label memory.  It also uncovers a stronger negative result than the
original paper: exhaustive physical-$X$ cues show no nonzero uniquely decoded
associative basin in the symmetric four-qubit model.  The primary conclusion
should therefore be finite-time retention and code-manifold repopulation, not
associative recall.

The main numerical and analytic artifacts are credible and reproducible in
bounded tests.  The response letter, manuscript, chronological log, and
reproduction entry point are now synchronized.  The draft is not ready to
send until the current TeX source is rendered and inspected.
In particular, incomplete SDP, diamond-norm, hardware, scaling, and monitored-
bath work must remain explicitly partial or out of scope.

## Remaining blocking correction

The response letter now distinguishes completed evidence from partial and
scope-limited items.  In particular, it does not claim a completed Pareto or
recovery SDP, numerical diamond threshold, monitored-jump simulation, scalable
architecture, or hardware break-even result.

1. **Run a current TeX build and inspect the rendered pages.**  Source
   validation passes, but the existing PDF predates the peer-review edits.
   R2.30 remains partial until the present source is compiled and visually
   checked for float placement, equation collisions, and caption readability.

## Item-by-item audit

| ID | Status | Evidence-backed assessment |
|---|---|---|
| R1.1 | partially closed | Nullity one, Gibbs residual, and slow modes establish a unique finite-system stationary state.  The referee's displayed jump is correctly shown to be zero for orthogonal memories, and a valid dark-space pump is derived.  No nonlinear label-selecting attractor is implemented, so only the scope-limited finite-time claim is supported. |
| R1.2 | closed | The commutator is nonzero, exact combined propagation is used, Lie/Strang errors are quantified, and the cadence theorem is restricted to isolated random-$Z$ increments. |
| R1.3 | partially closed | The exact terminal optimum on the actual $[[4,1,2]]$ space and the exact-label constrained $|+_L\rangle$ point are solved.  The requested approximate label/coherence Pareto frontier is formulated but not solved. |
| R1.4 | rebutted-with-reason | The finite-$N$ transverse-field claim is removed.  A rebuilt-generator diagnostic is supplied, but no large-$N$ barrier/tunneling theory is claimed. |
| R1.5 | closed | Spectrum, degeneracies, frequencies, rate law including $G(0)$, sector weights, assumptions, nullity, Gibbs residual, explicit transition data, and binary generator artifacts are present. |
| R2.1 | closed | All $16$ physical-$X$ subsets per label are enumerated at radii $0$--$4$, with cue-level data, ties, confusion, leakage, and an operational criterion.  The result is honestly negative: no nonzero decoded basin. |
| R2.2 | closed | $\Delta_{\rm control}$ and $\Delta_{\rm retrieval}$ are separated at $t\Gamma_{\rm ret}=8$, and the exhaustive readout is consistently identified as standardized and post hoc rather than independently preregistered. |
| R2.3 | closed within the declared diagnostic | The stabilizer-assisted name and $H(\lambda)$ decomposition are correct.  A manuscript-integrated sweep separates classical-label motion at $\lambda=0$ from plus-cat selection for $\lambda>0$; no broader control optimum across $\lambda$ is claimed. |
| R2.4 | partially closed | The encoding, erasure flag, worst-label error, and diamond-error definitions are derived.  No numerical diamond distance, declared thresholds, or certified compatibility region is supplied. |
| R2.5 | closed | The $(4,2,2)$ primary model and $(4,4,4)$ expanded diagnostic are separated, with $F_{e,2}=0.5107468007$ at the reference endpoint. |
| R2.6 | closed | The manuscript presents the proposition/evidence chain directly and places the six-spin population identity in the Appendix. |
| R2.7 | closed | The generator can be reconstructed from the paper and machine-readable model card; nullity and stationary residual are reported. |
| R2.8 | closed | $X/Y/Z$ sectors and rate sweeps show that $X$ retrieves classical populations while $Z$ supplies phase repair and $Y$ can increase label mixing. |
| R2.9 | closed | Syndrome pinching, code-valued replacement, logical trace preservation, and the Parseval/Bessel maximum-class bound are supplied. |
| R2.10 | closed | All optimality statements are restricted to terminal CPTP recovery for a declared finite-time Pauli channel. |
| R2.11 | closed | The symmetric-difference cadence identity is proved branch by branch and its failure conditions are listed. |
| R2.12 | closed | The complete primary channel is probed with a logical Bell state; $F_e$, survival/leakage, and the code-block PTM are archived.  The leaky-channel average is correctly $F_{\rm avg}^{\rm uncond}=(2F_e+s)/3$, giving $0.496710\to0.585153$. |
| R2.13 | closed | Raw and conditional $\operatorname{Re}\chi$ and $\operatorname{Im}\chi$ are archived using $\chi/\sqrt{p_Ap_B}$; the older symmetric-case magnitude is retained only as an additional scalar diagnostic. |
| R2.14 | closed within declared ideal model | Pre-, post-, cycle-average, and random-phase values are provided.  Latency and correction duration remain explicitly outside the ideal instantaneous protocol. |
| R2.15 | closed | Retrieval-only and full-noisy spectra are separated and reproduce the $558.97$ and $7.01646$ time scales.  Normalized right-mode Hilbert--Schmidt overlap and biorthogonal label-contrast contributions are archived. |
| R2.16 | closed | Analytic dephasing, dense/Krylov, Choi CPTP, Gibbs, and exhaustive branch checks pass; channel matrices and environments are archived.  “Exact” is appropriately limited to deterministic propagation in the declared finite model. |
| R2.17 | closed | Passive, measurement-only, conditional correction, and matched-frequency syndrome-independent sham channels are compared. |
| R2.18 | closed | Complete $(A,B,\perp)$ matrices, mutual information, and gain decomposition show that the radius-one target gain is equal wrong-label repopulation from leakage. |
| R2.19 | partially closed | Unequal local rates, correlated jumps, coherent drift, and all odd-$Z$ finite recovery choices are tested.  No arbitrary-CPTP SDP or disorder ensemble is solved. |
| R2.20 | rebutted-with-reason | The oracle is tied to an explicit random-unitary dilation and the ad hoc efficiency panel is removed from central evidence.  A realistic monitored-jump model remains future work and is not claimed. |
| R2.21 | closed as a bounded control | Both logical splittings and a $Z_L$-preserving two-body dissipator are tested for both labels; corrupted-cue checks expose the preservation/recall tradeoff.  This is not presented as a scalable associative basin. |
| R2.22 | rebutted-with-reason | The inconsistent frozen-bath scan is demoted.  A rebuilt full-secular comparison verifies Gibbs stationarity while exposing a near-degeneracy secularization problem. |
| R2.23 | closed | The packing inequality is explicitly restricted to nondegenerate exact phase-error correction and is not called an associative-capacity bound. |
| R2.24 | rebutted-with-reason | The paper states that no scalable associative architecture is established; the theory log gives only a resource-counted formal extension and explains its weight-$N$ limitation. |
| R2.25 | rebutted-with-reason | The cross-platform heatmap is removed from central evidence and no break-even claim remains.  The missing ingredients of a future equal-wall-clock CPTP cycle are stated. |
| R2.26 | closed | The title, abstract, discussion, and conclusion are model specific and now acknowledge the absence of a decoded basin, scalable capacity, quantum advantage, and hardware break-even. |
| R2.27 | closed | $N$, $M$, and $d_L$ are defined and the primary/expanded systems are labelled $(4,2,2)$ and $(4,4,4)$. |
| R2.28 | closed | The manuscript uses $\Gamma_{\rm ret}$, $\kappa_\phi$, $\Gamma_{\rm G}$, and $\Omega$ consistently and includes a result-group parameter table. |
| R2.29 | closed | The Appendix prints both seeds, complements, the full $6\times6$ coupling matrix, energy/rate convention, decoder, and tie-rule comparison; complete matrices remain machine readable. |
| R2.30 | partially closed | New figures distinguish exhaustive basins, process anisotropy, control arms, and timing phase; source validation passes.  The current edited TeX has not been compiled and visually inspected. |

## Mathematical and numerical spot checks

- The two-memory branch weights are internally consistent: the even-syndrome
  logical classes have weights $(1-r)^2$ and $r^2$, while the odd-syndrome
  classes both have weight $r(1-r)$.  Maximum-class recovery gives
  $F_e=1-r$.
- The corrected leaky-channel average-fidelity formula was independently
  checked against the six Pauli eigenstates, a qubit state $2$-design.
- The retrieval-only spectral mode
  $-0.001789017429\Gamma_{\rm ret}$ gives
  $1/|\lambda|=558.96605/\Gamma_{\rm ret}$, consistent with the previous fit.
- The full-noisy mode $-0.1425220963\Gamma_{\rm ret}$ gives
  $7.01646/\Gamma_{\rm ret}$ and must not be used to validate the
  retrieval-only fit.
- The referee's proposed autonomous jump is identically zero because
  $P_\mu P_\nu=0$ for $\mu\ne\nu$.

## Reproducibility audit

Directory-wise tests were rerun with the available Anaconda Python. The red-team pass first ran the 24 newly added tests; the final end-to-end reproducer then regenerated every available artifact and ran all suites:

| Workstream | Result |
|---|---:|
| Control compatibility | 5 passed |
| Multi-memory quantum model | 12 passed |
| Classical/quantum comparison | 7 passed |
| Optimal system recovery | 8 passed |
| Theory corrections | 4 passed |
| Classical-scope audit | 3 passed |
| Primary diagnostics | 6 passed |
| Generator/robustness audit | 11 passed |

All 56 tests passed after fresh artifact generation. The manuscript source validator also passes all 28 citation keys, 58 labels,
22 references, 16 included figures, environment counts, and brace checks.
Six author-metadata TODO markers remain, which is expected for a draft but must
be resolved before submission.  After renaming the generator test module to
avoid basename collision, a combined invocation of all four new suites passes
all 24 tests. The issue ledger has also been synchronized with the final
evidence, including items intentionally marked in progress or scope-limited.

## Markdown-math and artifact checks

No prohibited parenthesis-style or bracket-style LaTeX math delimiters were
found in the peer-review revision, theory corrections, primary diagnostics,
generator/robustness audit, or classical-scope audit.  The Markdown artifacts
use `$ ... $` and `$$ ... $$` as required.
