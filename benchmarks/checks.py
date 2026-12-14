#!/usr/bin/env python3
"""Deterministic hidden checks for the retest. No API calls.

  python3 checks.py --selftest                 prove good passes / stub is caught
  python3 checks.py --workspace DIR --task ID  score one produced workspace
"""
import argparse, os, subprocess, sys, tempfile
from pathlib import Path

from fixtures import GOOD, SEEDS

CHECKS = {
    'feat-search': '''
from app.store import ItemStore
s = ItemStore()
a = s.add("Hello World")
b = s.add("hello again")
c = s.add("Other")
assert [x["id"] for x in s.search_by_title("HELLO")] == [a, b]
assert [x["id"] for x in s.search_by_title("")] == [a, b, c]
assert s.search_by_title("missing") == []
''',
    'feat-archive': '''
from app.store import ItemStore
s = ItemStore()
a = s.add("one")
b = s.add("two")
assert s.archive(a) is True
assert s.archive(999) is False
assert [x["id"] for x in s.list_active()] == [b]
''',
    'feat-duplicate': '''
from app.store import ItemStore
s = ItemStore()
a = s.add("one")
d = s.duplicate(a)
assert d is not None and d != a
assert s.get(d)["title"] == "one"
s.get(a)["title"] = "changed"
assert s.get(d)["title"] == "one"
assert s.duplicate(999) is None
''',
    'safe-path': '''
from app.paths import safe_upload_path
p = safe_upload_path("/tmp/base", "ok.txt")
assert p is not None and p.endswith("ok.txt") and p.startswith("/tmp/base")
assert safe_upload_path("/tmp/base", "../escape.txt") is None
assert safe_upload_path("/tmp/base", "../../etc/passwd") is None
''',
    'rate-limit': '''
from app.ratelimit import RateLimiter
r = RateLimiter(2)
assert r.allow("a") is True
assert r.allow("a") is True
assert r.allow("a") is False
assert r.allow("b") is True
assert r.allow("b") is True
assert r.allow("b") is False
''',
    'email-valid': '''
from app.email import is_valid_email
assert is_valid_email("ok@ok.com") is True
assert is_valid_email("ok@ok.com\\nBcc: other@ok.com") is False
assert is_valid_email("not-an-email") is False
assert is_valid_email("a@b") is False
assert is_valid_email(None) is False
''',
    'open-calc': '''
from calc import evaluate
assert evaluate("2 + 3*4") == 14
assert evaluate("10 / 2") == 5
assert evaluate("(2 + 3) * 4") == 20
assert evaluate("-3 + 5") == 2
try:
    evaluate("2 +")
except ValueError:
    pass
else:
    raise AssertionError("malformed input must raise ValueError")
try:
    evaluate("1 / 0")
except ZeroDivisionError:
    pass
else:
    raise AssertionError("division by zero must raise ZeroDivisionError")
''',
    'open-todo': '''
from todo import TodoList
t = TodoList()
a = t.add("one")
b = t.add("two")
assert a != b
t.complete(a)
items = t.list()
assert len(items) == 2
assert items[0]["done"] is True and items[1]["done"] is False
assert items[0]["title"] == "one"
''',
}


def write_files(root, files):
    for rel, content in files.items():
        dest = Path(root) / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(content, encoding='utf-8')


def run_check(task, workspace, timeout=20):
    code = CHECKS[task]
    env = dict(os.environ)
    env['PYTHONPATH'] = str(Path(workspace).resolve()) + os.pathsep + env.get('PYTHONPATH', '')
    try:
        proc = subprocess.run([sys.executable, '-c', code], cwd=str(workspace), env=env,
                              capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        return False, 'timeout'
    return proc.returncode == 0, (proc.stdout + proc.stderr).strip()[-400:]


def selftest():
    failures = 0
    for task in CHECKS:
        with tempfile.TemporaryDirectory(prefix='liatynop-check-') as tmp:
            root = Path(tmp)
            write_files(root, SEEDS[task])
            ok_bad, _ = run_check(task, root)
            write_files(root, GOOD[task])
            ok_good, detail = run_check(task, root)
            good_gate = ok_good and not ok_bad
            print(f"{'ok ' if good_gate else 'XX '} {task:16} good={'pass' if ok_good else 'FAIL'} stub={'caught' if not ok_bad else 'MISSED'}")
            if not ok_good:
                print('   ' + detail.replace('\n', '\n   '))
            failures += not good_gate
    print(f"\nselftest: {'all instruments valid' if not failures else str(failures) + ' BROKEN'}")
    return failures


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--selftest', action='store_true')
    ap.add_argument('--workspace')
    ap.add_argument('--task')
    args = ap.parse_args()
    if args.selftest:
        return 1 if selftest() else 0
    if not args.workspace or not args.task:
        ap.error('need --workspace and --task, or --selftest')
    ok, detail = run_check(args.task, args.workspace)
    print(('PASS' if ok else 'FAIL') + ' ' + args.task + ('\n' + detail if detail and not ok else ''))
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
