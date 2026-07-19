# Figure provenance manifest

| Figure | Generator | Machine-readable data | Used in paper |
|---|---|---|:---:|
| `theory/task-hierarchy.png` | `theory/task_hierarchy.py` | Conceptual schematic | Yes |
| `multi_memory_quantum/figures/two-memory-retention.png` | `multi_memory_quantum/run_experiments.py` | `multi_memory_quantum/data/trajectory_retention_*.csv` | Yes |
| `multi_memory_quantum/figures/two-memory-recall.png` | `multi_memory_quantum/run_experiments.py` | `multi_memory_quantum/data/trajectory_recall_*.csv` | Yes |
| `multi_memory_quantum/figures/four-way-control-ablation.png` | `multi_memory_quantum/run_control_ablation.py` | `multi_memory_quantum/data/control_backaction_ablation.csv` | Yes |
| `multi_memory_quantum/figures/inter-memory-coherence.png` | `multi_memory_quantum/run_experiments.py` | `multi_memory_quantum/data/logical_coherence.csv` | Yes |
| `multi_memory_quantum/figures/bath-induced-label-mixing.png` | `multi_memory_quantum/run_experiments.py` | `multi_memory_quantum/data/bath_induced_label_mixing.csv` | Log |
| `control_compatibility/figures/memory-compatibility-fidelities.png` | `control_compatibility/run_experiment.py` | `control_compatibility/data/compatibility_trajectories.csv` | Yes |
| `control_compatibility/figures/pairwise-coherence-matrix.png` | `control_compatibility/run_experiment.py` | `control_compatibility/data/compatibility_trajectories.csv` | Log |
| `control_compatibility/figures/syndrome-resolution-sweep.png` | `control_compatibility/run_resolution_sweep.py` | `control_compatibility/data/syndrome_resolution_sweep.csv` | Yes |
| `optimal_system_recovery/figures/recovery-performance.png` | `optimal_system_recovery/run_experiment.py` | `optimal_system_recovery/data/metrics_over_time.csv` | Yes |
| `optimal_system_recovery/figures/kl-residual-heatmap.png` | `optimal_system_recovery/run_experiment.py` | `optimal_system_recovery/data/kl_residual_by_product.csv` | Log |
| `optimal_system_recovery/figures/cadence-invariance.png` | `optimal_system_recovery/run_experiment.py` | `optimal_system_recovery/data/cadence_sweep.csv` | Yes |
| `classical_quantum_comparison/figures/matched-recall-by-radius.png` | `classical_quantum_comparison/run_experiment.py` | `classical_quantum_comparison/data/recall_by_radius.csv` | Yes |
| `classical_quantum_comparison/figures/transverse-control-scan.png` | `classical_quantum_comparison/run_experiment.py` | `classical_quantum_comparison/data/transverse_control_scan.csv` | Yes |
| `experimental_feasibility/figures/break_even_map.png` | `experimental_feasibility/break_even_model.py` | `experimental_feasibility/data/break_even_grid.csv` | Yes |

All paths in this table are relative to `in_depth_investigations/`.
