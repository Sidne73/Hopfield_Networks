# Balanced two-memory study with unbounded temperature

This isolated rerun uses only balanced pattern separation, $d_{\mathrm{eff}}=N/2$, and no temperature upper bound. Temperature is parameterized by a positive softplus coordinate; $K$ remains bounded.

- `BALANCED_UNBOUNDED_REPORT.md`: physical construction and simulation results.
- `ANALYTIC_CONTROL_REPORT.md`: shape-preserving piecewise-cubic controls and dynamic validation.
- `results/metrics.csv`: every balanced memory/cue/protocol fidelity case.
- `results/control_schedules.csv`: optimized seven-knot schedules.
- `results/analytic_piecewise_coefficients.csv`: cubic formula coefficients for every interval.
- `figures/`: high-resolution PNG and vector PDF figures.

Reproduce from the repository root:

```powershell
python -m generic_two_memory_balanced_unbounded_temperature.run_study
python -m generic_two_memory_balanced_unbounded_temperature.fit_controls
```

