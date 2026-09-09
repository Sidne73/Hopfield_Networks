# Confusion matrix and leakage versus system size

## Construction

For the two orthogonal stored-memory labels, the final target probability is identified with the correct-label term, the probability of the other stored memory is the wrong-label term, and the missing memory-manifold population is leakage:

$$
Q_{\mu|\mu}=F_{\mathrm{target}},\qquad Q_{\nu\ne\mu|\mu}=F_{\mathrm{competing}},\qquad Q_{\perp|\mu}=1-P_{\mathcal M}.
$$

Because there are two memories, there is only one wrong-label contribution. Hence

$$
Q_{\mu|\mu}+Q_{\nu\ne\mu|\mu}+Q_{\perp|\mu}=1.
$$

The source is the current poster dataset, `generic_two_memory_balanced_unbounded_temperature/results/poster_summary.csv`. It contains only balanced memory pairs with $d_{\mathrm{eff}}=N/2$. Temperature is constrained to be positive but has no imposed upper bound, while the cat-parity coupling remains bounded. Values are averaged over the two exactly symmetric input labels $\mu=0,1$.

## What the baseline means

The baseline final state is **not** constructed by inserting the final temperature into a Boltzmann distribution. The baseline uses constant controls $T(t)=0.5\Gamma$ and $K(t)=1.0\Gamma$ for the full interval $0\leq t\leq16/\Gamma$, starts from the same corrupted cue as the optimized protocol, and numerically integrates the open-system master equation to $t_f$. The transition rates contain the thermal factor $[1+\exp(\Delta E/T)]^{-1}$, but the reported final state is a finite-time dynamical state and is not assumed to have reached thermal equilibrium. Because the baseline temperature is constant, there is also no distinct final-temperature quench.

## Initial corrupted states

The stored label includes a pattern and its global complement. For independent bit flips with probability $q$ and inter-memory Hamming distance $d$, the initial components are

$$
Q_{\mu|\mu}(0)=(1-q)^N+q^N,
$$

$$
Q_{\nu\ne\mu|\mu}(0)=q^d(1-q)^{N-d}+q^{N-d}(1-q)^d,
$$

$$
Q_{\perp|\mu}(0)=1-Q_{\mu|\mu}(0)-Q_{\nu\ne\mu|\mu}(0).
$$

At fixed per-qubit corruption, the probability of remaining exactly in either two-state cat-memory subspace decreases rapidly with $N$. At $q=0.20$, initial correct-label probability falls from 0.4112 at $N=4$ to 0.0687 at $N=12$; balanced-separation initial leakage rises from 0.5376 to 0.9312.

![Initial components](figures/q_initial_components_vs_n_q020.png)

![Initial noise maps](figures/q_initial_components_noise_maps.png)

The next figure places the initial state, baseline final state, and optimized final state next to one another. It shows that the optimized dynamics transfers nearly all of the initially leaked population into the two-memory manifold; the remaining error is predominantly wrong-label population.

![Initial and final partitions](figures/q_partition_initial_baseline_optimized_q020.png)

## Fixed-noise decomposition

The primary figures use independent bit flips with $q=0.20$.

![Probability partition](figures/q_partition_vs_n_q020.png)

![Components and leakage](figures/q_components_vs_n_q020.png)

For balanced separation, optimized correct-label probability rises from 0.6699 at $N=4$ to 0.8907 at $N=12$, while wrong-label probability falls from 0.3301 to 0.1093.

After optimization, leakage ranges from approximately $10^{-12}$ to $10^{-8}$ over the fixed-noise size sweep. Thus almost all residual failure is label mixing inside the two-memory manifold, rather than probability escaping that manifold. Baseline leakage is much larger: it decreases from about 0.053 at $N=4$ to 0.034 at $N=12$.

## Full noise sweep

The heat maps repeat the decomposition for every simulated independent-flip probability. Leakage uses a logarithmic color scale because it is many orders of magnitude smaller than the label probabilities after optimization.

![Noise maps](figures/q_components_noise_maps.png)

## Numerical audit

Rows exported: 80. Maximum discrepancy between $Q_{\mu|\mu}+Q_{\nu\ne\mu|\mu}$ and the stored memory-manifold population: $1.110e-16$. Maximum partition-sum error: $1.110e-16$.

The analytic initial-state formula agrees with the initial target fidelities stored by the simulator to $2.220e-16$.

`results/q_components.csv` contains the initial and final components in wide form. `results/q_stage_components.csv` contains initial, baseline-final, and optimized-final probabilities in long form.
