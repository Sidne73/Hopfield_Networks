# Reference report for the cat-state Hopfield manuscript

Prepared 9 September 2026. This report covers every entry in `references.bib` and records why it is present in the manuscript. The search emphasized primary papers, journal records, arXiv versions, and the reference chains of the closest open-quantum-Hopfield and quantum-associative-memory papers. It is broad across classical Hopfield theory, algorithmic and analog quantum memories, open-system finite-size and mean-field work, dissipative recovery, Markov-chain reduction, and optimal control.

## Relevance scale

- **5 — Essential:** directly defines the model lineage, method, operational distinction, or principal novelty comparison.
- **4 — High:** materially shapes the interpretation or an important limitation.
- **3 — Moderate:** useful context or a neighboring approach that should be acknowledged.
- **2 — Background:** establishes field breadth but is not close to the present mechanism.
- **1 — Marginal:** little direct bearing on the manuscript; no grade-1 item is retained in the bibliography.

## Main conclusion of the literature search

The broad claims are already occupied. Quantum associative memories, open quantum Hopfield networks, finite-size simulations, dissipative retrieval, metastable recovery, high-capacity quantum-optical memories, and experimental quantum simulations of Hopfield-type Hamiltonians all have clear precedents.

The defensible gap is the following conjunction: **two orthogonal entangled cat-state labels stored by a Hebbian spin Hamiltonian; an exact finite-size population quotient for corrupted-cue dynamics; a single label-independent time-dependent dissipative protocol; and a label-conditioned decomposition into target, competing-memory, and out-of-memory probability.** I did not find a prior work combining all four. This is an intersectional methods-and-diagnostics gap, not a first quantum associative memory, first dissipative recovery, first finite-size quantum Hopfield simulation, or quantum-advantage claim.

The 2025 framework of Labay-Mora et al. also sharpens the language: because the positive-temperature population chain here is connected and has a unique equilibrium, the result is best called a **finite-time associative-retrieval benchmark**, not an asymptotically stable quantum associative memory. Torres and Manzano (2024) is the closest finite-size model comparison; Botzung and Fiorelli (2025) is the closest recovery comparison; Ball and Yeo (1993) anchors the exact lumpability claim.

## A. Classical Hopfield theory and capacity

### 1. `Hopfield1982` — Hopfield, “Neural networks and physical systems with emergent collective computational abilities” — **5/5**

