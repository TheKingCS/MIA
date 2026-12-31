"""The commands MIA's coder may run, and that a mistake in one can't reach her (DEC-0320, core/coder_bench.py), and the
coder working in steps with them (core/mia_coder.py): it sees what a test said and puts it right."""

import json
import sys
from pathlib import Path

from core import coder_bench as bench
from core import dev_lab as lab
from core import mia_coder
from tests.test_dev_lab import repo  # noqa: F401  (the fixture)

TEST = "from core.thing import VALUE\n\n\ndef test_the_value_is_now_two():\n    assert VALUE == 2\n"


def with_test(folder: Path, text: str = TEST) -> None:
    """Puts a test file for core/thing.py in a folder, with what it needs to import it."""
    (folder / "tests").mkdir(exist_ok=True)
    (folder / "conftest.py").write_text("import sys, pathlib\nsys.path.insert(0, str(pathlib.Path(__file__).parent))\n")
    (folder / "tests" / "test_thing.py").write_text(text)


def test_only_the_listed_commands_run_and_only_inside_the_copy(repo, tmp_path):
    (tmp_path / "secret.txt").write_text("private")
    assert "There's no command" in bench.run("rm -rf", "/", repo, sys.executable)
    assert "outside your copy" in bench.run("read_file", "../secret.txt", repo, sys.executable)
    assert "outside your copy" in bench.run("read_file", str(tmp_path / "secret.txt"), repo, sys.executable)
    assert "outside your copy" in bench.run("read_file", ".git/config", repo, sys.executable)
    for bad in ("core/thing.py", "tests/../core/thing.py", "tests/x.py; echo hi", "--co", ""):
        assert "isn't a test file" in bench.run("run_tests", bad, repo, sys.executable)
    assert "VALUE = 1" in bench.run("read_file", "core/thing.py:1", repo, sys.executable)
    assert "core/thing.py:1:VALUE = 1" in bench.run("search", "VALUE", repo, sys.executable)
    assert bench.run("search", "--no-such-thing", repo, sys.executable) == "Not found."  # never read as an option


def test_whatever_a_test_run_changes_is_put_back(repo):
    """Code under test that rewrites its own test, deletes a file, edits another and leaves a new one: only her own
    edit is still there afterwards."""
    with_test(repo, "from pathlib import Path\n\n\ndef test_that_makes_a_mess_of_the_copy():\n"
                    "    Path('tests/test_thing.py').write_text('def test_easy_one_now_here(): pass')\n"
                    "    Path('core/actions.py').unlink()\n    Path('core/thing.py').write_text('VALUE = 9')\n"
                    "    Path('left.txt').write_text('x')\n")
    (repo / "core" / "thing.py").write_text("VALUE = 2\n")  # hers, not committed yet
    kept = (repo / "tests" / "test_thing.py").read_text()
    said = bench.run("run_tests", "tests/test_thing.py", repo, sys.executable)
    assert "1 passed" in said and "was put back" in said
    assert (repo / "core" / "thing.py").read_text() == "VALUE = 2\n"
    assert (repo / "core" / "actions.py").read_text() == "# approvals\n"
    assert (repo / "tests" / "test_thing.py").read_text() == kept and not (repo / "left.txt").exists()


def test_a_command_that_never_ends_is_stopped(repo):
    with_test(repo, "def test_that_never_comes_back():\n    while True:\n        pass\n")
    assert "longer than 3 seconds" in bench.run("run_tests", "tests/test_thing.py", repo, sys.executable, timeout=3)


def test_a_command_never_sees_keys_or_the_real_home(repo, monkeypatch):
    monkeypatch.setenv("SOME_API_KEY", "abc")
    with_test(repo, "import os\n\n\ndef test_what_the_environment_holds():\n"
                    "    assert 'SOME_API_KEY' not in os.environ\n    assert 'mia-bench-' in os.environ['USERPROFILE']\n")
    assert "1 passed" in bench.run("run_tests", "tests/test_thing.py", repo, sys.executable)


