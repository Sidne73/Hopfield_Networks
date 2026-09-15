# Coherent retrieval of two cat memories

This study compares fixed-temperature evolution and temperature-only control for normalized targets

$$ |\psi(r,\phi)\rangle = \frac{|c_1\rangle+r e^{i\phi}|c_2\rangle}{\sqrt{1+r^2}}. $$

The measured fidelity is $F=\langle\psi|\rho(t_f)|\psi\rangle$. It includes leakage and is not conditioned on successful projection.

## Findings

1. **The uncontrolled network improves corrupted quantum-state fidelity.** At $q=0.20$, the fixed $T=0.5$ protocol improves fidelity over the input for every logical direction, in both baths and at all three sizes. Improvement is not equivalent to high-fidelity retrieval: for example, N=8 XYZ leaves equal imaginary superpositions near fidelity 0.494.

2. **Temperature selection helps throughout this grid.** The selected controls improve over the fixed reference for every logical direction at q=0.20. 5 of six optimizations select constant T=0.05, the lower bound of the specified search range. In these cases the improvement is achievable with static cooling; a benefit of time dependence was not found.

3. **The N=6 XYZ modulation comparison.** Its training-objective gain over the best sampled/refined constant is 0.00046756 (0.04676 percentage points). At q=0.20 the Haar mean changes from 0.717307 to 0.718097; single-cat fidelity changes from 0.707523 to 0.705682, while equal-real fidelity changes from 0.778838 to 0.782695. Optimizing the average need not improve every state over the optimized static comparator.

4. **The preferred states depend on the bath and phase.** With X-only noise, equal real superpositions ($\phi=0,\pi$) are best; equal imaginary superpositions ($\phi=\pi/2,3\pi/2$) tie individual cats. For controlled N=8 XYZ at q=0.20, individual cats instead outperform every nontrivial superposition: F=0.805125 for the cats, 0.732520 for equal real states, and 0.677164 for equal imaginary states. These differences survive negligible final leakage and therefore concern logical information.

5. **There is a clean quantum-retrieval example, with a restricted noise model.** For N=8, the one-flip shell has zero initial fidelity for every r and phase. The X-only cold protocol recovers the entire logical sphere to F at least 0.99999988. Under the XYZ cold bath, the same cue gives approximately F=1.000000 for individual cats but F=0.750000 for equal real states and F=0.750000 for equal imaginary states. This distinguishes coherent recovery from successful basis-label recovery.

6. **Retention is easier than retrieval here.** Cold control preserves initially clean states essentially perfectly over the specified horizon in five cases; the N=6 XYZ schedule has worst-case clean fidelity about 0.999230. At the reference temperature, N=8 XYZ retains a clean cat at 0.917618 but an equal imaginary superposition at only 0.522034. Clean-input results alone would hide the correction-induced losses found above.

## Experiment

- Balanced patterns: $0^N$ and $0^{N/2}1^{N/2}$, $N=4,6,8$.
- Manuscript Hamiltonian, $J_0/\Gamma=2$, fixed $K/\Gamma=1$, terminal time $\Gamma t_f=16$.
- X bath: only energy-resolved $X_i$ couplings. XYZ bath: all original thermal $X_i,Y_i,Z_i$ couplings. Neither includes an additional dephasing dissipator. The XYZ bath can still destroy logical coherence. Rate scales remain one per physical site and bath axis; removing Y/Z changes both available transitions and total coupling strength, so the cross-bath comparison is not an isolated dephasing-rate ablation.
- Retention: clean input ($q=0$). Retrieval: independent initial $X$ errors at $q=0.1,0.2,0.3$, plus the uniform exactly-one-flip shell. The initial error channel acts on the entire coherent superposition, not on its labels separately.
- Grid: 61 amplitude ratios $r=\tan(\theta/2)$ with uniform $\theta\in[0,\pi]$, including both single-cat poles $r=0,\infty$; 73 phases over $[0,2\pi]$. The final phase endpoint duplicates the first as a periodicity check. A grid mean is not used as a Haar average.
- Reference: constant $T/\Gamma=0.5$. Optimized static comparator: 23 logarithmic trial temperatures plus the reference, followed by local scalar refinement around an interior best point.
- Control: seven linearly interpolated temperature knots bounded by $0.05\leq T/\Gamma\leq3$. Four L-BFGS-B starts optimize terminal fidelity averaged uniformly over the logical Bloch sphere and equally over training cues $q=0.1,0.2$. This is one common schedule per N/bath, independent of r, phase, intended label and realized error. Other cue strengths and the one-flip shell are validation tasks.
- The best constant schedule is retained as a candidate. There is no guarantee of a globally optimal schedule or globally optimal constant temperature. No K control, measurements, feedback, ancillas or state-dependent controls are used.

