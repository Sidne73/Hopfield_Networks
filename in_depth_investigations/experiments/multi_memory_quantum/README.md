# Simultaneous multi-memory quantum experiment

This directory contains an exact open-system simulation of two quantum cat memories stored by one four-qubit Hamiltonian. It is intentionally not a collection of target-specific state-preparation models.

Run the full experiment from this directory with:

```powershell
python run_experiments.py
```

Run its tests with:

```powershell
python -m pytest -q test_multi_memory_quantum.py
```

The full derivation and interpretation are in [EXPERIMENT_LOG.md](EXPERIMENT_LOG.md). Generated figures are in `figures/`, while CSV trajectories and `summary.json` are in `data/`.
