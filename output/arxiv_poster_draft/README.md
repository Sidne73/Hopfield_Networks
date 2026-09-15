# Poster-based arXiv draft

The manuscript is **Finite-time retrieval of two cat-state memories in a controlled open Hopfield model**. It is an English author-review draft based primarily on the final burgundy poster and its balanced, unbounded-temperature, two-memory dataset. Author names and affiliations follow the poster; the authors must review them before submission.

## Deliverables

- `manuscript.tex` and `references.bib`: editable manuscript and checked bibliography.
- `reference_report.md`: a source-linked description and 1--5 relevance grade for every one of the 54 bibliography entries.
- `../pdf/arxiv_poster_draft/manuscript.pdf`: compiled manuscript.
- `publication_assessment.md` and `../pdf/arxiv_poster_draft/publication_assessment.pdf`: separate publication assessment, including a recommendation for the first paper and the boundary with subsequent work.
- `arxiv_source_draft.zip`: portable TeX source archive with bibliography, compiled BBL, and five vector figures. This archive contains the paper, not the private editorial assessment. It is a draft package, not a submitted paper.
- `evidence/`: CSV and JSON records from reproducing the poster and evaluating one additional constant-control protocol.
- `figures/`: vector PDF figures and PNG previews regenerated from original CSVs.
- `CLAIM_SOURCES.md`: claim-to-data and literature provenance.

## Scope and findings

The primary poster is `output/pdf/poster_a0_notebook_burgundy/poster.tex`. Its results come from `generic_two_memory_balanced_unbounded_temperature` and `confusion_leakage_scaling` at commit `d6d3a06a0b92aef8309de24e666de317004d89aa`.

The manuscript keeps the two-memory retrieval results as its core. It does not incorporate the multi-memory transfer study, ancilla studies, or older feedback manuscript as if they were the same experiment. It corrects the confusion-matrix normalization, the exact-radius endpoint statement, the interpretation of the four-qubit one-flip shell, and the interpretation of “optimal” schedules.

The new audit replays all 260 poster cases and adds 130 constant-control cases. The constant control at T/Gamma=0.05 and K/Gamma=4 improves the original discrete regularized objective at N=4 from 0.656420027 to 0.665724868. This is included in the paper. It rules out global optimality of that selected schedule, without claiming that this constant control is best or that it beats the other sizes on their full objective.

## Reproduce the figures and audit

From the repository root, using the project scientific Python environment:

```powershell
python output/arxiv_poster_draft/audit_results.py
python output/arxiv_poster_draft/prepare_figures.py
python -m pytest -q generic_two_memory_scaling/test_scaling.py generic_two_memory_balanced_unbounded_temperature/test_study.py confusion_leakage_scaling/test_analysis.py
```

Verified scientific environment: Python 3.12.11, NumPy 2.3.1, SciPy 1.16.0, Matplotlib 3.10.3. The audit uses the existing simulator and frozen controls; it does not rerun the original optimization or overwrite source results. The script includes terminal-fidelity reproduction and probability checks. The existing tests cover parent-generator agreement at N=4, detailed balance, cue normalization, the discrete gradient, control settings, and exported results.

The report renderer uses ReportLab in the bundled document Python environment. Run `render_assessment.py` there to regenerate the assessment PDF. `validate_draft.py` checks references, figure dependencies, numerical table consistency, and the PDF/source package. It does not replace scientific review or visual inspection.

## Compile

With a standard TeX distribution, run inside this directory:

```powershell
pdflatex manuscript.tex
bibtex manuscript
pdflatex manuscript.tex
pdflatex manuscript.tex
```

This draft was compiled with the official portable Tectonic 0.17.0 compiler. From the repository root:

```powershell
./tmp/tools/tectonic/tectonic.exe --untrusted --keep-logs --keep-intermediates --outdir output/pdf/arxiv_poster_draft output/arxiv_poster_draft/manuscript.tex
```

The compiler was downloaded into this workspace and may require access to its normal TeX package cache. It is a build aid and is not included in the source archive. The manuscript uses standard article-class LaTeX, not a custom poster theme. The PDF and source archive were checked locally; an arXiv server compilation has not been performed. The included BBL avoids requiring bibliography generation during submission.

## Before release

Read `publication_assessment.md`. The preferred focused completion pass is a fair best-static-control comparison and an additional independent microscopic-generator/time-grid check, followed by author review and a versioned public release of the added audit. These are recommendations for improving submission readiness, not missing components of the requested draft and assessment. Stronger claims about memory capacity, coherent logical recovery, quantum advantage, or realistic implementation belong to later work.

No existing tracked study or manuscript was edited. No paper was submitted, no changes were pushed, and no authors were contacted.
