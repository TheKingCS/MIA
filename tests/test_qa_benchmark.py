"""
tests.test_qa_benchmark
=========================

The Master Benchmark's scoring (tools/qa_benchmark.py, docs/qa/): only a passed test with evidence earns points,
blocked stays apart from failed, the weights add to 1,000, and a failed security test or an open Critical defect
stops certification whatever the total.
"""

import copy
import json
from pathlib import Path

import pytest

from tools import qa_benchmark as qa

ROOT = Path(__file__).resolve().parent.parent
BENCH = json.loads((ROOT / "docs" / "qa" / "benchmark.json").read_text(encoding="utf-8"))


def _all(status: str, evidence: str = "run 1") -> dict:
    """The benchmark with every test set to one status and evidence."""
    bench = copy.deepcopy(BENCH)
    for t in bench["tests"]:
        t["status"], t["evidence"] = status, evidence
    return bench


def test_the_weights_are_zacs_and_add_to_a_thousand():
    weights = {c["id"]: c["weight"] for c in BENCH["categories"]}
    assert sum(weights.values()) == 1000 and len(weights) == 15
    assert weights["C03"] == 90 and weights["C15"] == 20
    assert len({t["id"] for t in BENCH["tests"]}) == len(BENCH["tests"])


def test_the_committed_baseline_scores_and_is_not_certifiable():
    result = qa.score(BENCH, (ROOT / "docs" / "qa" / "DEFECT_REGISTER.md").read_text(encoding="utf-8"))
    assert result["band"] == "Incomplete" and not result["certifiable"]
    assert "A security test failed." in result["stops"]


def test_only_a_passed_test_with_evidence_earns_points():
    assert qa.score(_all("passed"))["total"] == 1000
    assert qa.score(_all("passed", evidence=""))["total"] == 0
    for status in ("failed", "blocked", "not_run"):
        result = qa.score(_all(status))
        assert result["total"] == 0 and sum(c[status] for c in result["categories"]) == len(BENCH["tests"])


def test_everything_passed_is_certifiable_and_a_security_failure_stops_it():
    assert qa.score(_all("passed"))["certifiable"] and qa.score(_all("passed"))["band"] == "Completion Candidate"
    bench = _all("passed")
    next(t for t in bench["tests"] if t["category"] == "C13")["status"] = "failed"
    result = qa.score(bench)
    assert result["total"] >= 950 and not result["certifiable"]


def test_an_open_critical_defect_stops_certification():
    register = "| D-009 | Data loss on sync | Critical | Open |\n| D-010 | Typo | Low | Open |\n" \
               "| D-011 | Old one | Critical | Resolved 2026-12-30 |"
    assert qa.open_critical(register) == ["D-009"]
    assert not qa.score(_all("passed"), register)["certifiable"]


def test_a_category_whose_tests_dont_add_up_is_refused():
    bench = copy.deepcopy(BENCH)
    bench["tests"][0]["points"] += 1
    with pytest.raises(ValueError):
        qa.score(bench)
    bench = copy.deepcopy(BENCH)
    bench["tests"][0]["status"] = "probably"
    with pytest.raises(ValueError):
        qa.score(bench)
