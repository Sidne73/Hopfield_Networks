# Four-qubit quantum Hopfield simulation

This document describes the physical model and its implementation in
[qhn_simulator.py](qhn_simulator.py). It defines the stored states, Hamiltonian,
thermal jump operators, random initial density matrices, and fidelity
calculation used by the simulation.

## 1. Classical Hopfield networks

A classical Hopfield network contains $N$ binary neurons or spins,

$$
s_i\in\{-1,+1\},\qquad i=1,\ldots,N.
$$

The network is assigned an energy function

$$
E(\mathbf{s})
=-\frac{1}{2}\sum_{i\ne j}J_{ij}s_i s_j-\sum_i h_i s_i.
$$

The couplings $J_{ij}$ are chosen so that desired binary patterns are local
minima of this energy. For patterns $\boldsymbol{\xi}^{\mu}$, the usual Hebbian
prescription is

$$
J_{ij}=\frac{1}{N}\sum_{\mu}\xi_i^{\mu}\xi_j^{\mu},
\qquad J_{ii}=0.
$$

During an update, each spin tends to align with its effective local field,
usually lowering the energy. A noisy or incomplete input can consequently
relax toward a nearby stored pattern. The network is therefore an
*associative memory*: it retrieves a complete pattern from a partial cue.

With one Hebbian pattern and no external field, the transformation
$s_i\mapsto-s_i$ leaves the energy unchanged. The pattern and its inverse are
then degenerate. The present quantum version uses a different construction
that selects one unique pure memory.

## 2. Quantum generalization

There is no single unique definition of a quantum Hopfield network. A common
idea is to replace classical configurations by states in a Hilbert space and
to encode memories as low-energy states of a Hamiltonian. Here the neurons are
four qubits:

$$
\mathcal H=(\mathbb C^2)^{\otimes4},
\qquad \dim\mathcal H=16.
$$

The stored memory is a pure state

$$
\lvert\psi_{\mathrm{mem}}\rangle
=\sum_{z\in\{0,1\}^4}c_z\lvert z\rangle.
$$

When several coefficients $c_z$ are nonzero, the state can contain
computational-basis coherence. Its density matrix is

$$
\rho_{\mathrm{mem}}
=\lvert\psi_{\mathrm{mem}}\rangle
 \langle\psi_{\mathrm{mem}}\rvert,
$$

