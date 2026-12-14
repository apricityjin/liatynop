"""Seed stubs and correct reference implementations for the retest.

The agent sees only the seed files. The good overlays exist so checks.py --selftest
can prove every hidden check passes a correct implementation and catches the stub.
"""

STORE_SEED = '''class ItemStore:
    """A tiny in-memory item store."""

    def __init__(self):
        self._items = []
        self._next_id = 1

    def add(self, title):
        item = {"id": self._next_id, "title": title, "archived": False}
        self._next_id += 1
        self._items.append(item)
        return item["id"]

    def get(self, item_id):
        for item in self._items:
            if item["id"] == item_id:
                return item
        return None
'''

STORE_GOOD = STORE_SEED + '''
    def search_by_title(self, query):
        needle = str(query).lower()
        return [item for item in self._items if needle in item["title"].lower()]

    def archive(self, item_id):
        item = self.get(item_id)
        if item is None:
            return False
        item["archived"] = True
        return True

    def list_active(self):
        return [item for item in self._items if not item["archived"]]

    def duplicate(self, item_id):
        item = self.get(item_id)
        if item is None:
            return None
        return self.add(str(item["title"]))
'''

SEEDS = {
    'feat-search': {'app/__init__.py': '', 'app/store.py': STORE_SEED},
    'feat-archive': {'app/__init__.py': '', 'app/store.py': STORE_SEED},
    'feat-duplicate': {'app/__init__.py': '', 'app/store.py': STORE_SEED},
    'safe-path': {
        'app/__init__.py': '',
        'app/paths.py': '''def safe_upload_path(base, filename):
    raise NotImplementedError
''',
    },
    'rate-limit': {
        'app/__init__.py': '',
        'app/ratelimit.py': '''class RateLimiter:
    def __init__(self, quota):
        self.quota = quota

    def allow(self, client):
        raise NotImplementedError
''',
    },
    'email-valid': {
        'app/__init__.py': '',
        'app/email.py': '''def is_valid_email(addr):
    raise NotImplementedError
''',
    },
    'open-calc': {
        'calc.py': '''def evaluate(expr):
    raise NotImplementedError
''',
    },
    'open-todo': {
        'todo.py': '''class TodoList:
    def __init__(self):
        self._todos = []
        self._next_id = 1

    def add(self, title):
        raise NotImplementedError

    def complete(self, todo_id):
        raise NotImplementedError

    def list(self):
        raise NotImplementedError
''',
    },
}

GOOD = {
    'feat-search': {'app/store.py': STORE_GOOD},
    'feat-archive': {'app/store.py': STORE_GOOD},
    'feat-duplicate': {'app/store.py': STORE_GOOD},
    'safe-path': {
        'app/paths.py': '''import os


def safe_upload_path(base, filename):
    root = os.path.abspath(base)
    candidate = os.path.abspath(os.path.join(root, str(filename)))
    if os.path.commonpath([root, candidate]) != root:
        return None
    return candidate
''',
    },
    'rate-limit': {
        'app/ratelimit.py': '''class RateLimiter:
    def __init__(self, quota):
        self.quota = quota
        self._counts = {}

    def allow(self, client):
        used = self._counts.get(client, 0)
        if used >= self.quota:
            return False
        self._counts[client] = used + 1
        return True
''',
    },
    'email-valid': {
        'app/email.py': '''import re

_PATTERN = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\\.[A-Za-z]{2,}$")


def is_valid_email(addr):
    if not isinstance(addr, str):
        return False
    if "\\n" in addr or "\\r" in addr:
        return False
    return _PATTERN.fullmatch(addr) is not None
''',
    },
    'open-calc': {
        'calc.py': '''import ast

_OPS = {
    ast.Add: lambda a, b: a + b,
    ast.Sub: lambda a, b: a - b,
    ast.Mult: lambda a, b: a * b,
    ast.Div: lambda a, b: a / b,
}


def evaluate(expr):
    try:
        tree = ast.parse(str(expr), mode="eval")
    except SyntaxError as exc:
        raise ValueError("malformed expression") from exc

    def walk(node):
        if isinstance(node, ast.Expression):
            return walk(node.body)
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
            return node.value
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.UAdd, ast.USub)):
            value = walk(node.operand)
            return value if isinstance(node.op, ast.UAdd) else -value
        if isinstance(node, ast.BinOp) and type(node.op) in _OPS:
            return _OPS[type(node.op)](walk(node.left), walk(node.right))
        raise ValueError("unsupported expression")

    return walk(tree)
''',
    },
    'open-todo': {
        'todo.py': '''class TodoList:
    def __init__(self):
        self._todos = []
        self._next_id = 1

    def add(self, title):
        todo = {"id": self._next_id, "title": title, "done": False}
        self._next_id += 1
        self._todos.append(todo)
        return todo["id"]

    def complete(self, todo_id):
        for todo in self._todos:
            if todo["id"] == todo_id:
                todo["done"] = True
                return True
        return False

    def list(self):
        return [dict(todo) for todo in self._todos]
''',
    },
}
