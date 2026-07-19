# Reproducibility guide

## Recorded environment

The current Windows validation environment uses:

| Component | Version |
|---|---:|
| Python | 3.12.4 |
| NumPy | 1.26.4 |
| SciPy | 1.13.1 |
| Matplotlib | 3.8.4 |
| pytest | 7.4.4 |

Install the numerical dependencies from `requirements-core.txt`. The current
machine does not include a TeX engine or CVXPY; those limitations are stated
where they affect validation or optimization.

## One-command reproduction

From the investigation root, run:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\reproduce_all.ps1 -PythonExe C:\path\to\python.exe
```

The explicit process-level bypass is useful on Windows hosts whose default
policy blocks local unsigned scripts; it does not change the machine-wide
execution policy.

The script regenerates the exact channel, multi-memory, classical-population,
and any available extension figures before running the focused tests in every
experiment directory.

## Provenance convention

- Every plotted point is written to CSV or JSON in the same experiment's
  `data/` directory.
- Each figure is produced by a checked-in script; no image is edited by hand.
- Deterministic dense calculations report numerical physicality errors rather
  than sampling error bars.
- Ensemble confidence intervals are reserved for future random-codebook or
  trajectory studies with genuine sampling.
- The paper reads figures directly from the experiment directories so the
  manuscript and didactic logs use the same assets.
