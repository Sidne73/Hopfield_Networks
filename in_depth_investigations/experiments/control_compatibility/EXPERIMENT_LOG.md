# Experiment: when parity feedback preserves labels but loses quantum memory

## 1. Question

The earlier parity controller almost perfectly protected one cat memory. This
experiment asks a stricter question:

> If several orthogonal cat states are stored, can the same controller protect
> both the individual memory labels and coherent superpositions of those
> memories?

The distinction is essential. A protocol may preserve every stored basis
state when tested separately and still fail as a quantum memory.

## 2. Stored-memory manifold

For a four-bit string $x$, define its complement by

$$
\bar x=x\oplus1111
$$

and its plus-cat state by

$$
|C_x^+\rangle
=\frac{|x\rangle+|\bar x\rangle}{\sqrt2}.
$$

We use four orthogonal stored memories:

$$
x\in\{0000,0011,0101,0110\}.
$$

All satisfy

$$
X_1X_2X_3X_4|C_x^+\rangle=|C_x^+\rangle.
$$

The equal coherent superposition is

$$
|\Psi_{\mathcal M}\rangle
=\frac12\sum_{\mu=1}^{4}|C_\mu^+\rangle.
$$

Testing $|C_\mu^+\rangle$ individually measures classical-label retention.
Testing $|\Psi_{\mathcal M}\rangle$ measures whether the complete quantum
memory manifold is preserved.

## 3. Exact finite-time dephasing channel

For one qubit with Lindblad operator

$$
L=\sqrt{\gamma_\phi}Z,
$$

the master equation

$$
\dot\rho=\gamma_\phi(Z\rho Z-\rho)
$$

has the exact finite-time Pauli-channel form

$$
\mathcal E_\tau(\rho)
=(1-p)\rho+pZ\rho Z,
$$

with

$$
p=\frac{1-e^{-2\gamma_\phi\tau}}{2}.
$$

For four independent qubits, one cycle is a mixture over every error subset
$S\subseteq\{1,2,3,4\}$:

$$
\mathcal E_\tau^{(4)}(\rho)
=\sum_S p^{|S|}(1-p)^{4-|S|}Z_S\rho Z_S,
$$

where

$$
Z_S=\prod_{i\in S}Z_i.
$$

The code enumerates all 16 subsets, so no small-$p$ truncation is used.

## 4. Three recovery models

### 4.1 No recovery

Each branch retains $Z_S$. Odd-weight errors switch the $XXXX$ parity and
dephase an individual plus-cat toward an equal plus/minus mixture.

### 4.2 Parity-only feedback

The controller learns only whether $|S|$ is odd. When it is odd, it applies
$Z_1$. The residual operation is

$$
R_S=
\begin{cases}
Z_S,&|S|\text{ even},\\
Z_1Z_S,&|S|\text{ odd}.
\end{cases}
$$

Every $R_S$ contains an even number of $Z$ operators and therefore preserves
the positive $XXXX$ sector.

For a fixed cat memory, $R_S$ acts only as a sign:

$$
R_S|C_\mu^+\rangle=s_{S,\mu}|C_\mu^+\rangle.
$$

Thus its density matrix is perfectly preserved. But the sign depends on the
memory label $\mu$. An off-diagonal memory operator transforms as

$$
|C_\mu^+\rangle\langle C_\nu^+|
\longrightarrow
s_{S,\mu}s_{S,\nu}
|C_\mu^+\rangle\langle C_\nu^+|.
$$

Averaging over unknown error locations cancels these off-diagonal terms.

### 4.3 Environment-record upper bound

An oracle applies the exact $Z_S$ that occurred, so

$$
Z_SZ_S=I.
$$

This is not an ordinary recovery available from the four data qubits. The four
cats span the $[[4,2,2]]$ code stabilized by $XXXX$ and $ZZZZ$. Every single
$Z_i$ has the same stabilizer syndrome and the error spaces coincide,

$$
Z_i\mathcal M=Z_j\mathcal M.
$$

Moreover,

$$
P_{\mathcal M}Z_iZ_jP_{\mathcal M}
\not\propto P_{\mathcal M}
$$

for $i\ne j$. Therefore no post-noise system-only recovery can infer the
location and correct all $Z_i$ on an arbitrary state in $\mathcal M$. The
oracle instead assumes that an external monitor has recorded the complete
Pauli branch while the error occurred. It is an environment-assisted
trajectory-reversal upper bound.

## 5. Parameters

| Quantity | Value |
|---|---:|
| Physical dephasing rate | $\gamma_\phi=0.12\gamma$ |
| Feedback cycle | $\tau=0.25/\gamma$ |
| Total storage time | $8/\gamma$ |
| Stored memories | 4 |
| Error subsets per cycle | 16, exact |

This experiment isolates information retention. It intentionally omits
retrieval dynamics, which is studied separately using a common Hopfield
Hamiltonian.

## 6. Results

![Basis and superposition fidelities](figures/memory-compatibility-fidelities.png)

The left panel can give a misleadingly optimistic conclusion: parity feedback
preserves every stored cat when each is tested alone. The right panel reveals
that the same channel fails to preserve a coherent superposition of memory
labels.

![Pairwise coherence matrix](figures/pairwise-coherence-matrix.png)

The matrix shows which inter-memory coherences survive after $8/\gamma$. A
classical mixture would not contain these off-diagonal elements, so the loss
would be invisible to a benchmark based only on per-memory fidelities.

The exact numerical values are regenerated in
`data/compatibility_trajectories.csv`.

### How much external error-record information would be required?

The next figure interpolates between parity-only feedback and a complete
environment record. In each cycle the realized subset is supplied by an
external record with probability $r$; with probability $1-r$, the controller
knows only its parity.

$$
\mathcal E_r
=(1-r)\mathcal E_{\mathrm{parity}}
+r\mathcal E_{\mathrm{resolved}}.
$$

![Environment-record availability sweep](figures/syndrome-resolution-sweep.png)

This is not a system-syndrome or hardware model. It is an environment-record
resource curve: it quantifies the branch information an ideal bath monitor
would have to supply for the specified storage time. A realizable alternative
must either model such continuous monitoring or add physical redundancy so
the correctable errors occupy distinguishable syndrome spaces.

## 7. Interpretation

Parity feedback is a valid **classical-label protector** for this memory set,
but not a complete **quantum-manifold protector**. This is not a numerical
failure. The chosen code does not contain system-accessible information that
distinguishes the relevant error locations.

For a memory subspace projector $P_{\mathcal M}$ and physical errors $E_a$,
preservation of arbitrary superpositions requires

$$
P_{\mathcal M}E_a^\dagger E_bP_{\mathcal M}
=c_{ab}P_{\mathcal M}.
$$

The parity syndrome groups distinct $Z_i$ errors together even though their
residual actions differ inside $\mathcal M$. A controller for a multi-state
quantum associative memory must either continuously obtain a location record
from the environment or use a redundant/degenerate encoding in which the
correctable errors are distinguishable or act identically on the logical
memory.

## 8. Reproduction

Run

```powershell
C:\Users\sidne\anaconda3\python.exe run_experiment.py
C:\Users\sidne\anaconda3\python.exe -m pytest -q
```
