# Poster storyboard: controlled retrieval in an open quantum Hopfield network

## Proposed title

**Optimal-control enhancement of associative retrieval in an open quantum Hopfield network**

Suggested subtitle: *Two stored memories, local corruption, no ancilla, and exact scaling from four to twelve data qubits*

## One-sentence message

For local bit-flip cues, optimized dissipative dynamics reconstructs a two-pattern quantum memory increasingly well as the system grows, even while the cue's exact initial fidelity decreases exponentially; lowering the temperature floor from $0.15\Gamma$ to $10^{-6}\Gamma$ gives only selective additional gains.

## Recommended visual flow

Use an A0 landscape poster with three reading columns and a narrow conclusion strip across the bottom.

| Column | Question answered | Dominant visual |
|---|---|---|
| 1. Motivation and minimal model | What is associative memory, and what is its open-quantum analogue? | MNIST reconstruction followed by the $N=4$ model |
| 2. Generalization and method | How can the four-qubit construction be made exact for arbitrary $N$? | Agreement/disagreement reduction and control loop |
| 3. Results and analytic controls | Does retrieval scale, what does ultralow temperature change, and can the controls be summarized? | Scaling figure, control schedules, and analytic validation |

The intended reading order is

$$
\text{classical recall}
\longrightarrow
\text{open quantum memory}
\longrightarrow
N=4\text{ benchmark}
\longrightarrow
\text{arbitrary }N
\longrightarrow
\text{scaling and analytic controls}.
$$

---

## Column 1: From classical associative recall to the four-qubit quantum model

### 1. Classical Hopfield network

**Purpose.** Establish the intuitive task before introducing quantum notation.

For bipolar neurons $s_i\in\{-1,+1\}$ and stored patterns $\boldsymbol\xi^\mu$, the standard Hebbian model uses

$$
W_{ij}=\frac{1}{N}\sum_{\mu=1}^{p}\xi_i^\mu\xi_j^\mu,
\qquad W_{ii}=0,
$$

with energy

$$
E(\mathbf s)=-\frac12\sum_{i\ne j}W_{ij}s_is_j.
$$

Asynchronous updates $s_i\leftarrow\operatorname{sgn}(\sum_jW_{ij}s_j)$ descend this energy landscape. A corrupted input can therefore converge to a nearby stored attractor instead of being classified from scratch.

**Figure.** Use [the existing MNIST reconstruction](../classical_hopfield_networks/plots/mnist_reconstruction.png) across most of the column width.

**Caption.** *Classical associative recall: stored prototypes, inputs with 40% bipolar corruption, and reconstructed states. The displayed MNIST demonstration uses a symmetric Delta learning rule to reduce crosstalk between correlated digit patterns.*

**Transition sentence.** Classical Hopfield recall is robust but limited by crosstalk and classical state dynamics. This motivates asking whether engineered quantum dissipation and optimal control can create controllable quantum attractors.

### 2. Why an open quantum Hopfield network?

Use three short motivation bullets:

- Encode memories as quantum states rather than classical bit strings.
- Use an environment as a resource: energetically downhill bath transitions repair local errors.
- Optimize experimentally meaningful controls to balance error correction, thermal activation, and memory retention.

State the research question prominently:

> Can a single memory-blind control protocol reconstruct locally corrupted quantum memories, and does retrieval improve as $N$ grows?

### 3. Minimal $N=4$ construction

Use the original two pattern pairs $0000/1111$ and $0011/1100$. The stored cat memories are

$$
|M_0\rangle=\frac{|0000\rangle+|1111\rangle}{\sqrt2},
\qquad
|M_1\rangle=\frac{|0011\rangle+|1100\rangle}{\sqrt2}.
$$

With $J_0=2$, the Hamiltonian is

$$
H_4(t)=-(Z_1Z_2+Z_3Z_4)-K(t)X_1X_2X_3X_4.
$$

The Ising checks identify the classical pattern sectors. The nonlocal $X^{\otimes4}$ term selects the even-cat parity and protects the desired coherent memory sector.

**Figure.** Use [the four-qubit benchmark](figures/poster_n4_retrieval.pdf). If space is tight, crop to the balanced-separation column, which reproduces the original distance-two example.

**Caption.** *The four-qubit system demonstrates the full retrieval task before scaling: the optimized protocol improves retention and reconstruction for independent and exact-radius errors.*

---

## Column 2: Open-system model, noisy cues, optimal control, and arbitrary $N$

### 4. Bath-assisted retrieval

The bath acts locally through $X_i$, $Y_i$, and $Z_i$ channels resolved against the instantaneous Hamiltonian. A transition with energy change $\Delta E$ has rate

