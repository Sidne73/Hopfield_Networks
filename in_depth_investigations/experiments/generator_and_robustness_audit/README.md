# Generator and robustness audit

This directory is an independent peer-review audit of the four-qubit,
two-memory model. It imports the original implementation read-only and writes
all new results locally.

Run the audit with:

```powershell
python run_audit.py
```

Run its regression and physicality tests with:

```powershell
python -m pytest -q
```

The derivation and interpretation are in [AUDIT_LOG.md](AUDIT_LOG.md). The
point-by-point manuscript language is in [RESPONSE_DRAFT.md](RESPONSE_DRAFT.md).
The machine-readable generator, raw tables, and environment record are under
`data/`; the four generated figures are under `figures/`.

## File map

- `audit_model.py`: sector-resolved generators, channel utilities, and logical recovery.
- `run_audit.py`: reproducible experiments and figures.
- `test_generator_robustness_audit.py`: 11 analytic, CPTP, stationarity, and regression tests.
- `data/summary.json`: complete numerical summary.
- `data/machine_readable_model.json`: conventions and archive manifest.
- `data/hamiltonian_lambda1.npy`: exact $16\times16$ Hamiltonian.
- `data/retrieval_liouvillian_lambda1.npz`: exact sparse $256\times256$ retrieval generator.
- `data/davies_jump_operators_lambda1.npz`: all 28 weighted jump matrices.
