"""
core.mia_coder
================

MIA's own coder, and her shadow attempts (DEC-0074, T-0027;
`docs/DEVELOPMENTAL_INDEPENDENCE_REVIEW.md` sections 3.3 and 4.3).

**The coder** is her local model (qwen3-coder:30b), working in steps (DEC-0320;
before 2026-12-30 it had one reply and no way to check itself). Code gives it
the task and the current contents of the files it may change; it replies with
**commands** (the short list in core/coder_bench.py: run a test, check the
documentation, read, search; code runs them in the lab and shows it what they
said) and **edits** (an exact passage to find and what replaces it),
held to a JSON schema. Code applies an edit only when its passage appears
exactly once in a listed file, only inside the lab's copy, never on the
lab's protected list, and only when it adds nothing risky. No shell, no
other file changed, no network. (Whole new files
were tried first: on T-0019's four files the model hadn't finished after 20
minutes. Edits are a fraction of the output.)
(Codex's local mode was tried first, 2026-11-04: on Windows its sandbox stays
read-only, and the model didn't use its editing tools; letting it past the
sandbox would hand a local model the whole machine.)

**A shadow attempt** (`shadow()`): MIA works the same task the council is
working, from the same starting commit, in her own lab copy; the lab's own
check grades it (the full suite against the starting point); the outcome
goes into the history as a `shadow` event (pass, or fail and why) beside
the council's. It never merges: the proposal is rejected once graded. The
ledger (T-0028) reads these events to say what she can do.
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Callable, Optional

from core.coder_bench import COMMANDS, added_hazards

MODEL = "qwen3-coder:30b"
WHO = "MIA (ollama-coder)"
MAX_FILE = 40_000  # characters of one file she's given
MAX_FILES = 4

MAX_TURNS = 10  # steps in one sitting
MAX_COMMANDS = 3  # commands in one step
TRANSCRIPT = 14_000  # characters of what happened so far that she's shown

SCHEMA = {"type": "object", "properties": {
    "plan": {"type": "string"},
    "edits": {"type": "array", "items": {"type": "object", "properties": {
        "path": {"type": "string"}, "find": {"type": "string"}, "replace": {"type": "string"}},
        "required": ["path", "find", "replace"]}},
    "commands": {"type": "array", "items": {"type": "object", "properties": {
        "run": {"type": "string", "enum": list(COMMANDS)}, "arg": {"type": "string"}}, "required": ["run", "arg"]}},
    "said": {"type": "string"}}, "required": ["plan", "edits", "commands", "said"]}

PROMPT = """You are fixing code in MIA's development lab, a copy of her code where nothing you do can break her. You work
in steps: each reply can change files and run commands, then you see what happened and reply again. Below is the task,
then every file you may change, with its full current contents, then what you've done so far.

Work this way:
1. In "plan", list what the task asks for, each thing separately, and what's left of it.
2. If you need to see other code first, run read_file or search before you edit.
3. Make the edits, and in the same reply run the test that proves the task.
4. Read what it said. If it failed, find the cause in the message and fix that; don't guess.
5. When the test passes and everything on your list is done, reply with no edits and no commands. That ends it.

Reply with JSON: "plan"; "edits", each one a path, an exact passage copied from that file ("find": one to five whole
lines, enough to appear only once) and what replaces it ("replace"); "commands", at most 3, run after the edits, each a "run"
and its "arg"; and "said", two sentences on what you changed and why, true to what really happened. For a listed file
that's empty (a new file), or a new one you want to write again, give "find" as "" and the whole file as "replace".
Change as little as the task needs. Keep each file's style. Don't change files that aren't listed. Every new file starts
with a docstring saying what it is, what it does and how; every new class and function gets a docstring saying what it
does (DEC-0104: a test fails otherwise). Code that deletes files, starts programs, uses the network or names places
outside MIA isn't kept.

The commands:
{commands}

{task}

{files}