$$
w(\Delta E,T)=\frac{\Gamma}{1+\exp(\Delta E/T)}.
$$

At low temperature, downhill repair remains fast while uphill errors are suppressed. At exact degeneracy, the rate remains $\Gamma/2$. The new experiment allows

$$
10^{-6}\leq T(t)/\Gamma\leq1.50,
\qquad
0.25\leq K(t)/\Gamma\leq4.00.
$$

Recommended small process diagram:

$$
\rho_{\mathrm{cue}}(0)
\xrightarrow[\{X_i,Y_i,Z_i\}]{H[T(t),K(t)]}
\rho(t_f)
\xrightarrow{\langle M_\mu|\cdot|M_\mu\rangle}
F_\mu(t_f).
$$

### 5. Two physically interpretable corrupted inputs

**Independent local flips**

$$
\rho_{\mu,q}(0)=
\sum_Eq^{|E|}(1-q)^{N-|E|}
X_E|M_\mu\rangle\langle M_\mu|X_E.
$$

Its exact initial fidelity is

$$
F_\mu(0)=(1-q)^N+q^N,
$$

which decreases rapidly with $N$ for fixed $q$.

**Exact-radius shell**

$$
\rho_{\mu,r}(0)=\binom Nr^{-1}
\sum_{|E|=r}X_E|M_\mu\rangle\langle M_\mu|X_E.
$$

For $r>0$, its exact target fidelity is zero; successful retrieval is therefore genuine reconstruction rather than retention of an initially correct component.

### 6. Optimal-control objective

For each $N$, one seven-knot schedule is trained jointly over both separation families and both cue families. The fidelity component is

$$
\mathcal J_F=
0.55F(t_f)
+0.35\overline F_{\mathrm{last\ quarter}}
+0.10\overline F_{[0,t_f]}.
$$

Normalized slope and curvature penalties are subtracted to discourage experimentally implausible schedules. Optimization uses a discrete adjoint and projected Adam; all reported trajectories are independently recomputed with DOP853.

### 7. Exact arbitrary-$N$ two-memory construction

For arbitrary bipolar patterns $\boldsymbol\xi^0,\boldsymbol\xi^1$, use

$$
J_{ij}=\frac{J_0}{N}
\left(\xi_i^0\xi_j^0+\xi_i^1\xi_j^1\right),
\qquad
H(t)=-\sum_{i<j}J_{ij}Z_iZ_j-K(t)X^{\otimes N}.
$$

Gauge the first pattern to all $+1$ and divide sites into

- agreement block $A$: $\xi_i^0\xi_i^1=+1$;
- disagreement block $B$: $\xi_i^0\xi_i^1=-1$.

Then

$$
H_Z=-\frac{J_0}{N}\left(M_A^2+M_B^2-N\right).
$$

Permutation symmetry inside each block gives an exact strong-lumping reduction of dimension

$$
D_{\mathrm{reduced}}=4|A||B|,
$$

instead of $2^N$. This is exact for the stated Hamiltonian, local bath, and symmetric cue ensembles—not a mean-field approximation.

Define the two codebook geometries beside a small bit-string sketch:

- low separation: $d_{\mathrm{eff}}\simeq N/4$;
- balanced separation: $d_{\mathrm{eff}}=N/2$.

Balanced patterns have a larger disagreement block, so more qubits vote for the intended label and the corresponding barrier is more robust to local corruption.

---

## Column 3: Scaling result, ultralow-temperature controls, and analytic summary

### 8. Main scaling result

Make [the independent-noise scaling figure](figures/poster_independent_noise_scaling.pdf) the largest plot on the poster.

Recommended headline annotation:

$$
q=0.20,\quad d_{\mathrm{eff}}=N/2:
\qquad
F(0):0.4112\rightarrow0.0687,
\qquad
F(t_f):0.6799\rightarrow0.8909
$$

as $N$ increases from four to twelve.

This is the central finite-size result: the raw overlap with the exact memory becomes smaller, while controlled associative retrieval becomes stronger.

Secondary statements:

- At $q=0.20$, low-separation fidelity rises from $0.5000$ to $0.7800$.
- For the selected exact-radius balanced cue, the initial exact fidelity is zero and the final fidelity reaches $0.9999998$ at $N=12$.
- Balanced patterns generally outperform low-separation patterns because the label-bearing disagreement block is larger.

Use either [the exact-radius scaling plot](figures/poster_exact_radius_scaling.pdf) or [the fidelity heat map](figures/poster_fidelity_heatmap.pdf), depending on available space. The exact-radius plot makes the reconstruction claim clearer; the heat map communicates the full noise range more compactly.

### 9. What did the lower temperature floor change?

Use [the temperature-floor comparison](figures/poster_temperature_bound_comparison.pdf).

