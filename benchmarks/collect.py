#!/usr/bin/env python3
"""Collect measured metrics for every retest cell. No API calls.

  python3 collect.py --wire /path/to/main/wire.jsonl --agents-dir /path/to/session/agents
  python3 collect.py --wire-streams

Token usage comes from usage.record events in the subagent wire logs; duration from
subagent.spawned -> subagent.completed in the main wire; LOC from git diff --cached
against the seed commit; correctness from the deterministic hidden checks.
"""
import argparse, json, os, subprocess, sys, time
from collections import defaultdict
from pathlib import Path

from checks import run_check

BENCH = Path(__file__).resolve().parent
RUNS = BENCH / 'runs'
BASE = Path(os.environ.get('LIATYNOP_RUNS', '/tmp/liatynop-runs'))
PROMPTS_DIR = BASE / 'prompts'
PRICES = json.loads((BENCH / 'prices.json').read_text(encoding='utf-8'))
REGISTRY = json.loads((RUNS / 'cells.json').read_text(encoding='utf-8'))


def read_jsonl(path):
    events = []
    with open(path, errors='replace') as handle:
        for line in handle:
            line = line.strip()
            if not line:
                continue
            try:
                events.append(json.loads(line))
            except json.JSONDecodeError:
                continue
    return events


def wire_windows(wire_path, agents_dir):
    events = read_jsonl(wire_path)
    cells = {c['id']: c for c in REGISTRY['cells']}
    windows = {}
    for event in events:
        if event.get('type') != 'subagent.spawned':
            continue
        desc = str(event.get('description', ''))
        cid = desc.split('cell:', 1)[1].strip() if 'cell:' in desc else None
        if cid not in cells:
            continue
        sid, start = event.get('subagentId'), event.get('time')
        end = next((e.get('time') for e in events
                    if e.get('type') == 'subagent.completed' and e.get('subagentId') == sid
                    and e.get('time', 0) >= start), start)
        usage = {'output': 0, 'inputOther': 0, 'inputCacheRead': 0, 'inputCacheCreation': 0}
        wire = Path(agents_dir) / str(sid) / 'wire.jsonl'
        if wire.exists():
            for e in read_jsonl(wire):
                if e.get('type') == 'usage.record' and start <= e.get('time', 0) <= end + 1000:
                    for key in usage:
                        usage[key] += int(e.get('usage', {}).get(key, 0) or 0)
        windows[cid] = {'usage': usage, 'duration_ms': max(0, end - start),
                        'model': event.get('model'), 'source': 'wire'}
    return windows


def stream_windows():
    windows = {}
    for cell in REGISTRY['cells']:
        stream = PROMPTS_DIR / f"{cell['id']}.stream.jsonl"
        timing = PROMPTS_DIR / f"{cell['id']}.timing.json"
        if not stream.exists():
            continue
        usage = {'output': 0, 'inputOther': 0, 'inputCacheRead': 0, 'inputCacheCreation': 0}
        for event in read_jsonl(stream):
            payload = event.get('usage') or (event.get('message') or {}).get('usage') or {}
            if not isinstance(payload, dict):
                continue
            for key, aliases in (('output', ('output', 'output_tokens')),
                                 ('inputOther', ('inputOther', 'input_tokens')),
                                 ('inputCacheRead', ('inputCacheRead', 'cache_read_input_tokens')),
                                 ('inputCacheCreation', ('inputCacheCreation', 'cache_creation_input_tokens'))):
                for alias in aliases:
                    if alias in payload:
                        usage[key] += int(payload[alias] or 0)
                        break
        seconds = json.loads(timing.read_text(encoding='utf-8'))['seconds'] if timing.exists() else 0
        windows[cell['id']] = {'usage': usage, 'duration_ms': int(seconds * 1000),
                               'model': REGISTRY['model'], 'source': 'stream'}
    return windows


def loc_for(cell):
    """Source LOC of the delivered diff, tests excluded (ponytail.dev's own
    over-engineering proxy: writing a test is discipline, not bloat)."""
    ws = cell['workspace']
    subprocess.run(['git', '-C', ws, 'add', '-A'], capture_output=True, text=True)
    proc = subprocess.run(['git', '-C', ws, 'diff', '--cached', cell['seed_sha'], '--numstat'],
                          capture_output=True, text=True)
    added = test_added = files = 0
    for line in proc.stdout.splitlines():
        parts = line.split('\t')
        if len(parts) < 3:
            continue
        n = parts[0].strip()
        if not n.isdigit():
            continue
        if 'test' in parts[2].lower():
            test_added += int(n)
        else:
            added += int(n)
        files += 1
    return added, files, test_added


def cost_of(usage):
    return (usage['inputOther'] * PRICES['input'] +
            usage['inputCacheRead'] * PRICES['cache_read'] +
            usage['inputCacheCreation'] * PRICES['cache_creation'] +
            usage['output'] * PRICES['output']) / 1_000_000


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--wire')
    ap.add_argument('--agents-dir')
    ap.add_argument('--wire-streams', action='store_true')
    ap.add_argument('--results', default=str(RUNS / 'results.json'))
    args = ap.parse_args()
    if args.wire and args.agents_dir:
        windows = wire_windows(args.wire, args.agents_dir)
    elif args.wire_streams:
        windows = stream_windows()
    else:
        ap.error('need --wire plus --agents-dir, or --wire-streams')

    rows = []
    for cell in REGISTRY['cells']:
        w = windows.get(cell['id'])
        if not w:
            print(f"XX {cell['id']}: no usage window found")
            continue
        added, files, test_added = loc_for(cell)
        ok, detail = run_check(cell['task'], cell['workspace'])
        usage = w['usage']
        rows.append({'cell': cell['id'], 'task': cell['task'], 'kind': cell['kind'],
                     'arm': cell['arm'], 'run': cell['run'], 'loc': added, 'files': files,
                     'test_loc': test_added,
                     'out_tokens': usage['output'], 'in_tokens': usage['inputOther'],
                     'cache_read_tokens': usage['inputCacheRead'],
                     'cost': round(cost_of(usage), 6), 'duration_ms': w['duration_ms'],
                     'correct': ok, 'check_detail': detail if not ok else '',
                     'model': w['model'], 'source': w['source']})
        print(f"ok {cell['id']:34} loc={added:5} out={usage['output']:7} cost={rows[-1]['cost']:.5f} "
              f"time={w['duration_ms']/1000:7.1f}s check={'pass' if ok else 'FAIL'}")
    payload = {'model': REGISTRY['model'], 'agent': REGISTRY['agent'],
               'arms': REGISTRY['arms'], 'runs_per_cell': REGISTRY['runs_per_cell'],
               'prices': PRICES, 'measured_at': time.strftime('%Y-%m-%d %H:%M:%S'),
               'cells': rows}
    Path(args.results).write_text(json.dumps(payload, indent=2), encoding='utf-8')
    print(f"wrote {len(rows)} cells to {args.results}")


if __name__ == '__main__':
    main()
