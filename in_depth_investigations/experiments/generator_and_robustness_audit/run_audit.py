"""Run all generator, splitting, robustness, and recovery audits."""

from __future__ import annotations

import csv
import json
import platform
from pathlib import Path
import sys

import matplotlib.pyplot as plt
import numpy as np
import scipy
from scipy.linalg import eigvals, expm, norm, svdvals
from scipy.sparse import csr_matrix
from scipy.sparse import save_npz
from scipy.sparse.linalg import expm_multiply

import audit_model as audit


mm = audit.mm
HERE = Path(__file__).resolve().parent
DATA = HERE / "data"
FIGURES = HERE / "figures"


def write_csv(name: str, fieldnames: list[str], rows: list[dict[str, object]]) -> None:
    with (DATA / name).open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def energy_and_jump_audit() -> dict[str, object]:
    hamiltonian = audit.hamiltonian_lambda(1.0)
    eigenspaces = audit.spectral_projectors(hamiltonian)
    records = audit.sector_jump_records(
        hamiltonian, beta=4.0, sector_rates={"X": 1.0, "Y": 1.0, "Z": 1.0}
    )
    energy_rows = [
        {"energy": energy, "degeneracy": int(round(np.trace(projector).real))}
        for energy, projector in eigenspaces
    ]
    write_csv("hamiltonian_spectrum.csv", ["energy", "degeneracy"], energy_rows)

    frequency_rows: list[dict[str, object]] = []
    for axis in ("X", "Y", "Z"):
        axis_records = [record for record in records if record.axis == axis]
        for delta in sorted({record.delta_energy for record in axis_records}):
            selected = [record for record in axis_records if record.delta_energy == delta]
            frequency_rows.append(
                {
                    "axis": axis,
                    "delta_energy": delta,
                    "G_delta": selected[0].rate,
                    "component_count": len(selected),
                    "sum_component_norm_squared": sum(record.bare_component_norm**2 for record in selected),
                }
            )
    write_csv(
        "bohr_frequencies_and_rates.csv",
        ["axis", "delta_energy", "G_delta", "component_count", "sum_component_norm_squared"],
        frequency_rows,
    )

    basis_states = audit.canonical_cat_eigenbasis()
    transition_rows: list[dict[str, object]] = []
    for site, axis_name, axis in ((0, "X", mm.X), (0, "Y", mm.Y), (0, "Z", mm.Z)):
        coupling = mm.single_site(axis, site)
        for initial in basis_states:
            for final in basis_states:
                amplitude = np.vdot(final["ket"], coupling @ initial["ket"])
                if abs(amplitude) > 1e-10:
                    transition_rows.append(
                        {
                            "site_one_based": site + 1,
                            "axis": axis_name,
                            "initial": initial["label"],
                            "initial_energy": initial["energy"],
                            "final": final["label"],
                            "final_energy": final["energy"],
                            "delta_energy": float(final["energy"] - initial["energy"]),
                            "amplitude_real": float(amplitude.real),
                            "amplitude_imag": float(amplitude.imag),
                        }
                    )
    write_csv(
        "explicit_site1_transition_list.csv",
        list(transition_rows[0]),
        transition_rows,
    )

    z_plus = next(
        record
        for record in records
        if record.axis == "Z" and record.site == 0 and np.isclose(record.delta_energy, 2.0)
    )
    matrix_rows = []
    for row in range(mm.DIMENSION):
        for column in range(mm.DIMENSION):
            value = z_plus.jump[row, column]
            if abs(value) > 1e-12:
                matrix_rows.append(
                    {
                        "row_basis": f"{row:04b}",
                        "column_basis": f"{column:04b}",
                        "real": float(value.real),
                        "imag": float(value.imag),
                    }
                )
    write_csv("explicit_jump_Z1_delta_plus2.csv", list(matrix_rows[0]), matrix_rows)

    generator, _ = audit.sector_liouvillian(
        hamiltonian, 4.0, {"X": 1.0, "Y": 1.0, "Z": 1.0}
    )
    np.save(DATA / "hamiltonian_lambda1.npy", hamiltonian)
    save_npz(DATA / "retrieval_liouvillian_lambda1.npz", generator)
    np.savez_compressed(
        DATA / "davies_jump_operators_lambda1.npz",
        **{f"jump_{index:03d}": record.jump for index, record in enumerate(records)},
    )
    dense = generator.toarray()
    gibbs = mm.gibbs_state(hamiltonian, 4.0)
    residual = np.linalg.norm(dense @ gibbs.reshape(-1, order="F"))
    singular_values = np.sort(svdvals(dense))
    leading = sorted(eigvals(dense), key=lambda value: abs(value))[:8]
    nullity_tolerances = {
        f"{tolerance:.0e}": int(np.count_nonzero(singular_values < tolerance))
        for tolerance in (1e-8, 1e-10, 1e-12)
    }
    return {
        "energy_levels": energy_rows,
        "bohr_frequencies": sorted({record.delta_energy for record in records}),
        "jump_count": len(records),
        "sector_jump_counts": {
            axis: sum(record.axis == axis for record in records) for axis in ("X", "Y", "Z")
        },
        "G_zero": audit.fermi_rate(0.0, 4.0, 1.0),
        "gibbs_stationary_residual_frobenius": float(residual),
        "smallest_singular_values": singular_values[:8].tolist(),
        "numerical_nullity_by_absolute_tolerance": nullity_tolerances,
        "leading_eigenvalues_real_imag": [[float(value.real), float(value.imag)] for value in leading],
        "explicit_jump": {
            "axis": "Z",
            "site_one_based": 1,
            "delta_energy": 2.0,
            "G_delta": z_plus.rate,
            "bare_component_norm": z_plus.bare_component_norm,
            "nonzero_computational_basis_entries": len(matrix_rows),
        },
    }


