# Pattern-generated two-memory scaling with optimal control

## Executive summary

This study generalizes the four-data-qubit simple-ancilla model to arbitrary even $N$ and two arbitrary bipolar patterns. It uses the two physically meaningful cue ensembles that were absent from the global-random-state study: a uniform shell of exactly $r$ bit flips and independent local bit flips with probability $q$. One bounded control schedule is optimized jointly for both memories, both cue families, and both tested memory separations at each $N$ and ancilla model.

The full sweep contains 20 robust optimizations and 2080 validated protocol/cue cases for $N\in\{4,6,8,10,12\}$. All fixed optimization budgets completed: yes. Total optimization and validation time was 348.5 seconds.

At $q=0.20$ and balanced memory separation, the largest $N=4$ to $N=12$ optimized-fidelity change was +0.3809 for Protected maximally mixed tag. This is an observed finite-size trend, not an asymptotic theorem.

![Independent local-noise scaling](figures/independent_q_scaling.png)

![Retrieval gain scaling](figures/retrieval_gain_scaling.png)

## 1. Generic two-pattern construction

Let the two stored bipolar patterns be $\boldsymbol\xi^0,\boldsymbol\xi^1\in\{-1,+1\}^N$. The code accepts the patterns as data; no Pauli term or target index is specific to a particular bit string. The Hebbian matrix is

$$
J_{ij}=\frac{J_0}{N}\left(\xi_i^0\xi_j^0+\xi_i^1\xi_j^1\right),\qquad J_{ii}=0,
$$

and the diagonal memory Hamiltonian is

$$
H_Z=-\sum_{i<j}J_{ij}Z_iZ_j.
$$

Define $\tau_i=\xi_i^0\xi_i^1$. Sites with $\tau_i=+1$ form the agreement block $A$ and sites with $\tau_i=-1$ form the disagreement block $B$. Gauging the first pattern to all $+1$ gives

$$
H_Z=-\frac{J_0}{N}\left[M_A^2+M_B^2-N\right],
\qquad M_A=\sum_{i\in A}\widetilde Z_i,\quad M_B=\sum_{i\in B}\widetilde Z_i.
$$

Thus two arbitrary patterns are exactly two ferromagnetic blocks. Their four computational ground configurations are $\pm\boldsymbol\xi^0$ and $\pm\boldsymbol\xi^1$. Adding

$$
H_{\mathrm{mem}}(t)=H_Z-K(t)X_1X_2\cdots X_N
$$

selects the two even-cat memories

$$
|M_\mu\rangle=\frac{|\boldsymbol\xi^\mu\rangle+|-\boldsymbol\xi^\mu\rangle}{\sqrt2}.
$$

The original `0000`/`0011` model is recovered at $N=4$, $J_0=2$: the two blocks are $\{1,2\}$ and $\{3,4\}$, so $H_Z=-(Z_1Z_2+Z_3Z_4)$. Automated tests compare every entry of all four $N=4$ generators with the parent implementation.

### Pattern-generated tag

Choose any $i_+\in A$ and $i_-\in B$. The even-weight operator

$$
L=\xi_{i_+}^0\xi_{i_-}^0 Z_{i_+}Z_{i_-}
$$

commutes with global $X$, has eigenvalue $+1$ on $|M_0\rangle$ and $-1$ on $|M_1\rangle$, and generates the generic tag term

$$
H_{\mathrm{tag}}(t)=-g(t)LZ_{\mathrm a}.
$$

This reduces to $-gZ_1Z_3Z_5$ in the previous model.

## 2. Exact reduced open-system dynamics

Local $X$, $Y$, and $Z$ bath operators are resolved against the instantaneous commuting Hamiltonian and use the bounded detailed-balance rate

$$
w(\Delta E,T)=\frac{1}{1+e^{\Delta E/T}}.
$$

Permutation symmetry inside $A$ and $B$ closes the dynamics on the two violated-check counts $(k_A,k_B)$, global-cat parity, memory label, and optional tag bits. The degeneracy of a reduced state is

