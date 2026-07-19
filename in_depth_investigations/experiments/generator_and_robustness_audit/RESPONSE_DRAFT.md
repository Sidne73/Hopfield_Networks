# Point-by-point response draft: generator and robustness issues

## Reviewer 1, comment 2: noncommuting generators

We agree that the isolated-dephasing cadence proof cannot be applied without
qualification to the combined retrieval-plus-dephasing model. We now explicitly
define $\mathcal{L}_{\mathrm{ret}}$ and $\mathcal{L}_\phi$ and report

$$
\|[\mathcal{L}_{\mathrm{ret}},\mathcal{L}_\phi]\|_F=21.5441.
$$

The numerical trajectories use the exact combined propagator
$e^{t(\mathcal{L}_{\mathrm{ret}}+\mathcal{L}_\phi)}$ between feedback events.
We added a Lie-versus-Strang convergence audit: at cycle length $0.25$, the
representative one-step trace-distance errors are $0.04929$ and $0.01091$,
respectively. We have narrowed the analytic theorem to isolated dephasing and
now label the combined-model cadence dependence as numerical evidence only.

## Reviewer 1, comment 5: underspecified Davies generator

We have fully specified the generator. The Hamiltonian energies and
degeneracies are $(-3,2)$, $(-1,6)$, $(1,6)$, and $(3,2)$. The jump definition
is

$$
A_{i,a}(\Delta)=\sum_{E'-E=\Delta}\Pi_{E'}\sigma_i^a\Pi_E,
\qquad
L_{i,a,\Delta}=\sqrt{G_a(\Delta)}A_{i,a}(\Delta),
$$

with

$$
G_a(\Delta)=\frac{\Gamma_a}{1+e^{\beta\Delta}},
\quad
G_a(0)=\frac{\Gamma_a}{2},
\quad
\frac{G_a(\Delta)}{G_a(-\Delta)}=e^{-\beta\Delta}.
$$

At the reported point $\beta=4$ and
$\Gamma_X=\Gamma_Y=\Gamma_Z=1$. The allowed frequencies are $\pm2$ in the
$X$ sector, $0,\pm4$ in the $Y$ sector, and $\pm2$ in the $Z$ sector. We now
provide all rates, a full transition list, one explicit jump matrix, and binary
archives of all 28 jumps and the $256\times256$ Liouvillian. The Gibbs residual
is $6.89\times10^{-16}$ and the numerical nullity is one. We also state the
weak-coupling, Born, Markov, flat-prefactor KMS, and full-secular assumptions.
The rate law is now described accurately as phenomenological and
KMS-compatible, not hardware-derived.

## Reviewer 2, comment 3: Hopfield versus stabilizer assistance

We agree and have rewritten the model as

$$
H(\lambda)=H_{\mathrm{Hebb}}+\lambda H_{\mathrm{stab}}.
$$

The $\lambda$ sweep separates the two mechanisms. At $\lambda=0$, the peak
classical-label population rises from $0.716434$ to $0.850710$, but cat fidelity
never exceeds the input and ends at $0.422487$. At $\lambda=1$, peak cat
fidelity reaches $0.850328$. We therefore use the scope-limited term
“stabilizer-assisted Hopfield toy model.”

## Reviewer 2, comment 7: rates, degeneracies, and primitivity

We added a complete parameter and transition table, including $G(0)$ and all
degeneracies. The full local $X/Y/Z$ generator has a one-dimensional numerical
kernel at thresholds from $10^{-8}$ through $10^{-12}$ and a unique Gibbs
fixed point. The next singular value is $1.23493\times10^{-3}$. Thus the model
is primitive at finite temperature and does not have multiple asymptotic
memory attractors. We now state that all recall is finite-time metastable
retrieval and have removed any implication of asymptotic associative basins
from this part of the argument.

## Reviewer 2, comment 8: the bath itself repairs phase errors

