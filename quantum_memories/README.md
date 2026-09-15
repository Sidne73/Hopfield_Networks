# Quantum memories: superposition retrieval

Independent experiment for the coherent target

$$ |\psi(r,\phi)\rangle = \frac{|c_1\rangle+r e^{i\phi}|c_2\rangle}{\sqrt{1+r^2}}. $$

Run from the repository root:

```powershell
$env:OPENBLAS_NUM_THREADS='1'
$env:OMP_NUM_THREADS='1'
python -m quantum_memories.validation
python -m quantum_memories.run_study
```

Read [REPORT.md](REPORT.md) after the run. Figures and numeric data are in `figures/` and `results/`. To replay saved controls, use `python -m quantum_memories.run_study --reuse-controls`.

Both requested interpretations of no dephasing are tested: an X-only thermal bath, and the manuscript's XYZ thermal bath without any additional dephasing term. Temperature is the only control; K stays fixed. Each N/bath uses one common schedule across all amplitudes and phases. Clean and initially X-corrupted cues separate retention from retrieval. An optimized constant-temperature comparator tests whether time dependence itself helps.

`model.py` retains logical coherences through an exact invariant operator sector. `validation.py` compares it against an independently built physical-basis Lindblad generator. No code outside this folder is imported or modified. The physical convention follows the manuscript; the physical-basis validation construction is adapted conceptually from the existing `multi_memory_quantum.py` and `audit_model.py` experiments.