def splitting_audit() -> dict[str, object]:
    hamiltonian = audit.hamiltonian_lambda(1.0)
    l_ret, _ = audit.sector_liouvillian(
        hamiltonian, 4.0, {"X": 1.0, "Y": 1.0, "Z": 1.0}
    )
    l_phi = mm.liouvillian(
        np.zeros_like(hamiltonian), mm.phase_dephasing_jumps(0.12)
    )
    ret = l_ret.toarray()
    phi = l_phi.toarray()
    commutator = ret @ phi - phi @ ret
    comm_fro = norm(commutator, "fro")
    comm_spectral = norm(commutator, 2)
    initial = mm.projector(mm.memory_superposition()).reshape(-1, order="F")
    rows: list[dict[str, object]] = []
    for step in (0.5, 0.25, 0.125, 0.0625):
        exact = expm((ret + phi) * step)
        lie = expm(phi * step) @ expm(ret * step)
        strang = expm(phi * step / 2.0) @ expm(ret * step) @ expm(phi * step / 2.0)
        exact_state = exact @ initial
        for method, approximate in (("Lie", lie), ("Strang", strang)):
            difference = approximate - exact
            state_difference = (approximate @ initial - exact_state).reshape(
                (mm.DIMENSION, mm.DIMENSION), order="F"
            )
            rows.append(
                {
                    "step": step,
                    "method": method,
                    "relative_superoperator_frobenius_error": norm(difference, "fro") / norm(exact, "fro"),
                    "representative_state_trace_distance": 0.5 * np.linalg.eigvalsh(0.5 * (state_difference + state_difference.conj().T)).__abs__().sum(),
                }
            )
    write_csv("splitting_error.csv", list(rows[0]), rows)

    figure, axis = plt.subplots(figsize=(6.8, 4.5), constrained_layout=True)
    for method, marker, color in (("Lie", "o", "#D55E00"), ("Strang", "s", "#0072B2")):
        selected = [row for row in rows if row["method"] == method]
        axis.loglog(
            [row["step"] for row in selected],
            [row["representative_state_trace_distance"] for row in selected],
            marker=marker,
            color=color,
            linewidth=2,
            label=method,
        )
    axis.set(
        xlabel=r"Step $\Delta t\,\Gamma$",
        ylabel="One-step trace-distance error",
        title="The retrieval and phase generators do not commute",
    )
    axis.grid(alpha=0.25, which="both")
    axis.legend()
    figure.savefig(FIGURES / "splitting-error.png", dpi=220)
    plt.close(figure)

    step = 0.25
    exact_cycle = expm((ret + phi) * step)
    feedback_cycle = audit.superoperator_feedback() @ exact_cycle
    channel_checks = audit.choi_diagnostics(feedback_cycle, mm.DIMENSION)
    return {
        "commutator_frobenius_norm": float(comm_fro),
        "commutator_spectral_norm": float(comm_spectral),
        "relative_commutator_frobenius": float(comm_fro / (norm(ret, "fro") * norm(phi, "fro"))),
        "errors": rows,
        "exact_combined_feedback_cycle_choi": channel_checks,
    }


