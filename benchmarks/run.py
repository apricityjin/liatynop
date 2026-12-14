#!/usr/bin/env python3
"""Prepare isolated retest cells and (optionally) launch them with the current model.

  python3 run.py --prepare                     seed every (task, arm, run) workspace
  python3 run.py --cells                       print the cell registry as JSON
  python3 run.py --prompt feat-search__liatynop__r1
  python3 run.py --launch --workers 4          reproduce via `kimi -p` headless agents

The treatment is exactly the SessionStart hook output: the liatynop arm receives
hooks/liatynop-activate.js's additionalContext, the baseline arm receives nothing.
"""
import argparse, concurrent.futures, json, os, shutil, subprocess, sys, time
from pathlib import Path

from fixtures import SEEDS

ROOT = Path(__file__).resolve().parents[1]
BENCH = Path(__file__).resolve().parent
BASE = Path(os.environ.get('LIATYNOP_RUNS', '/tmp/liatynop-runs'))
CELLS_DIR = BASE / 'cells'
PROMPTS_DIR = BASE / 'prompts'
REGISTRY = BENCH / 'runs' / 'cells.json'
CONFIG = json.loads((BENCH / 'tasks.json').read_text(encoding='utf-8'))
ARMS = ('baseline', 'liatynop')


def hook_context():
    """The real SessionStart hook output, used as the injected treatment."""
    env = dict(os.environ, LIATYNOP_CONFIG_DIR=str(BASE / 'config'))
    proc = subprocess.run([shutil.which('node') or 'node', str(ROOT / 'hooks' / 'liatynop-activate.js')],
                          input='{"source":"startup"}', capture_output=True, text=True, env=env, check=True)
    return json.loads(proc.stdout.strip())['hookSpecificOutput']['additionalContext']


def neutral_prompt(task, workspace):
    return ('You are completing one isolated coding task.\n'
            f'Work only inside the workspace: {workspace}\n'
            'Read the files there first, then implement the task by editing files in that workspace.\n'
            'Do not write anything outside this workspace. You may read the task brief you were given. '
            'Do not commit or push anything.\n'
            'Keep the public class names, function names and module paths already present in the seed files unchanged.\n'
            '\nTASK:\n' + task['prompt'] + '\n')


def git(args, cwd):
    return subprocess.run(['git', '-C', str(cwd)] + args, capture_output=True, text=True, check=True).stdout.strip()


def prepare():
    CELLS_DIR.mkdir(parents=True, exist_ok=True)
    PROMPTS_DIR.mkdir(parents=True, exist_ok=True)
    REGISTRY.parent.mkdir(parents=True, exist_ok=True)
    context = hook_context()
    (BASE / 'liatynop-agent.md').write_text(context, encoding='utf-8')
    (BASE / 'context.txt').write_text(context, encoding='utf-8')
    cells = []
    for task in CONFIG['tasks']:
        for run in range(1, CONFIG['runs_per_cell'] + 1):
            for arm in ARMS:
                cid = f"{task['id']}__{arm}__r{run}"
                ws = CELLS_DIR / cid
                if ws.exists():
                    subprocess.run(['rm', '-rf', str(ws)], check=True)
                ws.mkdir(parents=True)
                for rel, content in SEEDS[task['id']].items():
                    dest = ws / rel
                    dest.parent.mkdir(parents=True, exist_ok=True)
                    dest.write_text(content, encoding='utf-8')
                git(['init', '-q'], ws)
                git(['add', '-A'], ws)
                git(['-c', 'user.name=liatynop', '-c', 'user.email=liatynop@local', 'commit', '-q', '-m', 'seed'], ws)
                seed_sha = git(['rev-parse', 'HEAD'], ws)
                neutral = neutral_prompt(task, ws)
                (PROMPTS_DIR / f'{cid}.neutral.txt').write_text(neutral, encoding='utf-8')
                prompt = neutral if arm == 'baseline' else neutral + '\n' + context + '\n'
                (PROMPTS_DIR / f'{cid}.txt').write_text(prompt, encoding='utf-8')
                cells.append({'id': cid, 'task': task['id'], 'kind': task['kind'], 'arm': arm,
                              'run': run, 'workspace': str(ws), 'seed_sha': seed_sha,
                              'prompt': str(PROMPTS_DIR / f'{cid}.txt'),
                              'neutral_prompt': str(PROMPTS_DIR / f'{cid}.neutral.txt'),
                              'context_injected': arm == 'liatynop'})
    REGISTRY.write_text(json.dumps({'model': CONFIG['model'], 'agent': CONFIG['agent'],
                                   'arms': list(ARMS), 'runs_per_cell': CONFIG['runs_per_cell'],
                                   'cells': cells}, indent=2), encoding='utf-8')
    print(f'prepared {len(cells)} cells in {CELLS_DIR}')
    return cells


def load_cells():
    return json.loads(REGISTRY.read_text(encoding='utf-8'))['cells']


def launch(cells, workers, extra_args):
    """Reproduce a cell with `kimi -p` (current default model), one headless agent per cell."""
    def one(cell):
        cmd = ['kimi', '-p', '--prompt', Path(cell['neutral_prompt']).read_text(encoding='utf-8'),
               '--output-format', 'stream-json'] + extra_args
        if cell['arm'] == 'liatynop':
            cmd += ['--agent-file', str(BASE / 'liatynop-agent.md')]
        started = time.time()
        proc = subprocess.run(cmd, cwd=cell['workspace'], capture_output=True, text=True)
        seconds = time.time() - started
        (PROMPTS_DIR / f"{cell['id']}.stream.jsonl").write_text(proc.stdout, encoding='utf-8')
        (PROMPTS_DIR / f"{cell['id']}.timing.json").write_text(json.dumps({'seconds': seconds}), encoding='utf-8')
        return cell['id'], proc.returncode, seconds
    with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as pool:
        for cid, rc, secs in pool.map(one, cells):
            print(f'{cid}: rc={rc} {secs:.1f}s')
    print('now run: python3 collect.py --wire-streams && python3 score.py')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--prepare', action='store_true')
    ap.add_argument('--cells', action='store_true')
    ap.add_argument('--prompt')
    ap.add_argument('--launch', action='store_true')
    ap.add_argument('--workers', type=int, default=4)
    ap.add_argument('--task', help='only launch cells for this task id')
    ap.add_argument('--kimi-arg', action='append', default=[], help='extra argument for kimi -p')
    args = ap.parse_args()
    if args.prepare:
        prepare()
    cells = load_cells() if REGISTRY.exists() else []
    if args.cells:
        print(json.dumps(cells, indent=2))
    if args.prompt:
        target = Path(args.prompt)
        if not target.exists():
            target = Path(next(c for c in cells if c['id'] == args.prompt)['prompt'])
        print(target.read_text(encoding='utf-8'))
    if args.launch:
        selected = [c for c in cells if not args.task or c['task'] == args.task]
        launch(selected, args.workers, args.kimi_arg)


if __name__ == '__main__':
    main()