whose off-diagonal entries are $c_zc_{z'}^*$. If the state cannot be factored
into four independent one-qubit states, it is entangled.

### 2.1 Stabilizer memory Hamiltonian

Each selectable memory is a stabilizer state. Four independent, mutually
commuting Pauli strings $K_\mu$ are chosen so that

$$
K_\mu\lvert\psi_{\mathrm{mem}}\rangle
=\lvert\psi_{\mathrm{mem}}\rangle,
\qquad \mu=1,\ldots,4.
$$

The memory Hamiltonian is

$$
\boxed{
H=-J\sum_{\mu=1}^{4}K_\mu
},
\qquad J>0.
$$

Every stabilizer has eigenvalues $k_\mu=\pm1$. The stored state has
$k_\mu=+1$ for all four stabilizers and energy $E_0=-4J$. Because the four
stabilizers are independent, this common eigenstate is unique. Violating one
stabilizer costs an energy $2J$.

The selectable memories are:

| Name | Stored pure state | Stabilizers $K_1,K_2,K_3,K_4$ |
|---|---|---|
| Product | $\lvert0011\rangle$ | $Z_1,Z_2,-Z_3,-Z_4$ |
| Coherent cat | $(\lvert0011\rangle+\lvert1100\rangle)/\sqrt2$ | $Z_1Z_2,-Z_2Z_3,Z_3Z_4,X_1X_2X_3X_4$ |
| GHZ+ | $(\lvert0000\rangle+\lvert1111\rangle)/\sqrt2$ | $Z_1Z_2,Z_2Z_3,Z_3Z_4,X_1X_2X_3X_4$ |
| Linear cluster | $\lvert C_4\rangle$ | $X_1Z_2,Z_1X_2Z_3,Z_2X_3Z_4,Z_3X_4$ |

The four-qubit linear cluster state is defined by

$$
\boxed{
\lvert C_4\rangle
=CZ_{12}CZ_{23}CZ_{34}\lvert+\rangle^{\otimes4}
=\frac{1}{4}\sum_{x_1,x_2,x_3,x_4\in\{0,1\}}
(-1)^{x_1x_2+x_2x_3+x_3x_4}
\lvert x_1x_2x_3x_4\rangle
},
$$

where $\lvert+\rangle=(\lvert0\rangle+\lvert1\rangle)/\sqrt2$ and
$CZ_{ij}$ is a controlled-$Z$ gate acting on neighboring qubits $i$ and $j$.
Thus it is the graph state associated with the chain $1-2-3-4$.

An omitted site carries the identity. For example,
$Z_1Z_2=Z\otimes Z\otimes I\otimes I$.

This is a small parent-Hamiltonian model of quantum associative relaxation.
It stores one pure state at a time; it is not meant to represent every proposed
quantum Hopfield architecture.

## 3. Lindblad dynamics

The qubits interact with a thermal environment, so the state is generally
described by a density matrix rather than a state vector. In units with
$\hbar=1$, its evolution obeys the
Gorini--Kossakowski--Sudarshan--Lindblad equation

$$
\boxed{
\frac{d\rho}{dt}
=-i[H,\rho]
+\sum_a\left(
L_a\rho L_a^\dagger
-\frac12\{L_a^\dagger L_a,\rho\}
\right)
}.
$$

The commutator describes coherent Hamiltonian evolution. The remaining terms
form the dissipator. Lindblad form guarantees that an initially physical state
remains Hermitian, positive semidefinite, and trace one.

### 3.1 Local system--bath couplings

The bath couples locally to each qubit through all three single-site Pauli
operators,

$$
S_{i,\alpha}=\sigma_i^\alpha,
\qquad i=1,\ldots,4,
\qquad \alpha\in\{x,y,z\}.
$$

To construct a thermal dissipator, these local operators are decomposed into
components with definite energy change. Write the Hamiltonian spectral
decomposition as

$$
H=\sum_\epsilon \epsilon\,\Pi_\epsilon,
$$

where $\Pi_\epsilon$ projects onto the complete, possibly degenerate,
energy-$\epsilon$ eigenspace.

For a system-energy change $\Delta=E_f-E_i$, define

$$
\boxed{
A_{i,\alpha}(\Delta)
=\sum_{E_f-E_i=\Delta}
\Pi_{E_f}S_{i,\alpha}\Pi_{E_i}
}.
$$

This operator maps the energy-$E_i$ sector into the energy-$E_f$ sector. The
simulation uses the bounded heat-bath or Glauber rate

$$
r_{\beta_c}(\Delta)
=\frac{\gamma}{1+e^{\beta_c\Delta}},
$$

and the jump operators are

$$
\boxed{
L_{i,\alpha,\Delta}
=\sqrt{r_{\beta_c}(\Delta)}\,A_{i,\alpha}(\Delta)
}.
$$

The constant $\gamma$ sets the dissipative time scale, and time is plotted in
units of $1/\gamma$. Downhill transitions have $\Delta<0$ and are favored at
positive $\beta_c$; uphill transitions are thermally suppressed.

The forward and reverse rates satisfy

$$
\frac{r_{\beta_c}(\Delta)}{r_{\beta_c}(-\Delta)}
=e^{-\beta_c\Delta}.
$$

This is detailed balance. It makes the Gibbs state

$$
\boxed{
\rho_c=\frac{e^{-\beta_c H}}{Z_c},
\qquad
Z_c=\operatorname{Tr}(e^{-\beta_c H})
}
$$

a stationary state of the Lindblad equation. The $\Delta=0$ components are
retained and describe mixing or dephasing inside degenerate energy sectors.

The bare couplings $S_{i,\alpha}$ are site-local. Their energy-resolved
components can appear nonlocal after projection onto interacting eigenspaces;
this is the standard global energy resolution of a thermal Davies-type
generator for an interacting system.

### 3.2 Ambient computational-basis noise

The engineered bath is deliberately designed to cool the system into the
selected memory. A second, uncontrolled ambient bath is added independently.
The complete equation is

$$
\boxed{
\frac{d\rho}{dt}
=-i[H,\rho]
+\mathcal D_c^{(\beta_c)}[\rho]
+\mathcal D_a^{(\beta_a)}[\rho]
}.
$$

The ambient bath contains two distinct physical effects.

#### Thermal relaxation and excitation

Each physical qubit is assigned a reference computational-basis splitting
$\omega$, with $\lvert0\rangle$ below $\lvert1\rangle$. The local lowering and
raising operators are

$$
\sigma_i^-=\lvert0\rangle_i\langle1\rvert,
\qquad
\sigma_i^+=\lvert1\rangle_i\langle0\rvert.
$$

The corresponding ambient jump operators are

$$
\boxed{
L_{i,-}^{(a)}
=\sqrt{\frac{\kappa_1}{1+e^{-\beta_a\omega}}}\,\sigma_i^-,
\qquad
L_{i,+}^{(a)}
=\sqrt{\frac{\kappa_1}{1+e^{+\beta_a\omega}}}\,\sigma_i^+
}.
$$

Their rate ratio obeys

$$
\frac{\Gamma_\uparrow}{\Gamma_\downarrow}
=e^{-\beta_a\omega}.
$$

Thus $\beta_a$ is the ambient inverse temperature. The code fixes
$\omega=1$, so only the dimensionless product $\beta_a\omega$ appears.
The parameter $\kappa_1$ controls the overall ambient population-relaxation
scale.

If this thermal ambient channel acted alone, its unique stationary state would
be the product Gibbs state

$$
\boxed{
\tau_a
=\left[
\frac{
\lvert0\rangle\langle0\rvert
+e^{-\beta_a\omega}\lvert1\rangle\langle1\rvert
}{
1+e^{-\beta_a\omega}
}
\right]^{\otimes4}
}.
$$

#### Pure computational-basis dephasing

Independent phase noise is represented by

$$
\boxed{
L_{i,\phi}^{(a)}=\sqrt{\kappa_\phi}\,Z_i
}.
$$

It leaves every computational-basis population unchanged while damping an
off-diagonal matrix element according to

$$
\rho_{z,z'}(t)
=e^{-2\kappa_\phi d_H(z,z')t}\rho_{z,z'}(0)
$$

when it acts alone. Here $d_H(z,z')$ is the Hamming distance between the two
bit strings. The cat coherence between $\lvert0011\rangle$ and
$\lvert1100\rangle$ has $d_H=4$ and therefore decays as
$e^{-8\kappa_\phi t}$.

Pure dephasing exchanges no energy and consequently has no intrinsic
temperature. Its strength is controlled by $\kappa_\phi$, while $\beta_a$
controls only the ambient excitation/relaxation balance. A temperature
dependence for $\kappa_\phi$ would require an additional microscopic model for
the bath's zero-frequency spectral density.

Using the standard notation

$$
\mathcal D[L](\rho)
=L\rho L^\dagger-\frac12\{L^\dagger L,\rho\},
$$

the ambient dissipator implemented in the code is

$$
\boxed{
\mathcal D_a^{(\beta_a)}[\rho]
=\sum_{i=1}^{4}
\left(
\mathcal D[L_{i,-}^{(a)}](\rho)
+\mathcal D[L_{i,+}^{(a)}](\rho)
+\mathcal D[L_{i,\phi}^{(a)}](\rho)
\right)
}.
$$

### 3.3 Numerical propagation

The complete density matrix has $16^2=256$ complex entries. The code stacks
its columns into a vector,

$$
\lvert\rho\rangle\!\rangle=\operatorname{vec}(\rho),
$$

and rewrites the master equation as

$$
\frac{d}{dt}\lvert\rho\rangle\!\rangle
=\mathcal L\lvert\rho\rangle\!\rangle.
$$

SciPy evaluates the action of $e^{t\mathcal L}$ on all initial density
matrices. No population-only reduction is made: all off-diagonal coherences
are propagated.

## 4. Random initial density matrices

The app offers two standard random ensembles. A fixed seed is used so changing
$\beta_c$, $\beta_a$, the noise rates, or the memory compares the same initial
conditions.

### 4.1 Haar-random pure states

Generate a complex vector $z\in\mathbb C^{16}$ with entries

$$
z_j=x_j+i y_j,
\qquad
x_j,y_j\sim\mathcal N(0,1),
$$

then normalize it:

$$
\lvert\phi\rangle=\frac{z}{\sqrt{z^\dagger z}},
\qquad
\rho_0=\lvert\phi\rangle\langle\phi\rvert.
$$

The rotational invariance of the complex Gaussian makes
$\lvert\phi\rangle$ Haar distributed on the complex unit sphere. The outer
product is automatically Hermitian and positive semidefinite, has trace one,
and has rank one. Its purity is
$\operatorname{Tr}(\rho_0^2)=1$.

### 4.2 Ginibre random mixed states

Generate a $16\times16$ complex matrix $G$ whose real and imaginary parts are
independent standard normal variables, then define

$$
\boxed{
\rho_0=\frac{GG^\dagger}
{\operatorname{Tr}(GG^\dagger)}
}.
$$

The matrix $GG^\dagger$ is Hermitian and positive semidefinite by construction,
and the denominator normalizes its trace. A square $G$ gives a full-rank state
with probability one. This samples the Hilbert--Schmidt ensemble of density
matrices. There is no unique uniform distribution over all mixed states.

In summary, the first method samples a random state vector and produces a
rank-one pure density matrix. The second samples a random positive matrix and
usually produces a full-rank mixed state. Both satisfy Hermiticity, positivity,
and unit trace without post-selection.

## 5. Fidelity and the new stationary state

### 5.1 Stored-state fidelity

Using the squared convention, the Uhlmann fidelity between two general density
matrices is

$$
F(\rho,\sigma)
=\left[
\operatorname{Tr}
\sqrt{\sqrt{\rho}\,\sigma\sqrt{\rho}}
\right]^2.
$$

Because the stored state is pure,
$\sigma=\lvert\psi_{\mathrm{mem}}\rangle\langle\psi_{\mathrm{mem}}\rvert$,
this reduces to

$$
\boxed{
F(t)
=\langle\psi_{\mathrm{mem}}\rvert
\rho(t)
\lvert\psi_{\mathrm{mem}}\rangle
}.
$$

This is the probability that a projective test finds the system in the stored
state. It lies between zero and one and is sensitive to coherence. For example,
an incoherent mixture of $\lvert0011\rangle$ and $\lvert1100\rangle$ is not
the same memory as their coherent cat superposition.

### 5.2 Engineered bath alone

With no ambient noise, the thermal equilibrium fidelity is

$$
F_c
=\langle\psi_{\mathrm{mem}}\rvert
\rho_c
\lvert\psi_{\mathrm{mem}}\rangle.
$$

Since the memory is the nondegenerate ground state with $E_0=-4J$,

$$
F_c
=\frac{e^{-\beta_c E_0}}{Z_c}
=\frac{e^{4\beta_c J}}{Z_c}.
$$

The four independent stabilizers each have eigenvalue $+1$ or $-1$, so the
partition function factorizes:

$$
Z_c=(2\cosh\beta_c J)^4.
$$

Thus every selectable memory has

$$
\boxed{
F_c
=\left(
\frac{1}{1+e^{-2\beta_c J}}
\right)^4
}.
$$

At infinite temperature, $\beta_c=0$, this gives $F_c=1/16$, as
expected for the maximally mixed state in a 16-dimensional Hilbert space. As
$\beta_c\rightarrow\infty$, it approaches one. With $J=1$ and $\beta_c=2$,
$F_c\approx0.9300$.

All selectable memories share this equilibrium value because their stabilizer
Hamiltonians have the same energy spectrum. Their transient trajectories need
not be identical: the stabilizer geometry, local bath matrix elements, initial
coherences, and entanglement structure affect the relaxation rates.

### 5.3 Both baths: a nonequilibrium steady state

The control bath prefers $\rho_c$, while the ambient thermal channel prefers
$\tau_a$ and the dephasing channel prefers the set of
computational-basis-diagonal states. In general,

$$
\mathcal D_a(\rho_c)\ne0,
\qquad
\mathcal D_c(\tau_a)\ne0.
$$

The baths therefore do not share a stationary state. When
$\beta_c\ne\beta_a$, there is no reason to expect a Gibbs state at an
intermediate temperature. Instead the system reaches a nonequilibrium steady
state $\rho_{\mathrm{ss}}$ defined exactly by

$$
\boxed{
\mathcal L_{\mathrm{tot}}\rho_{\mathrm{ss}}=0,
\qquad
\operatorname{Tr}(\rho_{\mathrm{ss}})=1
},
$$

where

$$
\mathcal L_{\mathrm{tot}}
=-i[H,\,\cdot\,]
+\mathcal D_c^{(\beta_c)}
+\mathcal D_a^{(\beta_a)}.
$$

After column-vectorizing the density matrix, the code solves

$$
\mathbf L_{\mathrm{tot}}
\lvert\rho_{\mathrm{ss}}\rangle\!\rangle=0
$$

with one row replaced by the trace-one constraint. This gives the exact
stationary density matrix for the finite four-qubit model. Its fidelity is

$$
\boxed{
F_{\mathrm{ss}}
=\langle\psi_{\mathrm{mem}}\rvert
\rho_{\mathrm{ss}}
\lvert\psi_{\mathrm{mem}}\rangle
}.
$$

There is generally no simpler closed form because the engineered and ambient
superoperators do not commute. A controlled weak-noise expansion can still be
derived. Scale the ambient dissipator by a small parameter $\lambda$:

$$
\mathcal L_{\mathrm{tot}}
=\mathcal L_c+\lambda\mathcal L_a.
$$

Writing

$$
\rho_{\mathrm{ss}}
=\rho_c+\lambda\,\delta\rho+O(\lambda^2)
$$

and matching first order gives

$$
\boxed{
\mathcal L_c(\delta\rho)
=-\mathcal L_a(\rho_c),
\qquad
\operatorname{Tr}(\delta\rho)=0
}.
$$

On the trace-zero subspace this can be written using the Drazin pseudoinverse
$\mathcal L_c^\#$:

$$
\boxed{
\delta\rho
=-\mathcal L_c^\#\mathcal L_a(\rho_c)
}.
$$

Consequently,

$$
F_{\mathrm{ss}}
=F_c
-\lambda
\langle\psi_{\mathrm{mem}}\rvert
\mathcal L_c^\#\mathcal L_a(\rho_c)
\lvert\psi_{\mathrm{mem}}\rangle
+O(\lambda^2).
$$

This shows why the correction depends on the memory rather than only on its
energy spectrum.

There is an important exact special case. For the product memory
$\lvert0011\rangle$, the control Gibbs state is computational-basis diagonal,
and therefore

$$
\mathcal D_\phi(\rho_c)=0.
$$

Pure dephasing alone does not alter its stationary state or fidelity. For the
cat, GHZ, and cluster memories, $\mathcal D_\phi(\rho_c)\ne0$, so dephasing
competes directly with the coherence that identifies the stored state.

In the strong-dephasing limit, $\rho_{\mathrm{ss}}$ becomes approximately
diagonal in the computational basis. For cat and GHZ memories, a diagonal
mixture cannot reproduce the phase relation and its fidelity cannot exceed
$1/2$. The cluster state has equal-magnitude support on all 16 basis states, so
any completely diagonal state has cluster fidelity exactly $1/16$.

### 5.4 Exact stationary-state comparison

For the parameters used in the comparison plot,

$$
\beta_c=2,\quad
\beta_a=0.5,\quad
\kappa_1=0.08\gamma,\quad
\kappa_\phi=0.12\gamma,\quad
J=\omega=\gamma=1,
$$

the linear stationary-state solve gives:

| Memory | Control-only $F_c$ | Two-bath $F_{\mathrm{ss}}$ | Mean at $t=8/\gamma$ |
|---|---:|---:|---:|
| Product $\lvert0011\rangle$ | 0.929973 | 0.861669 | 0.861669 |
| Coherent cat | 0.929973 | 0.686303 | 0.686053 |
| GHZ+ | 0.929973 | 0.686513 | 0.686259 |
| Linear cluster | 0.929973 | 0.654760 | 0.654759 |

The final column is the simulated mean over 32 Haar-random initial pure states.
Its agreement with the independently solved $F_{\mathrm{ss}}$ validates the
steady-state calculation. The small cat and GHZ differences at finite time are
residual relaxation error.

## 6. Fidelity plots

### 6.1 Engineered bath without ambient noise

The following simulations use eight Haar-random pure initial states,
$J=\gamma=1$, $\beta_c=2$, and $\kappa_1=\kappa_\phi=0$. Every solid line represents one full
density-matrix evolution. The dashed line is the analytic Gibbs limit.

### Product memory

![Fidelity evolution toward the product memory](figures/fidelity-product-0011.png)

The product memory $\lvert0011\rangle$ is stabilized by four one-site $Z$
terms. Local bath operators connect its stabilizer sectors directly, producing
rapid relaxation.

### Coherent cat memory

![Fidelity evolution toward the coherent cat memory](figures/fidelity-coherent-cat.png)

The cat target
$(\lvert0011\rangle+\lvert1100\rangle)/\sqrt2$ stores the original pattern
and its inverse as one coherent quantum memory. High fidelity requires the
correct off-diagonal coherence, not only the correct computational-basis
populations.

### Linear cluster memory

![Fidelity evolution toward the linear cluster state](figures/fidelity-linear-cluster.png)

The cluster target distributes entanglement across a four-site chain. It has
the same equilibrium fidelity as the other memories but a different stabilizer
geometry and transient response.

### 6.2 Mean fidelity with both baths

The next figure places all four memories under identical engineered and
ambient noise. Each curve is the mean over 32 Haar-random initial states; its
matching horizontal dotted line is the exact $F_{\mathrm{ss}}$ obtained from
the Liouvillian null space.

![Mean fidelity for all memories with engineered and ambient noise](figures/mean-fidelity-all-memories-ambient.png)

The product state is substantially more robust because computational-basis
dephasing cannot damage it directly. The coherent memories settle at lower
fidelities even though their control Hamiltonians remain isospectral.

### 6.3 Isolating pure dephasing

To isolate the coherence effect, this scan sets $\kappa_1=0$ and varies only
$\kappa_\phi$. Every point is an exact stationary-state solve rather than a
finite-time estimate.

![Steady fidelity versus computational-basis dephasing](figures/steady-fidelity-vs-dephasing.png)

The product-memory curve remains exactly at the control Gibbs value. Cat and
GHZ coincide for this symmetric dephasing model, while the cluster memory is
more fragile because its defining coherence is distributed over all 16
computational states.

The figures can be regenerated after modifying the model with:

    python generate_figures.py

## 7. Scope of the model

This simulation demonstrates that a detailed-balance Lindblad bath can retrieve
a coherent or entangled pure memory by cooling toward a Hamiltonian whose
unique ground state is that memory. It explicitly propagates density-matrix
coherences and compares product, cat, GHZ, and cluster memories.

It remains an intentionally small first model. Four qubits can be simulated
exactly, the memories are supplied through designed stabilizer Hamiltonians,
and only one memory is loaded at a time. Capacity, competing memories, basins
of attraction, imperfect cues, non-Markovian baths, and scalable parent
Hamiltonians require extensions beyond this example.