def trajectory_metrics(states: np.ndarray, target_index: int = 0) -> dict[str, float]:
    target = mm.MEMORIES[target_index]
    other = mm.MEMORIES[1 - target_index]
    cat_fidelity = mm.fidelity(states, target)
    target_label = audit.expectation(states, audit.label_projector(target_index))
    wrong_label = audit.expectation(states, audit.label_projector(1 - target_index))
    manifold = audit.expectation(states, mm.MEMORY_PROJECTOR)
    return {
        "initial_cat_fidelity": float(cat_fidelity[0]),
        "peak_cat_fidelity": float(cat_fidelity.max()),
        "final_cat_fidelity": float(cat_fidelity[-1]),
        "initial_target_label_population": float(target_label[0]),
        "peak_target_label_population": float(target_label.max()),
        "final_target_label_population": float(target_label[-1]),
        "final_wrong_label_population": float(wrong_label[-1]),
        "final_memory_manifold_population": float(manifold[-1]),
    }


def lambda_and_sector_audit() -> dict[str, object]:
    times = np.linspace(0.0, 8.0, 81)
    initial = mm.bit_flip_corruption(mm.projector(mm.MEMORIES[0]), 0.08)
    lambda_rows: list[dict[str, object]] = []
    for lambda_stab in np.linspace(0.0, 2.0, 9):
        hamiltonian = audit.hamiltonian_lambda(float(lambda_stab))
        generator, _ = audit.sector_liouvillian(
            hamiltonian, 4.0, {"X": 1.0, "Y": 1.0, "Z": 1.0}
        )
        metrics = trajectory_metrics(audit.propagate(generator, initial, times))
        lambda_rows.append({"lambda": float(lambda_stab), **metrics})
    write_csv("stabilizer_strength_sweep.csv", list(lambda_rows[0]), lambda_rows)

    sector_conditions = {
        "X_only": {"X": 1.0, "Y": 0.0, "Z": 0.0},
        "X_plus_Z": {"X": 1.0, "Y": 0.0, "Z": 1.0},
        "X_plus_Y": {"X": 1.0, "Y": 1.0, "Z": 0.0},
        "X_Y_Z": {"X": 1.0, "Y": 1.0, "Z": 1.0},
        "Z_only": {"X": 0.0, "Y": 0.0, "Z": 1.0},
    }
    sector_rows: list[dict[str, object]] = []
    hamiltonian = audit.hamiltonian_lambda(1.0)
    for name, rates in sector_conditions.items():
        generator, records = audit.sector_liouvillian(hamiltonian, 4.0, rates)
        metrics = trajectory_metrics(audit.propagate(generator, initial, times))
        sector_rows.append(
            {
                "condition": name,
                "Gamma_X": rates["X"],
                "Gamma_Y": rates["Y"],
                "Gamma_Z": rates["Z"],
                "jump_count": len(records),
                **metrics,
            }
        )
    write_csv("bath_sector_ablation.csv", list(sector_rows[0]), sector_rows)

    rate_rows: list[dict[str, object]] = []
    for gamma_y in (0.0, 0.25, 1.0):
        for gamma_z in (0.0, 0.25, 1.0):
            rates = {"X": 1.0, "Y": gamma_y, "Z": gamma_z}
            generator, _ = audit.sector_liouvillian(
                hamiltonian,
                4.0,
                rates,
                external_dephasing=[0.12] * mm.N_QUBITS,
            )
            metrics = trajectory_metrics(audit.propagate(generator, initial, times))
            rate_rows.append({"Gamma_X": 1.0, "Gamma_Y": gamma_y, "Gamma_Z": gamma_z, **metrics})
    write_csv("bath_sector_rate_sweep.csv", list(rate_rows[0]), rate_rows)

    rate_values = (0.0, 0.25, 1.0)
    cat_grid = np.asarray(
        [row["peak_cat_fidelity"] for row in rate_rows], dtype=float
    ).reshape((3, 3))
    label_grid = np.asarray(
        [row["peak_target_label_population"] for row in rate_rows], dtype=float
    ).reshape((3, 3))
    heatmap_figure, heatmap_axes = plt.subplots(
        1, 2, figsize=(9.2, 4.15), constrained_layout=True
    )
    for axis, grid, title in (
        (heatmap_axes[0], cat_grid, "Peak cat fidelity"),
        (heatmap_axes[1], label_grid, "Peak classical-label population"),
    ):
        image = axis.imshow(grid, origin="lower", vmin=0.7, vmax=0.86, cmap="viridis")
        axis.set(
            xticks=range(3),
            xticklabels=rate_values,
            yticks=range(3),
            yticklabels=rate_values,
            xlabel=r"$\Gamma_Z/\Gamma_X$",
            ylabel=r"$\Gamma_Y/\Gamma_X$",
            title=title,
        )
        for row_index in range(3):
            for column_index in range(3):
                axis.text(
                    column_index,
                    row_index,
                    f"{grid[row_index, column_index]:.3f}",
                    ha="center",
                    va="center",
                    color="white" if grid[row_index, column_index] < 0.78 else "black",
                )
    heatmap_figure.colorbar(image, ax=heatmap_axes, shrink=0.86, label="Peak metric")
    heatmap_figure.savefig(FIGURES / "sector-rate-sweep.png", dpi=220)
    plt.close(heatmap_figure)

    figure, axes = plt.subplots(1, 2, figsize=(11.0, 4.35), constrained_layout=True)
    axes[0].plot(
        [row["lambda"] for row in lambda_rows],
        [row["peak_cat_fidelity"] for row in lambda_rows],
        "o-",
        color="#0072B2",
        label="Peak cat fidelity",
    )
    axes[0].plot(
        [row["lambda"] for row in lambda_rows],
        [row["peak_target_label_population"] for row in lambda_rows],
        "s--",
        color="#D55E00",
        label="Peak classical-label population",
    )
    axes[0].set(xlabel=r"Stabilizer strength $\lambda/\Gamma_X$", ylabel="Peak metric", title="Hebbian versus stabilizer assistance", ylim=(0, 1.02))
    axes[0].grid(alpha=0.25)
    axes[0].legend(fontsize=9)
    names = [row["condition"] for row in sector_rows]
    x_values = np.arange(len(names))
    axes[1].bar(x_values - 0.18, [row["peak_target_label_population"] for row in sector_rows], width=0.36, color="#D55E00", label="Target-label population")
    axes[1].bar(x_values + 0.18, [row["peak_cat_fidelity"] for row in sector_rows], width=0.36, color="#0072B2", label="Cat fidelity")
    axes[1].set(xticks=x_values, xticklabels=names, ylabel="Peak metric", title="Bath-sector ablation", ylim=(0, 1.02))
    axes[1].tick_params(axis="x", rotation=25)
    axes[1].grid(alpha=0.2, axis="y")
    axes[1].legend(fontsize=9)
    figure.savefig(FIGURES / "lambda-and-sector-audit.png", dpi=220)
    plt.close(figure)
    return {"lambda_sweep": lambda_rows, "sector_ablation": sector_rows, "sector_rate_sweep": rate_rows}


