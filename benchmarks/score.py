#!/usr/bin/env python3
"""Score the retest with ponytail.dev's statistic: per-task median, ratio to
baseline, geometric mean of the ratios over tasks.

  python3 score.py --selftest        prove the arithmetic on a known fixture
  python3 score.py                  score benchmarks/runs/results.json
"""
import argparse, json, math, statistics
from collections import defaultdict
from pathlib import Path

BENCH = Path(__file__).resolve().parent
RESULTS = BENCH / 'runs' / 'results.json'
SUMMARY = BENCH / 'runs' / 'summary.json'
METRICS = ('loc', 'out_tokens', 'cost', 'duration_ms')
LABELS = {'loc': 'lines of code', 'out_tokens': 'output tokens', 'cost': 'cost', 'duration_ms': 'time'}


def median_by_task_arm(cells, metric):
    grouped = defaultdict(list)
    for c in cells:
        value = c.get(metric)
        if value is not None:
            grouped[(c['task'], c['arm'])].append(float(value))
    return {key: statistics.median(values) for key, values in grouped.items() if values}


def compute(cells, arms=('baseline', 'liatynop')):
    medians = {m: median_by_task_arm(cells, m) for m in METRICS}
    tasks = sorted({t for t, a in medians['loc'] if a == arms[0]} &
                   {t for t, a in medians['loc'] if a == arms[1]})
    per_task = {}
    ratios = defaultdict(list)
    for task in tasks:
        row = {}
        for metric in METRICS:
            a = medians[metric].get((task, arms[0]))
            b = medians[metric].get((task, arms[1]))
            ratio = (b / a) if (a and b is not None) else None
            row[metric] = {'baseline': a, arms[1]: b, 'ratio': ratio}
            if ratio and ratio > 0:
                ratios[metric].append(ratio)
        per_task[task] = row
    overall = {}
    for metric in METRICS:
        values = ratios[metric]
        geo = math.exp(statistics.fmean(math.log(v) for v in values)) if values else None
        overall[metric] = {'share': geo, 'change_pct': (geo - 1) * 100 if geo else None,
                           'tasks': len(values)}
    passed = {arm: (sum(1 for c in cells if c['arm'] == arm and c.get('correct')),
                    sum(1 for c in cells if c['arm'] == arm)) for arm in arms}
    return {'tasks': tasks, 'per_task': per_task, 'overall': overall,
            'hidden_checks': {arm: {'passed': p, 'total': n, 'rate': p / n if n else None}
                              for arm, (p, n) in passed.items()}}


def selftest():
    cells = []
    factors = {'loc': 1.5, 'out_tokens': 1.4, 'cost': 1.3, 'duration_ms': 1.4}
    for t in range(3):
        for arm in ('baseline', 'liatynop'):
            for run in (1, 2, 3):
                jitter = [0.9, 1.0, 1.1][run - 1]
                cell = {'task': f't{t}', 'arm': arm, 'run': run, 'correct': True}
                for metric, factor in factors.items():
                    cell[metric] = 100 * jitter * (factor if arm == 'liatynop' else 1.0)
                cells.append(cell)
    result = compute(cells)
    failures = 0
    for metric, factor in factors.items():
        got = result['overall'][metric]['change_pct']
        want = (factor - 1) * 100
        ok = got is not None and abs(got - want) < 0.01
        print(f"{'ok ' if ok else 'XX '} {metric:12} got {got:.2f}% want {want:.2f}%")
        failures += not ok
    print(f"\nselftest: {'all instruments valid' if not failures else str(failures) + ' BROKEN'}")
    return failures


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--selftest', action='store_true')
    ap.add_argument('--results', default=str(RESULTS))
    args = ap.parse_args()
    if args.selftest:
        return 1 if selftest() else 0
    payload = json.loads(Path(args.results).read_text(encoding='utf-8'))
    result = compute(payload['cells'])
    result['model'] = payload['model']
    result['agent'] = payload['agent']
    result['runs_per_cell'] = payload['runs_per_cell']
    result['measured_at'] = payload.get('measured_at')
    print(f"liatynop retest — {payload['model']}, {payload['agent']}, "
          f"{len(result['tasks'])} tasks, {payload['runs_per_cell']} runs per cell\n")
    print(f"  {'task':18} " + ' '.join(f'{LABELS[m][:9]:>10}' for m in METRICS))
    for task in result['tasks']:
        print(f"  {task:18} " + ' '.join(
            f"{((result['per_task'][task][m]['ratio'] or 0) - 1) * 100:9.1f}%" for m in METRICS))
    print('\n  ' + '\n  '.join(
        f"{LABELS[m]:16} {result['overall'][m]['change_pct']:+7.1f}%  "
        f"share {result['overall'][m]['share'] * 100:6.1f}%  ({result['overall'][m]['tasks']} tasks)"
        for m in METRICS))
    for arm, stat in result['hidden_checks'].items():
        print(f"  hidden checks {arm:10} {stat['passed']}/{stat['total']}")
    SUMMARY.write_text(json.dumps(result, indent=2), encoding='utf-8')
    print(f'\nwrote {SUMMARY}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
