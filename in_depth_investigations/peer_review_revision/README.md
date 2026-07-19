# Peer-review revision package

This directory is the entry point for the major revision prompted by Reviewers 1 and 2.

## Reading order

1. `RESPONSE_TO_REVIEWERS.md` answers every numbered criticism and distinguishes resolved, partial, and scope-limited responses.
2. `REVISION_LOG.md` records the work chronologically, including derivations, numerical decisions, corrections found by the independent audit, and the final reproduction run.
3. `ISSUE_LEDGER.md` maps each referee item to evidence and its current status.
4. `SCOPE_AND_CLAIM_DECISIONS.md` records which claims were retained, narrowed, removed, or converted into future work.
5. `theory_corrections/THEORY_LOG.md` contains the detailed analytic derivations and independent branch verification.
6. `final_audit/AUDIT.md` is the adversarial evidence audit; `final_audit/audit_status.csv` is its machine-readable status table.

The revised paper source is `../paper/draft.tex`. The new numerical logs and plots are in:

- `../experiments/reviewer_primary_diagnostics/`;
- `../experiments/generator_and_robustness_audit/`;
- `../experiments/classical_scope_audit/`.

## Reproduction

From `in_depth_investigations`, run:

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\reproduce_all.ps1 -PythonExe C:\path\to\python.exe
```

The final local run regenerated all available artifacts, passed 56 tests, and validated 28 citation keys, 58 labels, 22 references, and 16 included figures.

## Submission caveat

The current environment has no TeX engine. The revised `draft.tex` therefore still requires compilation and visual inspection before submission. The existing PDF predates this revision and must not be submitted as the rendered form of the new source.
