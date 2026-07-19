# Referee issue ledger

Statuses are **open**, **in progress**, **resolved**, or **scope-limited**. "Scope-limited" means the requested broad claim was removed because the present model cannot establish it. "In progress" marks a scientifically meaningful extension that is explicitly left open rather than claimed as completed.

| ID | Condensed issue | Required response/evidence | Workstream | Status |
|---|---|---|---|---|
| R1.1 | Primitive thermal bath has no true associative attractors | Check stationary structure; use finite-time language; discuss non-equilibrium alternatives | theory + spectrum | in progress |
| R1.2 | Isolated-noise cadence theorem is used beside noncommuting retrieval dynamics | Compute commutator and exact combined evolution; compare split conventions; narrow theorem | generator audit | resolved |
| R1.3 | State-dependent recovery versus the actual multi-memory manifold | Derive the recovery problem on the two-label code; report available label/coherence tradeoffs | theory + numerics | in progress |
| R1.4 | Transverse-field conclusion overgeneralizes a finite scan | Rebuild a consistent bath where tested and restrict the claim | generator audit + scope | scope-limited |
| R1.5 | Davies generator lacks microscopic and numerical specification | Tabulate spectrum, Bohr sectors, rates, degeneracies, assumptions, and a worked jump | generator audit | resolved |
| R2.1 | No operational basin of attraction | Enumerate all 16 physical X-error subsets per label at radii 0--4; report confusion and leakage | primary numerics | resolved |
| R2.2 | Endpoint recall does not beat the cue | Separate control gain and retrieval gain; use a fixed comparison time | primary numerics + paper | resolved |
| R2.3 | Stabilizer term, not Hebbian term, creates cats | Sweep H(lambda) and use "stabilizer-assisted" | generator audit | resolved |
| R2.4 | Compatibility lacks a norm and threshold | Define encoding, erasure flag, worst-label error, and diamond-norm criterion | theory | in progress |
| R2.5 | Two-memory and four-cat code spaces are conflated | Derive the (4,2,2) theorem; relabel (4,4,4) as an expanded diagnostic | theory + paper | resolved |
| R2.6 | Results read as disconnected stories | Add a proposition-evidence map and move noncentral material to appendices | integration | resolved |
| R2.7 | Davies assumptions, rates, and nullity are missing | Give the full generator specification and stationary residual/nullity | generator audit | resolved |
| R2.8 | Retrieval bath itself contains phase-repair channels | Decompose X, Z, and Y sectors; add X-only and rate-sensitivity diagnostics | generator audit | resolved |
| R2.9 | Global recovery proof skips WLOG steps | Supply pinching, code replacement, normalization, and Parseval arguments | theory | resolved |
| R2.10 | Terminal recovery is confused with arbitrary active control | Narrow the theorem to terminal recovery and formulate the broader causal problem | theory + paper | resolved |
| R2.11 | Cadence invariance is numerical only | Prove the symmetric-difference identity and list failure conditions | theory | resolved |
| R2.12 | Full two-memory model lacks a process metric | Compute encoded entanglement fidelity, average fidelity, leakage, and Pauli transfer matrix | primary numerics | resolved |
| R2.13 | Coherence magnitude hides rotations and leakage | Report complex and survival-conditioned coherence | primary numerics | resolved |
| R2.14 | Readout is synchronized post-correction | Report pre-correction, post-correction, cycle-average, and random-phase performance | primary numerics | resolved |
| R2.15 | Label lifetime lacks spectral support | Compute leading Liouvillian eigenvalues, modes, and label-contrast overlap | primary numerics | resolved |
| R2.16 | Numerical exactness is overstated | Add analytic checks, independent propagation, Choi checks, and machine-readable matrices | all numerics | resolved |
| R2.17 | Measurement backaction and correction are combined | Compare measurement-only, conditional recovery, and a syndrome-independent sham | primary numerics | resolved |
| R2.18 | Gain may only suppress leakage | Report full population matrices, gain decomposition, and label mutual information | primary numerics | resolved |
| R2.19 | Symmetric dephasing is fine-tuned | Test selected asymmetric/correlated cases and compare fixed with likelihood-based recovery | robustness | in progress |
| R2.20 | Oracle depends on a chosen dilation | Define the dilation and remove claims requiring an unspecified monitored record | theory + scope | scope-limited |
| R2.21 | Label mixing is built into the primitive degenerate bath | Test logical splitting and a sector-preserving dissipator | generator audit | resolved |
| R2.22 | Transverse-field dissipator is thermodynamically inconsistent | Rebuild a consistent frozen-Hamiltonian generator for the finite diagnostic; demote broad claims | generator audit + scope | scope-limited |
| R2.23 | Packing inequality is not a capacity bound | State the exact restricted domain and remove the general capacity implication | theory + paper | resolved |
| R2.24 | No scalable stabilizer family is defined | State the result as a finite counterexample and do not claim scalable resources | scope | scope-limited |
| R2.25 | Hardware plot is not break-even evidence | Remove it from central evidence and state the missing full-cycle requirements | scope | scope-limited |
| R2.26 | Title and conclusion exceed demonstrated scope | Replace them with model-specific, bounded claims | integration | resolved |
| R2.27 | N, memory count, and logical dimension are conflated | Standardize N, M, and d_L throughout | integration | resolved |
| R2.28 | Rates and time units are inconsistent | Standardize retrieval, dephasing, correction, and transverse-field units | integration | resolved |
| R2.29 | Classical benchmark lacks seeds, couplings, and tie rules | Print all definitions and report two tie conventions | classical audit | resolved |
| R2.30 | Figures and layout obscure timing and distinctions | Redesign plots, remove the unsupported hardware figure, validate source, and render TeX | integration | in progress |

## Remaining bounded work

The unresolved items are deliberately narrow: a full causal-control Pareto optimization (R1.3), a computed diamond-norm threshold region (R2.4), a broader disorder ensemble with a general optimal recovery (R2.19), and compilation plus visual inspection of the revised TeX (R2.30). R1.1 remains an open architectural extension because the present primitive bath has no true associative attractor; the manuscript now states that fact rather than claiming otherwise.
