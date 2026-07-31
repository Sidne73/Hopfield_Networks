# Simple ancilla model: Lindblad retrieval sweep

## Executive summary

The tag ancilla can turn label mixing into an activated process, but only a tag that is both initialized correctly and excluded from $X_5/Y_5$ bath couplings gives near-unit asymptotic target fidelity. A protected but initially noisy tag preserves its initial wrong-sector weight. A bath-coupled tag eventually restores the twofold Gibbs ambiguity, so its main benefit is a longer finite-time retrieval window rather than a new asymptotic attractor.

## Models

The untagged Hamiltonian is

$$
H_4=-J(Z_1Z_2+Z_3Z_4)-KX_1X_2X_3X_4.
$$

The tagged Hamiltonian is

$$
H_5=H_4-gZ_1Z_3Z_5.
$$

| Model | Initial random-noise endpoint | Retrieval-bath sites | Consequence |
|---|---|---|---|
| No ancilla | Maximally mixed four-qubit state | Data qubits 1--4 | Generic bath ultimately mixes the two cats |
| Fully protected ancilla | Maximally mixed data with tag fixed to the correct value | Data qubits 1--4 | Correct tag sector is invariant and has a unique target ground state |
| Protected noisy ancilla | Maximally mixed five-qubit state | Data qubits 1--4 | Initial wrong-tag population is frozen |
| Unprotected noisy ancilla | Maximally mixed five-qubit state | All five qubits | Tag flips reconnect the degenerate tagged cats |

The maximally mixed endpoint is the exact ensemble mean of a unitarily invariant normalized random positive matrix. The noisy input is $\rho_0=(1-\eta)|g\rangle\langle g|+\eta\sigma$. Linearity means only the $\eta=0$ and $\eta=1$ endpoint solutions are required; every intermediate curve is their convex combination.

## Sweep and classification

$J=1$ is fixed. The sweep uses $K/J\in(0.25, 0.5, 1.0, 2.0)$, $g/J\in(0.25, 0.5, 1.0, 2.0)$, $\beta J\in(0.5, 1.0, 2.0, 4.0)$, and 21 values of $\eta$ from 0 to 1. There are 4,368 classified parameter points.

1. **Decrease:** the global maximum is the initial fidelity and the equilibrium value is not larger.
2. **Increase:** the equilibrium fidelity is larger than the initial fidelity and there is no finite-time overshoot.
3. **Peak:** fidelity exceeds both its initial and equilibrium values at a finite time and then decays.

The phase maps use this global-maximum classification so every point belongs to one of the three requested regimes. 625 of 4,368 points have a smaller secondary wiggle and are therefore not strictly monotonic in the calculus sense; these are flagged by `strict_requested_shape=false` in the CSV rather than hidden or assigned an unrequested fourth color.

For regime 3, the characteristic decay time is the elapsed time from the peak until the excess fidelity above equilibrium falls to $1/e$ of its peak value. The output table also records the time to enter a 5% band above equilibrium.

## Regime counts

| Model | Decrease | Increase | Peak then decrease |
|---|---:|---:|---:|
| No ancilla | 154 | 16 | 166 |
| Fully protected ancilla (always right) | 525 | 736 | 83 |
| Protected ancilla (initially noisy) | 650 | 604 | 90 |
| Unprotected ancilla (initially noisy and bath-coupled) | 706 | 64 | 574 |

## Fidelity trajectories

### No ancilla

![No ancilla trajectories](figures/trajectories_no_ancilla.png)

### Fully protected ancilla (always right)

![Fully protected ancilla (always right) trajectories](figures/trajectories_fully_protected_ancilla.png)

### Protected ancilla (initially noisy)

![Protected ancilla (initially noisy) trajectories](figures/trajectories_protected_noisy_ancilla.png)

### Unprotected ancilla (initially noisy and bath-coupled)

![Unprotected ancilla (initially noisy and bath-coupled) trajectories](figures/trajectories_unprotected_noisy_ancilla.png)

### Hamiltonian-strength comparisons

![K sweep](figures/trajectories_K_sweep.png)

![g sweep](figures/trajectories_g_sweep.png)

## Phase maps

The colors identify decreasing (orange), increasing (green), and finite-time peak (blue) behavior.

![No-ancilla phase map](figures/phase_no_ancilla.png)

### Fully protected ancilla (always right)

![Fully protected ancilla (always right) K-g phase map](figures/phase_K_g_fully_protected_ancilla.png)

![Fully protected ancilla (always right) K-beta phase map](figures/phase_K_beta_fully_protected_ancilla.png)

### Protected ancilla (initially noisy)

![Protected ancilla (initially noisy) K-g phase map](figures/phase_K_g_protected_noisy_ancilla.png)