def recovery_robustness_audit() -> dict[str, object]:
    scenarios = {
        "symmetric_local": {"local": [0.12, 0.12, 0.12, 0.12], "correlated": [], "drift": [0, 0, 0, 0]},
        "left_pair_dominant": {"local": [0.24, 0.18, 0.04, 0.02], "correlated": [], "drift": [0, 0, 0, 0]},
        "right_pair_dominant": {"local": [0.03, 0.04, 0.20, 0.18], "correlated": [], "drift": [0, 0, 0, 0]},
        "undetected_logical_correlation": {"local": [0.08] * 4, "correlated": [(0b1010, 0.08)], "drift": [0, 0, 0, 0]},
        "harmless_stabilizer_correlation": {"local": [0.08] * 4, "correlated": [(0b1100, 0.08)], "drift": [0, 0, 0, 0]},
        "coherent_right_pair_drift": {"local": [0.08] * 4, "correlated": [], "drift": [0.0, 0.0, 0.18, -0.11]},
        "mixed_nonuniform": {"local": [0.18, 0.07, 0.13, 0.03], "correlated": [(0b1010, 0.04)], "drift": [0.05, -0.02, 0.12, 0.0]},
    }
    duration = 0.25
    cycles = 32
    odd_masks = [mask for mask in range(16) if mask.bit_count() % 2 == 1]
    rows: list[dict[str, object]] = []
    for scenario_name, parameters in scenarios.items():
        candidates: list[tuple[int, np.ndarray, dict[str, float], float]] = []
        for mask in odd_masks:
            channel, diagnostics = audit.encoded_phase_recovery_channel(
                parameters["local"], parameters["correlated"], parameters["drift"], duration, mask
            )
            final_fe = audit.entanglement_fidelity(channel, cycles)
            candidates.append((mask, channel, diagnostics, final_fe))
        fixed = next(candidate for candidate in candidates if candidate[0] == 0b1000)
        best = max(candidates, key=lambda candidate: candidate[3])
        for recovery_name, candidate in (("fixed_Z1", fixed), ("finite_ML", best)):
            mask, channel, diagnostics, final_fe = candidate
            rows.append(
                {
                    "scenario": scenario_name,
                    "recovery": recovery_name,
                    "correction_mask": f"{mask:04b}",
                    "entanglement_fidelity_one_cycle": diagnostics["entanglement_fidelity_one_cycle"],
                    "average_fidelity_one_cycle": audit.average_gate_fidelity(diagnostics["entanglement_fidelity_one_cycle"]),
                    "entanglement_fidelity_32_cycles": final_fe,
                    "average_fidelity_32_cycles": audit.average_gate_fidelity(final_fe),
                    "logical_tp_error": diagnostics["logical_tp_error_from_kraus"],
                    "choi_minimum_eigenvalue": diagnostics["choi_minimum_eigenvalue"],
                    "average_code_leakage": diagnostics["average_code_leakage"],
                }
            )
    write_csv("asymmetric_correlated_recovery.csv", list(rows[0]), rows)

    figure, axis = plt.subplots(figsize=(9.2, 4.8), constrained_layout=True)
    scenario_names = list(scenarios)
    fixed_values = [next(row["entanglement_fidelity_32_cycles"] for row in rows if row["scenario"] == name and row["recovery"] == "fixed_Z1") for name in scenario_names]
    best_values = [next(row["entanglement_fidelity_32_cycles"] for row in rows if row["scenario"] == name and row["recovery"] == "finite_ML") for name in scenario_names]
    x_values = np.arange(len(scenario_names))
    axis.bar(x_values - 0.18, fixed_values, width=0.36, color="0.45", label=r"Fixed $Z_1$")
    axis.bar(x_values + 0.18, best_values, width=0.36, color="#0072B2", label="Best odd-$Z$ finite recovery")
    axis.set(xticks=x_values, xticklabels=[name.replace("_", "\n") for name in scenario_names], ylabel=r"Logical $F_e$ after 32 cycles", title="Robustness of parity recovery beyond symmetric dephasing", ylim=(0, 1.02))
    axis.tick_params(axis="x", labelsize=8)
    axis.grid(alpha=0.2, axis="y")
    axis.legend(fontsize=9)
    figure.savefig(FIGURES / "recovery-robustness.png", dpi=220)
    plt.close(figure)
    return {"cycle_time": duration, "cycles": cycles, "rows": rows, "sdp_optimization_performed": False}