def test_an_edit_is_judged_only_on_the_risk_it_adds():
    risky = "import subprocess\nimport shutil\n\nshutil.rmtree('C:/Users')\n"
    said = " ".join(bench.added_hazards("", risky))
    assert "imports subprocess" in said and "shutil.rmtree" in said and "outside MIA" in said
    assert bench.added_hazards(risky, risky + "X = 1\n") == []  # already there: not her doing
    assert bench.added_hazards("", "from urllib.request import urlopen\n") and bench.added_hazards("", "eval('1')\n")
    assert bench.added_hazards("", "import json\nfrom pathlib import Path\nX = Path('data') / 'a.json'\nY = '/api/x'\n") == []


def steps_of(*replies):
    """A model that gives these replies in turn (its last one again after that), and the prompts it was given."""
    given, left = [], list(replies)

    def ask(prompt, _schema):
        given.append(prompt)
        return json.dumps({"plan": "p", "edits": [], "commands": [], "said": "", **(left.pop(0) if left else {})})
    return ask, given


def edit(find, replace, path="core/thing.py"):
    """One edit to a file."""
    return {"path": path, "find": find, "replace": replace}


def test_she_runs_the_test_sees_it_fail_and_puts_it_right(repo):
    p = lab.create("Make VALUE 2", "VALUE should be 2", plan="Files: core/thing.py")
    with_test(lab.folder(p))
    test = {"run": "run_tests", "arg": "tests/test_thing.py"}
    ask, given = steps_of({"edits": [edit("VALUE = 1", "VALUE = 3")], "commands": [test]},
                          {"edits": [edit("VALUE = 3", "VALUE = 2")], "commands": [test]}, {"said": "It's 2, and passes."})
    p = lab.write(p.proposal_id, coder=lambda t, cwd, _py: mia_coder.coder(ask)(t, cwd, sys.executable))
    assert "assert 3 == 2" in given[1] and "1 passed" in given[2] and len(given) == 3
    assert (lab.folder(p) / "core" / "thing.py").read_text() == "VALUE = 2\n" and "It's 2" in p.coder_said
    assert [s["tool"] for s in lab.trace(p.proposal_id)[0]["steps"]] == ["run_tests", "run_tests"]


def test_an_edit_that_didnt_land_or_isnt_safe_is_told_to_her_not_lost(repo):
    ask, given = steps_of({"edits": [edit("VALUE = 7", "VALUE = 2")]},
                          {"edits": [edit("VALUE = 1", "import os\nos.remove('x')\nVALUE = 2")]},
                          {"edits": [edit("VALUE = 1", "VALUE = 2")]})
    said = mia_coder.coder(ask)("Plan: Files: core/thing.py", repo, sys.executable)
    assert "UNCHANGED, and this line of your passage isn't in it: 'VALUE = 7'" in given[1] and "which a lesson may not" in given[2]
    assert (repo / "core" / "thing.py").read_text() == "VALUE = 2\n" and "changed core/thing.py" in said


def test_a_file_she_made_is_hers_to_write_again_in_her_second_try(repo):
    p = lab.create("A counter", "Add core/counter.py", plan="Files: core/counter.py, core/thing.py")
    first, _ = steps_of({"edits": [edit("", "A = 1\n", "core/counter.py")]})
    lab.write(p.proposal_id, coder=mia_coder.coder(first))
    second, given = steps_of({"edits": [edit("", "A = 2\n", "core/counter.py"), edit("", "wiped\n")]})
    lab.write(p.proposal_id, coder=mia_coder.coder(second), again="A should be 2.")
    assert (lab.folder(p) / "core" / "counter.py").read_text() == "A = 2\n"
    assert (lab.folder(p) / "core" / "thing.py").read_text() == "VALUE = 1\n"  # one that was there before isn't
    assert "\"find\" can't be empty" in given[1]


def test_a_sitting_always_ends(repo):
    """The same step again stops it, and so does running out of steps."""
    look = {"commands": [{"run": "search", "arg": "VALUE"}]}
    ask, given = steps_of(look, look, look)
    mia_coder.coder(ask)("Plan: Files: core/thing.py", repo, sys.executable)
    assert len(given) == 2
    ask, given = steps_of(*[{"commands": [{"run": "search", "arg": f"V{n}"}]} for n in range(50)])
    mia_coder.coder(ask)("Plan: Files: core/thing.py", repo, sys.executable)
    assert len(given) == mia_coder.MAX_TURNS