## Main numerical results

Entries below are final fidelities for iid corruption $q=0.20$. The poles are individual cats; real and imaginary columns are $r=1$ with $\phi=0$ and $\pi/2$. The two poles and the corresponding negative superpositions have equal fidelities by symmetry.

| Bath | N | Protocol | Single cat | Equal real | Equal imaginary | Haar mean | Leakage |
|---|---:|---|---:|---:|---:|---:|---:|
| X | 4 | Input | 0.411200 | 0.462400 | 0.411200 | 0.428267 | 0.537600 |
| X | 4 | Fixed T = 0.5 | 0.539107 | 0.964351 | 0.539107 | 0.680855 | 0.035649 |
| X | 4 | Optimized constant T | 0.680000 | 1.000000 | 0.680000 | 0.786667 | 0.000000 |
| X | 4 | Temperature control | 0.680000 | 1.000000 | 0.680000 | 0.786667 | 0.000000 |
| X | 6 | Input | 0.262208 | 0.270400 | 0.262208 | 0.264939 | 0.729600 |
| X | 6 | Fixed T = 0.5 | 0.617750 | 0.971650 | 0.617750 | 0.735717 | 0.028350 |
| X | 6 | Optimized constant T | 0.680000 | 1.000000 | 0.680000 | 0.786667 | 0.000000 |
| X | 6 | Temperature control | 0.680000 | 1.000000 | 0.680000 | 0.786667 | 0.000000 |
| X | 8 | Input | 0.167775 | 0.169085 | 0.167775 | 0.168212 | 0.830915 |
| X | 8 | Fixed T = 0.5 | 0.706744 | 0.978509 | 0.706744 | 0.797332 | 0.021491 |
| X | 8 | Optimized constant T | 0.813632 | 1.000000 | 0.813632 | 0.875755 | 0.000000 |
| X | 8 | Temperature control | 0.813632 | 1.000000 | 0.813632 | 0.875755 | 0.000000 |
| XYZ | 4 | Input | 0.411200 | 0.462400 | 0.411200 | 0.428267 | 0.537600 |
| XYZ | 4 | Fixed T = 0.5 | 0.511111 | 0.555680 | 0.491127 | 0.519306 | 0.052994 |
| XYZ | 4 | Optimized constant T | 0.680000 | 0.895959 | 0.680000 | 0.751986 | 0.000000 |
| XYZ | 4 | Temperature control | 0.680000 | 0.895959 | 0.680000 | 0.751986 | 0.000000 |
| XYZ | 6 | Input | 0.262208 | 0.270400 | 0.262208 | 0.264939 | 0.729600 |
| XYZ | 6 | Fixed T = 0.5 | 0.603635 | 0.519528 | 0.498041 | 0.540401 | 0.045827 |
| XYZ | 6 | Optimized constant T | 0.707523 | 0.778838 | 0.665559 | 0.717307 | 0.000005 |
| XYZ | 6 | Temperature control | 0.705682 | 0.782695 | 0.665914 | 0.718097 | 0.000000 |
| XYZ | 8 | Input | 0.167775 | 0.169085 | 0.167775 | 0.168212 | 0.830915 |
| XYZ | 8 | Fixed T = 0.5 | 0.705367 | 0.500880 | 0.494233 | 0.566827 | 0.039090 |
| XYZ | 8 | Optimized constant T | 0.805125 | 0.732520 | 0.677164 | 0.738270 | 0.000000 |
| XYZ | 8 | Temperature control | 0.805125 | 0.732520 | 0.677164 | 0.738270 | 0.000000 |