def symmetry_and_splitting_audit() -> dict[str, object]:
    logical_z = mm.pauli_string("ZIZI")
    times = np.linspace(0.0, 400.0, 161)
    rows: list[dict[str, object]] = []
    for delta in (0.0, 0.02, 0.05, 0.1):
        hamiltonian = audit.hamiltonian_lambda(1.0) + delta * logical_z
        standard, _ = audit.sector_liouvillian(
            hamiltonian, 4.0, {"X": 1.0, "Y": 1.0, "Z": 1.0}
        )
        preserving_jumps = audit.resolved_coupling_jumps(
            hamiltonian, 4.0, 1.0, audit.symmetry_preserving_couplings()
        )
        preserving = mm.liouvillian(hamiltonian, preserving_jumps)
        for initial_index, initial_label in enumerate(mm.MEMORY_LABELS):
            initial = mm.projector(mm.MEMORIES[initial_index])
            for name, generator in (("local_XYZ", standard), ("ZL_preserving_two_body", preserving)):
                states = audit.propagate(generator, initial, times)
                populations = mm.memory_populations(states)
                signed_contrast = populations[:, initial_index] - populations[:, 1 - initial_index]
                rows.append(
                    {
                        "logical_splitting_delta": delta,
                        "initial_label": initial_label,
                        "dissipator": name,
                        "final_memory_A": float(populations[-1, 0]),
                        "final_memory_B": float(populations[-1, 1]),
                        "final_outside": float(populations[-1, 2]),
                        "final_correct_minus_wrong": float(signed_contrast[-1]),
                        "minimum_correct_minus_wrong": float(signed_contrast.min()),
                    }
                )
    write_csv("logical_splitting_and_symmetry.csv", list(rows[0]), rows)

    cue_times = np.linspace(0.0, 8.0, 81)
    cue_hamiltonian = audit.hamiltonian_lambda(1.0)
    cue_jumps = audit.resolved_coupling_jumps(
        cue_hamiltonian, 4.0, 1.0, audit.symmetry_preserving_couplings()
    )
    cue_generator = mm.liouvillian(cue_hamiltonian, cue_jumps)
    cue_rows: list[dict[str, object]] = []
    for initial_index, initial_label in enumerate(mm.MEMORY_LABELS):
        corrupted = mm.bit_flip_corruption(mm.projector(mm.MEMORIES[initial_index]), 0.08)
        states = audit.propagate(cue_generator, corrupted, cue_times)
        metrics = trajectory_metrics(states, target_index=initial_index)
        cue_rows.append({"initial_label": initial_label, **metrics})
    write_csv("symmetry_preserving_corrupted_cues.csv", list(cue_rows[0]), cue_rows)

    figure, axis = plt.subplots(figsize=(6.8, 4.4), constrained_layout=True)
    for name, initial_label, color, marker, linestyle in (
        ("local_XYZ", "A", "#D55E00", "o", "-"),
        ("local_XYZ", "B", "#E69F00", "^", "--"),
        ("ZL_preserving_two_body", "A", "#0072B2", "s", "-"),
        ("ZL_preserving_two_body", "B", "#56B4E9", "D", "--"),
    ):
        selected = [row for row in rows if row["dissipator"] == name and row["initial_label"] == initial_label]
        axis.plot(
            [row["logical_splitting_delta"] for row in selected],
            [row["final_correct_minus_wrong"] for row in selected],
            marker=marker,
            color=color,
            linestyle=linestyle,
            linewidth=2,
            label=f"{name.replace('_', ' ')}, input {initial_label}",
        )
    axis.set(
        xlabel=r"Logical splitting $\delta/\Gamma$",
        ylabel=r"Correct-minus-wrong contrast at $t\Gamma=400$",
        title="Logical-sector mixing is dissipator dependent",
        ylim=(0, 1.03),
    )
    axis.grid(alpha=0.25)
    axis.legend(fontsize=9)
    figure.savefig(FIGURES / "logical-splitting-symmetry.png", dpi=220)
    plt.close(figure)
    return {"logical_Z_operator": "Z1 Z3", "rows": rows, "corrupted_cue_rows": cue_rows}


