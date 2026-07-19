# Classical benchmark reproducibility and scope audit

## Question being answered

Reviewer 2 correctly notes that a reader cannot reproduce the six-spin benchmark from a success curve alone. The benchmark needs the seed patterns, all operational targets, the full coupling matrix, the energy and time conventions, the decoder, and the treatment of ties. The reviewer also notes that the nonzero transverse-field run is not a Davies evolution of the controlled Hamiltonian.

## Step 1: print the exact memory problem

The two seed patterns are

$$
\xi^A=(1,1,1,1,1,1),
\qquad
\xi^B=(1,1,1,-1,-1,-1).
$$

Because the zero-field pairwise Hamiltonian is invariant under global spin inversion, the operational target list is ordered as

$$
(\xi^A,\xi^B,-\xi^A,-\xi^B).
$$

The Hebbian matrix is computed with

$$
J_{ij}=\frac{1}{N}\sum_{\mu\in\{A,B\}}\xi_i^\mu\xi_j^\mu,
\qquad J_{ii}=0,
$$

and the energy convention is

$$
E(s)=-\frac12s^{\mathsf T}Js.
$$

The script writes the numerical $6\times6$ matrix to `data/hebbian_coupling_matrix.csv` and prints the same matrix in `data/summary.json`.

## Step 2: specify the stochastic dynamics

For site $i$, the continuous-time heat-bath rate is

$$
w_i(s)=\frac{\Gamma_{\rm G}}{1+\exp[\beta\Delta E_i(s)]},
$$

with $\beta=3$, $\Gamma_{\rm G}=1$, and readout time $t\Gamma_{\rm G}=4$. The resulting $64\times64$ transition matrix is archived as `data/classical_transition_matrix.csv`.

## Step 3: expose the decoder convention

The nominal decoder selects a nearest operational target,

$$
\widehat\mu(s)=\arg\min_\mu d_H(s,\xi^\mu).
$$

An `argmin` is set-valued at a tie. We therefore report three explicit scoring rules:

1. **fractional:** divide unit credit uniformly over all nearest labels;
2. **failure:** every non-unique decoder result receives zero credit;
3. **lowest index:** deterministically choose the first label in the printed order.

The third convention is intentionally included to show the bias created by an arbitrary deterministic tie-break. The first two are the scientifically meaningful symmetric conventions.

## Step 4: interpret, do not overclaim

The zero-field quantum population construction remains an exact embedding of the same classical transition matrix. The nonzero-$\Omega$ experiment uses jumps fixed at $\Omega=0$ while adding $-\Omega\sum_iX_i$ to the Hamiltonian. It is therefore only an algorithmic coherent perturbation of a fixed Markov process. It is not a thermodynamically consistent Davies bath for $H(\Omega)$.

Accordingly, the revision removes this scan from the central physical evidence. It may remain as a clearly labeled appendix negative control, but it cannot support a general statement that transverse coherent control is detrimental or useless.

## Outputs

- `data/tie_convention_recall.csv`: all radii and three tie rules;
- `data/hebbian_coupling_matrix.csv`: exact couplings;
- `data/classical_transition_matrix.csv`: machine-readable channel;
- `data/summary.json`: complete definitions and per-target results;
- `figures/tie-convention-audit.png`: sensitivity to tie handling.

![Tie convention audit](figures/tie-convention-audit.png)

## Numerical result

The three curves coincide to machine precision at every radius. This is not because tie handling was omitted: the script constructs all three decoder score matrices independently. For this particular four-target set, every one of the 64 measured bit strings has a unique nearest operational target. The audit therefore turns a hidden convention into a verified invariance of this dataset; it does not imply that tie rules are irrelevant for other pattern sets.

The mean decoded-label success for $r=0,1,2$ is respectively $0.8803065543$, $0.6061862836$, and $0.3832789950$. All four targets agree to floating-point precision. The full results extend through $r=6$ in the CSV file.

## Verification and environment

The run used `C:\Users\sidne\anaconda3\python.exe` because the shell-default MSYS Python and the bundled document runtime do not contain SciPy, Matplotlib, and pytest together. Three tests pass:

- decoder score columns are nonnegative and never exceed unit mass;
- the fractional and deterministic decoders conserve unit score mass;
- the archived coupling matrix is symmetric and has zero diagonal.
