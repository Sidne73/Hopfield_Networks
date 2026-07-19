# Experiment log: matched classical--quantum associative-memory comparison

## Main result

This experiment compares classical and quantum retrieval from deliberately
corrupted stored patterns. It does **not** use Haar-random states as the main
benchmark. Every binary cue of a six-spin system is enumerated exactly for
every stored memory and grouped by its exact Hamming corruption radius.

The main conclusion is deliberately conservative:

> For the matched model studied here, the uncontrolled quantum population
> dynamics is exactly the classical continuous-time Glauber dynamics. A static
> local transverse control field does not improve retrieval. The optimization,
> which includes zero control, selects $\Omega^\star=0$.

At $\beta=3/\gamma$, retrieval time $t_f=4/\gamma$, and local dephasing
$\kappa_\phi=0.05\gamma$, the exhaustive results are:

| Model | Exact recall, $r=0$ | Exact recall, $r=1$ | Exact recall, $r=2$ | Label success, $r=1$ |
|---|---:|---:|---:|---:|
| Classical Glauber | 0.818545 | 0.551792 | 0.340069 | 0.606186 |
| Quantum, $\Omega=0$ | 0.818545 | 0.551792 | 0.340069 | 0.606186 |
| Quantum, $\Omega=0.05\gamma$ | 0.802595 | 0.542292 | 0.335751 | 0.599852 |
| Quantum, $\Omega=0.20\gamma$ | 0.598758 | 0.420488 | 0.279166 | 0.515010 |

The equality in the first two rows is verified for all $64\times64$
input--output transition probabilities to a maximum discrepancy of
$4.44\times10^{-16}$. This is an important null result: quantizing the state
space does not, by itself, yield a retrieval advantage.

![Recall versus exact corruption radius](figures/matched-recall-by-radius.png)

The green region contains $r=0,1$. Since the minimum distance between stored
attractors is three, only those corruption radii are guaranteed to identify a
unique intended label. Results for $r\geq2$ are still reported, but their cues
can lie closer to a competing memory.

## 1. Reproducibility and folder contents

- `model.py`: matched classical generator, quantum Lindbladian, corruption
  enumeration, decoders, and coherence diagnostics.
- `run_experiment.py`: exhaustive simulations, CSV/JSON export, and plots.
- `test_models.py`: physical and numerical regression tests.
- `data/`: machine-readable recall curves, control scan, confusion matrices,
  and summary statistics.
- `figures/`: publication-ready diagnostic plots.

From this directory, regenerate everything with:

```powershell
C:\Users\sidne\anaconda3\python.exe run_experiment.py
C:\Users\sidne\anaconda3\python.exe -m pytest -q test_models.py
```

The scientific dependencies are listed in `requirements.txt`. The experiment
is deterministic: no Monte Carlo samples or random seeds are used.

## 2. What is being compared?

The fair common task is *classical-label associative recall*:

1. select one stored binary attractor $\boldsymbol\xi^\mu$;
2. flip exactly $r$ of its six spins;
3. evolve for a fixed physical time $t_f$;
4. measure a binary output configuration;
5. ask whether the intended stored label was recovered.

Both models use:

- the same stored patterns;
- the same Hebbian coupling matrix;
- the same Ising energy landscape;
- the same inverse temperature $\beta$;
- the same single-spin attempt rate $\gamma$;
- the same retrieval time;
- the same complete set of corrupted inputs.

This operational comparison avoids equating unlike quantities. A classical
overlap is not compared directly with a quantum pure-state fidelity. Quantum
coherence is examined later as a separate capability that has no classical
counterpart.

## 3. Stored patterns and shared energy landscape

We choose two orthogonal representative patterns,

$$
\boldsymbol\xi^A=(+,+,+,+,+,+),
\qquad
\boldsymbol\xi^B=(+,+,+,-,-,-).
$$

The Hebbian weights are

$$
W_{ij}=\frac{1}{N}\sum_{\mu\in\{A,B\}}
\xi_i^\mu\xi_j^\mu,
\qquad
W_{ii}=0,
\qquad N=6.
$$

For these patterns,