def transverse_field_audit() -> dict[str, object]:
    initial = mm.bit_flip_corruption(mm.projector(mm.MEMORIES[0]), 0.08)
    times = np.linspace(0.0, 8.0, 81)
    h_zero = audit.hamiltonian_lambda(1.0)
    frozen_records = audit.sector_jump_records(h_zero, 4.0, {"X": 1.0, "Y": 1.0, "Z": 1.0})
    frozen_jumps = [record.jump for record in frozen_records]
    rows: list[dict[str, object]] = []
    for omega in (0.0, 0.001, 0.025, 0.05, 0.1, 0.2):
        hamiltonian = audit.hamiltonian_lambda(1.0, transverse_field=omega)
        frozen_generator = mm.liouvillian(hamiltonian, frozen_jumps)
        rebuilt_generator, rebuilt_records = audit.sector_liouvillian(
            hamiltonian, 4.0, {"X": 1.0, "Y": 1.0, "Z": 1.0}
        )
        gibbs = mm.gibbs_state(hamiltonian, 4.0).reshape(-1, order="F")
        for convention, generator, jump_count in (
            ("frozen_at_Omega_0", frozen_generator, len(frozen_records)),
            ("rebuilt_full_secular", rebuilt_generator, len(rebuilt_records)),
        ):
            states = audit.propagate(generator, initial, times)
            metrics = trajectory_metrics(states)
            rows.append(
                {
                    "Omega": omega,
                    "generator_convention": convention,
                    "jump_count": jump_count,
                    "gibbs_residual": float(np.linalg.norm(generator @ gibbs)),
                    **metrics,
                }
            )
    write_csv("transverse_field_generator_comparison.csv", list(rows[0]), rows)

    figure, axes = plt.subplots(1, 2, figsize=(10.8, 4.3), constrained_layout=True)
    for convention, color, marker in (("frozen_at_Omega_0", "#D55E00", "o"), ("rebuilt_full_secular", "#0072B2", "s")):
        selected = [row for row in rows if row["generator_convention"] == convention]
        axes[0].plot([row["Omega"] for row in selected], [row["peak_cat_fidelity"] for row in selected], marker=marker, color=color, linewidth=2, label=convention.replace("_", " "))
        axes[1].semilogy([row["Omega"] for row in selected], [max(row["gibbs_residual"], 1e-16) for row in selected], marker=marker, color=color, linewidth=2, label=convention.replace("_", " "))
    axes[0].set(xlabel=r"Transverse field $\Omega/\Gamma$", ylabel="Peak target-cat fidelity", title="Observable sensitivity")
    axes[1].set(xlabel=r"Transverse field $\Omega/\Gamma$", ylabel=r"$\|\mathcal{L}[\rho_\beta(H_\Omega)]\|_2$", title="Thermodynamic consistency")
    for axis in axes:
        axis.grid(alpha=0.25)
    axes[0].legend(fontsize=8)
    figure.savefig(FIGURES / "transverse-generator-consistency.png", dpi=220)
    plt.close(figure)
    return {"rows": rows}


