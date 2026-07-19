# Draft response: primary four-qubit diagnostics

## R2.1 — No demonstrated associative basin

We agree. We replaced the independent-error-probability proxy by an exhaustive enumeration of all $16$ physical $X$-error subsets for each of the two targets, grouped by exact radii $r=0,\ldots,4$. We now report the complete decoder matrix $(A,B,\mathrm{outside})$, ties, leakage, target minima, and label mutual information. The common readout $t_*\Gamma_{\rm ret}=1$ is a standardized post-hoc diagnostic chosen after the earlier timing study, not an outcome-blind preregistration.

The new calculation changes our interpretation. At radius one, the controlled decoder row is $(0.459892,0.459892,0.080215)$ for either input label. Hence every one-error cue is an A/B tie and $I(M;Y)=0$. At radius two, the wrong label is modal. No nonzero radius passes our operational criterion requiring unique correct decoding plus improvement over both the passive and input baselines. We therefore remove the claim that this model demonstrates an associative basin and describe the result as finite-time code-manifold repopulation and retention.

## R2.2 — The fixed endpoint can be worse than the input

We agree and now separate

$$
\Delta_{\rm control}=F_{\rm controlled}-F_{\rm passive}
$$

from

$$
\Delta_{\rm retrieval}=F_{\rm controlled}-F_{\rm input}.
$$

Both are evaluated at a standardized fixed $t_*\gamma=1$ for the exhaustive basin. This readout is held constant across all cues and conditions but is explicitly labeled post hoc rather than outcome-blind preregistration, because earlier exploratory trajectories were known. For exact radius one, both gains in mean target population are positive, but the full decoder shows that the same population is also assigned to the wrong memory, so this is not label retrieval. For radius zero, $\Delta_{\rm control}=0.097649$ while $\Delta_{\rm retrieval}=-0.048876$, correctly distinguishing noise mitigation from improvement on an already perfect input. We revise the abstract and conclusions accordingly.

## R2.12 — Full encoded process metric

We now encode half of a logical Bell pair with $V=(|C_A\rangle,|C_B\rangle)$ and apply the complete $H+\mathcal L_{\rm ret}+\mathcal L_\phi+$ feedback channel to the system. At $t\gamma=8$, control changes

$$
F_e: 0.305971\rightarrow0.391474,
\qquad
F_{\rm avg}^{\rm uncond}:0.496710\rightarrow0.585153,
$$

and reduces Bell-averaged leakage from $0.121810$ to $0.027490$. Because the decoded code block is trace decreasing, we use $F_{\rm avg}^{\rm uncond}=(2F_e+s)/3$, with mean code survival $s$, rather than the trace-preserving expression $(2F_e+1)/3$. A direct six-Pauli-eigenstate average agrees within $2.22\times10^{-16}$ across both channels. The controlled code-block Pauli-transfer diagonal is $(0.972510,0.021182,0.021037,0.551167)$ in $(I,X,Y,Z)$ order. Thus the controller improves survival and logical-$Z$ retention but leaves logical-$X/Y$ coherence almost completely lost.

We also corrected the isolated-dephasing theorem for the actual two-memory code:

$$
F_e^{(K=2)}(t)=\frac{1+e^{-4\kappa_\phi t}}{2}=0.5107468007
$$

at the reported parameters. The exact simulation agrees to $4.44\times10^{-16}$. The earlier four-dimensional result is now labeled only as an expanded-code diagnostic.

## R2.13 — Complex coherence and conditioning

We now store $\operatorname{Re}\chi_{AB}$ and $\operatorname{Im}\chi_{AB}$ separately and report the requested complex conditioned quantity

$$
\chi_{AB}^{\rm cond}=\frac{\chi_{AB}}{\sqrt{p_Ap_B}}.
$$

At the final controlled boundary, $\chi_{AB}=0.01059093352+2.32\times10^{-21}i$ and $\chi_{AB}^{\rm cond}=0.0217806+4.78\times10^{-21}i$. We retain $2|\chi|/(p_A+p_B)$ only as a symmetric magnitude diagnostic; it equals $|\chi_{AB}^{\rm cond}|$ here because $p_A=p_B$. The negligible imaginary part follows from the real symmetric model rather than from discarding phase information.

## R2.14 — Endpoint synchronization bias

We now distinguish $F_{\rm pre}$, $F_{\rm post}$, the cycle average, and a fixed-seed observation with phase uniform in the final feedback interval. At $t\gamma=8$ these are $0.716652$, $0.761838$, $0.737315$, and $0.738129\pm0.001235$, respectively. The old post-correction endpoint overstates a phase-unsynchronized readout by about $0.0237$. All revised plots label the sampling convention explicitly.

## R2.15 — Liouvillian spectral content

We diagonalized both exact $256\times256$ Liouvillians so that the old long-time fit is tested against the same retrieval-only generator. We use $O_L=|C_A\rangle\langle C_A|-|C_B\rangle\langle C_B|$ and archive both the normalized right-mode Hilbert--Schmidt overlap $\eta_k=|\operatorname{Tr}(O_L^\dagger R_k)|/(\|O_L\|_F\|R_k\|_F)$ and the biorthogonal contribution excited by $|C_A\rangle\langle C_A|-\rho_{\rm ss}$. For $\mathcal L_{\rm ret}$, the label-bearing eigenvalue is $-0.001789017429\gamma$, $\eta=0.999999975$, the label-contrast contribution is $0.999850939$, and its decay time $558.966/\gamma$ agrees with the old fit $558.97/\gamma$. For $\mathcal L_{\rm ret}+\mathcal L_\phi$, the leading target-bearing eigenvalue is $-0.1425220963\gamma$, with decay time $7.01646/\gamma$, $\eta=0.997128099$, and contribution $0.949059667$. Each generator has one zero eigenvalue within $10^{-9}$, identifying both signals as transients rather than stationary attractors.

## R2.16 — Independent numerical validation

We added three independent checks: the analytic two-memory dephasing result; dense matrix exponential versus Krylov propagation, agreeing in vector $2$-norm to $2.15\times10^{-16}$; and an explicitly constructed one-cycle physical Choi matrix. Its minimum eigenvalue is $-3.02\times10^{-16}$ and its trace-preservation error is $4.32\times10^{-15}$. All six new regression tests pass, and every cue, $Q$ matrix, process matrix, spectrum, and random-phase sample is archived as CSV or JSON.

## R2.17 — Measurement and sham controls

We now compare passive evolution, nonselective parity measurement alone, conditional correction, and a syndrome-independent stochastic $Z_1$ sham calibrated to the same mean correction frequency $0.0597223$ per cycle. Measurement alone equals passive evolution numerically. Conditional correction gives target retention $0.761838$ and leakage $0.027490$; the sham gives $0.491237$ and $0.195372$. The improvement therefore requires the measured syndrome to condition the correction.

## R2.18 — Leakage suppression versus label recovery

We now provide the full population matrices and decompose each target gain as

$$
\Delta p_{\rm target}=-\Delta p_{\rm wrong}-\Delta p_{\rm outside}.
$$

At radius one, control changes target, wrong-label, and outside probabilities by $(+0.051858,+0.051858,-0.103716)$. The target gain is therefore exactly paired with the same wrong-label gain and comes from leakage suppression. The label mutual information remains zero. We have revised the text to state this limitation directly.