$$
W=\frac13
\begin{pmatrix}
0&1&1&0&0&0\\
1&0&1&0&0&0\\
1&1&0&0&0&0\\
0&0&0&0&1&1\\
0&0&0&1&0&1\\
0&0&0&1&1&0
\end{pmatrix}.
$$

Thus the benchmark consists of two ferromagnetic three-spin blocks. It is
simple enough for exact analysis but still contains multiple competing
attractors.

The classical Hopfield energy is

$$
E(\mathbf s)=-\frac12\sum_{i,j}W_{ij}s_i s_j.
$$

With no longitudinal bias, it obeys the unavoidable global spin-flip symmetry
$E(\mathbf s)=E(-\mathbf s)$. We therefore count all four physical ground-state
attractors as memories:

$$
\mathcal A=
\left\{
\boldsymbol\xi^A,
\boldsymbol\xi^B,
-\boldsymbol\xi^A,
-\boldsymbol\xi^B
\right\}.
$$

Silently discarding the inverse patterns would unfairly count genuine stable
attractors as failures. The minimum pairwise Hamming distance in $\mathcal A$
is

$$
d_{\min}=3,
$$

so nearest-memory decoding has guaranteed unique correction radius

$$
r_c=\left\lfloor\frac{d_{\min}-1}{2}\right\rfloor=1.
$$

Every target is a strict one-spin local minimum. Flipping one spin from a
ground state costs $\Delta E=4/3$.

## 4. Exact corruption ensemble

For target $\boldsymbol\xi^\mu$ and radius $r$, define

$$
\mathcal C_{\mu,r}
=
\left\{
\mathbf s:\ d_H(\mathbf s,\boldsymbol\xi^\mu)=r
\right\}.
$$

There are exactly

$$
|\mathcal C_{\mu,r}|={6\choose r}
$$

cues per target. Across four targets, the experiment averages
$4{6\choose r}$ target--cue pairs at radius $r$. A cue that occurs for two
different targets is retained twice because the operational question includes
the intended label.

This is exhaustive small-$N$ enumeration, not uncertainty-prone random
sampling. To expose memory preference, the CSV also reports the minimum,
maximum, and standard deviation across the four target-wise means. Symmetry
makes the observed target standard deviations smaller than $10^{-15}$.

## 5. Classical continuous-time Glauber dynamics

For configuration $\mathbf s$, the local field is

$$
h_i(\mathbf s)=\sum_jW_{ij}s_j.
$$

Flipping $s_i$ changes the energy by

$$
\Delta E_i(\mathbf s)
=E(\mathbf s^{(i)})-E(\mathbf s)
=2s_i h_i(\mathbf s),
$$

where $\mathbf s^{(i)}$ denotes $\mathbf s$ with spin $i$ reversed. We use the
heat-bath or Glauber rate

$$
w_i(\mathbf s)
=\frac{\gamma}{1+e^{\beta\Delta E_i(\mathbf s)}}.
$$

Its forward/reverse ratio is

$$
\frac{w_i(\mathbf s)}{w_i(\mathbf s^{(i)})}
=e^{-\beta\Delta E_i(\mathbf s)},
$$

so the process satisfies local detailed balance with the Hopfield energy.

Let $p_{\mathbf s}(t)$ be the probability of configuration $\mathbf s$. The
continuous-time master equation is

$$
\frac{dp_{\mathbf s}}{dt}
=\sum_i
\left[
w_i(\mathbf s^{(i)})p_{\mathbf s^{(i)}}
-w_i(\mathbf s)p_{\mathbf s}
\right].
$$

Writing $d\mathbf p/dt=G\mathbf p$, the exact finite-time channel is

$$
T_C(t)=e^{tG},
\qquad
[T_C(t)]_{y,x}=P_C(y\mid x;t).
$$

No asynchronous update ordering is sampled. The continuous-time generator
already averages all Poisson-distributed single-spin update events exactly.

## 6. Matched quantum open dynamics

### 6.1 Quantum embedding of the same Hopfield energy

Replace $s_i$ by $Z_i$. The problem Hamiltonian is

$$
H_P=-\frac12\sum_{i,j}W_{ij}Z_iZ_j.
$$

Its computational-basis energies are exactly the classical energies:

$$
H_P|\mathbf s\rangle=E(\mathbf s)|\mathbf s\rangle.
$$

