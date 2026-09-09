# Exact multi-memory scaling without ancillas

## Executive summary

This study answers two separate questions:

1. Can the exact two-memory gauge/permutation reduction be extended to an arbitrary number $p$ of stored memories?
2. What happens in a first controlled memory-load experiment when the earlier no-ancilla control is applied without retraining as $p$ increases?

The answer to the first question is **yes, exactly**, but the computational advantage shrinks rapidly for generic random codebooks. Gauge the first pattern to all $+1$. Each physical site is then labeled by the $(p-1)$ signs it carries in the remaining patterns. Sites with the same signature are permutation-equivalent. If $C$ different signatures occur with occupancies $n_1,\ldots,n_C$, the exact population model with a global cat stabilizer has

$$
D_{\mathrm{lump}}=2^C\prod_{c=1}^{C}n_c
$$

macrostates, instead of $2^N$. The two-memory result is the special case $C=2$, giving $D_{\mathrm{lump}}=4n_1n_2$. For random codebooks, however, $C$ approaches $N$ after only a modest number of memories and the reduction becomes the full Hilbert space. For example, at $N=12$, 85% of the sampled $p=6$ codebooks already had no compression; at $N=24$, the median reduction became the full $2^{24}$ space at $p=7$.

There is no general even-$p$ analogue that restores the two-block reduction. Even $p$ permits some pairs of signature vectors to be orthogonal; odd $p$ does not. This sparsifies selected couplings but does not merge signature classes or remove their relative orientations. The $p=2$ system is exceptional because its only two projective signature vectors are mutually orthogonal, so the Hamiltonian separates into two ferromagnetic blocks.

The first dynamical experiment used $N=10$, $p=2,\ldots,6$, 12 nested random codebooks with minimum projective distance three, independent local errors $q=0.10,0.20$, and no ancillas. It froze the earlier $N=10$, two-memory no-ancilla control at $T=0.15$ and the mean optimized $K=3.334251$, for $t_f=16/\Gamma$. Therefore it is a **transfer diagnostic**, not a new optimum for $p>2$.

The mean final target fidelity fell from $0.9346$ to $0.1914$ for $q=0.10$ and from $0.8113$ to $0.1370$ for $q=0.20$ as $p$ rose from two to six. The physical cause is visible directly in the Hebbian landscape: the fraction of stored memories that remained strict one-spin local minima fell from $1.000$ to $0.264$, and the mean minimum one-spin energy gap changed from $+2.333$ to $-0.289$. Thus the observed loss is not merely an optimizer mismatch. Hebbian cross-talk has already destabilized many nominal memories at the large finite load $p/N=0.6$.

## 1. Scope and conventions

There are $N$ data qubits and $p$ stored bipolar patterns

$$
\boldsymbol\xi^\mu=(\xi_1^\mu,\ldots,\xi_N^\mu),
\qquad \xi_i^\mu\in\{-1,+1\},
\qquad \mu=0,\ldots,p-1.
$$

As in the preceding study, a quantum memory is a cat state, so $\boldsymbol\xi^\mu$ and $-\boldsymbol\xi^\mu$ denote the same stored memory. Codebooks therefore contain no duplicate or complementary pair.

The experiment intentionally omits ancillas. The Hamiltonian retains the Hebbian Ising term and the global-$X$ cat stabilizer,

$$
H(t)=H_Z-K(t)X_1X_2\cdots X_N,
$$

with

$$
W_{ij}=\frac{1}{N}\sum_{\mu=0}^{p-1}\xi_i^\mu\xi_j^\mu,
\qquad W_{ii}=0,
$$

and

$$
H_Z=-J_0\sum_{i<j}W_{ij}Z_iZ_j.
$$

The numerical study uses $J_0=2$ and $\Gamma=1$. This is the same normalization as the two-memory scaling model.

## 2. First-pattern gauge and projective site signatures

Define gauged spins and gauged patterns by

$$
Y_i=\xi_i^0 Z_i,
\qquad
\eta_i^\mu=\xi_i^\mu\xi_i^0.
$$

Then $\eta_i^0=+1$ at every site. This is a local unitary gauge transformation and does not change the spectrum or retrieval physics. The information distinguishing site $i$ is now

$$
\mathbf s_i=(\eta_i^1,\ldots,\eta_i^{p-1})\in\{-1,+1\}^{p-1}.
$$

