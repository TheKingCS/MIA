"""
tools.qa_benchmark
====================

The Master Benchmark's score (docs/qa/MASTER_BENCHMARK.md, Zac's certification brief of 2026-12-21), worked out
from docs/qa/benchmark.json and nothing else, so the score can never run ahead of the evidence:

- a test earns its points only when its status is `passed` and it names its evidence;
- `failed`, `blocked` and `not_run` earn nothing, and are counted apart (blocked is never folded into failed);
- a failed security test (category C13), or any open Critical defect named in docs/qa/DEFECT_REGISTER.md, stops
  certification whatever the total.

    python -m tools.qa_benchmark            # the score, by category
    python -m tools.qa_benchmark --json     # the same, for the QA Center later

Reads files only; changes nothing.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BENCHMARK = ROOT / "docs" / "qa" / "benchmark.json"
DEFECTS = ROOT / "docs" / "qa" / "DEFECT_REGISTER.md"
STATUSES = ("passed", "failed", "blocked", "not_run")
SECURITY = "C13"


def earned(test: dict) -> int:
    """Pure logic. A test's points: all of them only when it passed and says what showed it."""
    return test["points"] if test["status"] == "passed" and str(test.get("evidence", "")).strip() else 0


def open_critical(register: str) -> list[str]:
    """Pure logic. The ids of defects marked Critical and not Resolved in the register's table rows."""
    found = []
    for line in register.splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) >= 4 and re.fullmatch(r"D-\d{3}", cells[0]) and cells[2].lower() == "critical" \
                and not cells[3].lower().startswith("resolved"):
            found.append(cells[0])
    return found


def score(bench: dict, register: str = "") -> dict:
    """Pure logic. The total, each category's line, the band, and why certification is or isn't possible."""
    problems = [t["id"] for t in bench["tests"] if t["status"] not in STATUSES]
    if problems:
        raise ValueError("Unknown status on " + ", ".join(problems))
    categories = []
    for cat in bench["categories"]:
        tests = [t for t in bench["tests"] if t["category"] == cat["id"]]
        if sum(t["points"] for t in tests) != cat["weight"]:
            raise ValueError(f"{cat['id']}'s tests don't add up to its weight of {cat['weight']}")
        counts = {s: sum(1 for t in tests if t["status"] == s) for s in STATUSES}
        categories.append({"id": cat["id"], "name": cat["name"], "weight": cat["weight"],
                           "score": sum(earned(t) for t in tests), **counts})
    total = sum(c["score"] for c in categories)
    band = next(name for low, high, name in bench["bands"] if low <= total <= high)
    stops = []
    if any(t["category"] == SECURITY and t["status"] == "failed" for t in bench["tests"]):
        stops.append("A security test failed.")
    critical = open_critical(register)
    if critical:
        stops.append("Open Critical defects: " + ", ".join(critical) + ".")
    untested = sum(1 for t in bench["tests"] if t["status"] != "passed")
    if untested:
        stops.append(f"{untested} of {len(bench['tests'])} tests haven't passed yet.")
    return {"commit": bench.get("tested_commit", ""), "date": bench.get("date", ""), "total": total, "band": band,
            "categories": categories, "certifiable": not stops, "stops": stops}


def main(argv=None) -> int:
    """Print the score (or its JSON) from docs/qa/benchmark.json and the defect register."""
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)
    bench = json.loads(BENCHMARK.read_text(encoding="utf-8"))
    register = DEFECTS.read_text(encoding="utf-8") if DEFECTS.exists() else ""
    result = score(bench, register)
    if args.json:
        print(json.dumps(result, indent=1))
        return 0
    print(f"MIA Master Benchmark, commit {result['commit'][:10]} ({result['date']})")
    for c in result["categories"]:
        print(f"  {c['id']} {c['name']:<42} {c['score']:>4} / {c['weight']:<4} passed {c['passed']}, failed "
              f"{c['failed']}, blocked {c['blocked']}, not run {c['not_run']}")
    print(f"Total {result['total']} / 1000: {result['band']}")
    print("Certifiable." if result["certifiable"] else "Not certifiable: " + " ".join(result["stops"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
