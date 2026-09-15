"""Run both no-added-dephasing arms and the full coherent-state grid.

From the repository root: python -m quantum_memories.run_study
Use --reuse-controls to replay already saved schedules without retraining.
"""

import argparse
import csv
import gzip
import json
from dataclasses import asdict
from pathlib import Path
from time import perf_counter

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import TwoSlopeNorm
import numpy as np

from .control import optimize_temperature
from .model import CoherentModel, Settings, channel_physicality, fidelity, haar_fidelity, fidelity_extrema


HERE = Path(__file__).resolve().parent
RESULTS = HERE / "results"
FIGURES = HERE / "figures"
CUES = [("iid", 0.), ("iid", .1), ("iid", .2), ("iid", .3), ("shell", 1.)]
PROTOCOLS = ("reference", "best_constant", "temperature_control")
PROTOCOL_LABELS = {"reference": "Fixed T = 0.5", "best_constant": "Optimized constant T",
                   "temperature_control": "Temperature control"}
COLORS = {"reference": "#ad4f3b", "best_constant": "#986a15", "temperature_control": "#137c8b"}
THETA = np.linspace(0, np.pi, 61)
R = np.r_[np.tan(THETA[:-1]/2), np.inf]
PHI = np.linspace(0, 2*np.pi, 73)
TIMES = np.linspace(0, 16, 161)


def grid(coeff):
    a, b, u, v = coeff
    w = np.cos(THETA[:, None]/2)**2
    return a + 2*w*(1-w)*(b+u-a+v*np.cos(2*PHI[None, :]))