Equivalently, the full pattern vector at a site is

$$
\mathbf v_i=(1,\mathbf s_i)\in\{-1,+1\}^p.
$$

Before gauge fixing, $\mathbf v$ and $-\mathbf v$ are related by a local spin gauge. Choosing the first component to be $+1$ selects one representative of each projective pair. This is the origin of the bound

$$
C\leq \min(N,2^{p-1})
$$

on the number of occupied site classes.

All sites with the same $\mathbf s_i$ have identical couplings to every other signature class and are interchangeable under the Hamiltonian and a uniform local Pauli bath. This is the multi-memory analogue of the two-memory agreement/disagreement split.

Several codebook transformations only relabel this construction:

- changing the sign of any stored pattern reflects one signature coordinate;
- permuting the memories permutes coordinates after choosing a new gauge pattern;
- permuting physical sites within a signature class changes nothing.

These transformations do not identify two distinct occupied signatures inside a generic fixed codebook. A further coarsening is possible only for a specially structured codebook whose coupling rows and cue statistics have additional exact symmetries.

## 3. Hebbian energy in class variables

Let class $c$ contain $n_c$ sites and have canonical signature vector $\mathbf v_c$. Its gauged magnetization is

$$
m_c=\sum_{i\in c}y_i.
$$

The overlap with stored pattern $\mu$ is

$$
M_\mu=\sum_{c=1}^{C}v_{c\mu}m_c.
$$

Using

$$
\sum_{i<j}\xi_i^\mu\xi_j^\mu z_i z_j
=\frac12\left(M_\mu^2-N\right),
$$

the Ising energy becomes

$$
E_Z=-\frac{J_0}{2N}
\left[
\sum_{\mu=0}^{p-1}M_\mu^2-pN
\right].
$$

Therefore the energy depends on the spin configuration only through the $C$ class magnetizations. It is useful to define the class coupling Gram matrix

$$
G_{cd}=\mathbf v_c\cdot\mathbf v_d
=p-2d_H(\mathbf v_c,\mathbf v_d).
$$

For two memories the two possible canonical vectors are $(1,+1)$ and $(1,-1)$, whose dot product vanishes. This removes every cross term and gives the two independent ferromagnetic blocks found previously. For $p>2$, generic $G_{cd}$ are nonzero, so relative orientations of all occupied classes must be retained.

## 4. Exact cat-basis strong lumping

Choose one root spin in each occupied class. For class $c$, let

- $k_c\in\{0,\ldots,n_c-1\}$ count non-root spins opposite to its root;
- $\sigma_c\in\{-1,+1\}$ be the orientation of its root;
- $\pi\in\{0,1\}$ be the eigenvalue sector of $X_1\cdots X_N$, with eigenvalue $(-1)^\pi$.

Global inversion flips every $\sigma_c$ but represents the same cat pair. Fix $\sigma_1=+1$, leaving $C-1$ relative orientation bits. A macrostate is consequently

$$
(k_1,\ldots,k_C;\sigma_2,\ldots,\sigma_C;\pi).
$$

Its class magnetizations are

$$
m_c=\sigma_c(n_c-2k_c),
$$

and its full energy is

$$
E=E_Z-K(-1)^\pi.
$$

The macrostate degeneracy is

$$
g(k_1,\ldots,k_C)=\prod_{c=1}^{C}{n_c-1\choose k_c}.
$$

There are $\prod_c n_c$ syndrome-weight choices, $2^{C-1}$ relative orientations, and two parities. Hence

$$
D_{\mathrm{lump}}=2^C\prod_c n_c.
$$

The degeneracies recover the complete cat-basis Hilbert dimension exactly:

$$
\sum_{\text{macrostates}}g
=2^C\prod_c2^{n_c-1}
=2^N.
$$

No mean-field or large-$N$ approximation appears here.

### Local bath transitions

A local $X$ on a non-root site changes one $k_c$ by $\pm1$ and preserves $\pi$. A local $Y$ performs the same syndrome change and toggles $\pi$. Their multiplicities are respectively $n_c-1-k_c$ and $k_c$ for raising and lowering $k_c$.

Flipping the root of class $c$ sends

$$
k_c\longmapsto n_c-1-k_c
$$