$$
\binom{|A|-1}{k_A}\binom{|B|-1}{k_B}.
$$

All microscopic jump multiplicities are retained. The reduced dimensions are $4|A||B|$ without a tag and $8|A||B|$ with a tag, instead of $2^N$ and $2^{N+1}$. This is an exact strong-lumpability reduction for the declared symmetric Hamiltonian, bath, and cue ensembles; it is not a mean-field approximation.

## 3. Primary noisy inputs

### Exact-radius cues

For memory $\mu$, all error masks of Hamming weight $r$ are averaged uniformly:

$$
\rho_{\mu,r}(0)=\binom Nr^{-1}\sum_{|E|=r}X_E|M_\mu\rangle\langle M_\mu|X_E.
$$

This resolves basin geometry directly and distinguishes guaranteed small-radius correction from ambiguous cues near another memory.

### Independent local bit flips

The second input is the physical product channel

$$
\rho_{\mu,q}(0)=\sum_Eq^{|E|}(1-q)^{N-|E|}X_E|M_\mu\rangle\langle M_\mu|X_E.
$$

Its exact initial target fidelity is

$$
F_\mu(0)=(1-q)^N+q^N.
$$

The raw fidelity therefore decreases with $N$. Associative scaling is demonstrated only if the dynamics reconstructs the intended label strongly enough that the final fidelity or retrieval gain improves.

## 4. Ancilla conventions and fair objective

The four models are:

| Model | Initial tag | Tag bath | Interpretation |
|---|---|---|---|
| No ancilla | None | None | Memory-blind associative baseline |
| Protected addressed tag | Correct label | No | Addressed retrieval; the tag supplies the intended label |
| Protected maximally mixed tag | Correct/wrong with equal weight | No | Frozen tag uncertainty |
| Bath-coupled maximally mixed tag | Correct/wrong with equal weight | Yes | Tag can be thermally repaired |

The primary objective is data-memory fidelity after tracing over the tag. Joint data-plus-correct-tag fidelity is also saved. This prevents an auxiliary tag error from being mistaken for loss of an otherwise correctly retrieved data memory.

The addressed tag is explicitly not memory blind. At complete cue erasure it performs label-conditioned preparation, whereas the no-ancilla model must infer the basin from the data.

## 5. Control protocol and sweep

The study uses $N\in\{4,6,8,10,12\}$ and two pattern distances: approximately $N/4$ (low separation) and $N/2$ (balanced separation). For each $N$ and model, one schedule is trained jointly on both separations, $q\in\{0.10,0.20\}$, and exact-radius cues at approximately 25% and 40% of the effective inter-memory distance. Label-exchange symmetry makes the memory-0 and memory-1 training objectives exactly equal, so one representative is evaluated during optimization; validation explicitly propagates both memories.

There are 7 linearly interpolated knots over $t_f=16/\Gamma$, with $T\in[0.15,1.50]$, $K\in[0.25,4.00]$, and $g\in[0.25,4.00]$. The objective weights are 55% terminal fidelity, 35% last-quarter mean fidelity, and 10% whole-trajectory mean fidelity, with the same normalized slope and curvature penalties as the preceding control study.

The baseline is constant $T=0.5$, $K=1$, and $g=1$. Fixed-budget projected Adam uses an analytic discrete adjoint on a 480-step positivity-preserving Euler grid and retains the best bounded iterate or the baseline, whichever scores higher. Every reported trajectory is independently recomputed with DOP853.

## 6. Results

### Independent flips at $q=0.20$, balanced separation