## Does temperature modulation add anything beyond choosing a constant temperature?

This is evaluated on the actual optimization objective (Haar average, training q=0.1 and 0.2), not only on a selected favorable grid point.

| Bath | N | Selected static T | Static score | Selected control score | Gain over static |
|---|---:|---:|---:|---:|---:|
| X | 4 | 0.050000 | 0.83333333 | 0.83333333 | 0.00000000 |
| X | 6 | 0.050000 | 0.83333328 | 0.83333328 | 0.00000000 |
| X | 8 | 0.050000 | 0.91973324 | 0.91973324 | 0.00000000 |
| XYZ | 4 | 0.050000 | 0.80613162 | 0.80613162 | 0.00000000 |
| XYZ | 6 | 0.163753 | 0.77942624 | 0.77989380 | 0.00046756 |
| XYZ | 8 | 0.050000 | 0.80187317 | 0.80187317 | 0.00000000 |

## Retention versus retrieval

Clean inputs already have fidelity one: control can reduce their loss but cannot demonstrate reconstruction from such a cue. The following worst-case values minimize over the entire logical Bloch sphere, analytically, rather than just the sampled grid.

| Bath | N | Clean: reference worst F | Clean: control worst F | q=.20: input worst F | q=.20: reference worst F | q=.20: control worst F | One-flip: control worst F |
|---|---:|---:|---:|---:|---:|---:|---:|
| X | 4 | 0.640317 | 1.000000 | 0.411200 | 0.539107 | 0.680000 | 0.500000 |
| X | 6 | 0.852284 | 1.000000 | 0.262208 | 0.617750 | 0.680000 | 0.666667 |
| X | 8 | 0.944473 | 1.000000 | 0.167775 | 0.706744 | 0.813632 | 1.000000 |
| XYZ | 4 | 0.522458 | 1.000000 | 0.411200 | 0.491127 | 0.680000 | 0.500000 |
| XYZ | 6 | 0.539688 | 0.999230 | 0.262208 | 0.498041 | 0.665914 | 0.626823 |
| XYZ | 8 | 0.522034 | 1.000000 | 0.167775 | 0.494233 | 0.677164 | 0.750000 |

## Exact phase dependence and interpretation

The final memory-subspace block has the form

$$ \rho_{\mathrm{mem}}=\begin{pmatrix} a w+b(1-w)&u z+v z^*\\u z^*+v z&b w+a(1-w)\end{pmatrix},\quad w=\frac{1}{1+r^2},\quad z=\frac{r e^{-i\phi}}{1+r^2}. $$

Here $a,b$ come from diagonal input operators and $u,v$ from the independently propagated off-diagonal input operator. These are not inferred from basis-state fidelities. The common bath symmetries and real paired jump phases make all four coefficients real.

$$ F(r,\phi)=a+\frac{2r^2}{(1+r^2)^2}\,[b+u-a+v\cos(2\phi)]. $$

Thus the fidelity is symmetric under $r\mapsto1/r$ and periodic under $\phi\mapsto\phi+\pi$. Every phase dependence in this model has the displayed cosine form. The exact Haar-average fidelity is $(2a+b+u)/3$. The unconditional entanglement fidelity with a reference qubit is $(a+u)/2$; it is also exported in channel_coefficients.csv.

For the X-only bath, the coherent and population generators coincide: $u=a$ and $v=b$. Consequently

$$ F_X(r,\phi)=a+b\left[\frac{2r\cos\phi}{1+r^2}\right]^2. $$

Logical label swaps preserve the equal real superpositions (the logical X eigenstates) but damage individual cats and equal imaginary superpositions. An equal-real superposition can therefore outperform a single stored cat without demonstrating equal protection for arbitrary quantum states. With only X couplings, positive cat parity is conserved and the fixed K shift drops out of all populated-sector transition energies.

In the XYZ bath, u and v must be evaluated; good diagonal populations alone do not establish good logical coherence. This experiment intentionally separates that bath-induced coherence loss from any extra external dephasing term.