and reverses its relative class orientation. If the reference root in class one flips, all $C-1$ stored relative orientations reverse when the global representative is restored. Every physical $Z_i$ toggles only $\pi$, giving multiplicity $N$.

For an edge $a\rightarrow b$, the implemented rate is

$$
r_{b\leftarrow a}
=m_{ba}\,\Gamma
\frac{1}{1+\exp[(E_b-E_a)/T]},
$$

where $m_{ba}$ is the exact microscopic multiplicity. These multiplicities make the reduced chain obey detailed balance with

$$
P_a^{\mathrm{eq}}\propto g_a e^{-E_a/T}.
$$

## 5. Why even numbers of memories are not generally special

The gauge construction works identically for every $p$. Increasing $p$ by one adds one signature bit and doubles the maximum number of site classes, irrespective of whether the new $p$ is even or odd.

There is one parity-dependent algebraic fact. Because

$$
\mathbf v_c\cdot\mathbf v_d=p-2h,
$$

two signature vectors can be orthogonal only when $p$ is even, with $h=p/2$. For odd $p$, every pairwise dot product is an odd nonzero integer. But for even $p>2$, only selected class pairs are orthogonal. The remaining coupling graph is generally connected, the signature classes remain distinct, and all relative orientations are still needed. Thus:

- even $p$ can produce extra zero entries in the class coupling matrix;
- it does not generically reproduce the two-memory block factorization;
- specially designed even-$p$ codebooks may exploit orthogonal substructures, but that is a code-design property rather than a universal symmetry.

The exceptional simplicity of $p=2$ comes from having exactly two projective signatures and zero coupling between them, not merely from two being even.

## 6. Structural scaling experiment

For each $N\in\{12,16,24\}$ and $p=2,\ldots,9$, 400 random codebooks were generated, giving 9,600 structural samples. The empirical occupied-class count was compared with the independent-signature occupancy estimate

$$
\mathbb E[C]
=2^{p-1}
\left[1-\left(1-2^{-(p-1)}\right)^N\right].
$$

The estimate is a useful benchmark; the actual sampler additionally rejects duplicate cat memories.

![Signature-class scaling](figures/signature_class_scaling.png)

Selected results are:

| $N$ | $p$ | mean $C$ | mean $\log_2D_{\mathrm{lump}}$ | median $D_{\mathrm{lump}}/2^N$ | fraction with $D_{\mathrm{lump}}=2^N$ |
|---:|---:|---:|---:|---:|---:|
| 12 | 2 | 2.000 | 7.034 | 0.0342 | 0.000 |
| 12 | 4 | 6.388 | 11.025 | 0.5625 | 0.035 |
| 12 | 5 | 8.592 | 11.720 | 0.8750 | 0.500 |
| 12 | 6 | 10.070 | 11.935 | 1.0000 | 0.850 |
| 16 | 3 | 3.953 | 11.317 | 0.0439 | 0.000 |
| 16 | 5 | 10.445 | 15.377 | 0.7500 | 0.218 |
| 16 | 6 | 12.797 | 15.804 | 1.0000 | 0.638 |
| 24 | 3 | 3.982 | 13.885 | 0.0010 | 0.000 |
| 24 | 5 | 12.605 | 21.993 | 0.2813 | 0.003 |
| 24 | 6 | 17.070 | 23.355 | 0.7500 | 0.228 |
| 24 | 7 | 20.192 | 23.810 | 1.0000 | 0.638 |
| 24 | 9 | 22.965 | 23.987 | 1.0000 | 0.968 |

The exact reduction is therefore highly effective when $p$ is fixed and small enough that many sites repeat each signature. It ceases to compress a generic codebook once most occupied classes are singletons. This is not a failure of the derivation: a singleton-rich random codebook has lost the physical permutation symmetry that made exact lumping useful.

For asymptotic fixed $p$, $C\leq2^{p-1}$ is fixed and $D_{\mathrm{lump}}$ is polynomial in $N$, with worst balanced scaling approximately $N^C$. For memory load $p=O(N)$, random signatures are almost all unique, $C\simeq N$, and the exact dimension returns to $2^N$.

## 7. First no-ancilla memory-count experiment

### Protocol