def numerical_validation() -> dict[str, object]:
    hamiltonian_zero = np.zeros((mm.DIMENSION, mm.DIMENSION), dtype=np.complex128)
    generator = mm.liouvillian(hamiltonian_zero, mm.phase_dephasing_jumps(0.12))
    initial = mm.projector(mm.MEMORIES[0])
    times = np.linspace(0.0, 2.0, 21)
    states = audit.propagate(generator, initial, times)
    coherence = np.asarray(
        [abs(rho[0, 15]) / abs(initial[0, 15]) for rho in states]
    )
    analytic = np.exp(-8.0 * 0.12 * times)
    analytic_error = float(np.max(np.abs(coherence - analytic)))

    hamiltonian = audit.hamiltonian_lambda(1.0)
    full_generator, _ = audit.sector_liouvillian(
        hamiltonian,
        4.0,
        {"X": 1.0, "Y": 1.0, "Z": 1.0},
        external_dephasing=[0.12] * 4,
    )
    vector = mm.projector(mm.memory_superposition()).reshape(-1, order="F")
    sparse_result = expm_multiply(full_generator * 0.25, vector)
    dense_generator = full_generator.toarray()
    dense_result = expm(dense_generator * 0.25) @ vector
    dense_sparse_error = float(np.linalg.norm(sparse_result - dense_result))
    eigenvalues, eigenvectors = np.linalg.eig(dense_generator)
    eigen_coefficients = np.linalg.solve(eigenvectors, vector)
    eigen_result = eigenvectors @ (np.exp(0.25 * eigenvalues) * eigen_coefficients)
    eigen_sparse_error = float(np.linalg.norm(eigen_result - sparse_result))
    eigenvector_condition_number = float(np.linalg.cond(eigenvectors))

    environment = {
        "python": sys.version,
        "platform": platform.platform(),
        "numpy": np.__version__,
        "scipy": scipy.__version__,
        "matplotlib": plt.matplotlib.__version__,
    }
    with (DATA / "environment.json").open("w", encoding="utf-8") as handle:
        json.dump(environment, handle, indent=2)
    return {
        "pure_dephasing_coherence_formula": "exp(-8 kappa_phi t)",
        "pure_dephasing_maximum_absolute_error": analytic_error,
        "dense_expm_vs_sparse_expm_multiply_vector_error": dense_sparse_error,
        "eigendecomposition_vs_sparse_expm_multiply_vector_error": eigen_sparse_error,
        "eigenvector_matrix_condition_number": eigenvector_condition_number,
        "environment": environment,
    }


