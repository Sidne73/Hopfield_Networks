# Superconducting-circuit hardware roadmap

**Purpose.** This document turns the four-data-qubit memory-compatibility test into a conservative superconducting-circuit experiment. It distinguishes demonstrated hardware primitives from proposed integration steps and from the assumptions of the accompanying break-even model. It does not claim that parameters reported on different processors can be combined in one device without further loss.

## 1. Executive recommendation

Use a surface-code-style cell with four data transmons $D_1,ldots,D_4$ and one central syndrome transmon $A$. The minimum experiment therefore needs five qubits. The first scientific target should not be “demonstrate error-corrected quantum memory.” It should be the sharper and experimentally discriminating statement:

> A repeated $XXXX$ parity check with fixed $Z_1$ feedback can improve retention of both stored memory labels while failing to protect the logical coherence between them.

This is a valuable experiment because a basis-fidelity-only benchmark would call the same controller successful. The device must consequently measure both:

1. memory-label populations; and
2. the complete logical Bloch vector, or preferably the logical process matrix, across the two-memory span.

The recommended implementation order is:

1. a standard four-CNOT ancilla parity map, because every error source is individually diagnosable;
2. the faster collective joint-parity map of Huai *et al.* after the scientific signal is established;
3. stroboscopic stabilizer pumping of the full two-memory space;
4. only then an analog or continuously driven realization.

The full source list is in `references_hardware.bib`.

## 2. The four-data-qubit memory is a one-logical-qubit code

The two target memories are

$$
|A_L\rangle
=\frac{|0000\rangle+|1111\rangle}{\sqrt2},
$$

and

$$
|B_L\rangle
=\frac{|0011\rangle+|1100\rangle}{\sqrt2}.
$$

Their two-dimensional span is the simultaneous $+1$ eigenspace of

$$
S_1=Z_1Z_2,
\qquad
S_2=Z_3Z_4,
\qquad
S_3=X_1X_2X_3X_4.
$$

Three independent stabilizers on four data qubits leave one encoded logical qubit. A convenient logical Pauli choice is

$$
\overline Z=Z_1Z_3,
\qquad
\overline X=X_3X_4,
\qquad
\overline Y=i\overline X\overline Z.
$$

These obey

$$
\overline Z|A_L\rangle=|A_L\rangle,
\qquad
\overline Z|B_L\rangle=-|B_L\rangle,
$$

and

$$
\overline X|A_L\rangle=|B_L\rangle.
$$

This algebra gives a direct laboratory separation between the two tasks:

- label retention is primarily a $\overline Z$-basis test;
- inter-memory coherence requires $\overline X$ and $\overline Y$ measurements.

