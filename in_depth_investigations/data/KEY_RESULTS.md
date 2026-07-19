# Consolidated numerical results

This table is an index, not a substitute for the didactic experiment logs.
Every value below is linked to a machine-readable source in the corresponding
experiment directory.

## Common two-memory model at $t\gamma=8$

| Metric | No phase noise, no feedback | No phase noise + feedback | Phase noise, no feedback | Phase noise + feedback |
|---|---:|---:|---:|---:|
| Mean retention fidelity | 0.992319 | 0.993530 | 0.590832 | 0.761838 |
| Mean recall fidelity | 0.847232 | 0.848153 | 0.546160 | 0.680707 |
| Retention leakage | 0.001006 | 0.000558 | 0.121810 | 0.027490 |
| Recall leakage | 0.001006 | 0.000558 | 0.121810 | 0.027490 |

The clean controller backaction is $+0.001211$ for retention and $+0.000921$
for recall. The noisy gains are $+0.171007$ and $+0.134546$. Controlled
endpoints are post-correction boundary samples.

The tested inter-memory coherence at $t\gamma=8$ is $0.021182$ both with and
without parity feedback; the no-phase-noise reference is $0.98550$.

Source: `experiments/multi_memory_quantum/data/summary.json` and
`experiments/multi_memory_quantum/data/control_backaction_ablation_summary.json`.

## Four-cat $[[4,2,2]]$ channel

| Metric | No recovery | Fixed-$Z_1$ parity | Optimal system-only | External-record oracle |
|---|---:|---:|---:|---:|
| $F_e$ at $\tau\gamma=0.25$ | 0.888519 | 0.915190 | 0.915190 | 1.000000 |
| $F_{\rm avg}$ at $\tau\gamma=0.25$ | 0.889478 | 0.932152 | 0.932152 | 1.000000 |
| $F_e$ at $t\gamma=8$ | 0.141178 | 0.266120 | 0.266120 | 1.000000 |
| $F_{\rm avg}$ at $t\gamma=8$ | 0.212989 | 0.412896 | 0.412896 | 1.000000 |

The parity recovery saturates an analytic state-independent system-only upper
bound for equal independent dephasing. At fixed total time $t\gamma=8$, its
entanglement fidelity changes by only $7.2\times10^{-15}$ when the number of
ideal cycles is swept from 1 to 128.

Source: `experiments/optimal_system_recovery/data/summary.json`.

## Exact classical population embedding

| Hamming radius | Exact-attractor recall | Decoded-label success |
|---:|---:|---:|
| 0 | 0.818545 | 0.880307 |
| 1 | 0.551792 | 0.606186 |
| 2 | 0.340069 | 0.383279 |

The quantum population channel at $\Omega=0$ matches classical Glauber
dynamics to $4.44\times10^{-16}$. The declared six-point static-field scan
selects $\Omega=0$.

Source: `experiments/classical_quantum_comparison/data/summary.json` and
`experiments/classical_quantum_comparison/RESULTS_SUMMARY.md`.

## Phenomenological hardware stress point

At effective parity fidelity $0.90$ and post-measurement latency
$0.50\,\mu\mathrm{s}$, the five-transmon sensitivity model gives label gain
$+0.2629$ and inter-memory-coherence gain $-0.0485$. The full displayed grid
has label break-even but no joint coherence break-even. These are model outputs,
not a device prediction.

Source: `experimental_feasibility/data/break_even_grid.csv` and
`experimental_feasibility/HARDWARE_ROADMAP.md`.