- Data qubits: $N=10$.
- Stored memories: nested prefixes $p=2,3,4,5,6$ of the same six-memory codebook.
- Disorder samples: 12 independently drawn codebooks.
- Code constraint: every pattern pair has projective Hamming distance at least three.
- Intended memories: every stored memory, averaged within each codebook before estimating uncertainty across codebooks.
- Inputs: independent physical $X$ errors with $q=0.10$ and $q=0.20$.
- Ancillas: none.
- Hamiltonian scale: $J_0=2$.
- Transferred fixed control: $T=0.15$, $K=3.334251$.
- Evolution time: $t_f=16/\Gamma$.
- Propagation: sparse matrix exponential of the exact reduced generator.

The input target fidelity is exactly

$$
F_{\mathrm{in}}=(1-q)^{10}+q^{10},
$$

which is $0.348678$ for $q=0.10$ and $0.107374$ for $q=0.20$.

The temperature equals every temperature knot in the previous $N=10$ no-ancilla optimum. The fixed $K$ is the mean of its seven optimized knots. Freezing it removes time-dependent-control and reoptimization effects from this first memory-load diagnostic. It must not be interpreted as the best achievable $p>2$ control.

![Memory-count dynamics](figures/memory_count_dynamics.png)

### Retrieval results

Values are means over 12 codebooks after first averaging over their stored memories. Reported uncertainties in the CSV are standard errors across codebooks.

| $p$ | mean exact dimension | final $F$, $q=.10$ | gain, $q=.10$ | final $F$, $q=.20$ | gain, $q=.20$ | stored manifold, $q=.20$ |
|---:|---:|---:|---:|---:|---:|---:|
| 2 | 93 | 0.9346 | +0.5859 | 0.8113 | +0.7039 | 1.0000 |
| 3 | 397 | 0.7774 | +0.4287 | 0.6091 | +0.5017 | 0.9066 |
| 4 | 795 | 0.5073 | +0.1586 | 0.3670 | +0.2596 | 0.6814 |
| 5 | 1003 | 0.3002 | -0.0484 | 0.2162 | +0.1088 | 0.5540 |
| 6 | 1024 | 0.1914 | -0.1573 | 0.1370 | +0.0296 | 0.4275 |

At $p=5$ and $p=6$, the protocol damages the cleaner $q=0.10$ cues on average: their final target fidelities are below their input fidelities. The same dynamics still gives a small positive gain to $q=0.20$ cues. A low-temperature relaxation can therefore repair a strongly corrupted cue while pulling a cleaner cue away from a nominal memory that is no longer a stable energy minimum.

The stored-memory-manifold probability drops to $0.4275$ at $p=6$, so most lost target population is not simply transferred to another declared memory. It enters cross-talk or spurious configurations. The mean best-competitor fidelity is only $0.1833$ for $p=6$, $q=0.20$.

### Landscape stability

For each memory and site, the exact energy cost $\Delta_iE$ of a local $X_i$ error was computed. Since $X_i$ preserves global cat parity, $K$ cancels from this diagnostic.

| $p$ | mean minimum $\Delta_iE$ | stable-site fraction | fraction of memories that are strict one-spin minima |
|---:|---:|---:|---:|
| 2 | +2.333 | 1.000 | 1.000 |
| 3 | +1.289 | 0.997 | 0.972 |
| 4 | +0.667 | 0.952 | 0.625 |
| 5 | +0.107 | 0.953 | 0.583 |
| 6 | -0.289 | 0.894 | 0.264 |

The mean single-site stability can look deceptively good: 89.4% of sites are still locally stable at $p=6$. Retrieval only needs one downhill escape direction to lose a strict local minimum, so the minimum-gap distribution is the more relevant statistic. Cross-talk first appears in the extreme tail and then opens deterministic downhill channels.

This finite system reaches $p/N=0.6$, far above the low-load regime of the random classical Hopfield model. The loss of local stability is therefore physically expected. The experiment does not estimate a thermodynamic capacity; it demonstrates that memory number and qubit number must be scaled together and that maximizing target fidelity cannot rescue a pattern that the chosen Hebbian Hamiltonian no longer stores as a basin.

## 8. Numerical validation

Eight automated tests pass:

1. first-pattern gauge covariance of the Hebbian matrix;
2. signature-class count bounds;
3. recovery of the full $2^N$ Hilbert dimension from macrostate degeneracies;
4. equality of the $p=2$ dimension, energy spectrum, and generator spectrum with the previous exact model;
5. entrywise strong-lumpability comparison with every microscopic cat-basis generator column for a $p=3$, $N=5$ parent system;
6. agreement with the direct pairwise Hebbian energy for random spin configurations;
7. stochasticity and degeneracy-weighted detailed balance;
8. exact cue normalization and analytic initial fidelity.

Across all 480 propagated cue/memory cases, the largest normalization error was $2.78\times10^{-14}$ and the minimum population was $1.36\times10^{-56}$, so no negative-population correction was required.

## 9. Limitations

- The dynamical sweep is a fixed-control transfer test, not an optimal-control study for each $p$.
- There are only 12 dynamical codebooks at $N=10$. Standard errors quantify this sampled disorder but do not establish asymptotic scaling.
- Codebooks were conditioned to minimum projective distance three. Unconditioned random codebooks would mix memory-load effects with trivially close targets.
- The Hebbian prescription is unchanged as $p$ grows. It therefore includes the physically meaningful growth of cross-talk, but also changes the total interaction statistics.
- The bath is the same instantaneous Glauber/Davies population model used previously. Coherences outside the common cat-energy basis and non-Markovian effects are not represented.
- Exact signature lumping is practical only while repeated site classes remain. It cannot by itself reach the extensive-capacity regime $p=\alpha N$ for generic codebooks.

## 10. Recommended next numerical experiment

The next controlled experiment should separate **control failure** from **storage failure**.

1. Use $N=12$ and $p=2,3,4$. The structural data show that $p=4$ is already costly but usually still compressed; $p\geq5$ frequently approaches the full dimension.
2. Draw at least 20 training and 20 held-out codebooks at a fixed minimum relative projective distance, and retain every intended memory in the robust objective.
3. Train a separate no-ancilla $T(t),K(t)$ schedule for each $p$ on both independent-$q$ and exact-radius cues. Compare it with the transferred $p=2$ schedule.
4. Report target fidelity, best competitor, total stored-memory manifold, spurious probability, minimum one-flip gap, and the fraction of patterns that are genuine local minima before optimization.
5. Split results by storage status. Optimization should be judged on stable memories; unstable memories should be reported separately because no cooling schedule can turn a downhill target into a basin without changing the Hamiltonian.
6. In a secondary comparison, test a coupling/temperature normalization that holds a chosen energy statistic fixed as $p$ grows. This distinguishes raw cross-talk physics from a trivial total-energy rescaling, but it should not replace the standard $1/N$ Hebbian model.

For larger $N$ with fixed small $p$, the exact signature model remains useful. For $p=\alpha N$, the next method should be kinetic Monte Carlo, tensor-network/cluster approximations for structured codebooks, or a controlled mean-field description. A promising code-design direction is to deliberately restrict and balance the occupied signature classes, preserving permutation symmetry while increasing $p$; that is more mathematically justified than assuming an even number of memories will restore the two-memory reduction.

## 11. Reproducibility and files

- `model.py`: arbitrary codebooks, first-pattern gauge, exact signature classes, strong-lumped generator, cues, propagation, and stability gaps.
- `test_model.py`: eight exactness and physicality tests.
- `run_study.py`: structural Monte Carlo, first dynamical sweep, CSV aggregation, and figures.
- `results/structural_samples.csv`: all 9,600 structural samples.
- `results/structural_summary.csv`: aggregated class and dimension scaling.
- `results/dynamical_samples.csv`: all cue/memory-level dynamical results.
- `results/dynamical_summary.csv`: codebook-level means and standard errors.
- `results/metadata.json`: protocol and numerical audit.

From the repository root, with the project scientific dependencies on `PYTHONPATH`, run:

```powershell
python -m pytest -q multi_memory_scaling_study\test_model.py
python -m multi_memory_scaling_study.run_study
```

## References

1. J. J. Hopfield, "Neural networks and physical systems with emergent collective computational abilities," *Proceedings of the National Academy of Sciences* **79**, 2554-2558 (1982).
2. D. J. Amit, H. Gutfreund, and H. Sompolinsky, "Storing infinite numbers of patterns in a spin-glass model of neural networks," *Physical Review Letters* **55**, 1530-1533 (1985).
3. R. J. Glauber, "Time-dependent statistics of the Ising model," *Journal of Mathematical Physics* **4**, 294-307 (1963).