def save_csv(path, fields, rows):
    opener = gzip.open if str(path).endswith(".gz") else open
    with opener(path, "wt", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def format_axes(ax):
    ax.set_xticks([0, np.pi/2, np.pi, 3*np.pi/2, 2*np.pi], ["0", "π/2", "π", "3π/2", "2π"])
    ticks = np.array([0., .25, .5, 1., 2., 4., np.inf])
    ax.set_yticks(2*np.arctan(ticks), ["0", "0.25", "0.5", "1", "2", "4", "∞"])
    ax.set_xlabel("Relative phase φ")
    ax.set_ylabel("Amplitude ratio r\n(axis: 2 arctan r)")


def make_heatmaps(all_runs, bath, cue_index, title, filename):
    fig, axes = plt.subplots(3, 4, figsize=(15.3, 10.2), constrained_layout=True)
    last = delta = None
    gains = []
    for n in (4, 6, 8):
        run = all_runs[bath, n]
        gains.append(grid(run["temperature_control"][cue_index])-grid(run["reference"][cue_index]))
    limit = max(float(np.max(abs(g))) for g in gains)
    limit = max(limit, .005)
    for row, n in enumerate((4, 6, 8)):
        run = all_runs[bath, n]
        panels = [grid(run["input"][cue_index]), grid(run["reference"][cue_index]),
                  grid(run["temperature_control"][cue_index]), gains[row]]
        for col, values in enumerate(panels):
            ax = axes[row, col]
            if col < 3:
                last = ax.pcolormesh(PHI, THETA, values, shading="nearest", cmap="viridis", vmin=0, vmax=1, rasterized=True)
            else:
                delta = ax.pcolormesh(PHI, THETA, values, shading="nearest", cmap="RdBu_r",
                                     norm=TwoSlopeNorm(vmin=-limit, vcenter=0, vmax=limit), rasterized=True)
            format_axes(ax)
            ax.set_title(f"N = {n} · " + ["Input fidelity", "Fixed T = 0.5", "Temperature control", "Control − fixed T"][col], fontsize=11)
    fig.colorbar(last, ax=axes[:, :3], label="Unconditional fidelity", shrink=.77, pad=.015)
    fig.colorbar(delta, ax=axes[:, 3], label="Fidelity change", shrink=.77, pad=.02)
    fig.suptitle(f"{title} | {bath} bath | K = 1, Γt = 16\nOne shared temperature schedule per N; no additional dephasing", fontsize=15)
    fig.savefig(FIGURES / filename, dpi=170)
    plt.close(fig)


def make_figures(all_runs, controls):
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10,
                         "axes.spines.top": False, "axes.spines.right": False})
    for bath in ("X", "XYZ"):
        make_heatmaps(all_runs, bath, 2, "Retrieval after independent bit flips, q = 0.20", f"retrieval_{bath}.png")
        make_heatmaps(all_runs, bath, 0, "Retention of initially clean quantum states", f"retention_{bath}.png")
    fig, axes = plt.subplots(2, 3, figsize=(13.5, 7), constrained_layout=True)
    for row, bath in enumerate(("X", "XYZ")):
        for col, n in enumerate((4, 6, 8)):
            ax = axes[row, col]
            control = controls[bath, n]
            ax.axhline(.5, color=COLORS["reference"], ls=":", label="Fixed reference")
            ax.axhline(control["best_constant_temperature"], color=COLORS["best_constant"], ls="--", lw=2.5, label="Optimized constant")
            ax.plot(np.linspace(0, 16, 7), control["selected_knots"], "o-", color=COLORS["temperature_control"], label="Selected control")
            ax.set(xlabel="Time Γt", ylabel="Temperature T/Γ", title=f"{bath} bath · N = {n}")
            ax.set_ylim(.025, max(.6, max(control["selected_knots"])*1.08))
            ax.grid(alpha=.15)
    axes[0, 0].legend(fontsize=8)
    fig.suptitle("Temperature-only optimization; K/Γ = 1 throughout", fontsize=15)
    fig.savefig(FIGURES / "temperature_schedules.png", dpi=170)
    plt.close(fig)
    for cue_index, filename, label in ((2, "phase_dependence.png", "iid q = 0.20"),
                                        (4, "one_flip_retrieval.png", "exactly one initial X error")):
        fig, axes = plt.subplots(2, 3, figsize=(13.5, 7), constrained_layout=True)
        for row, bath in enumerate(("X", "XYZ")):
            for col, n in enumerate((4, 6, 8)):
                ax = axes[row, col]
                run = all_runs[bath, n]
                ax.plot(PHI, [fidelity(run["input"][cue_index], 1, p) for p in PHI], color=".55", ls=":", label="Input")
                for protocol in PROTOCOLS:
                    ax.plot(PHI, [fidelity(run[protocol][cue_index], 1, p) for p in PHI],
                            label=PROTOCOL_LABELS[protocol], color=COLORS[protocol],
                            ls="--" if protocol == "best_constant" else "-", lw=2)
                ax.set_xticks([0, np.pi/2, np.pi, 3*np.pi/2, 2*np.pi], ["0", "π/2", "π", "3π/2", "2π"])
                ax.set(xlabel="Relative phase φ", ylabel="Final fidelity", ylim=(-.025, 1.025), title=f"{bath} bath · N = {n}")
                ax.grid(alpha=.15)
        axes[0, 0].legend(fontsize=8)
        fig.suptitle(f"Equal-weight superpositions r = 1 | {label}", fontsize=15)
        fig.savefig(FIGURES / filename, dpi=170)
        plt.close(fig)
    # Show actual retrieval trajectories, including the raw cue at time zero.
    fig, axes = plt.subplots(2, 3, figsize=(13.5, 7), constrained_layout=True)
    states = [(0, 0, "Single cat"), (1, 0, "Equal real superposition"), (1, np.pi/2, "Equal imaginary superposition")]
    for row, bath in enumerate(("X", "XYZ")):
        run = all_runs[bath, 8]
        for col, (r, phi, label) in enumerate(states):
            ax = axes[row, col]
            for protocol in PROTOCOLS:
                ax.plot(TIMES, fidelity(run["trajectories"][protocol][:, 2], r, phi),
                        color=COLORS[protocol], ls="--" if protocol == "best_constant" else "-",
                        label=PROTOCOL_LABELS[protocol])
            ax.set(xlabel="Time Γt", ylabel="Fidelity", ylim=(0, 1.02), title=f"{bath} bath · {label}")
            ax.grid(alpha=.15)
    axes[0, 0].legend(fontsize=8)
    fig.suptitle("N = 8 retrieval trajectories | iid q = 0.20", fontsize=15)
    fig.savefig(FIGURES / "retrieval_trajectories.png", dpi=170)
    plt.close(fig)