=== What you've done so far
{so_far}"""


class CoderError(RuntimeError):
    """MIA's coder couldn't do it; the message says why."""


def files_of(task_text: str) -> list[str]:
    """Pure logic. The files a lab task lists ("Files: a.py, b.py")."""
    m = re.search(r"^\s*(?:Plan:\s*)?Files:\s*(.+)$", task_text, re.M)
    return [f.strip() for f in m.group(1).split(",") if f.strip()][:MAX_FILES] if m else []


def _ollama(prompt: str, schema: dict) -> str:
    """One request to the local coder model: the prompt, its answer held to a JSON schema, near-zero temperature and a 32k context; up to 20 minutes, at the configured server (`local_server_url()`, LS-08). Returns the response text."""
    import urllib.request

    body = json.dumps({"model": MODEL, "prompt": prompt, "stream": False, "format": schema,
                       "options": {"temperature": 0.1, "num_ctx": 32768}}).encode("utf-8")
    request = urllib.request.Request(__import__("core.llm_manager", fromlist=["local_server_url"]).local_server_url() + "/api/generate", data=body,
                                     headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(request, timeout=1200) as answer:
        return json.loads(answer.read()).get("response", "")


def _squash(line: str) -> str:
    """Pure logic. A line with its spacing collapsed, to compare lines whose only difference is whitespace."""
    return " ".join(line.split())


def locate(text: str, find: str) -> Optional[tuple[int, int]]:
    """Pure logic. Where `find` is in `text`: exactly, once; else the one run of whole lines that matches it line by
    line with runs of spaces counted as one (a small model gets a table row's or an indent's spacing wrong: Night
    School, 2026-11-06), then the same with blank lines left out of the count (it drops those from a long passage:
    2026-12-30). None when it's missing or there's more than one."""
    if find and text.count(find) == 1:
        start = text.index(find)
        return start, start + len(find)
    want = [_squash(l) for l in find.strip("\n").splitlines()]
    if not want or not any(want):
        return None
    lines = text.splitlines(keepends=True)
    starts = [0]
    for line in lines:
        starts.append(starts[-1] + len(line))
    hits = [i for i in range(len(lines) - len(want) + 1)
            if all(_squash(lines[i + k]) == want[k] for k in range(len(want)))]
    if hits:
        first, past = hits[0], hits[0] + len(want)
    else:
        full = [i for i, l in enumerate(lines) if _squash(l)]
        said = [w for w in want if w]
        hits = [k for k in range(len(full) - len(said) + 1)
                if all(_squash(lines[full[k + n]]) == said[n] for n in range(len(said)))]
        if hits:
            first, past = full[hits[0]], full[hits[0] + len(said) - 1] + 1
    if len(hits) != 1:
        return None
    end = starts[past]
    if text[:end].endswith("\n") and not find.endswith("\n"):
        end -= 1  # keep the line break after the passage, as an exact match would
    return starts[first], end


def left_out(text: str, find: str) -> str:
    """Pure logic. The line of the file a long passage skipped over: where its lines stop following the file's, from
    its first line on. "" when that isn't what's wrong."""
    want = [w for w in (_squash(l) for l in find.splitlines()) if w]
    lines = [l for l in text.splitlines() if _squash(l)]
    best, odd = 0, ""
    for i, line in enumerate(lines):
        if not want or _squash(line) != want[0]:
            continue
        n = 0
        while n < len(want) and i + n < len(lines) and _squash(lines[i + n]) == want[n]:
            n += 1
        if n > best and n < len(want) and i + n < len(lines):
            best, odd = n, lines[i + n]
    return odd


def why_not_found(text: str, find: str, own: bool) -> str:
    """Pure logic. What to tell her when a passage isn't in a file once: the first of her lines that isn't there, so
    she sees the file still says what it said, and the way out (a shorter passage, or a file of her own written whole).
    Her live runs of 2026-12-30: told only "missing", she took the edit as made and quoted her own version next."""
    way = " Give fewer lines (one to five), copied from the file as shown above" + (
        ", or give \"find\" as \"\" and the whole file as \"replace\"." if own else ".")
    have = {_squash(l) for l in text.splitlines()}
    odd = next((l for l in find.splitlines() if _squash(l) and _squash(l) not in have), None)
    if not find.strip():
        return "that file has text in it, so \"find\" can't be empty: the file is unchanged." + way
    if odd is not None:
        return f"the file is UNCHANGED, and this line of your passage isn't in it: {odd.strip()[:160]!r}." + way
    skipped = left_out(text, find)
    if skipped:
        return f"the file is UNCHANGED: your passage left out this line, which comes in the middle of it: {skipped.strip()[:160]!r}." + way
    return "the file is UNCHANGED: those lines are there more than once, or in another order." + way


def _own_files(cwd: Path, allowed: list[str]) -> set:
    """The listed files that are hers to write whole: not there yet, empty, or made by her last sitting in this lab
    (its commit is the newest and added them)."""
    from core.dev_lab import LAB_AUTHOR, _git

    own = {f for f in allowed if not _text(cwd, f).strip()}
    if _git("log", "-1", "--format=%ae", cwd=cwd, check=False) == LAB_AUTHOR[1]:
        own |= set(allowed) & set(_git("show", "--format=", "--name-only", "--diff-filter=A", "HEAD", cwd=cwd,
                                       check=False).splitlines())
    return own


def _text(cwd: Path, name: str) -> str:
    """One listed file as it is now ("" when it isn't there yet); CoderError outside the lab or too long for her."""
    path = (cwd / name).resolve()
    if cwd.resolve() not in path.parents:
        raise CoderError(f"{name} is outside the lab.")
    text = path.read_text(encoding="utf-8") if path.exists() else ""
    if len(text) > MAX_FILE:
        raise CoderError(f"{name} is too long for her model ({len(text)} characters).")
    return text


def _edit(cwd: Path, edits: list, allowed: list[str], new: set, changed: list, skipped: list) -> tuple[list[str], bool]:
    """Applies one step's edits to her listed files, adding to `changed` and `skipped`. Returns what to tell her, and
    whether one of her own files' edits didn't go in (so she's shown, and gets to put it right). An edit that would
    make a file too long, or adds something risky (core/coder_bench.hazards), isn't kept."""
    news, missed = [], False
    for item in edits:
        f = str(item.get("path", "")).replace("\\", "/")
        f = f[2:] if f.startswith("./") else f
        if f not in allowed:
            skipped.append(f"{f}: not a file she may change")
            news.append(f"Edit to {f} NOT made: it isn't one of your files.")
            continue  # only the listed files, whatever she says
        text = after = _text(cwd, f)
        find, replace, why, tell = str(item.get("find", "")), str(item.get("replace", "")), "", ""
        if not find and replace.strip() and (f in new or not text.strip()):
            after = replace  # a new file: her edit is all of it
        else:
            span = locate(text, find) if find else None
            if span is None:
                why = f"its passage {'is missing' if not find or find not in text else 'appears more than once'}"
                tell = why_not_found(text, find, f in new)
            else:
                after = text[:span[0]] + replace + text[span[1]:]
        if not why and len(after) > MAX_FILE:
            why = "it would be too long"
        if not why and f.endswith(".py"):
            risky = added_hazards(text, after)
            why = f"it {', '.join(risky[:3])}, which a lesson may not" if risky else ""
        if why:
            skipped.append(f"{f}: {why}")
            news.append(f"Edit to {f} NOT made: {tell or why + '.'}")
            missed = True
            continue
        (cwd / f).parent.mkdir(parents=True, exist_ok=True)
        (cwd / f).write_text(after, encoding="utf-8")
        changed.append(f)
        news.append(f"Edit to {f} made.")
    return news, missed


def coder(ask: Optional[Callable[[str, dict], str]] = None) -> Callable[[str, Path, str], str]:
    """A coder for core/dev_lab.write: (task, lab folder, python) -> what it said, working in steps with her commands
    (core/coder_bench.py)."""
    from core.coder_bench import run
    from core.dev_lab import CoderSaid, touches_protected

    def write(task: str, cwd, python: str) -> str:
        """Her sitting: steps of edits and commands until she says she's done, repeats herself, or runs out of
        steps. Returns what she said with what was really changed, carrying the commands she ran as its trace."""
        cwd = Path(cwd)
        allowed = [f for f in files_of(task) if not touches_protected([f])]
        if not allowed:
            raise CoderError("The task lists no file MIA may change.")
        new = _own_files(cwd, allowed)  # hers to write whole, and to write again
        changed, skipped, steps, so_far, words, last = [], [], [], [], "", None
        for turn in range(MAX_TURNS):
            shown = "\n\n".join(f"=== {f}\n{_text(cwd, f)}" for f in allowed)
            prompt = PROMPT.format(task=task, files=shown, so_far="\n\n".join(so_far)[-TRANSCRIPT:] or "(nothing yet)",
                                   commands="\n".join(f"- {k}: {v}" for k, v in COMMANDS.items()))
            try:
                reply = json.loads((ask or _ollama)(prompt, SCHEMA))
            except ValueError as problem:
                if changed:
                    break  # what she did before stands, and is graded
                raise CoderError("Her model's reply wasn't JSON.") from problem
            except OSError:  # it timed out, or the model server went away
                if changed:
                    break
                raise
            doing = (reply.get("edits") or [], (reply.get("commands") or [])[:MAX_COMMANDS])
            if doing == last:
                break  # the same step again would only repeat its result
            last = doing
            words = str(reply.get("said", ""))[:600] or words
            news, missed = _edit(cwd, doing[0], allowed, new, changed, skipped)
            for item in doing[1]:
                name, arg = str(item.get("run", "")), str(item.get("arg", ""))
                steps.append({"tool": name, "target": arg[:200]})
                news.append(f"$ {name} {arg}\n{run(name, arg, cwd, python)}")
            if not doing[1] and not missed:
                break  # nothing left to look at: she's done
            so_far.append(f"--- Step {turn + 1}. Your plan: {str(reply.get('plan', ''))[:500]}\n" + "\n".join(news))
        note = (f" (changed {', '.join(sorted(set(changed)))})" if changed else " (changed nothing)") + \
            (f"; skipped {'; '.join(dict.fromkeys(skipped[-3:]))}" if skipped else "")
        return CoderSaid(words + note, steps)
    return write


def shadow(task_id: str, lab=None, ask=None, suite=None, folder=None, log=None) -> dict:
    """MIA's attempt at a task, graded on the suite and recorded, never merged; the summary says whether a
    proving test was there (a merge would need one). Returns {"outcome", "summary", ...}."""
    from core import work_activity, work_tasks

    if lab is None:
        from core import dev_lab as lab
    tasks = work_tasks.load(folder) if folder else work_tasks.load()
    task = work_tasks._get(tasks, task_id)
    record = (lambda d: work_activity.record(WHO, "shadow", task.id, d, log)) if log else \
        (lambda d: work_activity.record(WHO, "shadow", task.id, d))
    from core.dev_knowledge import briefing  # what the team learned, as the council gets it (DEC-0073)

    known = briefing(task)
    p = lab.create(f"MIA's attempt: {task.title}", task.body or task.title, evidence=f"Task {task.id} (shadow)",
                   plan=f"Files: {', '.join(task.files)}" + (f"\n\n{known}" if known else ""))
    try:
        p = lab.write(p.proposal_id, coder=coder(ask))
    except Exception as problem:
        lab.reject(p.proposal_id, f"shadow: {problem}")
        record(f"fail: couldn't write ({str(problem)[:200]})")
        return {"outcome": "fail", "summary": str(problem)[:200], "proposal": p.proposal_id}
    if p.status != lab.WRITTEN:
        lab.reject(p.proposal_id, "shadow: nothing changed")
        record(f"fail: {p.note or 'changed nothing'}")
        return {"outcome": "fail", "summary": p.note, "proposal": p.proposal_id}
    # Practice, never merged: graded on the suite. Her coder may only edit the task's listed files, so it often can't
    # add the proving test a merge needs (DEC-0224); the grade says whether one was there.
    p = lab.check(p.proposal_id, suite=suite, require_proof=False)
    tests = getattr(p, "tests", {}) or {}
    outcome = "pass" if p.status == lab.READY else "fail"
    summary = (f"{tests.get('summary', '')}; {'proved by a test' if tests.get('shown_by') else 'no proving test'}; "
               f"fixed {len(tests.get('fixed') or [])}, "
               f"new failures {len(tests.get('new_failures') or [])}; files {', '.join(p.files or [])}")
    record(f"{outcome}: {summary}" + ("" if outcome == "pass" else f" ({p.note})"[:300]))
    lab.reject(p.proposal_id, "shadow attempt: graded, never merged")
    return {"outcome": outcome, "summary": summary, "proposal": p.proposal_id, "said": p.coder_said}
