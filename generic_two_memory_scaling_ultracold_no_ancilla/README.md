# Ultralow-temperature no-ancilla scaling

This folder is an isolated rerun of the generic two-memory scaling experiment with only the no-ancilla model and $T_{\min}/\Gamma=10^{-6}$.

- `ULTRACOLD_SCALING_REPORT.md`: simulation construction and primary results.
- `ANALYTIC_CONTROL_REPORT.md`: fitted control formulas and direct dynamical validation.
- `POSTER_STORYBOARD.md`: complete logical poster narrative and asset placement.
- `results/metrics.csv`: every memory, cue, separation, and protocol fidelity case.
- `results/control_schedules.csv`: optimized seven-knot controls for each $N$.
- `results/dense_control_schedules.csv`: poster/analysis-ready piecewise-linear controls.
- `figures/`: high-resolution PNG and vector PDF poster figures.

Reproduce from the repository root:

```powershell
python -m generic_two_memory_scaling_ultracold_no_ancilla.run_study
python -m generic_two_memory_scaling_ultracold_no_ancilla.fit_controls
```

