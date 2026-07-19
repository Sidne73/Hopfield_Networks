"""Lightweight structural validation when a TeX engine is unavailable."""

from collections import Counter
from pathlib import Path
import re


HERE = Path(__file__).resolve().parent
TEX = HERE / "draft.tex"
BIB = HERE.parent / "literature" / "references.bib"
FIGURE_DIRS = (
    HERE.parent / "experiments" / "multi_memory_quantum" / "figures",
    HERE.parent / "experiments" / "reviewer_primary_diagnostics" / "figures",
    HERE.parent / "experiments" / "generator_and_robustness_audit" / "figures",
    HERE.parent / "experiments" / "control_compatibility" / "figures",
    HERE.parent / "experiments" / "optimal_system_recovery" / "figures",
    HERE.parent / "experiments" / "classical_quantum_comparison" / "figures",
    HERE.parent / "experimental_feasibility" / "figures",
    HERE.parent / "theory",
)


def main() -> None:
    tex = TEX.read_text(encoding="utf-8")
    bib = BIB.read_text(encoding="utf-8")
    failures: list[str] = []

    bib_keys = set(re.findall(r"@[A-Za-z]+\{([^,]+),", bib))
    citation_keys = {
        key.strip()
        for group in re.findall(r"\\cite\{([^}]+)\}", tex)
        for key in group.split(",")
    }
    missing_citations = sorted(citation_keys - bib_keys)
    if missing_citations:
        failures.append(f"missing bibliography keys: {missing_citations}")

    labels = re.findall(r"\\label\{([^}]+)\}", tex)
    duplicates = sorted(key for key, count in Counter(labels).items() if count > 1)
    if duplicates:
        failures.append(f"duplicate labels: {duplicates}")
    references = set(re.findall(r"\\(?:eqref|ref)\{([^}]+)\}", tex))
    missing_labels = sorted(references - set(labels))
    if missing_labels:
        failures.append(f"undefined labels: {missing_labels}")

    environment_tokens = re.findall(r"\\(begin|end)\{([^}]+)\}", tex)
    environment_stack: list[str] = []
    for action, environment in environment_tokens:
        if action == "begin":
            environment_stack.append(environment)
        elif not environment_stack or environment_stack.pop() != environment:
            failures.append(f"mis-nested environment near {action}{{{environment}}}")
            break
    if environment_stack:
        failures.append(f"unclosed environments: {environment_stack}")

    if tex.count("{") != tex.count("}"):
        failures.append("unbalanced braces")

    figure_names = re.findall(r"\\includegraphics(?:\[[^]]*\])?\{([^}]+)\}", tex)
    missing_figures = []
    for name in figure_names:
        if not any((directory / name).is_file() for directory in FIGURE_DIRS):
            missing_figures.append(name)
    if missing_figures:
        failures.append(f"missing figure files: {sorted(missing_figures)}")

    if failures:
        for failure in failures:
            print(f"FAIL: {failure}")
        raise SystemExit(1)

    print(f"PASS: {len(citation_keys)} citation keys resolve")
    print(f"PASS: {len(labels)} labels and {len(references)} references resolve")
    print(f"PASS: {len(figure_names)} included figures resolve")
    print(f"PASS: environments and simple brace counts are balanced")
    print(f"INFO: {tex.count('TODO')} author-metadata TODO markers remain")


if __name__ == "__main__":
    main()