[Primary source](https://doi.org/10.1073/pnas.79.8.2554)

The founding energy-based associative-memory paper. It introduces symmetric recurrent couplings, collective attractors, and content-addressable retrieval from partial information. The present Hamiltonian inherits its Hebbian coupling matrix and low-energy-memory logic, although the stored objects are positive-parity cat states and the readout is a finite-time quantum-state fidelity.

### 2. `Amit1985` — Amit, Gutfreund, and Sompolinsky, “Spin-glass models of neural networks” — **4/5**

[Primary source](https://doi.org/10.1103/PhysRevA.32.1007)

Develops the statistical-mechanical description of Hopfield networks, including retrieval, mixture, and spin-glass regimes. It is important for explaining why overlap, spurious states, and thermal relaxation are standard classical diagnostics. The current two-pattern symmetry reduction avoids the disordered many-pattern regime studied there.

### 3. `Amit1985Capacity` — Amit, Gutfreund, and Sompolinsky, “Storing infinite numbers of patterns in a spin-glass model of neural networks” — **3/5**

[Primary source](https://doi.org/10.1103/PhysRevLett.55.1530)

Establishes the thermodynamic extensive-load analysis of the Hopfield model. It supports the manuscript’s warning that increasing $N$ while always storing two memories is not a capacity study. Its order parameters and phase transitions concern a different scaling limit from the fixed-load benchmark here.

### 4. `McEliece1987` — McEliece et al., “The capacity of the Hopfield associative memory” — **3/5**

[Primary source](https://doi.org/10.1109/TIT.1987.1057328)

Gives rigorous capacity results for reliable storage in the classical Hebbian model. This is a useful counterweight to loose uses of “capacity”: the manuscript measures recovery of two fixed labels, not the maximum number of patterns that can be stored and retrieved with high probability.

### 5. `Gardner1988` — Gardner, “The space of interactions in neural network models” — **3/5**

[Primary source](https://doi.org/10.1088/0305-4470/21/1/030)

Introduces the Gardner volume approach to neural-network storage and learnability. It is methodologically relevant to later quantum-capacity papers, especially Bödeker et al. and Lewenstein et al., but not to the exact two-pattern dynamics calculated here.

## B. Early, algorithmic, circuit, and hardware quantum associative memories

### 6. `Nishimori1996` — Nishimori and Nonomura, “Quantum effects in neural networks” — **2/5**

[arXiv](https://arxiv.org/abs/cond-mat/9603105) · [Journal](https://doi.org/10.1143/JPSJ.65.3780)

Studies an equilibrium transverse-field Hopfield model using replica/statistical-mechanical tools. It is an early quantum-Hopfied precedent, but it does not model open finite-time retrieval of quantum labels.

### 7. `Ventura2000` — Ventura and Martinez, “Quantum associative memory” — **2/5**

[arXiv](https://arxiv.org/abs/quant-ph/9807053) · [Journal](https://doi.org/10.1016/S0020-0255(99)00101-2)

An early Grover-style proposal that stores patterns in a superposition and retrieves them by a quantum search procedure. Its algorithmic memory architecture and probabilistic readout differ fundamentally from relaxation in a physical Hopfield energy landscape.

### 8. `Trugenberger2001` — Trugenberger, “Probabilistic quantum memories” — **2/5**

[arXiv](https://arxiv.org/abs/quant-ph/0012100) · [Journal](https://doi.org/10.1103/PhysRevLett.87.067901)

Proposes a probabilistic, content-addressable quantum memory with postselected retrieval. It is historically important to quantum associative memory, while the present model uses deterministic open-system evolution and evaluates unconditional final populations.

### 9. `Diamantini2006` — Diamantini and Trugenberger, “Quantum neural networks” — **2/5**

[arXiv](https://arxiv.org/abs/quant-ph/0609117) · [Journal](https://doi.org/10.1103/PhysRevLett.97.130503)

Constructs a unitary qubit network with long-range Hebbian interactions and analyzes storage density. It helps distinguish coherent quantum-neural-network models from the population-preserving dissipative sector used in this manuscript.

### 10. `Neigovzen2009` — Neigovzen et al., “Quantum pattern recognition with liquid-state nuclear magnetic resonance” — **2/5**

[arXiv](https://arxiv.org/abs/0802.1592) · [Journal](https://doi.org/10.1103/PhysRevA.79.042321)

Demonstrates an adiabatic pattern-recognition protocol using NMR. It is useful experimental context, but the task is classification against stored classical templates, not dissipative recovery of entangled memories.

### 11. `Inoue2011` — Inoue, “Retrieval phase diagrams of quantum associative memory” — **2/5**

[arXiv](https://arxiv.org/abs/1103.3787) · [Journal](https://doi.org/10.1088/1742-6596/297/1/012012)

Analyzes quantum-assisted recall and retrieval phase diagrams using quantum Monte Carlo ideas. The focus is equilibrium/algorithmic performance rather than a finite-time GKSL channel or conditional quantum-label confusion.

### 12. `Schuld2014` — Schuld, Sinayskiy, and Petruccione, “Quantum walks on graphs representing the firing patterns of a quantum neural network” — **3/5**

[arXiv](https://arxiv.org/abs/1404.0159) · [Journal](https://doi.org/10.1103/PhysRevA.89.032333)

Uses stochastic quantum walks on a graph whose nodes represent network firing patterns, with transitions designed to funnel probability toward memories. It is a relevant open-walk retrieval construction, but its memories are graph nodes/computational patterns rather than encoded cat states in a Hebbian spin Hamiltonian.

### 13. `Rebentrost2018` — Rebentrost et al., “Quantum Hopfield neural network” — **2/5**

[arXiv](https://arxiv.org/abs/1710.03599) · [Journal](https://doi.org/10.1103/PhysRevA.98.042308)

Amplitude-encodes a large Hopfield network and applies quantum algorithms for pattern recognition and optimization, obtaining complexity logarithmic in the data dimension under its access assumptions. This is a computational-algorithmic notion of a quantum Hopfield network, not the physical open spin network studied here.

### 14. `Meinhardt2020` — Meinhardt et al., “Quantum Hopfield neural networks: A new approach and its storage capacity” — **2/5**

[Publisher record](https://doi.org/10.1007/978-3-030-50433-5_44)

Explores associative mapping through a trained quantum neural-network channel on small examples. It belongs to the learned-circuit/channel branch of the field and provides context for why “quantum associative memory” is broader than Hopfield relaxation.

### 15. `Tang2019` — Tang et al., “Experimental quantum stochastic walks simulating associative memory of Hopfield neural networks” — **3/5**

[arXiv](https://arxiv.org/abs/1901.02462) · [Journal](https://doi.org/10.1103/PhysRevApplied.11.024020)

Implements a seven-state quantum stochastic walk in a three-dimensional photonic chip and demonstrates a Hopfield-like association between graph nodes. It is an important physical demonstration, but it simulates a small classical-pattern memory graph rather than storing entangled memory states.

### 16. `Miller2021` — Miller and Mukhopadhyay, “A quantum Hopfield associative memory implemented on an actual quantum processor” — **3/5**

[arXiv](https://arxiv.org/abs/2105.11590) · [Journal](https://doi.org/10.1038/s41598-021-02866-z)

Builds a circuit-level QHAM from quantum-neuron primitives and runs it on IBM hardware, with noise and effective-capacity benchmarks. It is a notable hardware precedent, but its circuit architecture, classical pattern task, and capacity definition are not those of the controlled open-system model.

### 17. `Quiroz2021` — Quiroz et al., “Particle track classification using quantum associative memory” — **2/5**

[arXiv](https://arxiv.org/abs/2011.11848) · [Journal](https://doi.org/10.1016/j.nima.2021.165557)

Uses quantum-annealing formulations of QAMM and QCAM for detector-track classification on a D-Wave processor. It broadens the application landscape, but retrieval returns a classical classification and is governed by annealing/embedding rather than the manuscript’s dissipative cat-basis dynamics.

### 18. `Das2023` — Das et al., “Experimental quantum pattern recognition in IBMQ and diamond NVs” — **2/5**

[arXiv](https://arxiv.org/abs/2205.00561) · [Journal](https://doi.org/10.1007/s42484-022-00093-x)

Tests swap-test-based pattern similarity on IBM devices and an NV-center platform and proposes an associative-recognition extension. It is a recognition protocol, not autonomous reconstruction of corrupted quantum labels.

### 19. `Rosenhahn2026` — Rosenhahn, Osborne, and Hirche, “Stochastic neural networks for quantum devices” — **2/5**

[arXiv](https://arxiv.org/abs/2602.22241) · [Journal](https://doi.org/10.1007/s42484-026-00438-w)

Introduces stochastic artificial neurons realized with controlled rotations, an optimization procedure, and examples including Hopfield networks. Published two days before this report, it is current circuit-oriented context; its Hopfield examples reconstruct classical patterns and do not overlap the open cat-memory mechanism.

## C. Open quantum Hopfield networks: the closest model lineage

### 20. `Rotondo2018` — Rotondo et al., “Open quantum generalisation of Hopfield neural networks” — **5/5**

[arXiv](https://arxiv.org/abs/1701.01727) · [Journal](https://doi.org/10.1088/1751-8121/aaabcb)

The central model predecessor. It defines an open quantum Hopfield network with operator-valued Glauber-type dissipative rates and a coherent transverse field, derives thermodynamic mean-field equations, and identifies stationary and oscillatory phases. The present work shares the Hebbian/open-spin lineage but changes the stored observables to cat projectors, uses a commuting global-parity Hamiltonian, and solves a closed finite-size population sector exactly rather than a thermodynamic order-parameter dynamics.

This paper should be cited wherever the model is called an “open quantum Hopfield” model. It also prevents claims that open-system Hopfield retrieval or coherent–dissipative competition is new here.

### 21. `Fiorelli2019` — Fiorelli et al., “Quantum accelerated approach to the thermal state ... with applications to pattern retrieval” — **4/5**

[arXiv](https://arxiv.org/abs/1806.02747) · [Journal](https://doi.org/10.1103/PhysRevA.99.032126)

Shows that suitable unitary rotations of dissipative jump operators can accelerate approach to a classical thermal state and studies Hopfield retrieval through macroscopic overlaps. This is the key precedent against interpreting the present controlled schedule as the first use of quantum/open dynamics to improve retrieval speed. The current work does not perform the matched classical-vs-quantum speedup analysis required to make an acceleration or advantage claim.

### 22. `Fiorelli2022` — Fiorelli, Lesanovsky, and Müller, “Phase diagram of quantum generalized Potts-Hopfield neural networks” — **3/5**

[arXiv](https://arxiv.org/abs/2109.10140) · [Journal](https://doi.org/10.1088/1367-2630/ac5490)

Generalizes the open Hopfield construction to multistate Potts variables and maps its mean-field phases. It demonstrates that richer local alphabets and limit cycles are already part of the open-QNN literature; it does not address finite-size cat labels or exact lumping.

### 23. `Fiorelli2023MeanField` — Fiorelli, Müller, and Lesanovsky, “Mean-field dynamics ... with collective operator-valued rates” — **4/5**

[arXiv](https://arxiv.org/abs/2302.04155) · [Journal](https://doi.org/10.1088/1367-2630/ace470)

Provides a rigorous validity result for mean-field equations in open systems with collective operator-valued rates, including the open Hopfield network. It is an important methodological contrast: the manuscript’s $4n_an_b$ chain is an exact quotient at each finite $N$ for a restricted diagonal sector, not a large-$N$ approximation.

### 24. `Fiorelli2024Fluctuations` — Fiorelli, “Quantum fluctuation dynamics ... with applications to Hopfield-like networks” — **4/5**

[arXiv](https://arxiv.org/abs/2402.00792) · [Journal](https://doi.org/10.1088/1751-8121/ad6363)

Develops mesoscopic fluctuation theory around open-system mean-field dynamics and applies it to Hopfield-type models. The reported correlations are predominantly classical, with weak discord and no useful entanglement in the regimes analyzed. This reinforces the manuscript’s careful separation between quantum target projectors and a classically simulable population process.

### 25. `Torres2024` — Torres and Manzano, “Dissipative quantum Hopfield network: A numerical analysis” — **5/5**

[arXiv](https://arxiv.org/abs/2305.02681) · [Journal](https://doi.org/10.1088/1367-2630/ad5e15)

The closest finite-size precedent. It simulates quantum trajectories for finite dissipative Hopfield networks, finds that finite-size noise damps mean-field pattern–antipattern oscillations, and observes a nuanced role for the transverse field: it can reduce small-system capacity while helping escape mixtures and spin-glass traps. Therefore neither “finite-size open quantum Hopfield simulation” nor “quantum-assisted escape from retrieval errors” is new.

The distinction is precise. Torres and Manzano evaluate classical pattern overlaps in a noncommuting transverse-field model and sample trajectories; this manuscript stores two positive-parity cat labels, stays in an exactly closed cat-population sector, applies one common temperature/parity schedule, and resolves correct label, competing label, and leakage conditionally. The paper’s novelty statement should be anchored to that difference.

### 26. `Kimura2025` — Kimura and Kato, “Analysis of discrete modern Hopfield networks in open quantum system” — **3/5**

[arXiv](https://arxiv.org/abs/2411.02883) · [Journal](https://doi.org/10.1103/3966-8xs2)

Extends the open quantum Hopfield framework to modern/higher-order interactions and studies stable fixed points and limit cycles. It is the nearest theoretical precedent for higher-body Hopfield interactions, although the global parity term here plays a different role: it splits cat parity without increasing classical pattern-storage order.

### 27. `Boedeker2023` — Bödeker, Fiorelli, and Müller, “Optimal storage capacity of quantum Hopfield neural networks” — **4/5**

[arXiv](https://arxiv.org/abs/2210.07894) · [Journal](https://doi.org/10.1103/PhysRevResearch.5.023074)

Uses a Gardner analysis to determine storage capacity in open quantum Hopfield networks and studies how temperature and coherent drive affect it. This is the decisive citation for the manuscript’s capacity disclaimer: a sweep over $N$ with exactly two increasingly separated patterns measures redundancy/geometry, not extensive load capacity.

### 28. `Carollo2024` — Carollo and Lesanovsky, “Applicability of mean-field theory for time-dependent open quantum systems ...” — **4/5**

[arXiv](https://arxiv.org/abs/2403.17163) · [Journal](https://doi.org/10.1103/PhysRevLett.133.150401)

Proves mean-field applicability for broad time-dependent infinite-range open systems. It is relevant because the present controls are explicitly time dependent, but the methods are complementary: this manuscript uses finite-size strong lumpability rather than a thermodynamic limit.

## D. General quantum associative memory, cat memories, and dissipative recovery

### 29. `Lewenstein2021` — Lewenstein et al., “Storage capacity and learning capability of quantum neural networks” — **4/5**

[arXiv](https://arxiv.org/abs/2011.06113) · [Journal](https://doi.org/10.1088/2058-9565/ac070f)

Treats a quantum neural network as a CPTP map and shows that an $N$-dimensional Hilbert space can support up to $N$ linearly independent stationary pure states, while the compatible-map volume shrinks as more states are imposed. It supplies a genuinely quantum notion of storage and exposes why Hilbert-space state count, basin volume, and physical realizability must not be conflated. The current two-label study does not estimate any of these capacities.

### 29a. `Marconi2022` — Marconi et al., “The role of coherence theory in attractor quantum neural networks” — **4/5**

[arXiv](https://arxiv.org/abs/2112.10867) · [Journal](https://doi.org/10.22331/q-2022-09-08-794)

Characterizes attractor quantum neural networks as non-coherence-generating channels and relates network depth to decohering power. It also analyzes faulty networks and when coherence or entanglement can act as resources. The paper is directly relevant to the present scope boundary: an entangled target basis alone does not demonstrate that coherence powers retrieval or that the channel protects coherent logical information.

### 30. `LabayMora2023` — Labay-Mora, Zambrini, and Giorgi, “Quantum associative memory with a single driven-dissipative nonlinear oscillator” — **4/5**

[arXiv](https://arxiv.org/abs/2205.09491) · [Journal](https://doi.org/10.1103/PhysRevLett.130.190602)

Shows associative behavior in a single nonlinear oscillator whose metastable phase-space lobes act as memories and whose basins recall coherent-state inputs. This is a major dissipative-QAM precedent and is closer operationally than algorithmic search memories. The state space, metastable mechanism, and capacity metric differ from the finite Hebbian spin code here.

### 31. `LabayMora2024` — Labay-Mora, Zambrini, and Giorgi, “Quantum memories for squeezed and coherent superpositions ...” — **4/5**

[arXiv](https://arxiv.org/abs/2309.06300) · [Journal](https://doi.org/10.1103/PhysRevA.109.032407)

Extends the driven-dissipative oscillator analysis to squeezed states and coherent superpositions. Strong symmetries can stabilize squeezed cat states, while weak-symmetry regimes support metastable associative behavior. It is directly relevant to the manuscript’s need to separate retrieval of individual cat labels from preservation of coherent superpositions across a logical memory space.

### 32. `LabayMora2025` — Labay-Mora et al., “Theoretical framework for quantum associative memories” — **5/5**

[arXiv](https://arxiv.org/abs/2408.14272) · [Journal](https://doi.org/10.1088/2058-9565/ade184)

The essential conceptual framework. It classifies digital/analog and closed/open QAMs and formulates operational conditions involving fixed memory states, basins, and orthogonal decaying subspaces. It also emphasizes that linear quantum dynamics preserves mixtures and that metastable memories ultimately lose information.

Applied here, this framework forbids an overclaim: the connected positive-temperature population chain has one equilibrium, so high endpoint fidelity is transient retrieval rather than multiple stationary attractors. It also motivates the conditional confusion analysis, since population in the overall memory span is insufficient if it lands on the wrong label.

### 33. `Botzung2025` — Botzung and Fiorelli, “Error recovery protocols within metastable decoherence-free subspaces” — **4/5**

[arXiv](https://arxiv.org/abs/2506.19631)

Studies finite-time recovery in metastable decoherence-free subspaces in a two-qubit example and a Kerr resonator, with fidelity, leakage, and recovery-time diagnostics. It is the closest conceptual recovery paper and blocks any claim that transient dissipation-assisted error repair is first shown here. The present contribution differs by associative competition between two stored labels and explicit wrong-memory probability under a common label-independent control.

## E. Cavity, photonic, and recent quantum-Hopfield platforms

### 34. `Fiorelli2020Dicke` — Fiorelli et al., “Signatures of associative memory behavior in a multi-mode spin-boson model” — **3/5**

[arXiv](https://arxiv.org/abs/2003.01004) · [Journal](https://doi.org/10.1103/PhysRevLett.125.070604)

Maps multimode light–matter physics to Hopfield-like retrieval and identifies associative-memory signatures in a Dicke setting. It is an important analog-platform route, but its memories are macroscopic pattern phases rather than entangled state labels.

### 35. `Carollo2021Dicke` — Carollo and Lesanovsky, “Exactness of mean-field equations for open Dicke models ...” — **3/5**

[arXiv](https://arxiv.org/abs/2009.13932) · [Journal](https://doi.org/10.1103/PhysRevLett.126.230601)

Proves mean-field exactness for a class of open multimode Dicke models and applies it to pattern retrieval. It helps situate exact analytical methods in the field, while its exactness is thermodynamic mean-field exactness, not a finite-$N$ Markov quotient.

### 36. `Marsh2021` — Marsh et al., “Enhancing associative memory recall and storage capacity using confocal cavity QED” — **4/5**

[arXiv](https://arxiv.org/abs/2009.01227) · [Journal](https://doi.org/10.1103/PhysRevX.11.021048)

Shows how confocal cavity QED can generate programmable interactions and improve retrieval/capacity relative to a conventional Hopfield landscape, including deterministic dynamics distinct from Glauber relaxation. It is a strong physical-platform and classical-pattern comparator, not a quantum-state memory test.

### 37. `Marsh2025` — Marsh et al., “High-capacity associative memory in a quantum-optical spin glass” — **4/5**

[arXiv](https://arxiv.org/abs/2509.12202)

Reports driven-dissipative cavity-QED associative memory in a finite spin glass, with capacity up to seven times the finite-size Hopfield benchmark at 16 spins. Its dynamically evolving connectivity turns natural glassy minima into useful memories. This is crucial current context for any “scaling with $N$” discussion, but it studies classical spin patterns and a many-memory capacity question rather than entangled labels.

### 38. `Zanfardino2026` — Zanfardino et al., “Experimental quantum-enhanced associative memory” — **3/5**

[arXiv](https://arxiv.org/abs/2504.00111) · [Journal](https://doi.org/10.1103/945c-11wt)

Maps multiphoton processes to higher-order $p$-body Hopfield interactions and demonstrates the associated memory physics on a programmable photonic platform. The experimental output is a classical spin configuration sampled with quantum photonic resources; it does not preserve or retrieve cat-state quantum information.

### 39. `Giordani2026` — Giordani et al., “Observation of associative-memory retrieval and spin-glass phases on a photonic quantum simulator” — **3/5**

[arXiv](https://arxiv.org/abs/2605.22922)

Realizes a four-body Hopfield Hamiltonian through two-photon processes and observes retrieval, blackout/spin-glass, and paramagnetic regimes for small spin systems. It is a recent experimental demonstration of higher-order associative physics, but again the memories and readout are classical Ising patterns.

### 40. `Barney2026` — Barney et al., “Quantum-stabilized patterns in a vector Hopfield network” — **3/5**

[arXiv](https://arxiv.org/abs/2606.06597)

Introduces noncommuting quantum vector spins and finds that quantum fluctuations can enhance the critical retrieval temperature and target overlap, with the enhancement growing toward capacity. This is current theoretical evidence for genuinely quantum-assisted associative phases, but it is a thermodynamic vector-spin model rather than an open finite-time cat-state channel.

## F. Open-system dynamics, exact reduction, and metastability

### 41. `Glauber1963` — Glauber, “Time-dependent statistics of the Ising model” — **5/5**

[Primary source](https://doi.org/10.1063/1.1703954)

Introduces stochastic single-spin relaxation satisfying thermal detailed balance. The manuscript’s logistic rate is explicitly Glauber-type, so this is a direct foundation rather than general background. The paper must still call its quantum bath phenomenological because the energy-resolved jump construction and time-modulated temperature go beyond the original classical model.

### 42. `Davies1974` — Davies, “Markovian master equations” — **5/5**

[Primary source](https://doi.org/10.1007/BF01608389)

Establishes weak-coupling Markovian master equations with energy-resolved transitions and thermal structure. It is the foundation for calling the assumed generator “Davies-type.” The manuscript appropriately avoids claiming a microscopic derivation for arbitrarily fast modulation of $T(t)$ and $K(t)$.

### 43. `Gorini1976` — Gorini, Kossakowski, and Sudarshan, “Completely positive dynamical semigroups of N-level systems” — **4/5**

[Primary source](https://doi.org/10.1063/1.522979)

One half of the GKSL characterization of completely positive Markov semigroup generators. It belongs with Lindblad in the bath definition and corrects the common habit of citing only one of the two 1976 derivations.

### 44. `Lindblad1976` — Lindblad, “On the generators of quantum dynamical semigroups” — **4/5**

[Primary source](https://doi.org/10.1007/BF01608499)

The complementary structural theorem for Markovian completely positive generators. It supports the form of the instantaneous master equation, but not by itself the physical validity of treating a changing bath temperature as instantaneously equilibrated.

### 45. `BallYeo1993` — Ball and Yeo, “Lumpability and marginalisability for continuous-time Markov chains” — **5/5**

[Primary source](https://doi.org/10.2307/3214762)

Provides continuous-time strong-lumpability conditions: microscopic states in one block must have identical aggregate rates into every other block. That is exactly the property asserted for configurations sharing $(k_a,k_b,\pi,\ell)$. This citation turns “exact reduction” from informal symmetry language into a standard Markov-chain statement; the manuscript’s explicit transition multiplicities provide the model-specific proof.

### 46. `Macieszczak2016` — Macieszczak et al., “Towards a theory of metastability in open quantum dynamics” — **4/5**

[arXiv](https://arxiv.org/abs/1512.05801) · [Journal](https://doi.org/10.1103/PhysRevLett.116.240404)

Develops spectral and geometric tools for long-lived metastable manifolds in open quantum systems. It supplies the language needed to distinguish transient plateaus from true stationary memories and motivates analysis of effective dynamics inside a metastable manifold.

### 47. `Macieszczak2021` — Macieszczak et al., “Theory of classical metastability in open quantum systems” — **4/5**

[arXiv](https://arxiv.org/abs/2006.01227) · [Journal](https://doi.org/10.1103/PhysRevResearch.3.033047)

Characterizes when metastable open-system dynamics is effectively classical. It is especially relevant because the tested sector here is exactly a classical population chain despite the entangled target basis. The manuscript goes further in its special two-pattern setting by giving an exact finite-size quotient, not merely an approximate metastable description.

### 48. `Verstraete2009` — Verstraete, Wolf, and Cirac, “Quantum computation and quantum-state engineering driven by dissipation” — **3/5**

[arXiv](https://arxiv.org/abs/0803.1447) · [Journal](https://doi.org/10.1038/nphys1342)

A foundational demonstration that engineered dissipation can prepare quantum states and implement computation. It provides broad context for dissipative control, but it is not an associative-memory or conditional-decoding analysis.

### 49. `Lieu2020` — Lieu, Liu, and Gorshkov, “Dissipative error correction and long-time memory in open quantum systems” — **4/5**

[arXiv](https://arxiv.org/abs/2008.02816) · [Journal](https://doi.org/10.1103/PhysRevLett.125.240405)

Studies autonomous dissipative correction and conditions for long-time information storage. It is an important boundary reference: the present finite-time label recovery has neither the logical-channel tests nor the lifetime scaling needed to count as autonomous quantum error correction.

## G. Quantum-information criteria and numerical control

### 50. `Knill1997` — Knill and Laflamme, “Theory of quantum error-correcting codes” — **5/5**

[Primary source](https://doi.org/10.1103/PhysRevA.55.900)

Gives the conditions for a channel to correct errors on an encoded subspace. Recovering each basis cat with high fidelity does not establish these conditions because the channel’s action on inter-label coherence is unmeasured. This is the primary citation for the manuscript’s refusal to claim preservation of an arbitrary logical qubit.

### 51. `Nielsen1996` — Nielsen, “The entanglement fidelity and quantum error correction” — **5/5**

[arXiv](https://arxiv.org/abs/quant-ph/9606012)

Explains entanglement fidelity as a channel-level measure and connects it to quantum error correction. It makes the operational limitation concrete: target-state fidelities for two basis labels can be high even if a reference-entangled logical state loses coherence.

### 52. `Koch2022` — Koch et al., “Quantum optimal control in quantum technologies” — **3/5**

[arXiv](https://arxiv.org/abs/2205.12110) · [Journal](https://doi.org/10.1140/epjqt/s40507-022-00138-x)

A broad strategic review of quantum optimal-control methods, constraints, and validation. It supports the methodological context for optimizing temperature/parity schedules and the need to distinguish a numerically selected finite-budget control from a certified global optimum.

### 53. `Kingma2015` — Kingma and Ba, “Adam: A method for stochastic optimization” — **2/5**

[arXiv](https://arxiv.org/abs/1412.6980)

Defines the Adam optimizer used for the seven-knot schedules. It is a reproducibility citation, not scientific evidence for the memory mechanism or for global optimality.

## Recommended citation priorities in the manuscript

The main text should discuss, rather than merely list, at least these entries:

1. **Rotondo2018** for the open quantum Hopfield model lineage.
2. **Torres2024** as the closest finite-size numerical predecessor.
3. **LabayMora2025** for the operational definition and finite-time/asymptotic distinction.
4. **BallYeo1993** for the exact finite-state quotient.
5. **Botzung2025** for transient dissipative recovery and leakage diagnostics.
6. **Boedeker2023** and **Marsh2025** for why the current $N$ sweep is not capacity.
7. **Knill1997** and **Nielsen1996** for why basis-label fidelity is not logical quantum-memory fidelity.
8. **Fiorelli2019** for why no acceleration or quantum-advantage claim follows from the present controls.

The remaining references are appropriate as compact field mapping or methodological support. A long undifferentiated citation block would weaken the paper; the revised introduction groups them by architecture and uses the closest works to delimit the actual gap.

## Search limitations

The search was comprehensive but cannot prove a universal negative. Terminology varies across quantum neural networks, stochastic walks, reservoir computing, dissipative codes, and associative memories; unpublished work and non-indexed proceedings may exist. The novelty language should therefore remain “to our knowledge” and describe the precise conjunction of features rather than say that no related reduction, retrieval protocol, or error decomposition has ever appeared.