The stabilizer structure is not speculative. Weight-four parity measurements on five-transmon layouts were demonstrated by [Takita *et al.* (2016)](https://doi.org/10.1103/PhysRevLett.117.210505), and [Gupta *et al.* (2024)](https://doi.org/10.1038/s41586-023-06846-3) used the closely related $[[4,2,2]]$ superconducting code in an encoded-state experiment with adaptive circuits.

## 3. Minimum chip and control stack

### 3.1 Five-transmon layout

Use four data transmons around a central syndrome transmon:

```text
          D1
           |
      D2 --A-- D3
           |
          D4
```

Each data--ancilla edge should have a tunable coupler or a calibrated microwave entangling interaction. Direct tunable couplers between $D_1$--$D_2$ and $D_3$--$D_4$ are desirable for the two pair interactions, but they are not mandatory: both $ZZ$ rotations can also be synthesized through the central ancilla.

The required control stack is:

- independent microwave $X/Y$ control for all transmons;
- virtual-$Z$ frame control;
- tunable two-qubit entangling gates or collective iSWAP-like interactions;
- fast dispersive readout of $A$ with minimal data-qubit dephasing;
- FPGA-level syndrome discrimination and conditional branching;
- active reset or conditional reset of $A$;
- final simultaneous data-qubit readout in arbitrary Pauli bases.

### 3.2 Why five qubits are enough for the first test

One ancilla can be reused sequentially for $S_1$, $S_2$, and $S_3$. This is slower than using three ancillas, but it minimizes calibration overhead. The experiment is already decisive with only the $S_3=XXXX$ check, because it directly tests the parity-only controller studied numerically.

The five-qubit device cannot identify which $Z_i$ occurred after the fact. All four single-$Z_i$ errors have the same $S_3$ syndrome in this code. That limitation is the physical content of the experiment, not a calibration defect.

## 4. Native $XXXX$ parity mapping

### 4.1 Standard four-CNOT map

Initialize the ancilla in $|0\rangle_A$. To measure $ZZZZ$, apply

$$
\operatorname{CNOT}_{D_1\rightarrow A},
\operatorname{CNOT}_{D_2\rightarrow A},
\operatorname{CNOT}_{D_3\rightarrow A},
\operatorname{CNOT}_{D_4\rightarrow A},
$$

then measure $A$ in the computational basis. For a computational basis state $|z_1z_2z_3z_4\rangle$, the ancilla becomes

$$
|z_1\oplus z_2\oplus z_3\oplus z_4\rangle_A.
$$

Therefore ancilla outcome 0 corresponds to $ZZZZ=+1$ and outcome 1 to $ZZZZ=-1$.

To measure $XXXX$, rotate every data qubit before and after the same map:

$$
H^{\otimes4}XXXXH^{\otimes4}=ZZZZ.
$$

The complete sequence is

```text
D1: --H--o---------------H--
         |
D2: --H-----o------------H--
            |
D3: --H--------o---------H--
               |
D4: --H-----------o------H--
                  |
 A: --|0>--X--X--X--X--MZ--
```

In a transmon processor, each CNOT can be compiled from a CZ plus one-qubit rotations. Tunable-coupler experiments have demonstrated a $60$ ns CZ with $99.76\%$ two-qubit interaction fidelity and a $30$ ns $ZZ$-free iSWAP with $99.87\%$ interaction fidelity [Sung *et al.* (2021)](https://doi.org/10.1103/PhysRevX.11.021058). These are primitive benchmarks, not the expected fidelity of a four-gate parity instrument.

If four entangling gates each had independent fidelity $f_{2q}$, the entangling-gate-only ceiling would scale approximately as

$$
F_{\mathrm{4gate}}\simeq f_{2q}^{4}.
$$

At $f_{2q}=0.9976$, this idealized product is about $0.9904$ before basis rotations, readout, leakage, spectator errors, and coherent accumulation. This estimate shows that a compiled parity map can in principle exceed the presently reported direct weight-four assignment fidelity, but only after careful correlated-error calibration.

### 4.2 Collective joint-parity map

[Huai *et al.* (2024)](https://doi.org/10.1038/s41467-024-47379-1) demonstrated a faster joint-parity measurement on a tunable-coupler superconducting processor. The weight-four unitary is built from two sequential collective two-data-plus-syndrome segments. For an $X$-basis weight-four measurement they reported:

- average parity fidelity $89.5\%$;
- $436$ ns parity-circuit time.

The corresponding $Z$-basis values were $90.4\%$ and $396$ ns; their reported average over $X$ and $Z$ procedures was $90.0\%$. A two-data-qubit joint-parity unitary achieved $95.0\%$ raw process fidelity in $79$ ns and $98.5\%$ after SPAM removal. The weight-four result is the appropriate conservative anchor for this proposal.

The collective sequence requires two pairs of data qubits to be brought successively into resonance with $A$ while tunable couplers equalize the effective interaction strengths. This reduces nominal circuit time but introduces calibration sensitivity to:

- simultaneous resonance errors;
- coupler-amplitude mismatch;
- transient phases during flux excursions;
- leakage into higher transmon levels;
- frequency crowding and spectator interactions.

The scientific experiment should first run with the standard map and then repeat with the collective map. Agreement between the two implementations would strongly reduce the chance that a coherence loss is a platform-specific gate artifact.

## 5. Conditional feedback, readout, reset, and latency

### 5.1 Feedback rule

Let the measured syndrome be $m_3=\pm1$. The parity-only controller is

$$
R(m_3)=
\begin{cases}
I,&m_3=+1,\\
Z_1,&m_3=-1.
\end{cases}
$$

On transmons, $Z_1$ should normally be a virtual-$Z$ frame update. This avoids an additional microwave pulse. The controller firmware must propagate that frame into all later $X/Y$ drives and into the sign of any effective $XXXX$ evolution. If the experiment requires a literal physical correction before an analog Hamiltonian interval, implement the equivalent calibrated phase shift rather than treating a software label as if it had changed the hardware Hamiltonian.

### 5.2 Readout anchors

[Andersen *et al.* (2019)](https://doi.org/10.1038/s41534-019-0185-4) used a $200$ ns readout pulse and a $400$ ns integration window with approximately $99\%$ assignment probability on a three-transmon feedback experiment. They measured less than $0.3\%$ probability of an unwanted phase error on data qubits from ancilla readout, but also observed deterministic measurement-induced phases that required virtual-$Z$ compensation.

A later independent device demonstrated $99.5\%$ two-state assignment fidelity with $140$ ns readout [Chen *et al.* (2023)](https://doi.org/10.1038/s41534-023-00689-6). This is evidence for a plausible fast-readout target, not evidence that the Huai weight-four map and the Chen readout performance coexist on one chip.

### 5.3 Feedback latency anchors

In the Andersen experiment, the delay from parity detection to the feedback pulse was $1\,\mu\mathrm{s}$ and was the dominant source of reduced fidelity. They used dynamical decoupling during the delay and obtained Bell-state stabilization near $74\%$ over as many as 12 cycles.

In a 2024 IBM dynamic-circuit experiment, classical branching added a roughly $500$ ns constant latency penalty [Gupta *et al.* (2024)](https://doi.org/10.1038/s41586-023-06846-3). This supplies a more recent cross-platform target. Again, it is not a guarantee for the proposed five-qubit stack.

### 5.4 Ancilla reset

After measuring $A$:

1. if the assignment is $|1\rangle_A$, issue a conditional $X_A$;
2. deplete or actively reset the readout resonator if residual photons measurably dephase the data;
3. verify $A$ is in the computational subspace before the next parity map;
4. periodically perform three-level readout to quantify $|2\rangle_A$ leakage.

Reset and resonator depletion should be overlapped with the classical feedback interval where possible. Their time is device dependent and is therefore folded into the latency variable in the break-even model rather than assigned an unjustified universal number.

### 5.5 Quantitative cycle-time envelope

| Component | Demonstrated or assumed range | Status |
|---|---:|---|
| Weight-four $X$ parity circuit | $0.436\,\mu\mathrm{s}$ | Huai 2024 demonstrated value |
| Ancilla readout/integration | $0.140$--$0.400\,\mu\mathrm{s}$ | Values from different devices |
| Classical branch plus correction/reset latency | $0.5$--$1.0\,\mu\mathrm{s}$ | Cross-paper design envelope |
| Physical one-qubit pulse, if virtual $Z$ is unavailable | about $0.05\,\mu\mathrm{s}$ | Andersen 2019 device value |
| Nominal complete cycle | $1.08$--$1.84\,\mu\mathrm{s}$ | Sum of cross-paper anchors; not one-device prediction |

The first hardware milestone should be a measured complete-cycle instrument, including map, readout, branch, correction, reset, and data disturbance. Reporting only parity assignment fidelity is insufficient.

## 6. Error budget that must be measured

| Error source | Effect on this experiment | Required calibration | Mitigation |
|---|---|---|---|
| Parity assignment error | Wrong $Z_1$ feedback or missed correction | Prepare all 32 $XXXX$ parity-basis product states and fit the assignment matrix | Repeated readout, Bayesian decoding, improved JPM calibration |
| Non-QND parity map | Direct loss of logical information even with correct assignment | Conditional process tomography inside both syndrome sectors | Echoed entanglers, pulse shaping, spectator compensation |
| Latency dephasing | Errors after syndrome capture are invisible to that cycle | Ramsey and cat-coherence decay during the exact branch interval | Shorter branch path, dynamical decoupling, Pauli-frame feedback |
| Ancilla $T_1$ during mapping/readout | Syndrome error correlated with data faults | Prepare ancilla $|1\rangle$ and characterize propagated faults | Flagging, faster measurement, leakage-aware decoding |
| Measurement-induced Stark phase | Deterministic logical phase masquerading as memory decoherence | Ramsey each data qubit with the ancilla readout inserted | Calibrated virtual-$Z$ compensation |
| Residual $ZZ$ crosstalk | Coherent phases and label-dependent bias | Simultaneous Ramsey over all five qubits | Tunable-coupler off point, echoes, compiled phase cancellation |
| Data leakage | Population leaves the qubit/code space and persists across cycles | Three-level readout after each cycle depth | Leakage-reduction unit or conditional reset |
| Conditional-$Z_1$ error | Imperfect restoration of measured parity | Interleaved benchmark of the complete branch, not only $Z_1$ | Virtual $Z$, frame verification |
| Readout crosstalk | Ancilla measurement directly dephases memories | Data Ramsey with/without ancilla readout | Separate Purcell filters, pulse shaping, resonator depletion |
| Drift | Apparent cycle-number dependence and asymmetric memories | Interleave A/B and all control conditions in time | Frequent calibration and randomized acquisition order |

Three quantities must not be collapsed into one “parity fidelity”:

1. syndrome assignment fidelity;
2. conditional data-state fidelity within the correct syndrome sector;
3. full instrument fidelity, including the classical record.

## 7. Realizing the memory Hamiltonian

The two-memory Hamiltonian is

$$
H_{\mathrm{mem}}
=-J(Z_1Z_2+Z_3Z_4)-\Omega X_1X_2X_3X_4.
$$

The three Pauli terms commute:

$$
[Z_1Z_2,Z_3Z_4]=0,
$$

and

$$
[Z_1Z_2,XXXX]=[Z_3Z_4,XXXX]=0.
$$

Consequently, the digital evolution factorizes exactly:

$$
e^{-itH_{\mathrm{mem}}}
=e^{+iJtZ_1Z_2}
e^{+iJtZ_3Z_4}
e^{+i\Omega tXXXX}.
$$

There is no Trotter error in this ideal factorization. Experimental error still grows with circuit depth.

### 7.1 Two-body $ZZ$ rotations

A general pair rotation can be synthesized as

$$
e^{-i\theta Z_iZ_j/2}
=\operatorname{CNOT}_{i\rightarrow j}
R_Z^{(j)}(\theta)
\operatorname{CNOT}_{i\rightarrow j}.
$$

Alternatively, a tunable coupler can accumulate a calibrated conditional phase directly. The two disjoint rotations on $(D_1,D_2)$ and $(D_3,D_4)$ can run in parallel if spectator coupling remains controlled.

### 7.2 Effective $XXXX$ rotation with a parity-phase gadget

First synthesize a $ZZZZ$ rotation. Prepare $A$ in $|0\rangle$, compute the four-data parity onto $A$, apply $R_Z^{(A)}(2\theta)$, and uncompute the parity. On a data computational basis state, the ancilla $Z$ eigenvalue after the compute step is the $ZZZZ$ eigenvalue. Therefore the net data operation is

$$
U_{ZZZZ}(\theta)=e^{-i\theta ZZZZ}.
$$

Sandwiching by data Hadamards yields

$$
U_{XXXX}(\theta)
=H^{\otimes4}U_{ZZZZ}(\theta)H^{\otimes4}
=e^{-i\theta XXXX}.
$$

This coherent gadget needs eight entangling gates if the parity is computed and uncomputed through the ancilla. A data-only CNOT ladder can reduce the count to six entanglers when connectivity permits. The coherent gadget must not include ancilla measurement; $A$ should disentangle back to $|0\rangle$.

### 7.3 Recommended alternative: stroboscopic stabilizer pumping

An analog four-body interaction is not necessary for the first demonstration. Sequentially measure $S_1$, $S_2$, and $S_3$ and apply

$$
R_1(-1)=X_1,
\qquad
R_2(-1)=X_3,
\qquad
R_3(-1)=Z_1.
$$

Each recovery anticommutes with its target stabilizer and commutes with the other two. Repetition pumps population toward the common $+1$ subspace while retaining its two-dimensional logical degree of freedom.

This pumping is **not automatically associative recall**. It restores a stabilizer sector; it does not prove that corrupted cues are routed to the correct one of $|A_L\rangle$ and $|B_L\rangle$. Label confusion and logical coherence must still be measured.

## 8. Five-qubit discriminating experiment

### 8.1 Scientific hypotheses

Test two hypotheses separately:

$$
H_{\mathrm{label}}:
F_A^{\mathrm{ctrl}}>F_A^{\mathrm{no\ ctrl}}
\quad\text{and}\quad
F_B^{\mathrm{ctrl}}>F_B^{\mathrm{no\ ctrl}},
$$

and

$$
H_{\mathrm{quantum}}:
F_e^{\mathrm{ctrl}}>F_e^{\mathrm{no\ ctrl}},
$$

where $F_e$ is the logical entanglement fidelity or an experimentally reconstructed process-fidelity equivalent. The first can be true while the second is false.

### 8.2 Phase 0: instrument calibration

Before preparing cat memories:

1. benchmark every one- and two-qubit gate;
2. reconstruct the $XXXX$ syndrome assignment matrix;
3. perform conditional data process tomography for both ancilla outcomes;
4. measure data dephasing during map, readout, branch, and reset separately;
5. measure leakage versus cycle count;
6. verify the syndrome statistics do not depend on logical state when no injected error is present.

The calibration output should be a complete parity instrument

$$
\{\mathcal M_{+},\mathcal M_{-}\},
$$

not only two assignment probabilities.

### 8.3 Phase 1: prepare a tomographically complete logical set

Prepare the six cardinal logical states:

$$
|A_L\rangle,
\quad
|B_L\rangle,
$$

$$
|\pm_L\rangle
=\frac{|A_L\rangle\pm|B_L\rangle}{\sqrt2},
$$

and

$$
|\pm i_L\rangle
=\frac{|A_L\rangle\pm i|B_L\rangle}{\sqrt2}.
$$

The two basis memories alone cannot distinguish quantum protection from measure and reprepare.

### 8.4 Phase 2: inject controlled dephasing

Between feedback cycles, apply randomized physical $Z_i$ pulses according to a predeclared rate. The random location is recorded for later diagnostics but is hidden from the real-time controller. The controller receives only the measured $XXXX$ parity.

This controlled injection has three advantages:

1. the physical error model is known exactly;
2. its rate can be swept without waiting for natural drift;
3. location-resolved offline analysis can separate controller failure from device background noise.

Repeat with natural idle dephasing after the injection experiment validates the analysis.

### 8.5 Phase 3: four mandatory conditions

Acquire all logical inputs under:

1. no injected dephasing, no parity controller;
2. injected dephasing, no parity controller;
3. no injected dephasing, parity controller on;
4. injected dephasing, parity controller on.

Randomize the acquisition order and interleave calibration shots. Never compare conditions collected in separate unmonitored calibration epochs.

### 8.6 Phase 4: final measurements

Measure:

- stabilizers $S_1$, $S_2$, and $S_3$ to quantify leakage from the memory space;
- $\overline Z$ to distinguish $A_L$ and $B_L$ populations;
- $\overline X$ and $\overline Y$ to quantify inter-memory coherence;
- the complete logical process matrix from the six cardinal inputs;
- the syndrome history for every shot.

Do not postselect away leakage or unfavorable syndromes in the primary result. Postselected curves may appear only as diagnostics.

The label confusion matrix should include an explicit outside-code outcome. The syndrome record should also be tested for memory-label leakage through

$$
I(\mu:S_1,S_2,ldots,S_n).
$$

### 8.7 Phase 5: associative-recall extension

Prepare cues by applying controlled $X$ corruptions to $|A_L\rangle$ and $|B_L\rangle$. Then run either the digital memory evolution or stabilizer pumping and report:

- correct-label probability at one fixed readout time;
- wrong-label probability;
- outside-code probability;
- logical coherence for coherent cue families;
- latency and operation count.

A stabilizer pump that returns every cue to the code space but randomizes $\overline Z$ is not an associative memory.

### 8.8 Predeclared success criteria

For an initial demonstration, use confidence intervals and require:

1. positive worst-memory label gain over the noisy uncontrolled condition;
2. no statistically significant label bias between A and B;
3. controller-on/no-noise backaction reported explicitly;
4. positive logical entanglement-fidelity gain for any claim of quantum protection;
5. no use of the hidden error-location record by the online controller;
6. full-cycle parity-instrument fidelity and leakage reported.

If only criteria 1--3 are met, the correct conclusion is “classical-label protection without quantum-memory protection.”

## 9. Seven- and eight-qubit upgrades

### Seven-qubit version

Use four data transmons and three syndrome transmons, one for each stabilizer. This removes repeated ancilla reset from the critical path and permits pipelining, although entangling gates that share data qubits still require collision-aware scheduling. It also lets the experiment distinguish:

- $S_1$ and $S_2$ bit-flip syndromes;
- $S_3$ phase-parity syndrome;
- correlated measurement faults across instruments.

### Eight-qubit version

Add a reference transmon $R$ to the seven-qubit layout. Prepare

$$
|\Phi\rangle_{R,L}
=\frac{|0\rangle_R|A_L\rangle+|1\rangle_R|B_L\rangle}{\sqrt2}.
$$

After storage and retrieval, tomography of $R$ and the logical Pauli operators directly estimates entanglement fidelity. This is a cleaner quantum-memory witness than one logical superposition and remains within the requested five-to-eight-qubit scale.

## 10. Reproducible break-even model

The script `break_even_model.py` evaluates a deliberately small phenomenological model. It is not fitted to one processor.

### 10.1 Channel used

Independent phase noise is parameterized by a single-qubit $T_\phi$. A computational-basis matrix element whose bit strings differ at Hamming distance $d$ is multiplied by

$$
e^{-dt/T_\phi}.
$$

For one feedback cycle, the model applies

$$
\rho\longmapsto
\mathcal D_{\mathrm{cycle}}
\left[
\sum_{s=\pm1}
\sum_{m=\pm1}
p(m|s)
R_m
\mathcal E_{\tau_{\mathrm{lat}}}
\left(
P_s
\mathcal E_{\tau_{\mathrm{map}}+\tau_{\mathrm{ro}}}(\rho)
P_s
\right)
R_m^\dagger
\right],
$$

where

$$
P_s=\frac{I+sXXXX}{2},
$$

$$
p(m=s|s)=F_p,
$$

and

$$
R_{+}=I,
\qquad
R_{-}=Z_1.
$$

$\mathcal D_{\mathrm{cycle}}$ is a small global depolarizing disturbance used as a sensitivity parameter for unmodeled data damage. It is not inferred from a cited parity fidelity.

### 10.2 Default assumptions

| Parameter | Default | Interpretation |
|---|---:|---|
| Total storage time | $20\,\mu\mathrm{s}$ | Chosen design window |
| Single-data-qubit $T_\phi$ | $40\,\mu\mathrm{s}$ | Deliberately challenging injected/effective phase noise |
| Weight-four $X$ parity map | $0.436\,\mu\mathrm{s}$ | Huai 2024 circuit-time anchor |
| Readout | $0.140\,\mu\mathrm{s}$ | Chen 2023 fast-readout anchor |
| Data depolarization per cycle | $0.002$ | Explicit stress-model assumption |
| Conditional correction error | $0.0005$ | Explicit stress-model assumption |
| Swept parity fidelity | $0.80$--$1.00$ | Effective syndrome-report fidelity |
| Swept post-measurement latency | $0$--$2\,\mu\mathrm{s}$ | Includes branch/reset scheduling |

The $0.90$ parity-fidelity markers and $0.5$ or $1.0\,\mu\mathrm{s}$ latency markers combine values from different experiments only to define stress points. They are not a single-device operating point.

### 10.3 Baseline analytic values

For one complement cat, the two computational branches differ on all four qubits. Without feedback,

$$
F_{A}^{(0)}(T)
=F_{B}^{(0)}(T)
=\frac{1+e^{-4T/T_\phi}}{2}.
$$

At the default $T=20\,\mu\mathrm{s}$ and $T_\phi=40\,\mu\mathrm{s}$,

$$
F_{A}^{(0)}=F_B^{(0)}=0.5677.
$$

The relevant A--B logical coherence differs at two physical bits in each contributing branch, giving

$$
C_{AB}^{(0)}(T)=e^{-2T/T_\phi}=0.3679.
$$

These values provide simple checks on the code.

### 10.4 Results

![Break-even map](figures/break_even_map.png)

The model predicts positive individual-memory fidelity gain throughout the displayed parameter window, but no positive inter-memory-coherence gain. This is the expected qualitative signature of parity-only feedback on this encoding.

| Effective parity fidelity | Latency | Cycles in $20\,\mu\mathrm{s}$ | Controlled label fidelity | Label gain | Controlled logical coherence | Coherence gain | Joint break-even? |
|---:|---:|---:|---:|---:|---:|---:|:---:|
| $0.90$ | $0.50\,\mu\mathrm{s}$ | 18 | 0.8305 | +0.2629 | 0.3194 | -0.0485 | No |
| $0.90$ | $1.00\,\mu\mathrm{s}$ | 12 | 0.8074 | +0.2397 | 0.3232 | -0.0446 | No |
| $0.95$ | $0.50\,\mu\mathrm{s}$ | 18 | 0.8738 | +0.3061 | 0.3371 | -0.0308 | No |

The ordinary fidelity of $|+_L\rangle$ can increase even while $C_{AB}$ decreases, because population restoration and leakage reduction contribute to state fidelity. This is why the laboratory test must reconstruct logical $\overline X$ and $\overline Y$, not only quote one superposition fidelity.

### 10.5 Reproduction

From the project root, run

```powershell
C:\Users\sidne\anaconda3\python.exe in_depth_investigations\experimental_feasibility\break_even_model.py
```

The script regenerates:

- `data/break_even_grid.csv`;
- `figures/break_even_map.png`.

All main assumptions can be changed from the command line. For example:

```powershell
C:\Users\sidne\anaconda3\python.exe in_depth_investigations\experimental_feasibility\break_even_model.py --tphi-us 80 --cycle-depolarization 0.001
```

### 10.6 Limitations of the model

The model omits:

- amplitude damping;
- non-Markovian and correlated noise;
- transmon leakage;
- coherent over-rotations;
- state-dependent readout backaction;
- ancilla $T_1$ fault propagation;
- reset failure and residual photons as separate channels;
- drift and crosstalk;
- microscopic pulse dynamics.

Its purpose is to identify which measured quantities set break-even and to prevent parity assignment fidelity from being mistaken for a full device prediction. The next simulation should use a five-transmon multilevel Hamiltonian with measured pulses and a reconstructed parity instrument.

## 11. Laboratory execution roadmap

### Milestone H0: five-qubit primitive calibration

- Demonstrate all data--ancilla entangling gates.
- Calibrate arbitrary-basis data tomography.
- Measure the complete latency from the end of syndrome capture to the effective frame update.
- Quantify ancilla leakage and resonator depletion.

**Gate:** stable calibrations over the time needed to interleave all four experiment conditions.

### Milestone H1: QND $XXXX$ instrument

- Prepare eigenstates across both parity sectors.
- Reconstruct syndrome assignment and conditional data disturbance.
- Repeat the instrument for 1, 2, 4, 8, and 16 cycles.

**Proposed design target:** effective weight-four assignment above $90\%$, per-cycle outside-code leakage below $0.2\%$, and conditional logical dephasing independently resolved. These are project targets, not thresholds established by the cited papers.

### Milestone H2: two labels under injected phase noise

- Prepare $|A_L\rangle$ and $|B_L\rangle$.
- Acquire the four mandatory noise/control conditions.
- Report average and worst-memory fidelity, leakage, and cycle-resolved sawtooth trajectories.

**Gate:** positive worst-memory label gain with no statistically significant A/B bias.

### Milestone H3: inter-memory coherence

- Prepare all six logical cardinal states.
- Reconstruct the logical process matrix.
- Compare coherence, entanglement fidelity, and label fidelity.

**Expected discriminating outcome:** label gain with absent or negative logical-coherence gain for parity-only feedback.

### Milestone H4: full stabilizer pumping and recall

- Add sequential $S_1$ and $S_2$ pumping.
- Test controlled $X$-corrupted cues.
- Measure whether basin restoration preserves the correct logical label.

**Gate:** positive fixed-time recall gain without convergence to a label-independent mixture.

### Milestone H5: seven/eight-qubit quantum-memory witness

- Add dedicated stabilizer ancillas and optionally a reference qubit.
- Estimate entanglement fidelity directly.
- Compare active feedback with Pauli-frame-only processing and with a no-association encoded-memory baseline.

**Gate for a quantum-protection claim:** controlled entanglement fidelity exceeds noisy uncontrolled storage after all operations, latency, reset, and leakage are included.

## 12. What would count as experimental success?

The most realistic first publication-quality result is not a universal protected quantum associative memory. It is a controlled demonstration that exposes the distinction between classical and quantum stored information on the same device:

1. both memory labels survive better with parity feedback;
2. the syndrome record remains label blind;
3. inter-memory coherence does not improve, despite favorable basis fidelities;
4. the effect agrees with a calibrated instrument model;
5. a redundant or redesigned recovery is then shown to be necessary for true quantum break-even.

That outcome would directly validate the central theoretical warning of the project and would be more informative than another single-target stabilization experiment.