![Protected ancilla (initially noisy) K-beta phase map](figures/phase_K_beta_protected_noisy_ancilla.png)

### Unprotected ancilla (initially noisy and bath-coupled)

![Unprotected ancilla (initially noisy and bath-coupled) K-g phase map](figures/phase_K_g_unprotected_noisy_ancilla.png)

![Unprotected ancilla (initially noisy and bath-coupled) K-beta phase map](figures/phase_K_beta_unprotected_noisy_ancilla.png)

## Regime-specific metrics

### No ancilla

The largest regime-2 final fidelity is 0.499665 at $K=2.0$, $g=n/a$, $\beta=4.0$, and $\eta=1.00$.
The largest regime-3 peak is 0.972937 at $K=2.0$, $g=n/a$, $\beta=4.0$, and $\eta=0.05$.
The longest peak-to-$1/e$ decay time in the grid is 745.974/\Gamma at $K=2.0$, $g=n/a$, $\beta=4.0$, and $\eta=0.90$.

![No ancilla metrics](figures/metrics_no_ancilla.png)

### Fully protected ancilla (always right)

The largest regime-2 final fidelity is 0.999329 at $K=2.0$, $g=2.0$, $\beta=4.0$, and $\eta=0.90$.
The largest regime-3 peak is 0.975975 at $K=1.0$, $g=0.25$, $\beta=4.0$, and $\eta=0.05$.
The longest peak-to-$1/e$ decay time in the grid is 314.123/\Gamma at $K=2.0$, $g=0.25$, $\beta=4.0$, and $\eta=0.20$.

![Fully protected ancilla (always right) metrics](figures/metrics_fully_protected_ancilla.png)

### Protected ancilla (initially noisy)

The largest regime-2 final fidelity is 0.974346 at $K=2.0$, $g=2.0$, $\beta=4.0$, and $\eta=0.05$.
The largest regime-3 peak is 0.963048 at $K=1.0$, $g=0.5$, $\beta=4.0$, and $\eta=0.05$.
The longest peak-to-$1/e$ decay time in the grid is 314.168/\Gamma at $K=2.0$, $g=0.25$, $\beta=4.0$, and $\eta=0.20$.

![Protected ancilla (initially noisy) metrics](figures/metrics_protected_noisy_ancilla.png)

### Unprotected ancilla (initially noisy and bath-coupled)

The largest regime-2 final fidelity is 0.499665 at $K=2.0$, $g=2.0$, $\beta=4.0$, and $\eta=1.00$.
The largest regime-3 peak is 0.974344 at $K=2.0$, $g=2.0$, $\beta=4.0$, and $\eta=0.05$.
The longest peak-to-$1/e$ decay time in the grid is 2.22164e+06/\Gamma at $K=2.0$, $g=2.0$, $\beta=4.0$, and $\eta=0.90$.

![Unprotected ancilla (initially noisy and bath-coupled) metrics](figures/metrics_unprotected_noisy_ancilla.png)

## Interpretation

- Increasing $K$ suppresses loss of the positive-cat stabilizer and generally raises the low-temperature cat-manifold population.
- Increasing $g$ creates a larger mismatch penalty between the data label $Z_1Z_3$ and the ancilla tag $Z_5$. It delays label transfer only when the bath can flip the tag; when $Z_5$ is conserved, it instead makes each tag sector a target-selective cooling problem.
- Higher $\beta$ improves ground-space occupation but can make the decay from a transient peak extremely slow. This is why time is displayed on a symmetric-log scale and why the spectral solution, rather than a short fixed integration window, is used.
- A protected noisy tag cannot repair probability initialized in the wrong $Z_5$ sector. This is visible as an $\eta$-dependent ceiling even when the within-sector thermal fidelity is nearly one.
- An unprotected tag does not change the asymptotic factor-of-two ambiguity: a primitive detailed-balance bath assigns equal equilibrium weight to the two degenerate tagged ground states. It can nevertheless move the regime boundary and extend the useful finite-time peak.

## Numerical method and limitations

The energy-resolved Pauli Lindblad equation is reduced exactly to a population master equation in the common stabilizer eigenbasis. The reduction is exact for the target fidelity of the chosen perfect/random-mixture inputs: Pauli jumps permute joint eigenstates, so off-diagonal density-matrix elements do not feed the target population. The study uses the ensemble-mean random density matrix rather than one seed-dependent realization. It does not include the separately added phase-dephasing channel, coherent control, readout error, or non-Pauli bath couplings.

## Data and reproduction

- `results/sweep_results.csv`: every classified parameter point and metric.
- `results/representative_trajectories.csv`: plotted reference trajectories.
- `results/regime_counts.csv`: regime counts by model.
- `results/metadata.json`: grid and definition metadata.
- Run `python run_study.py` with the dependencies in `requirements.txt` to regenerate everything.
