# Results summary for paper integration

## Matched benchmark

- Six spins, two Hebbian representatives, and their two unavoidable global
  inverses: four operational memories.
- Minimum target distance $d_{\min}=3$ and guaranteed unique decoding radius
  $r_c=1$.
- Exact enumeration of all $4{6\choose r}$ intended-memory/cue pairs at each
  corruption radius; no Haar averages or Monte Carlo uncertainty.
- Classical and quantum models use the same weights, energies, temperature,
  attempt rate, retrieval time, and corrupted inputs.

At $\beta=3/\gamma$, $t_f=4/\gamma$, and
$\kappa_\phi=0.05\gamma$:

| Quantity | Result |
|---|---:|
| Classical exact recall, $r=0$ | 0.818545 |
| Classical exact recall, $r=1$ | 0.551792 |
| Classical exact recall, $r=2$ | 0.340069 |
| Classical decoded-label success, $r=1$ | 0.606186 |
| Maximum classical/quantum population discrepancy at $\Omega=0$ | $4.44\times10^{-16}$ |
| Optimized static field in the declared scan | $\Omega^\star=0$ |
| Exact recall at $r=1$, $\Omega=0.20\gamma$ | 0.420488 |
| Clean-input label mixing, $\Omega=0$ | 0.119693 |
| Clean-input label mixing, $\Omega=0.20\gamma$ | 0.290338 |

## Claims supported by the data

1. At zero coherent field and for computational-basis cues, the quantum GKSL
   population channel is exactly continuous-time classical Glauber dynamics.
2. No retrieval advantage is found for the tested static local transverse
   field; because zero control is allowed, the optimum is not worse than the
   baseline and is attained at $\Omega=0$.
3. The shared finite-temperature retrieval bath is not memory-label
   preserving. A nonzero transverse field increases cross-memory mixing in
   this benchmark.
4. In the two-cat extension, perfect global-parity feedback can retain each
   stored cat above $0.930354$ within a $0.25/\gamma$ cycle while an unresolved
   error followed by fixed $Z_1$ correction reverses the relative memory phase
   for three of six error sites. Uniform unknown error locations therefore
   erase inter-memory coherence after one corrected event.

## Claims not supported

- No classical or quantum advantage is established.
- No capacity or large-$N$ scaling claim is supported.
- The negative static-field result does not rule out schedules, feedback, or
  reservoir engineering.
- The matched quantum jumps are not a microscopic Davies bath of the full
  controlled Hamiltonian when $\Omega\ne0$.

Full methods, derivations, figures, and limitations are in
[EXPERIMENT_LOG.md](EXPERIMENT_LOG.md).
