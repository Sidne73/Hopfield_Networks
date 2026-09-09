# Confusion and leakage scaling

This analysis decomposes the final state into correct-label, wrong-label, and outside-memory-manifold probabilities for the balanced memory pairs used by the current poster. It reads `generic_two_memory_balanced_unbounded_temperature/results/poster_summary.csv`; no optimization is repeated.

Run from the repository root:

```powershell
python -m confusion_leakage_scaling.run_analysis
```

The primary fixed-noise comparison uses independent bit flips with $q=0.20$. The full simulated independent-noise grid is exported as both CSV and heat maps.
