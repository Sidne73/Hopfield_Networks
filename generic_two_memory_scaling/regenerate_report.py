"""Regenerate the Markdown report from completed machine-readable outputs."""

from __future__ import annotations

import csv
import json

from generic_two_memory_scaling.model import ControlSettings
from generic_two_memory_scaling.run_scaling_study import RESULTS, write_report


METRIC_INTEGER_FIELDS = {
    "n_qubits",
    "hamming_distance",
    "effective_distance",
    "pattern_seed",
    "agreement_count",
    "disagreement_count",
    "memory",
}
METRIC_STRING_FIELDS = {
    "separation_family",
    "pattern_0",
    "pattern_1",
    "model",
    "model_title",
    "protocol",
    "input_family",
}
OPTIMIZATION_INTEGER_FIELDS = {
    "n_qubits",
    "training_tasks",
    "iterations",
    "evaluations",
}
OPTIMIZATION_STRING_FIELDS = {
    "model",
    "model_title",
    "message",
    "start_objectives",
}


def read_rows(path, integer_fields, string_fields):
    with path.open(newline="", encoding="utf-8") as handle:
        rows = []
        for raw in csv.DictReader(handle):
            row = {}
            for key, value in raw.items():
                if key in string_fields:
                    row[key] = value
                elif key in integer_fields:
                    row[key] = int(value)
                elif key == "success":
                    row[key] = value.lower() == "true"
                else:
                    row[key] = float(value)
            rows.append(row)
    return rows


def main() -> None:
    metrics = read_rows(
        RESULTS / "metrics.csv", METRIC_INTEGER_FIELDS, METRIC_STRING_FIELDS
    )
    optimizations = read_rows(
        RESULTS / "optimization_summary.csv",
        OPTIMIZATION_INTEGER_FIELDS,
        OPTIMIZATION_STRING_FIELDS,
    )
    metadata = json.loads((RESULTS / "metadata.json").read_text(encoding="utf-8"))
    write_report(
        metrics,
        optimizations,
        ControlSettings(),
        float(metadata["total_runtime_seconds"]),
    )
    print(
        f"Regenerated report from {len(metrics)} metric rows and "
        f"{len(optimizations)} optimization rows.",
        flush=True,
    )


if __name__ == "__main__":
    main()
