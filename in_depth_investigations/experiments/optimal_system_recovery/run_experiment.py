"""Generate figures and machine-readable results for optimal recovery."""

from __future__ import annotations

import csv
import importlib.util
import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from optimal_system_recovery import (
    CODE_PATTERNS,
    LOGICAL_DIMENSION,
    cumulative_recovered_probabilities,
    error_class_probabilities,
    kl_residual_by_error_product,
    mask_label,
    numerical_channel_diagnostics,
    phase_flip_probability,
    recovered_logical_probabilities,
    recovery_metrics,
)


HERE = Path(__file__).resolve().parent
FIGURES = HERE / "figures"
DATA = HERE / "data"
DEPHASING_RATE = 0.12
TOTAL_TIME = 8.0
REFERENCE_CYCLE = 0.25


def main() -> None:
    FIGURES.mkdir(parents=True, exist_ok=True)
    DATA.mkdir(parents=True, exist_ok=True)
    times = np.linspace(0.0, TOTAL_TIME, 161)
    metrics = recovery_metrics(times, DEPHASING_RATE)

    # Performance of a storage interval followed by one recovery.
    figure, axes = plt.subplots(1, 2, figsize=(11.2, 4.35), constrained_layout=True)
    axes[0].plot(times, metrics.entanglement_fidelity_no_recovery, color="0.35", linewidth=2.2, label="No recovery")
    axes[0].plot(times, metrics.entanglement_fidelity_parity, color="#0072B2", linewidth=2.2, label=r"Parity + fixed $Z_1$")
    axes[0].plot(times, metrics.entanglement_fidelity_optimal, color="#CC79A7", linewidth=1.5, linestyle="--", label="Optimal system-only (exactly equal)")
    axes[0].plot(times, metrics.entanglement_fidelity_oracle, color="#009E73", linewidth=2.0, linestyle=":", label="Oracle: external branch record")
    axes[0].set(title="Entanglement fidelity", ylabel=r"$F_e$")
    axes[1].plot(times, metrics.average_fidelity_no_recovery, color="0.35", linewidth=2.2, label="No recovery")
    axes[1].plot(times, metrics.average_fidelity_parity, color="#0072B2", linewidth=2.2, label=r"Parity + fixed $Z_1$")
    axes[1].plot(times, metrics.average_fidelity_optimal, color="#CC79A7", linewidth=1.5, linestyle="--", label="Optimal system-only (exactly equal)")
    axes[1].plot(times, metrics.average_fidelity_oracle, color="#009E73", linewidth=2.0, linestyle=":", label="Oracle: external branch record")
    axes[1].set(title="Haar-averaged logical fidelity", ylabel=r"$F_{\rm avg}$")
    for axis in axes:
        axis.set(xlabel=r"Storage interval $t\gamma$", xlim=(0, TOTAL_TIME), ylim=(0, 1.01))
        axis.grid(alpha=0.22)
    axes[0].legend(fontsize=8.5, loc="lower left")
    figure.savefig(FIGURES / "recovery-performance.png", dpi=220)
    plt.close(figure)

    # Leakage is physical; TP defect refers to projecting the no-recovery
    # physical channel back to the code without a completion map.
    figure, axes = plt.subplots(1, 2, figsize=(11.2, 4.25), constrained_layout=True)
    axes[0].plot(times, 1.0 - metrics.code_survival_no_recovery, color="0.35", linewidth=2.2, label="No recovery")
    axes[0].plot(times, 1.0 - metrics.code_survival_parity, color="#0072B2", linewidth=2.0, label="Parity / optimal")
    axes[0].plot(times, 1.0 - metrics.code_survival_oracle, color="#009E73", linewidth=1.8, linestyle=":", label="Oracle")
    axes[0].set(title="Population outside the code", ylabel="Leakage")
    axes[1].plot(times, metrics.logical_tp_defect_no_recovery, color="0.35", linewidth=2.2, label="Projected no-recovery block")
    axes[1].plot(times, metrics.logical_tp_defect_parity, color="#0072B2", linewidth=2.0, label="Parity / optimal CPTP")
    axes[1].plot(times, metrics.logical_tp_defect_oracle, color="#009E73", linewidth=1.8, linestyle=":", label="Oracle")
    axes[1].set(title="Logical trace-preservation diagnostic", ylabel=r"$1-\operatorname{Tr}[\mathcal{E}_L(I/d)]$")
    for axis in axes:
        axis.set(xlabel=r"Storage interval $t\gamma$", xlim=(0, TOTAL_TIME), ylim=(-0.01, 0.51))
        axis.grid(alpha=0.22)
        axis.legend(fontsize=8.5)
    figure.savefig(FIGURES / "leakage-and-tp-diagnostics.png", dpi=220)
    plt.close(figure)

    # Recovered logical Pauli channel.
    logical_probabilities = np.asarray(
        [
            recovered_logical_probabilities(
                float(phase_flip_probability(time, DEPHASING_RATE))
            )
            for time in times
        ]
    )
    figure, axis = plt.subplots(figsize=(7.0, 4.5), constrained_layout=True)
    axis.plot(times, logical_probabilities[:, 0], color="#0072B2", linewidth=2.2, label=r"Identity $I_L$")
    axis.plot(times, logical_probabilities[:, 1], color="#D55E00", linewidth=2.0, label=r"Each of $Z_{L1},Z_{L2},Z_{L1}Z_{L2}$")
    axis.set(
        title="Optimal system-only recovery leaves logical dephasing",
        xlabel=r"Storage interval $t\gamma$",
        ylabel="Logical Pauli probability",
        xlim=(0, TOTAL_TIME),
        ylim=(0, 1.01),
    )
    axis.grid(alpha=0.22)
    axis.legend()
    figure.savefig(FIGURES / "recovered-logical-channel.png", dpi=220)
    plt.close(figure)

    # Weighted KL residual heat map aggregated by K_a^dagger K_b product.
    kl_values = np.column_stack(
        [kl_residual_by_error_product(float(time), DEPHASING_RATE) for time in times]
    )
    row_order = sorted(range(16), key=lambda mask: (mask.bit_count(), mask))
    figure, axis = plt.subplots(figsize=(9.0, 6.0), constrained_layout=True)
    image = axis.imshow(
        kl_values[row_order],
        origin="lower",
        aspect="auto",
        extent=(times[0], times[-1], -0.5, 15.5),
        cmap="magma",
        vmin=0.0,
    )
    axis.set(
        title="Weighted Knill-Laflamme residual by error-product class",
        xlabel=r"Storage interval $t\gamma$",
        ylabel=r"Product $K_a^\dagger K_b\propto Z_T$",
        yticks=np.arange(16),
        yticklabels=[mask_label(mask) for mask in row_order],
    )
    figure.colorbar(image, ax=axis, label=r"Aggregated residual $\mathcal{R}_T$")
    figure.savefig(FIGURES / "kl-residual-heatmap.png", dpi=220)
    plt.close(figure)

    # At fixed total time, changing ideal Markovian feedback cadence cannot
    # improve the residual logical dephasing for this symmetry-reduced channel.
    cycle_counts = np.asarray([1, 2, 4, 8, 16, 32, 64, 128])
    cycle_times = TOTAL_TIME / cycle_counts
    cumulative_fe = np.asarray(
        [
            cumulative_recovered_probabilities(
                TOTAL_TIME, float(cycle_time), DEPHASING_RATE
            )[0]
            for cycle_time in cycle_times
        ]
    )
    figure, axis = plt.subplots(figsize=(6.9, 4.4), constrained_layout=True)
    axis.semilogx(cycle_times, cumulative_fe, "o-", color="#0072B2", linewidth=2.1, label="Optimal system-only")
    axis.axhline(1.0, color="#009E73", linestyle=":", linewidth=2.0, label="External-record oracle")
    axis.set(
        title=rf"Cadence cannot remove logical dephasing at $t\gamma={TOTAL_TIME:g}$",
        xlabel=r"Recovery-cycle duration $\tau\gamma$",
        ylabel=r"Cumulative $F_e$",
        ylim=(0, 1.01),
    )
    axis.grid(alpha=0.22, which="both")
    axis.legend()
    figure.savefig(FIGURES / "cadence-invariance.png", dpi=220)
    plt.close(figure)

    # Raw data.
    metric_columns = {
        "time": metrics.time,
        "phase_flip_probability": metrics.phase_flip_probability,
        "Fe_no_recovery": metrics.entanglement_fidelity_no_recovery,
        "Fe_parity_fixed_Z1": metrics.entanglement_fidelity_parity,
        "Fe_optimal_system_only": metrics.entanglement_fidelity_optimal,
        "Fe_oracle_external_record": metrics.entanglement_fidelity_oracle,
        "Favg_no_recovery": metrics.average_fidelity_no_recovery,
        "Favg_parity_fixed_Z1": metrics.average_fidelity_parity,
        "Favg_optimal_system_only": metrics.average_fidelity_optimal,
        "Favg_oracle_external_record": metrics.average_fidelity_oracle,
        "survival_no_recovery": metrics.code_survival_no_recovery,
        "survival_parity": metrics.code_survival_parity,
        "tp_defect_projected_no_recovery": metrics.logical_tp_defect_no_recovery,
        "tp_defect_parity": metrics.logical_tp_defect_parity,
    }
    with (DATA / "metrics_over_time.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(metric_columns)
        writer.writerows(zip(*metric_columns.values()))
    with (DATA / "logical_channel_over_time.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["time", "p_I", "p_ZL1", "p_ZL2", "p_ZL1ZL2"])
        writer.writerows(np.column_stack((times, logical_probabilities)))
    with (DATA / "kl_residual_by_product.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["product_mask", "product_label", *[f"t={time:.6g}" for time in times]])
        for mask in range(16):
            writer.writerow([mask, mask_label(mask), *kl_values[mask]])
    with (DATA / "cadence_sweep.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["cycle_count", "cycle_time", "cumulative_Fe_optimal", "Fe_oracle"])
        writer.writerows(zip(cycle_counts, cycle_times, cumulative_fe, np.ones_like(cumulative_fe)))

    def point_summary(time: float) -> dict[str, object]:
        q = float(phase_flip_probability(time, DEPHASING_RATE))
        a0, a1, a2 = error_class_probabilities(q)
        point = recovery_metrics(np.asarray([time]), DEPHASING_RATE)
        return {
            "time": time,
            "phase_flip_probability": q,
            "error_class_probabilities": {"a0": a0, "a1_each": a1, "a2_each": a2},
            "logical_probabilities_after_parity": recovered_logical_probabilities(q).tolist(),
            "Fe": {
                "no_recovery": float(point.entanglement_fidelity_no_recovery[0]),
                "parity_fixed_Z1": float(point.entanglement_fidelity_parity[0]),
                "optimal_system_only": float(point.entanglement_fidelity_optimal[0]),
                "oracle_external_record": 1.0,
            },
            "Favg": {
                "no_recovery": float(point.average_fidelity_no_recovery[0]),
                "parity_fixed_Z1": float(point.average_fidelity_parity[0]),
                "optimal_system_only": float(point.average_fidelity_optimal[0]),
                "oracle_external_record": 1.0,
            },
            "code_survival_no_recovery": float(point.code_survival_no_recovery[0]),
            "diagnostics": numerical_channel_diagnostics(time, DEPHASING_RATE),
            "optimality_certificate": {
                "system_only_upper_bound": a0 + a1,
                "constructive_fixed_Z1_lower_bound": a0 + a1,
                "gap": 0.0,
            },
        }

    summary = {
        "model": {
            "code": "[[4,2,2]]",
            "logical_dimension": LOGICAL_DIMENSION,
            "cat_patterns": CODE_PATTERNS,
            "dephasing_rate": DEPHASING_RATE,
            "reference_cycle": REFERENCE_CYCLE,
            "total_time": TOTAL_TIME,
            "cvxpy_available": importlib.util.find_spec("cvxpy") is not None,
            "optimization_method": "exact stabilizer/logical-Pauli symmetry reduction with matching constructive lower and maximum-likelihood upper bounds",
        },
        "reference_cycle_result": point_summary(REFERENCE_CYCLE),
        "total_time_single_recovery_result": point_summary(TOTAL_TIME),
        "cadence": {
            "cycle_counts": cycle_counts.tolist(),
            "cycle_times": cycle_times.tolist(),
            "cumulative_Fe_optimal": cumulative_fe.tolist(),
            "spread": float(cumulative_fe.max() - cumulative_fe.min()),
        },
        "kl_residual": {
            "nonzero_product_classes": [mask_label(mask) for mask in range(16) if mask.bit_count() == 2],
            "zero_product_classes": [mask_label(mask) for mask in range(16) if mask.bit_count() != 2],
            "maximum_at_total_time": float(kl_values[:, -1].max()),
        },
    }
    with (DATA / "summary.json").open("w", encoding="utf-8") as handle:
        json.dump(summary, handle, indent=2)
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
