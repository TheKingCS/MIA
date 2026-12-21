"""No module in core/ defines the same top-level pattern name twice (sweep 267: a second `_ADD_PRODUCT` in
core/assistant_turn.py quietly replaced sweep 250's, and sweep 264 nearly did the same to `_METER_ASK`). A later
assignment wins in Python, so the first route stops working with no error; this test fails instead.
How: reads each core/*.py and counts its module-level `NAME = re.compile(` assignments.
Run with: pytest tests/test_no_pattern_defined_twice.py
"""
import re
from collections import Counter
from pathlib import Path

CORE = Path(__file__).resolve().parent.parent / "core"


def test_no_core_module_assigns_one_pattern_name_twice():
    twice = {}
    for path in sorted(CORE.glob("*.py")):
        names = re.findall(r"^([A-Za-z_][A-Za-z0-9_]*) = re\.compile\(", path.read_text(encoding="utf-8"), re.M)
        doubled = sorted(n for n, c in Counter(names).items() if c > 1)
        if doubled:
            twice[path.name] = doubled
    assert not twice, f"pattern names defined twice (the later one replaces the earlier): {twice}"