| $N$ | Model | Noise | Initial $F$ | Constant final | Optimized final | Retrieval gain | Control gain |
|---:|---|---:|---:|---:|---:|---:|---:|
| 4 | No ancilla | 0.20 | 0.4112 | 0.5111 | 0.6799 | +0.2687 | +0.1688 |
| 4 | Protected addressed tag | 0.20 | 0.4112 | 0.9300 | 1.0000 | +0.5888 | +0.0700 |
| 4 | Protected maximally mixed tag | 0.20 | 0.4112 | 0.4735 | 0.4998 | +0.0886 | +0.0262 |
| 4 | Bath-coupled maximally mixed tag | 0.20 | 0.4112 | 0.5385 | 0.6733 | +0.2621 | +0.1348 |
| 6 | No ancilla | 0.20 | 0.2622 | 0.6036 | 0.6800 | +0.4178 | +0.0764 |
| 6 | Protected addressed tag | 0.20 | 0.2622 | 0.9276 | 1.0000 | +0.7378 | +0.0724 |
| 6 | Protected maximally mixed tag | 0.20 | 0.2622 | 0.4817 | 0.7080 | +0.4458 | +0.2263 |
| 6 | Bath-coupled maximally mixed tag | 0.20 | 0.2622 | 0.6115 | 0.6887 | +0.4265 | +0.0772 |
| 8 | No ancilla | 0.20 | 0.1678 | 0.7054 | 0.8125 | +0.6447 | +0.1071 |
| 8 | Protected addressed tag | 0.20 | 0.1678 | 0.8765 | 0.9679 | +0.8001 | +0.0914 |
| 8 | Protected maximally mixed tag | 0.20 | 0.1678 | 0.5538 | 0.8088 | +0.6410 | +0.2549 |
| 8 | Bath-coupled maximally mixed tag | 0.20 | 0.1678 | 0.6921 | 0.8112 | +0.6434 | +0.1191 |
| 10 | No ancilla | 0.20 | 0.1074 | 0.7573 | 0.8136 | +0.7062 | +0.0563 |
| 10 | Protected addressed tag | 0.20 | 0.1074 | 0.8487 | 0.9386 | +0.8312 | +0.0899 |
| 10 | Protected maximally mixed tag | 0.20 | 0.1074 | 0.6441 | 0.8314 | +0.7241 | +0.1873 |
| 10 | Bath-coupled maximally mixed tag | 0.20 | 0.1074 | 0.7413 | 0.8155 | +0.7081 | +0.0742 |
| 12 | No ancilla | 0.20 | 0.0687 | 0.8007 | 0.8863 | +0.8175 | +0.0856 |
| 12 | Protected addressed tag | 0.20 | 0.0687 | 0.8518 | 0.8986 | +0.8299 | +0.0468 |
| 12 | Protected maximally mixed tag | 0.20 | 0.0687 | 0.7184 | 0.8807 | +0.8120 | +0.1623 |
| 12 | Bath-coupled maximally mixed tag | 0.20 | 0.0687 | 0.7868 | 0.8826 | +0.8139 | +0.0958 |

### Exact-radius cues near $r/d_{\mathrm{eff}}=0.40$, balanced separation