The effect is selective rather than universal:

- largest $q=0.20$ improvement: $+0.0426$ at $N=10$ with low separation;
- balanced $N=12$ improvement: $+0.00461$;
- most other changes are below $0.012$.

Interpretation: $T_{\min}=0.15\Gamma$ was already close to low-temperature saturation for many tasks. The new optimizer does not simply hold $T$ at $10^{-6}\Gamma$: it uses small finite-temperature windows, indicating a compromise between suppressing uphill errors and retaining useful repair pathways. Because the objective is nonconvex and the optimization budget is fixed, the rerun comparison should not be presented as a theorem that the temperature floor alone caused every difference.

### 10. Obtained controls

Use [the optimized control schedules](figures/poster_control_schedules.pdf).

Poster takeaway:

- $N=4$ follows a retrieve-then-freeze strategy: $T$ cools from $0.2065\Gamma$ to the floor while $K$ rises from $1.8506\Gamma$ to $3.5057\Gamma$.
- For $N\geq6$, $K/\Gamma$ remains near three, while $T/\Gamma$ occupies the ultracold but generally finite range $10^{-6}$ to approximately $0.058$.
- The identical $N=8$ and $N=10$ knot schedules arise because the inherited $N=8$ schedule remained the best bounded iterate for the fixed $N=10$ optimization budget.

### 11. Compact analytic controls

Use [the analytic-fit plot](figures/poster_analytic_control_fits.pdf) as the optional final technical panel.

Define $s=\Gamma t/16$. The selected low-complexity families include clipped affine ramps, constants, and one cosine ramp. For example,

$$
T_4(s)=\operatorname{clip}(0.223684-0.432607s,10^{-6},1.5),
\qquad
K_4(s)=1.805381+1.617636s,
$$

while the selected $N=8$ and $N=10$ representations are

$$
T(s)=0.0143289,
\qquad
K(s)=3.08762.
$$

Do not place all ten formulas in the main poster. Put the full coefficient table in a QR-linked supplement or the accompanying report.

The analytic curves were inserted directly into the master equation. Across 40 representative cases:

$$
\max|\Delta F(t_f)|=5.09\times10^{-6},
\qquad
\max_t|\Delta F(t)|=3.16\times10^{-3}.
$$

Use [the analytic validation plot](figures/poster_analytic_validation.pdf) if the audience needs evidence that the formulas preserve the actual dynamics rather than merely fitting seven control knots.

---

## Bottom strip: conclusions, limitations, and next steps

### Three conclusions

1. **Controlled retrieval improves with size for local cues.** This occurs even as exact initial cue fidelity decreases with $N$.
2. **Memory geometry matters.** Balanced pattern separation gives a larger label-bearing block and generally stronger recall.
3. **Ultralow temperature is not the whole explanation.** The gain over the previous floor is mostly modest, and optimized protocols retain finite-temperature windows.

### Limitations to state explicitly

- Results through $N=12$ demonstrate a finite-size trend, not a thermodynamic retrieval threshold.
- The $X^{\otimes N}$ control is nonlocal and would require an ancilla-mediated gadget, parity interaction, or stabilizer-pumping implementation.
- The instantaneous Davies/Glauber population model neglects non-Markovian effects and coherences outside the common cat-energy basis.
- There is no claim of quantum computational advantage over classical Hopfield recall.

### Next experiments

- Reoptimize within the selected analytic control families to obtain low-dimensional protocols with uncertainty estimates.
- Add more $N$ values before fitting a universal size-dependent control law.
- Move from two memories to $p=3,4$ while separating storage failure from control failure.
- Test phase noise, relaxation, coherent rotation errors, and hardware-local realizations of $X^{\otimes N}$.

## Poster asset checklist

| Priority | Asset | Suggested use |
|---:|---|---|
| 1 | `../classical_hopfield_networks/plots/mnist_reconstruction.png` | Classical motivation |
| 1 | `figures/poster_independent_noise_scaling.pdf` | Main result |
| 1 | `figures/poster_control_schedules.pdf` | Obtained controls |
| 2 | `figures/poster_n4_retrieval.pdf` | Minimal model |
| 2 | `figures/poster_temperature_bound_comparison.pdf` | New-versus-old experiment |
| 2 | `figures/poster_exact_radius_scaling.pdf` | Strong reconstruction evidence |
| 3 | `figures/poster_analytic_control_fits.pdf` | Analytic appendix/final panel |
| 3 | `figures/poster_analytic_validation.pdf` | Fit validation |
| 3 | `figures/poster_fidelity_heatmap.pdf` | Alternative compact summary |

Use the PDF versions for the poster wherever possible; they retain vector text and lines. PNG versions are included for slides and rapid previews.