All claims concern this finite time, fixed pair of patterns and specified X-error cues. Recovery of arbitrary logical states under these cues does not imply correction of arbitrary physical noise, indefinite storage, large memory capacity, or quantum computational advantage.

## Numerical validation

The solver propagates the full diagonal and paired off-diagonal sectors in the cat basis. The physical dimension is $2^N$; there are $2\cdot2^N$ real sector components per cue. Energy-degenerate transitions remain grouped within each physical site/axis and Bohr frequency. No secular splitting within an energy degeneracy, positivity clipping, trace renormalization or logical postselection is applied.

validation.py independently constructs the Hamiltonian in the computational basis, diagonalizes it, builds grouped Davies jumps, and evolves the full density matrix. Both baths are checked at N=4, for six logical axes and a generic complex superposition, iid and shell cues, and a nonconstant schedule. An additional N=6 full-density check covers four logical directions and the fractional energy gaps. Analytic temperature sensitivities are compared with centered finite differences.

Final study trajectories use DOP853 with rtol=2e-11, atol=2e-13 and maximum step 0.1, restarted at each temperature knot. A tighter replay checks terminal coefficients. Full-output Choi positivity is tested using its exact eigenvalues $p_s\pm|c_s|$; trace preservation is checked at all 161 output times for all five cues and three protocols.