The simple experimentally familiar coherent forcing is a uniform transverse
field,

$$
H_Q(\Omega)=H_P-\Omega\sum_iX_i.
$$

Only one control parameter, $\Omega$, is introduced.

### 6.2 Quantum Glauber jumps

For a precise matched comparison, define

$$
L_i
=\sum_{\mathbf s}
\sqrt{w_i(\mathbf s)}
|\mathbf s^{(i)}\rangle\langle\mathbf s|.
$$

The full open dynamics is

$$
\frac{d\rho}{dt}
=-i[H_Q(\Omega),\rho]
+\sum_i\mathcal D[L_i](\rho)
+\kappa_\phi\sum_i\mathcal D[Z_i](\rho),
$$

with

$$
\mathcal D[L](\rho)
=L\rho L^\dagger
-\frac12\left\{L^\dagger L,\rho\right\}.
$$

The local $Z_i$ terms model independent computational-basis dephasing.

### 6.3 Proof of the exact classical limit

Set $\Omega=0$ and start from a diagonal state,

$$
\rho=\sum_{\mathbf s}p_{\mathbf s}
|\mathbf s\rangle\langle\mathbf s|.
$$

First, $[H_P,\rho]=0$. Second,

$$
L_i\rho L_i^\dagger
=\sum_{\mathbf s}w_i(\mathbf s)p_{\mathbf s}
|\mathbf s^{(i)}\rangle\langle\mathbf s^{(i)}|,
$$

while

$$
L_i^\dagger L_i
=\sum_{\mathbf s}w_i(\mathbf s)
|\mathbf s\rangle\langle\mathbf s|.
$$

The diagonal entries consequently satisfy

$$
\frac{d\rho_{\mathbf s\mathbf s}}{dt}
=\sum_i
\left[
w_i(\mathbf s^{(i)})\rho_{\mathbf s^{(i)}\mathbf s^{(i)}}
-w_i(\mathbf s)\rho_{\mathbf s\mathbf s}
\right],
$$

which is exactly the classical master equation. Also,
$\mathcal D[Z_i](\rho)=0$ for every diagonal $\rho$. Therefore

$$
\boxed{
P_Q(y\mid x;t,\Omega=0)=P_C(y\mid x;t)
}
$$

for every computational input $x$, output $y$, time, and dephasing rate. The
code verifies this identity numerically.

This construction supplies a rigorous null model. It should not be confused
with a microscopic Davies bath of the *controlled* Hamiltonian when
$\Omega\ne0$; see the limitations in Section 12.

## 7. Operational metrics

### 7.1 Exact-attractor recall

The strict retrieval probability at corruption radius $r$ is

$$
R_{\mathrm{exact}}(r)
=\frac{1}{4{6\choose r}}
\sum_{\mu=1}^{4}
\sum_{x\in\mathcal C_{\mu,r}}
P(y=\boldsymbol\xi^\mu\mid x;t_f).
$$

This asks whether the dynamical output is exactly the intended stored pattern.
It is the primary associative-recall metric.

### 7.2 Decoded label success

For every measured output $y$, let $M(y)$ be the set of nearest stored
attractors. The unbiased nearest-memory score is

$$
q_\mu(y)=
\begin{cases}
1/|M(y)|,&\mu\in M(y),\\
0,&\mu\notin M(y).
\end{cases}
$$

Then

$$
R_{\mathrm{label}}(r)
=\frac{1}{4{6\choose r}}
\sum_{\mu,x\in\mathcal C_{\mu,r}}
\sum_y q_\mu(y)P(y\mid x;t_f).
$$

This less stringent metric credits outputs that remain in the intended basin,
even if they have not reached its exact attractor.

### 7.3 Confusion matrix

For an uncorrupted stored input, define

$$
C_{\nu\mu}
=\sum_yq_\nu(y)P(y\mid\boldsymbol\xi^\mu;t_f).
$$

Each column sums to one. The average off-diagonal memory-label mixing is

$$
M=1-\frac14\operatorname{Tr}C.
$$

### 7.4 Why both scores are necessary

