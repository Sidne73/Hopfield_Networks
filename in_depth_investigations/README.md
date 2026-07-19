# In-depth investigations: controlled quantum associative memory

This workspace develops a publication-oriented study of whether quantum
control can protect several states stored simultaneously in a quantum Hopfield
analog without destroying memory identity or coherence between memories.

## Research questions

1. Can one common open-system Hamiltonian retrieve more than one stored
   quantum state from corrupted inputs?
2. Can feedback or autonomous control suppress physical decoherence without
   selecting one stored memory over the others?
3. When does a controller preserve classical memory labels but destroy quantum
   coherence inside the memory manifold?
4. How do quantum and classical Hopfield memories compare under matched
   couplings, corruptions, and resource assumptions?
5. Which conclusions survive realistic controller imperfections and increasing
   system size?

## Organization

```text
in_depth_investigations/
|-- literature/          Targeted gap review and verified bibliography
|-- theory/              General compatibility conditions and analytic results
|-- experiments/         Independent reproducible numerical investigations
|-- experimental_feasibility/  Superconducting-circuit design and stress map
|-- paper/               PRX-oriented LaTeX draft and figure assets
|-- data/                Consolidated machine-readable result tables
|-- reviews/             Internal critical audits and claim checks
`-- peer_review_revision/ External-review ledger, response, and revision log
```

Every experiment directory contains executable code, focused tests, generated
data and figures, and a didactic Markdown log with step-by-step derivations.

## Start here

1. Read `RESEARCH_ROADMAP.md` for the dependency-ordered PRX program and its
   scientific gates.
2. Read `theory/MEMORY_COMPATIBILITY_THEORY.md` for the distinction between
   stored-label protection and identity-channel protection on the memory
   manifold.
3. Reproduce the common two-memory dynamics from
   `experiments/multi_memory_quantum/`.
4. Inspect the exact $[[4,2,2]]$ controller obstruction in
   `experiments/control_compatibility/` and the system-only recovery analysis
   in `experiments/optimal_system_recovery/`.
5. Use `experiments/classical_quantum_comparison/` as an exact population
   embedding and negative control, not as evidence of quantum advantage.
6. Read `peer_review_revision/REVISION_LOG.md` and
   `peer_review_revision/RESPONSE_TO_REVIEWERS.md` for the major-revision
   record prompted by external review.
7. Read `reviews/RED_TEAM_REVIEW.md` and
   `reviews/PUBLICATION_READINESS.md` before interpreting the paper draft in
   `paper/draft.tex`.

## Current headline result

In the common two-label model, ideal parity feedback improves finite-time
retention and noisy controlled cue fidelity, but the declared late endpoint
does not beat the input cue and therefore is not retrieval improvement.  The
controller also fails to preserve the identity channel on the actual
$[[4,1,2]]$ encoded label space.  An expanded $[[4,2,2]]$ four-cat channel is
retained only as a separate diagnostic.  The perfect comparator uses a chosen
external Kraus-branch record; it is not a richer syndrome available from the
four data qubits and is not representation independent.

## Status convention

- **Established:** directly verified analytically and numerically.
- **Supported:** observed across the tested finite-size parameter range.
- **Hypothesis:** plausible extrapolation requiring additional work.
- **Not supported:** tested proposal did not improve the stated metric.

No result should be described as a quantum advantage unless the classical and
quantum protocols use a matched operational task and resource accounting.
