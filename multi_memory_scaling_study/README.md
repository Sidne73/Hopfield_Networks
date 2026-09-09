# Multi-memory scaling study

This isolated folder generalizes the exact two-memory no-ancilla population model to arbitrary stored-memory count using first-pattern gauge fixing and permutation classes of site signatures.

Read [MEMORY_COUNT_SCALING_REPORT.md](MEMORY_COUNT_SCALING_REPORT.md) for the derivation, numerical experiment, results, interpretation, and limitations.

Main entry points:

```powershell
python -m pytest -q multi_memory_scaling_study\test_model.py
python -m multi_memory_scaling_study.run_study
```