| $N$ | Model | Noise | Initial $F$ | Constant final | Optimized final | Retrieval gain | Control gain |
|---:|---|---:|---:|---:|---:|---:|---:|
| 4 | No ancilla | 1 | 0.0000 | 0.4735 | 0.5000 | +0.5000 | +0.0265 |
| 4 | Protected addressed tag | 1 | 0.0000 | 0.9300 | 1.0000 | +1.0000 | +0.0700 |
| 4 | Protected maximally mixed tag | 1 | 0.0000 | 0.4735 | 0.4996 | +0.4996 | +0.0261 |
| 4 | Bath-coupled maximally mixed tag | 1 | 0.0000 | 0.4735 | 0.5000 | +0.5000 | +0.0265 |
| 6 | No ancilla | 1 | 0.0000 | 0.6181 | 0.6667 | +0.6667 | +0.0485 |
| 6 | Protected addressed tag | 1 | 0.0000 | 0.9296 | 1.0000 | +1.0000 | +0.0704 |
| 6 | Protected maximally mixed tag | 1 | 0.0000 | 0.4823 | 0.7494 | +0.7494 | +0.2671 |
| 6 | Bath-coupled maximally mixed tag | 1 | 0.0000 | 0.6224 | 0.6920 | +0.6920 | +0.0696 |
| 8 | No ancilla | 2 | 0.0000 | 0.6345 | 0.7835 | +0.7835 | +0.1490 |
| 8 | Protected addressed tag | 2 | 0.0000 | 0.8527 | 0.9608 | +0.9608 | +0.1081 |
| 8 | Protected maximally mixed tag | 2 | 0.0000 | 0.5191 | 0.7737 | +0.7737 | +0.2547 |
| 8 | Bath-coupled maximally mixed tag | 2 | 0.0000 | 0.6153 | 0.7810 | +0.7810 | +0.1658 |
| 10 | No ancilla | 2 | 0.0000 | 0.7907 | 0.8666 | +0.8666 | +0.0760 |
| 10 | Protected addressed tag | 2 | 0.0000 | 0.8773 | 0.9647 | +0.9647 | +0.0874 |
| 10 | Protected maximally mixed tag | 2 | 0.0000 | 0.6565 | 0.9016 | +0.9016 | +0.2451 |
| 10 | Bath-coupled maximally mixed tag | 2 | 0.0000 | 0.7639 | 0.8702 | +0.8702 | +0.1063 |
| 12 | No ancilla | 2 | 0.0000 | 0.8955 | 0.9948 | +0.9948 | +0.0993 |
| 12 | Protected addressed tag | 2 | 0.0000 | 0.9278 | 0.9981 | +0.9981 | +0.0704 |
| 12 | Protected maximally mixed tag | 2 | 0.0000 | 0.7912 | 0.9922 | +0.9922 | +0.2010 |
| 12 | Bath-coupled maximally mixed tag | 2 | 0.0000 | 0.8747 | 0.9909 | +0.9909 | +0.1162 |

### Observed scaling trends

- In the memory-blind no-ancilla model at $q=0.20$ and balanced separation, optimized final fidelity rises from 0.6799 at $N=4$ to 0.8863 at $N=12$, even though the raw cue fidelity falls from 0.4112 to 0.0687.
- The protected maximally mixed tag shows the largest increase, 0.4998 to 0.8807, because increasing block barriers let the optimizer suppress the initially wrong protected tag by driving $g$ to its lower bound rather than allowing that frozen tag to select the wrong data label.
- The bath-coupled mixed tag reaches 0.8826 at $N=12$, essentially the same scale as the no-ancilla result. In this two-pattern benchmark the repairable tag changes the route and control schedule but does not create a clear large-$N$ fidelity advantage.
- The correctly addressed tag starts at unit final fidelity for $N=4$ but falls to 0.8986 for balanced $N=12$. The label is supplied correctly, yet the number of local parity-changing channels grows with $N$; label selection does not by itself protect the global cat coherence and all excited stabilizer sectors.
- Separation matters differently with and without an address. At $N=12$ and $q=0.20$, the no-ancilla result is 0.7785 for low separation versus 0.8863 for balanced separation, while the correct tag lifts the low-separation case to 0.9995 by explicitly resolving the fragile small label block.
- For the balanced exact-radius cue selected in the table, the no-ancilla fidelity reaches 0.9948 at $N=12$. This is the clearest direct basin-retrieval result: the input has zero exact target fidelity, while collective relaxation reconstructs the intended cat with near-unit probability.

![Exact-radius scaling](figures/exact_radius_scaling.png)

![N=12 output decomposition](figures/n12_output_decomposition.png)

![N=12 optimized controls](figures/n12_control_schedules.png)

All realization-level values, both memories, both protocols, and every tested noise strength are retained in `results/metrics.csv`; the tables above average only the two symmetric intended memories.

## 7. Why global random-matrix noise behaves differently

For a square complex Ginibre/Wishart state in dimension $d=2^N$, the target population obeys

$$
\mathbb E[p_M]=\frac1d,\qquad
\operatorname{SD}(p_M)=\sqrt{\frac{d-1}{d^2(d^2+1)}}\sim d^{-3/2}.
$$