```json
{
  "X_N4_reference": {
    "max_trace_error": 1.3322676295501878e-15,
    "minimum_population": 0.0,
    "minimum_choi_eigenvalue": 0.0,
    "tight_terminal_coefficient_error": 1.1102230246251565e-15,
    "rhs_evaluations": 2562
  },
  "X_N4_best_constant": {
    "max_trace_error": 8.881784197001252e-16,
    "minimum_population": 0.0,
    "minimum_choi_eigenvalue": 0.0,
    "tight_terminal_coefficient_error": 4.440892098500626e-16,
    "rhs_evaluations": 2517
  },
  "X_N4_temperature_control": {
    "max_trace_error": 8.881784197001252e-16,
    "minimum_population": 0.0,
    "minimum_choi_eigenvalue": 0.0,
    "tight_terminal_coefficient_error": 4.440892098500626e-16,
    "rhs_evaluations": 2517
  },
  "X_N6_reference": {
    "max_trace_error": 1.7763568394002505e-15,
    "minimum_population": 0.0,
    "minimum_choi_eigenvalue": 0.0,
    "tight_terminal_coefficient_error": 8.881784197001252e-16,
    "rhs_evaluations": 2577
  },
  "X_N6_best_constant": {
    "max_trace_error": 2.220446049250313e-15,
    "minimum_population": 0.0,
    "minimum_choi_eigenvalue": 0.0,
    "tight_terminal_coefficient_error": 1.1102230246251565e-15,
    "rhs_evaluations": 2547
  },
  "X_N6_temperature_control": {
    "max_trace_error": 2.220446049250313e-15,
    "minimum_population": 0.0,
    "minimum_choi_eigenvalue": 0.0,
    "tight_terminal_coefficient_error": 1.1102230246251565e-15,
    "rhs_evaluations": 2547
  },
  "X_N8_reference": {
    "max_trace_error": 5.329070518200751e-15,
    "minimum_population": 0.0,
    "minimum_choi_eigenvalue": 0.0,
    "tight_terminal_coefficient_error": 9.992007221626409e-16,
    "rhs_evaluations": 2577
  },
  "X_N8_best_constant": {
    "max_trace_error": 5.10702591327572e-15,
    "minimum_population": 0.0,
    "minimum_choi_eigenvalue": 0.0,
    "tight_terminal_coefficient_error": 6.661338147750939e-16,
    "rhs_evaluations": 2577
  },
  "X_N8_temperature_control": {
    "max_trace_error": 5.10702591327572e-15,
    "minimum_population": 0.0,
    "minimum_choi_eigenvalue": 0.0,
    "tight_terminal_coefficient_error": 6.661338147750939e-16,
    "rhs_evaluations": 2577
  },
  "XYZ_N4_reference": {
    "max_trace_error": 1.7763568394002505e-15,
    "minimum_population": 0.0,
    "minimum_choi_eigenvalue": 0.0,
    "tight_terminal_coefficient_error": 6.661338147750939e-16,
    "rhs_evaluations": 2697
  },
  "XYZ_N4_best_constant": {
    "max_trace_error": 8.881784197001252e-16,
    "minimum_population": 0.0,
    "minimum_choi_eigenvalue": -4.336808689942018e-18,
    "tight_terminal_coefficient_error": 6.661338147750939e-16,
    "rhs_evaluations": 2637
  },
  "XYZ_N4_temperature_control": {
    "max_trace_error": 8.881784197001252e-16,
    "minimum_population": 0.0,
    "minimum_choi_eigenvalue": -4.336808689942018e-18,
    "tight_terminal_coefficient_error": 6.661338147750939e-16,
    "rhs_evaluations": 2637
  },
  "XYZ_N6_reference": {
    "max_trace_error": 2.9976021664879227e-15,
    "minimum_population": 0.0,
    "minimum_choi_eigenvalue": 0.0,
    "tight_terminal_coefficient_error": 1.1102230246251565e-15,
    "rhs_evaluations": 2682
  },
  "XYZ_N6_best_constant": {
    "max_trace_error": 3.3306690738754696e-15,
    "minimum_population": 0.0,
    "minimum_choi_eigenvalue": 0.0,
    "tight_terminal_coefficient_error": 9.992007221626409e-16,
    "rhs_evaluations": 2622
  },
  "XYZ_N6_temperature_control": {
    "max_trace_error": 2.1094237467877974e-15,
    "minimum_population": 0.0,
    "minimum_choi_eigenvalue": 0.0,
    "tight_terminal_coefficient_error": 9.992007221626409e-16,
    "rhs_evaluations": 2622
  },
  "XYZ_N8_reference": {
    "max_trace_error": 8.43769498715119e-15,
    "minimum_population": 0.0,
    "minimum_choi_eigenvalue": 0.0,
    "tight_terminal_coefficient_error": 4.440892098500626e-16,
    "rhs_evaluations": 2667
  },
  "XYZ_N8_best_constant": {
    "max_trace_error": 5.551115123125783e-15,
    "minimum_population": 0.0,
    "minimum_choi_eigenvalue": -9.486769009248164e-20,
    "tight_terminal_coefficient_error": 1.1102230246251565e-15,
    "rhs_evaluations": 2607
  },
  "XYZ_N8_temperature_control": {
    "max_trace_error": 5.551115123125783e-15,
    "minimum_population": 0.0,
    "minimum_choi_eigenvalue": -9.486769009248164e-20,
    "tight_terminal_coefficient_error": 1.1102230246251565e-15,
    "rhs_evaluations": 2607
  }
}
```

## Files and reproduction

- `results/grid_fidelities.csv.gz`: complete r/phase grid, input and final fidelity, gain relative to input/reference, and leakage. Standard gzip-compressed CSV.
- `results/grid_arrays.npz`: the same grids in a compact NumPy archive, with theta, r and phi axes.
- `results/channel_coefficients.csv`: a,b,u,v, Haar fidelity, entanglement fidelity, leakage and exact full-sphere extrema of fidelity and gains for all cues/protocols.
- `results/trajectories.npz`: time-resolved channel coefficients for all cases.
- `results/control_*.json`: constant-temperature scans, optimizer diagnostics and selected schedules.
- `results/numerical_checks.json`: trace, Choi-positivity and tighter-replay checks.
- `validation_results.json`: independent physical-basis validation and gradient checks.
- `figures/`: retention/retrieval heatmaps, equal-weight phase cuts, temperature schedules and trajectories.

```powershell
$env:OPENBLAS_NUM_THREADS='1'
$env:OMP_NUM_THREADS='1'
python -m quantum_memories.validation
python -m quantum_memories.run_study
# Replay saved controls and regenerate outputs:
python -m quantum_memories.run_study --reuse-controls
```

Study wall time for this invocation: 32.9 seconds. See results/metadata.json for configuration and software versions.