We decomposed the bath into $X$, $Y$, and $Z$ sectors and swept their rates. The
$X$ sector alone performs computational-population retrieval: it raises peak
correct-label population to $0.850710$. Under the added phase channel it does
not improve cat fidelity, which falls to $0.424546$ at $t=8$. Adding a $Z$
sector at unit rate raises peak cat fidelity to $0.768153$ without changing the
label peak. The $Y$ sector combines bit and phase action and increases
inter-label mixing in this model. We now report
$\Gamma_X$, $\Gamma_Y$, $\Gamma_Z$, and $\kappa_\phi$ separately rather than
calling their sum “retrieval.”

## Reviewer 2, comment 16: independent validation

We added 11 automated tests and machine-readable archives. The analytic
dephasing law $e^{-8\kappa_\phi t}$ agrees with numerical evolution to
$1.67\times10^{-16}$; dense and Krylov propagation agree to
$1.53\times10^{-16}$. We also compare a separately diagonalized Liouvillian
propagator with the Krylov result: the error is $1.71\times10^{-15}$ and the
eigenvector condition number is $8.76$. The exact
$16$-dimensional feedback-cycle Choi matrix has
trace-preservation residual $2.11\times10^{-15}$ and minimum eigenvalue
$-4.39\times10^{-16}$. We archive the Hamiltonian, all jumps, the Liouvillian,
raw CSV tables, source code, tests, and the numerical environment.

## Reviewer 2, comment 19: asymmetric, correlated, and coherent phase noise

We added independent local rates, correlated $Z$-string jumps, and coherent
$Z$ drift. We enumerate all eight odd-$Z$ parity corrections. For Pauli noise
this is a finite maximum-likelihood coset decoder; for coherent drift it is only
the best recovery in that finite class. In the right-pair-dominant case, fixed
$Z_1$ gives $F_e=0.501144$ at $t=8$, whereas the noise-adapted correction gives
$F_e=0.663140$. Undetected correlated logical errors cannot be repaired by the
single parity record. We did not run an SDP for arbitrary CPTP recovery and now
say so explicitly; the finite decoder is not presented as a global channel
optimum. The seven targeted cases are not a disorder ensemble, so we do not
claim disorder-averaged performance.

## Reviewer 2, comment 21: logical splitting and model-specific mixing

We added $\delta Z_L$ with $Z_L=Z_1Z_3$ and compared the original local bath
with an energy-resolved two-body bath whose couplings all commute with $Z_L$.
We propagated both initial labels, not only the energetically disfavored one.
The symmetry-preserving bath retains correct-minus-wrong contrast $0.999665$
for either exact memory across the sweep. We also tested bit-flip-corrupted cues
for both labels. Correct-label population rises only from $0.716434$ to
$0.727268$, symmetrically for $A$ and $B$. Those cues expose the tradeoff: a
bath that exactly preserves $Z_L$ cannot repair error components that changed
$Z_L$. We therefore present this as a symmetry control establishing that local
coupling choices cause the mixing, not as a complete protected-recall protocol.
The control is explicitly nonprimitive and changes the model.

## Reviewer 2, comment 22: transverse-field inconsistency

We agree. For every $\Omega$ we rebuilt the projectors, Bohr frequencies, and
jumps of $H_\Omega$. The frozen generator fails the Gibbs test as soon as
$\Omega\neq0$: its residual is $0.0764$ at $\Omega=0.05$ and $0.383$ at
$\Omega=0.2$. The rebuilt generator gives residuals near $10^{-13}$ and produces
quantitatively different fidelity curves. Rebuilding is practical for four
qubits. However, an arbitrarily small field splits degeneracies and changes the
full-secular jump count, so the $\Omega\rightarrow0$ crossover requires partial
secularization when splittings approach linewidths. We recommend removing the
old frozen-generator scan from the main evidence and replacing it with a
rebuilt or partial-secular study; any frozen scan should be labeled only as an
algorithmic perturbation.