At $r=1$, the cue already has the correct nearest label at $t=0$, so decoded
label success alone can decrease while exact-attractor probability initially
increases. Conversely, exact recall can undervalue a partially repaired cue.
Reporting both makes the finite-time basin dynamics transparent.

## 8. Retrieval and basin results

The scan uses

$$
\beta=3/\gamma,
\qquad
t_f=4/\gamma,
\qquad
\kappa_\phi=0.05\gamma,
$$

and

$$
\Omega/\gamma\in
\{0,0.05,0.10,0.20,0.35,0.50\}.
$$

Zero belongs to the admissible control set. Hence an optimized controller can
never be declared detrimental merely because a poor nonzero amplitude was
chosen. The primary selection score is mean label success over the guaranteed
radii $r=0,1$. The result is

$$
\boxed{\Omega^\star=0}.
$$

Every nonzero amplitude in the declared scan lowers both label success and
exact recall. This does not prove that every pulse shape or every quantum bath
must fail. It shows that a static one-parameter transverse field brings no
advantage in this landscape and matched dissipator.

![Transverse-control scan](figures/transverse-control-scan.png)

Dephasing has no effect at $\Omega=0$ because all states reached from the
computational cues remain diagonal. When $\Omega>0$, coherent off-diagonal
components are generated, and dephasing changes their contribution. Here that
change is small and does not reverse the negative control trend.

## 9. Does the common bath mix stored labels?

Yes. Finite-temperature Glauber jumps do not stop once a target is reached.
They can thermally leave one attractor, traverse excited configurations, and
arrive at another. For uncorrupted inputs at $t_f=4/\gamma$:

| Channel | Mean retained label | Mean label mixing $M$ |
|---|---:|---:|
| Classical / quantum at $\Omega=0$ | 0.880307 | 0.119693 |
| Quantum at $\Omega=0.20\gamma$ | 0.709662 | 0.290338 |

The static field more than doubles the mixing for the representative nonzero
amplitude. The complete matrix distinguishes transitions to the nearest other
memories from the much rarer transition to the global inverse.

![Memory confusion matrices](figures/memory-confusion-matrices.png)

Because $\Omega^\star=0$, the right panel intentionally displays
$\Omega=0.20\gamma$ rather than relabeling the identical zero-field matrix as a
new optimized result.

## 10. Quantum information is stricter than classical recall

Good population recall does not show that a network stores quantum
information. To expose the distinction, pair each representative pattern with
its inverse in an even cat state,

$$
|C_\mu^+\rangle
=\frac{|\boldsymbol\xi^\mu\rangle
+|-\boldsymbol\xi^\mu\rangle}{\sqrt2},
\qquad \mu\in\{A,B\}.
$$

A common two-memory parent Hamiltonian can be written

$$
H_{\mathrm{cat}}
=H_P-KX_1X_2X_3X_4X_5X_6,
$$

which selects even rather than odd cats while leaving the $A$ and $B$ memory
labels degenerate.

### 10.1 Independent phase noise

For jumps $\sqrt{\kappa_\phi}Z_i$, the two components of either cat differ at
all $N=6$ sites. Its coherence decays as

$$
\rho_{\xi,-\xi}(t)
=e^{-2N\kappa_\phi t}\rho_{\xi,-\xi}(0),
$$

so the individual cat fidelity is

$$
F_{\mathrm{cat}}(t)
=\frac12\left(1+e^{-2N\kappa_\phi t}\right).
$$

### 10.2 Perfect parity feedback and its hidden logical error

An ideal measurement of
$X_1X_2X_3X_4X_5X_6$ detects whether an odd number of $Z$ errors occurred.
If a negative syndrome is always followed by $Z_1$, either individual stored
cat is restored up to a phase. With cycle time $\Delta t=0.25/\gamma$, the
worst fidelity just before a correction is

$$
F_{\min}^{\mathrm{cycle}}
=\frac12\left(1+e^{-2N\kappa_\phi\Delta t}\right)
=0.930354.
$$

However, if the actual error was $Z_i$, the combined recovery is $Z_1Z_i$.
On cat label $\mu$ it contributes

$$
Z_1Z_i|C_\mu^+\rangle
=\xi_1^\mu\xi_i^\mu|C_\mu^+\rangle.
$$

The relative coherence between $A$ and $B$ is multiplied by