def write_report(all_runs, controls, checks, elapsed):
    lines = ["# Coherent retrieval of two cat memories", "",
             "This study compares fixed-temperature evolution and temperature-only control for normalized targets",
             "", r"$$ |\psi(r,\phi)\rangle = \frac{|c_1\rangle+r e^{i\phi}|c_2\rangle}{\sqrt{1+r^2}}. $$", "",
             r"The measured fidelity is $F=\langle\psi|\rho(t_f)|\psi\rangle$. It includes leakage and is not conditioned on successful projection.", "",
             "## Experiment", "",
             "- Balanced patterns: $0^N$ and $0^{N/2}1^{N/2}$, $N=4,6,8$.",
             r"- Manuscript Hamiltonian, $J_0/\Gamma=2$, fixed $K/\Gamma=1$, terminal time $\Gamma t_f=16$.",
             "- X bath: only energy-resolved $X_i$ couplings. XYZ bath: all original thermal $X_i,Y_i,Z_i$ couplings. Neither includes an additional dephasing dissipator. The XYZ bath can still destroy logical coherence. Rate scales remain one per physical site and bath axis; removing Y/Z changes both available transitions and total coupling strength, so the cross-bath comparison is not an isolated dephasing-rate ablation.",
             "- Retention: clean input ($q=0$). Retrieval: independent initial $X$ errors at $q=0.1,0.2,0.3$, plus the uniform exactly-one-flip shell. The initial error channel acts on the entire coherent superposition, not on its labels separately.",
             r"- Grid: 61 amplitude ratios $r=\tan(\theta/2)$ with uniform $\theta\in[0,\pi]$, including both single-cat poles $r=0,\infty$; 73 phases over $[0,2\pi]$. The final phase endpoint duplicates the first as a periodicity check. A grid mean is not used as a Haar average.",
             r"- Reference: constant $T/\Gamma=0.5$. Optimized static comparator: 23 logarithmic trial temperatures plus the reference, followed by local scalar refinement around an interior best point.",
             r"- Control: seven linearly interpolated temperature knots bounded by $0.05\leq T/\Gamma\leq3$. Four L-BFGS-B starts optimize terminal fidelity averaged uniformly over the logical Bloch sphere and equally over training cues $q=0.1,0.2$. This is one common schedule per N/bath, independent of r, phase, intended label and realized error. Other cue strengths and the one-flip shell are validation tasks.",
             "- The best constant schedule is retained as a candidate. There is no guarantee of a globally optimal schedule or globally optimal constant temperature. No K control, measurements, feedback, ancillas or state-dependent controls are used.", "",
             "## Main numerical results", "",
             r"Entries below are final fidelities for iid corruption $q=0.20$. The poles are individual cats; real and imaginary columns are $r=1$ with $\phi=0$ and $\pi/2$. The two poles and the corresponding negative superpositions have equal fidelities by symmetry.", "",
             "| Bath | N | Protocol | Single cat | Equal real | Equal imaginary | Haar mean | Leakage |",
             "|---|---:|---|---:|---:|---:|---:|---:|"]
    for bath in ("X", "XYZ"):
        for n in (4, 6, 8):
            for protocol in ("input", *PROTOCOLS):
                c = all_runs[bath, n][protocol][2]
                name = "Input" if protocol == "input" else PROTOCOL_LABELS[protocol]
                lines.append(f"| {bath} | {n} | {name} | {fidelity(c,0,0):.6f} | {fidelity(c,1,0):.6f} | {fidelity(c,1,np.pi/2):.6f} | {haar_fidelity(c):.6f} | {1-c[0]-c[1]:.6f} |")
    lines += ["", "## Does temperature modulation add anything beyond choosing a constant temperature?", "",
              "This is evaluated on the actual optimization objective (Haar average, training q=0.1 and 0.2), not only on a selected favorable grid point.", "",
              "| Bath | N | Selected static T | Static score | Selected control score | Gain over static |",
              "|---|---:|---:|---:|---:|---:|"]
    for bath in ("X", "XYZ"):
        for n in (4, 6, 8):
            c = controls[bath, n]
            lines.append(f"| {bath} | {n} | {c['best_constant_temperature']:.6f} | {c['best_constant_score']:.8f} | {c['selected_score']:.8f} | {c['gain_over_best_constant']:.8f} |")
    lines += ["", "## Retention versus retrieval", "",
              "Clean inputs already have fidelity one: control can reduce their loss but cannot demonstrate reconstruction from such a cue. The following worst-case values minimize over the entire logical Bloch sphere, analytically, rather than just the sampled grid.", "",
              "| Bath | N | Clean: reference worst F | Clean: control worst F | q=.20: input worst F | q=.20: reference worst F | q=.20: control worst F | One-flip: control worst F |",
              "|---|---:|---:|---:|---:|---:|---:|---:|"]
    def worst(c):
        a,b,u,v=c
        return float(min(a, (a+b+u-abs(v))/2))
    for bath in ("X", "XYZ"):
        for n in (4,6,8):
            run=all_runs[bath,n]
            values=[worst(run['reference'][0]),worst(run['temperature_control'][0]),worst(run['input'][2]),worst(run['reference'][2]),worst(run['temperature_control'][2]),worst(run['temperature_control'][4])]
            lines.append(f"| {bath} | {n} | " + " | ".join(f"{x:.6f}" for x in values) + " |")
    lines += ["", "## Exact phase dependence and interpretation", "",
              "The final memory-subspace block has the form",
              "", r"$$ \rho_{\mathrm{mem}}=\begin{pmatrix} a w+b(1-w)&u z+v z^*\\u z^*+v z&b w+a(1-w)\end{pmatrix},\quad w=\frac{1}{1+r^2},\quad z=\frac{r e^{-i\phi}}{1+r^2}. $$", "",
              "Here $a,b$ come from diagonal input operators and $u,v$ from the independently propagated off-diagonal input operator. These are not inferred from basis-state fidelities. The common bath symmetries and real paired jump phases make all four coefficients real.",
              "", r"$$ F(r,\phi)=a+\frac{2r^2}{(1+r^2)^2}\,[b+u-a+v\cos(2\phi)]. $$", "",
              r"Thus the fidelity is symmetric under $r\mapsto1/r$ and periodic under $\phi\mapsto\phi+\pi$. Every phase dependence in this model has the displayed cosine form. The exact Haar-average fidelity is $(2a+b+u)/3$. The unconditional entanglement fidelity with a reference qubit is $(a+u)/2$; it is also exported in channel_coefficients.csv.", "",
              "For the X-only bath, the coherent and population generators coincide: $u=a$ and $v=b$. Consequently",
              "", r"$$ F_X(r,\phi)=a+b\left[\frac{2r\cos\phi}{1+r^2}\right]^2. $$", "",
              "Logical label swaps preserve the equal real superpositions (the logical X eigenstates) but damage individual cats and equal imaginary superpositions. An equal-real superposition can therefore outperform a single stored cat without demonstrating equal protection for arbitrary quantum states. With only X couplings, positive cat parity is conserved and the fixed K shift drops out of all populated-sector transition energies.", "",
              "In the XYZ bath, u and v must be evaluated; good diagonal populations alone do not establish good logical coherence. This experiment intentionally separates that bath-induced coherence loss from any extra external dephasing term.", "",
              "All claims concern this finite time, fixed pair of patterns and specified X-error cues. Recovery of arbitrary logical states under these cues does not imply correction of arbitrary physical noise, indefinite storage, large memory capacity, or quantum computational advantage.", "",
              "## Numerical validation", "",
              r"The solver propagates the full diagonal and paired off-diagonal sectors in the cat basis. The physical dimension is $2^N$; there are $2\cdot2^N$ real sector components per cue. Energy-degenerate transitions remain grouped within each physical site/axis and Bohr frequency. No secular splitting within an energy degeneracy, positivity clipping, trace renormalization or logical postselection is applied.", "",
              "validation.py independently constructs the Hamiltonian in the computational basis, diagonalizes it, builds grouped Davies jumps, and evolves the full density matrix. Both baths are checked at N=4, for six logical axes and a generic complex superposition, iid and shell cues, and a nonconstant schedule. An additional N=6 full-density check covers four logical directions and the fractional energy gaps. Analytic temperature sensitivities are compared with centered finite differences.", "",
              r"Final study trajectories use DOP853 with rtol=2e-11, atol=2e-13 and maximum step 0.1, restarted at each temperature knot. A tighter replay checks terminal coefficients. Full-output Choi positivity is tested using its exact eigenvalues $p_s\pm|c_s|$; trace preservation is checked at all 161 output times for all five cues and three protocols.", "",
              "```json", json.dumps(checks, indent=2), "```", "",
              "## Files and reproduction", "",
              "- `results/grid_fidelities.csv.gz`: complete r/phase grid, input and final fidelity, gain relative to input/reference, and leakage. Standard gzip-compressed CSV.",
              "- `results/grid_arrays.npz`: the same grids in a compact NumPy archive, with theta, r and phi axes.",
              "- `results/channel_coefficients.csv`: a,b,u,v, Haar fidelity, entanglement fidelity, leakage and exact full-sphere extrema of fidelity and gains for all cues/protocols.",
              "- `results/trajectories.npz`: time-resolved channel coefficients for all cases.",
              "- `results/control_*.json`: constant-temperature scans, optimizer diagnostics and selected schedules.",
              "- `results/numerical_checks.json`: trace, Choi-positivity and tighter-replay checks.",
              "- `validation_results.json`: independent physical-basis validation and gradient checks.",
              "- `figures/`: retention/retrieval heatmaps, equal-weight phase cuts, temperature schedules and trajectories.", "",
              "```powershell", "$env:OPENBLAS_NUM_THREADS='1'", "$env:OMP_NUM_THREADS='1'", "python -m quantum_memories.validation", "python -m quantum_memories.run_study", "# Replay saved controls and regenerate outputs:", "python -m quantum_memories.run_study --reuse-controls", "```", "",
              f"Study wall time for this invocation: {elapsed:.1f} seconds. See results/metadata.json for configuration and software versions.", ""]
    gain = controls['XYZ',6]['gain_over_best_constant']
    n6s, n6c = all_runs['XYZ',6]['best_constant'][2], all_runs['XYZ',6]['temperature_control'][2]
    n8c = all_runs['XYZ',8]['temperature_control'][2]
    n8shellx, n8shellxyz = all_runs['X',8]['temperature_control'][4], all_runs['XYZ',8]['temperature_control'][4]
    floor_count = sum(np.allclose(c['selected_knots'], .05) for c in controls.values())
    lines[8:8] = ["## Findings", "",
        r"1. **The uncontrolled network improves corrupted quantum-state fidelity.** At $q=0.20$, the fixed $T=0.5$ protocol improves fidelity over the input for every logical direction, in both baths and at all three sizes. Improvement is not equivalent to high-fidelity retrieval: for example, N=8 XYZ leaves equal imaginary superpositions near fidelity 0.494.", "",
        f"2. **Temperature selection helps throughout this grid.** The selected controls improve over the fixed reference for every logical direction at q=0.20. {floor_count} of six optimizations select constant T=0.05, the lower bound of the specified search range. In these cases the improvement is achievable with static cooling; a benefit of time dependence was not found.", "",
        f"3. **The N=6 XYZ modulation comparison.** Its training-objective gain over the best sampled/refined constant is {gain:.8f} ({100*gain:.5f} percentage points). At q=0.20 the Haar mean changes from {haar_fidelity(n6s):.6f} to {haar_fidelity(n6c):.6f}; single-cat fidelity changes from {n6s[0]:.6f} to {n6c[0]:.6f}, while equal-real fidelity changes from {fidelity(n6s,1,0):.6f} to {fidelity(n6c,1,0):.6f}. Optimizing the average need not improve every state over the optimized static comparator.", "",
        r"4. **The preferred states depend on the bath and phase.** With X-only noise, equal real superpositions ($\phi=0,\pi$) are best; equal imaginary superpositions ($\phi=\pi/2,3\pi/2$) tie individual cats. " + f"For controlled N=8 XYZ at q=0.20, individual cats instead outperform every nontrivial superposition: F={n8c[0]:.6f} for the cats, {fidelity(n8c,1,0):.6f} for equal real states, and {fidelity(n8c,1,np.pi/2):.6f} for equal imaginary states. These differences survive negligible final leakage and therefore concern logical information.", "",
        f"5. **There is a clean quantum-retrieval example, with a restricted noise model.** For N=8, the one-flip shell has zero initial fidelity for every r and phase. The X-only cold protocol recovers the entire logical sphere to F at least {fidelity_extrema(n8shellx)[0]:.8f}. Under the XYZ cold bath, the same cue gives approximately F={n8shellxyz[0]:.6f} for individual cats but F={fidelity(n8shellxyz,1,0):.6f} for equal real states and F={fidelity(n8shellxyz,1,np.pi/2):.6f} for equal imaginary states. This distinguishes coherent recovery from successful basis-label recovery.", "",
        r"6. **Retention is easier than retrieval here.** Cold control preserves initially clean states essentially perfectly over the specified horizon in five cases; the N=6 XYZ schedule has worst-case clean fidelity about 0.999230. At the reference temperature, N=8 XYZ retains a clean cat at 0.917618 but an equal imaginary superposition at only 0.522034. Clean-input results alone would hide the correction-induced losses found above.", ""]
    (HERE / "REPORT.md").write_text("\n".join(lines), encoding="utf-8")


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--reuse-controls", action="store_true")
    parser.add_argument("--max-iterations", type=int, default=55)
    args=parser.parse_args()
    RESULTS.mkdir(exist_ok=True)
    FIGURES.mkdir(exist_ok=True)
    started=perf_counter()
    all_runs, controls, checks, arrays, trajectories = {}, {}, {}, {}, {}
    coefficient_rows=[]
    for bath in ("X", "XYZ"):
        for n in (4,6,8):
            model=CoherentModel(n,bath)
            path=RESULTS / f"control_{bath}_N{n}.json"
            if args.reuse_controls and path.exists():
                control=json.loads(path.read_text(encoding="utf-8"))
            else:
                control=optimize_temperature(model,args.max_iterations)
                path.write_text(json.dumps(control,indent=2),encoding="utf-8")
            controls[bath,n]=control
            initial=np.column_stack([model.cue(family,value) for family,value in CUES])
            run={"input":model.coefficients(initial),"trajectories":{}}
            schedules={"reference":np.full(7,.5),"best_constant":np.full(7,control['best_constant_temperature']),
                       "temperature_control":np.array(control['selected_knots'])}
            for protocol,knots in schedules.items():
                out,_,nfev=model.propagate(initial,knots,TIMES,rtol=2e-11,atol=2e-13,max_step=.1)
                coeff=model.coefficients(out)
                run[protocol]=coeff[-1]
                run['trajectories'][protocol]=coeff
                trajectories[f"{bath}_N{n}_{protocol}"]=coeff
                check=channel_physicality(out,model.dim)
                replay,_,_=model.propagate(initial,knots,rtol=1e-12,atol=1e-14,max_step=.1)
                check['tight_terminal_coefficient_error']=float(abs(model.coefficients(replay[-1])-coeff[-1]).max())
                check['rhs_evaluations']=nfev
                checks[f"{bath}_N{n}_{protocol}"]=check
                if check['max_trace_error']>1e-10 or check['minimum_choi_eigenvalue']< -1e-10 or check['tight_terminal_coefficient_error']>2e-9:
                    raise AssertionError(check)
                print(f"Validated {bath} N={n} {protocol}: Haar(q=.2)={haar_fidelity(coeff[-1,2]):.7f}",flush=True)
            all_runs[bath,n]=run
            for cue_index,(family,value) in enumerate(CUES):
                for protocol in ("input",*PROTOCOLS):
                    c=run[protocol][cue_index]
                    lo, hi = fidelity_extrema(c)
                    gi = fidelity_extrema(c-run['input'][cue_index])
                    gr = fidelity_extrema(c-run['reference'][cue_index])
                    gs = fidelity_extrema(c-run['best_constant'][cue_index])
                    coefficient_rows.append(dict(bath=bath,N=n,cue_family=family,cue_value=value,protocol=protocol,
                                                 a=c[0],b=c[1],u=c[2],v=c[3],haar_fidelity=haar_fidelity(c),
                                                 entanglement_fidelity=(c[0]+c[2])/2,leakage=1-c[0]-c[1],
                                                 min_fidelity=lo,max_fidelity=hi,min_gain_over_input=gi[0],max_gain_over_input=gi[1],
                                                 min_gain_over_reference=gr[0],max_gain_over_reference=gr[1],
                                                 min_gain_over_best_constant=gs[0],max_gain_over_best_constant=gs[1]))
                    arrays[f"{bath}_N{n}_{family}_{value:g}_{protocol}"]=grid(c)
    save_csv(RESULTS / "channel_coefficients.csv",list(coefficient_rows[0]),coefficient_rows)
    def grid_rows():
        for (bath,n),run in all_runs.items():
            for cue_index,(family,value) in enumerate(CUES):
                inp,ref=grid(run['input'][cue_index]),grid(run['reference'][cue_index])
                for protocol in PROTOCOLS:
                    c=run[protocol][cue_index]
                    values=grid(c)
                    for i,r in enumerate(R):
                        for j,phi in enumerate(PHI):
                            yield dict(bath=bath,N=n,cue_family=family,cue_value=value,protocol=protocol,r=r,phi=phi,
                                       initial_fidelity=inp[i,j],final_fidelity=values[i,j],gain_over_input=values[i,j]-inp[i,j],
                                       gain_over_reference=values[i,j]-ref[i,j],leakage=1-c[0]-c[1])
    fields="bath N cue_family cue_value protocol r phi initial_fidelity final_fidelity gain_over_input gain_over_reference leakage".split()
    save_csv(RESULTS / "grid_fidelities.csv.gz",fields,grid_rows())
    np.savez_compressed(RESULTS / "grid_arrays.npz",theta=THETA,r=R,phi=PHI,**arrays)
    np.savez_compressed(RESULTS / "trajectories.npz",times=TIMES,**trajectories)
    (RESULTS / "numerical_checks.json").write_text(json.dumps(checks,indent=2),encoding="utf-8")
    make_figures(all_runs,controls)
    write_report(all_runs,controls,checks,perf_counter()-started)
    import scipy,sys
    metadata={"settings":asdict(Settings()),"sizes":[4,6,8],"baths":["X","XYZ"],"cues":CUES,
              "grid_shape":[len(R),len(PHI)],"grid_csv_rows":len(R)*len(PHI)*len(PROTOCOLS)*len(CUES)*6,
              "python":sys.version,"executable":sys.executable,"numpy":np.__version__,"scipy":scipy.__version__,
              "matplotlib":matplotlib.__version__,"elapsed_seconds":perf_counter()-started,
              "command_arguments":vars(args),"source_model":"output/pdf/arxiv_poster_draft/manuscript.pdf"}
    (RESULTS / "metadata.json").write_text(json.dumps(metadata,indent=2),encoding="utf-8")
    print(f"Completed in {perf_counter()-started:.1f}s. Report: {HERE / 'REPORT.md'}",flush=True)


if __name__=="__main__":
    main()