Thus random realizations become less distinguishable as $N$ grows, but the intended memory information also vanishes. This concentration is real and is plotted below, but it is not evidence of improved associative recall.

![Wishart concentration](figures/wishart_concentration.png)

## 8. Physical interpretation

1. **Pattern generality.** For exactly two Hebbian patterns, arbitrary bit strings are gauge/permutation equivalent once their mutual distance is fixed. Testing different strings at the same distance would reproduce the same reduced dynamics; varying separation is the nonredundant codebook test in this symmetric model.
2. **Why size can help.** If both blocks contain $O(N)$ spins and $q<1/2$, their noisy magnetizations concentrate around the correct signs. The energy released by repairing a block becomes collective, while thermally crossing between memory sectors requires a growing fluctuation. The numerical sweep tests whether this statistical separation is realized within the fixed control time.
3. **Why low separation is harder.** When the disagreement block is small, few spins distinguish the memories. A single error can reverse that block at small $N$, and its barrier grows more slowly than for balanced patterns.
4. **What the tag changes.** A correct protected tag explicitly breaks memory degeneracy. A protected random tag freezes incorrect side information; a bath-coupled tag can repair that side information but also adds a noise channel. These are different physical tasks and are not merged into one claim.
5. **Retrieval versus retention.** Final fidelity alone can increase even when the dynamics never beats the input cue. The report therefore places $F(t_f)-F(0)$ beside control gain over the constant schedule.

## 9. Limitations

- The $X^{\otimes N}$ term is mathematically clean but increasingly nonlocal. A hardware study must replace it by an ancilla-mediated parity interaction, stabilizer pump, or explicit gadget and count the overhead.
- The rank-two Hebbian interaction is all-to-all inside each block. It can be represented through two collective overlap operators, but finite-connectivity hardware will break the exact permutation reduction.
- The Davies generator is assumed to follow time-dependent controls instantaneously, as in the preceding study.
- Only data-qubit $X$ cue corruption is used here. Phase noise, relaxation, coherent rotations, and controller imperfections remain separate scaling axes.
- The model stores two complement-symmetric cat memories. Scaling the memory count $p$ changes the site-class structure and is a distinct next experiment.
- Results through $N=12$ establish a finite-size trend only. They do not establish a thermodynamic retrieval threshold or quantum advantage.

## 10. Numerical checks and reproduction

High-accuracy validation conserved probability to 3.44e-15; the smallest population was 0.00e+00. The largest memory-0 versus memory-1 final-fidelity difference was 1.33e-15, and the largest discrete-adjoint versus DOP853 training-fidelity-objective difference was 3.35e-04.

Automated tests verify the exact $N=4$ parent-generator regression for all four ancilla families, Hilbert-space degeneracy counting, detailed balance of the lumped generator, cue normalization and analytic initial fidelity, and the discrete-adjoint gradient against finite differences.

- `model.py`: arbitrary pattern pairs, exact lumped generator, local cue ensembles, robust adjoint optimizer, and DOP853 validation.
- `run_scaling_study.py`: full sweep, checkpoints, figures, CSV/JSON outputs, and this report.
- `test_scaling.py`: regression, physicality, detailed-balance, cue, and gradient tests.
- `results/patterns.csv`: the reproducible arbitrary pattern pairs.
- `results/optimization_summary.csv`: convergence and runtime for every robust schedule.
- `results/metrics.csv`: all cue-, memory-, model-, size-, separation-, and protocol-level metrics.
- `results/control_schedules.csv`: optimized knot values.
- Run `python -m generic_two_memory_scaling.run_scaling_study` from the repository root.

## References

- P. Rotondo *et al.*, [Open quantum generalisation of Hopfield neural networks](https://arxiv.org/abs/1701.01727).
- B. P. Marsh *et al.*, [Enhancing Associative Memory Recall and Storage Capacity Using Confocal Cavity QED](https://doi.org/10.1103/PhysRevX.11.021048).
- A. Labay-Mora *et al.*, [Theoretical framework for quantum associative memories](https://doi.org/10.1088/2058-9565/ade184).