$$
\lambda_i
=\left(\xi_1^A\xi_i^A\right)
 \left(\xi_1^B\xi_i^B\right).
$$

For sites $i=1,2,3$, $\lambda_i=+1$; for sites $i=4,5,6$,
$\lambda_i=-1$. Thus the same recovery that gives excellent fidelity for each
stored cat implements an undetected logical phase flip on half the possible
single-site errors. If all sites are equally likely and the error location is
not resolved, averaging one corrected event gives

$$
\frac16\sum_{i=1}^{6}\lambda_i=0.
$$

The inter-memory quantum coherence is completely erased, even though either
classical label and either individual cat appears protected.

![Quantum coherence stress test](figures/quantum-coherence-stress-test.png)

This is an analytic, isolated dephasing diagnostic; it is not folded into the
Glauber recall numbers. Its purpose is to prevent a category error in later
claims: preserving stored basis states is weaker than preserving arbitrary
superpositions of stored states.

## 11. Interpretation

The results support four precise statements.

1. **No automatic quantum advantage.** A quantum embedding can reproduce the
   classical stochastic memory exactly. Quantization alone changes no recall
   probability.
2. **The tested control is not useful.** In this simple, barrier-free block
   landscape, a static transverse field creates additional mixing rather than
   a helpful escape route from spurious minima.
3. **The retrieval bath is not label preserving.** Detailed balance guarantees
   thermal equilibrium, not indefinite memory retention. Finite-temperature
   jumps cause measurable cross-memory confusion.
4. **State-wise protection is insufficient.** A fixed parity correction can
   preserve each cat memory while destroying coherence between different cat
   memories.

None of these statements establishes a classical or quantum computational
advantage. They provide a controlled baseline against which more sophisticated
feedback, autonomous correction, colored-noise protection, or nontrivial
energy landscapes must be tested.

## 12. Limitations

- $N=6$ is exactly enumerable but far below a capacity-scaling regime.
- The two representative patterns produce two disconnected three-spin
  ferromagnets. This removes spurious minima and therefore gives coherent
  tunneling little plausible benefit.
- The $L_i$ jumps are configuration-conditioned operators chosen to enforce an
  exact classical limit. They are a legitimate GKSL model, but for
  $\Omega\ne0$ they are not the global Davies jumps obtained from the full
  controlled Hamiltonian $H_Q(\Omega)$.
- Only a static uniform transverse field is scanned. Annealed, pulsed,
  measurement-based, and reservoir-engineered controls remain open.
- The comparison is fair for binary label retrieval. Classical dynamics has no
  analogue of unknown quantum phase, entanglement fidelity, or coherent
  superpositions of memory labels.
- No hardware noise model or controller resource cost is assigned here.

## 13. Immediate extensions toward a PRX-level claim

1. Repeat the matched construction for random and correlated pattern sets with
   genuine spurious minima, using $N=8$--$14$ quantum trajectories.
2. Compare classical simulated annealing with a time-dependent quantum
   schedule under equal wall-clock time, control bandwidth, and bath strength.
3. Rebuild the quantum bath from the instantaneous spectrum of
   $H_Q(\Omega(t))$ and check whether any apparent gain survives a microscopic
   detailed-balance model.
4. Add syndrome measurements sufficient to identify the phase-error site, or
   encode the memory labels so every correctable error acts identically on the
   full memory subspace.
5. Report the full memory channel, including worst-label recall, confusion,
   entanglement fidelity, and logical coherence—not only average target-state
   fidelity.
6. Establish scaling of basin volume, memory lifetime, capacity, and controller
   overhead. A high-impact claim requires a trend or theorem beyond this exact
   small-system baseline.

## 14. Numerical checks

The automated tests verify:

- all four targets are strict one-spin local minima;
- local detailed balance;
- classical probability conservation and positivity;
- exact zero-control equality of classical and quantum populations;
- invariance of diagonal populations to pure dephasing at zero control;
- normalized nearest-memory decoding;
- trace preservation of the controlled Lindbladian.

All numerical results are stored with more digits than shown in this document.
The figures and tables can therefore be independently reconstructed from the
CSV and JSON files without rerunning the density-matrix evolution.
