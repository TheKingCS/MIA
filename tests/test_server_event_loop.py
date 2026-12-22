"""
tests.test_server_event_loop
==============================

No `async def` route in server/app.py waits on the store lock or does a store's work on the server's event loop
(D-001, docs/qa/DEFECT_REGISTER.md, fixed 2026-12-22). An async route reads its upload, then hands the locked part to
a thread (`await run_in_threadpool(_screen, ...)` or `await run_in_threadpool(_locked, ...)`). Done on the loop, one
upload waiting on a turn's lock stopped every other request: the phone's screens froze (measured 4.7 s for a request
that normally takes 0.02 s, tools/qa_acceptance.py's stall check).

Read from the code's syntax tree, so a new route that slips back is caught without starting a server.
"""

import ast
from pathlib import Path

APP = Path(__file__).resolve().parent.parent / "server" / "app.py"


def _async_routes(tree: ast.AST):
    """Every `async def` decorated `@app.<method>(path)`, with its path."""
    for node in ast.walk(tree):
        if isinstance(node, ast.AsyncFunctionDef):
            for d in node.decorator_list:
                if isinstance(d, ast.Call) and isinstance(d.func, ast.Attribute) \
                        and isinstance(d.func.value, ast.Name) and d.func.value.id == "app" and d.args:
                    yield node, ast.literal_eval(d.args[0])


def _done_on_the_loop(route: ast.AsyncFunctionDef) -> list[str]:
    """What the route does with the store lock itself, outside a function it hands to a thread."""
    found = []

    def visit(node):
        for child in ast.iter_child_nodes(node):
            if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda)):
                continue  # a helper's body runs where it's called: in a thread, when handed to run_in_threadpool
            if isinstance(child, ast.Call):
                f = child.func
                name = f.id if isinstance(f, ast.Name) else getattr(f, "attr", "")
                if name in ("_screen", "_locked"):
                    found.append(f"line {child.lineno}: {name}() called on the event loop")
            if isinstance(child, ast.withitem):
                held = ast.unparse(child.context_expr)
                if "turn_lock" in held or "store_lock" in held:
                    found.append(f"line {child.context_expr.lineno}: `with {held}` on the event loop")
            visit(child)

    visit(route)
    return found


def test_no_async_route_takes_the_store_lock_on_the_event_loop():
    tree = ast.parse(APP.read_text(encoding="utf-8"))
    wrong = {path: found for route, path in _async_routes(tree) if (found := _done_on_the_loop(route))}
    assert wrong == {}, "Hand these to run_in_threadpool (D-001):\n" + "\n".join(f"{p}: {f}" for p, f in wrong.items())


def test_the_check_sees_the_pattern_it_guards_against():
    bad = ast.parse('''
@app.post("/x")
async def x(request):
    with app.state.turn_lock:
        pass
    return _screen("p", "a", lambda v: v)
''')
    good = ast.parse('''
@app.post("/y")
async def y(request):
    def keep():
        with app.state.turn_lock:
            return 1
    await run_in_threadpool(_locked, keep)
    return await run_in_threadpool(_screen, "p", "a", lambda v: v)
''')
    assert len(_done_on_the_loop(next(_async_routes(bad))[0])) == 2
    assert _done_on_the_loop(next(_async_routes(good))[0]) == []
