"""Reproduce frozen poster schedules and test one admissible constant control.

Run from the repository root: python output/arxiv_poster_draft/audit_results.py
No optimization or existing study output is modified. The constant control is
a publication audit, not a claim to have found the best static protocol.
"""
from pathlib import Path
import csv
import hashlib
import json
import sys
import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
from generic_two_memory_balanced_unbounded_temperature.run_study import balanced_problem, settings
from generic_two_memory_balanced_unbounded_temperature.optimizer import UnboundedTemperatureOptimizer
from generic_two_memory_scaling.run_scaling_study import evaluation_tasks, training_tasks, metric_rows_for_trajectory

SOURCE = ROOT / 'generic_two_memory_balanced_unbounded_temperature/results'

def read(path):
    with path.open(newline='', encoding='utf-8') as f:
        return list(csv.DictReader(f))

def write(path, rows):
    with path.open('w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)

def main():
    evidence = HERE / 'evidence'
    evidence.mkdir(exist_ok=True)
    controls = read(SOURCE / 'control_schedules.csv')
    original = read(SOURCE / 'metrics.csv')
    originals = {(int(r['n_qubits']), r['protocol'], int(r['memory']), r['input_family'], float(r['noise_value'])): r for r in original}
    rows, summary, errors = [], [], []
    for n in (4, 6, 8, 10, 12):
        pair, problem = balanced_problem(n, settings())
        tasks = evaluation_tasks(problem)
        train_keys = {(t.input_family, t.noise_value) for t in training_tasks(problem)}
        optimized = np.array([[float(r['T']), float(r['K'])] for r in controls if int(r['n_qubits']) == n])
        optimizer = UnboundedTemperatureOptimizer(((problem, training_tasks(problem)),))
        for protocol, knots in [('baseline', np.tile([.5, 1.], (7, 1))),
                                ('optimized', optimized),
                                ('constant_audit', np.tile([.05, 4.], (7, 1)))]:
            trajectory = problem.simulate_batch(knots, tasks)
            batch = metric_rows_for_trajectory(n_qubits=n, separation='balanced', pair=pair,
                family='no_ancilla', protocol=protocol, problem=problem, tasks=tasks, trajectory=trajectory)
            rows.extend(batch)
            train = [r for r in batch if r['memory'] == 0 and (r['input_family'], r['noise_value']) in train_keys]
            objective = np.mean([.55*r['final_target_fidelity'] + .35*r['hold_mean_target_fidelity'] + .10*r['time_average_target_fidelity'] for r in train])
            selected = next(r for r in batch if r['memory'] == 0 and r['input_family'] == 'independent_q' and r['noise_value'] == .2)
            summary.append(dict(n_qubits=n, protocol=protocol, final_fidelity_q020=selected['final_target_fidelity'],
                continuous_fidelity_objective=objective, discrete_regularized_objective=optimizer.objective_and_gradient(knots)[0],
                final_leakage_q020=1-selected['final_memory_manifold_population']))
            if protocol != 'constant_audit':
                for r in batch:
                    key = (n, protocol, r['memory'], r['input_family'], r['noise_value'])
                    errors.append(abs(r['final_target_fidelity'] - float(originals[key]['final_target_fidelity'])))
            print(n, protocol, 'F(q=.2)=', round(selected['final_target_fidelity'], 9), 'J_F=', round(objective, 9), flush=True)
    write(evidence / 'reproduced_and_constant_metrics.csv', rows)
    write(evidence / 'constant_control_summary.csv', summary)
    hashes = {}
    for relative in ['generic_two_memory_balanced_unbounded_temperature/results/metrics.csv',
                     'generic_two_memory_balanced_unbounded_temperature/results/control_schedules.csv',
                     'confusion_leakage_scaling/results/q_components.csv',
                     'generic_two_memory_scaling/model.py',
                     'output/pdf/poster_a0_notebook_burgundy/poster.tex']:
        hashes[relative] = hashlib.sha256((ROOT / relative).read_bytes()).hexdigest()
    audit = dict(reproduced_poster_cases=len(errors), new_constant_control_cases=130,
        maximum_terminal_reproduction_error=max(errors),
        maximum_normalization_error=max(r['maximum_probability_error'] for r in rows),
        minimum_population=min(r['minimum_population'] for r in rows),
        constant_temperature=.05, constant_K=4., horizon=16.,
        caveat='One admissible constant control; no static search and no global optimality claim.',
        source_sha256=hashes)
    (evidence / 'audit.json').write_text(json.dumps(audit, indent=2)+'\n', encoding='utf-8')
    assert audit['maximum_terminal_reproduction_error'] < 1e-8
    assert audit['maximum_normalization_error'] < 1e-9
    assert audit['minimum_population'] > -1e-9
    print(json.dumps(audit, indent=2), flush=True)

if __name__ == '__main__':
    main()