def main() -> None:
    DATA.mkdir(parents=True, exist_ok=True)
    FIGURES.mkdir(parents=True, exist_ok=True)
    summary = {
        "model_specification": energy_and_jump_audit(),
        "noncommuting_generators": splitting_audit(),
        "stabilizer_and_bath_sectors": lambda_and_sector_audit(),
        "recovery_robustness": recovery_robustness_audit(),
        "logical_splitting_and_symmetry": symmetry_and_splitting_audit(),
        "transverse_field": transverse_field_audit(),
        "numerical_validation": numerical_validation(),
    }
    with (DATA / "summary.json").open("w", encoding="utf-8") as handle:
        json.dump(summary, handle, indent=2)
    model_card = {
        "qubits": 4,
        "hamiltonian": "-(Z1 Z2 + Z3 Z4) - lambda X1 X2 X3 X4",
        "primary_lambda": 1.0,
        "beta": 4.0,
        "rate_function": "G_a(Delta)=Gamma_a/(1+exp(beta Delta))",
        "sector_rates": {"Gamma_X": 1.0, "Gamma_Y": 1.0, "Gamma_Z": 1.0},
        "external_phase_rate_per_site": 0.12,
        "vectorization": "column-major",
        "secular_tolerance": 1e-9,
        "feedback_cycle": 0.25,
        "binary_archives": {
            "hamiltonian": "hamiltonian_lambda1.npy",
            "retrieval_liouvillian": "retrieval_liouvillian_lambda1.npz",
            "davies_jump_operators": "davies_jump_operators_lambda1.npz",
        },
    }
    with (DATA / "machine_readable_model.json").open("w", encoding="utf-8") as handle:
        json.dump(model_card, handle, indent=2)
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
