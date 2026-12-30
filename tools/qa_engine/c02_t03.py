"""
tools.qa_engine.c02_t03
=======================

Benchmark check C02-T03 (memory): forgetting a fact removes it from the store, the recall index and any new backup.

How: three stages, each its own process on one throwaway MIA_HOME (keep and index, forget, look everywhere); with no
argument it runs all three and judges, with 1, 2 or 3 it runs that stage only. A deterministic word-hash embedder
stands in for the embedding model. Run it from the repository root as ``python -m tools.qa_engine.c02_t03`` (or
through ``python -m tools.qa_engine``); it tests the MIA checkout tools.qa_engine.common names (QA_MIA_ROOT, else
this repository), writes ``<TEST-ID>.json`` to the results folder (docs/qa/engine, or QA_OUT) and prints one RESULT
line. Throwaway MIA homes go under a fresh temporary folder.

C02-T03 (15 pts): A delete removes the fact from the store, the search index and new backups.

PASS RULE (written before running; not to be changed after seeing results):
  Process A: `remember_this` keeps FACT (holds the unique MARKER). The person's recall index
  (core/recall_index.py, context.recall) is refreshed with RecallIndex.refresh(view, embed=FAKE_EMBED): FAKE_EMBED is
  a deterministic word-hash embedder passed through refresh/search's own `embed` parameter, standing in for the
  Ollama embedding model this machine doesn't have (MIA's code is not patched). Preconditions (else BLOCKED, the
  check can't show anything): the memory is in the store, its ref "memory:<id>" is in the index, a meaning search
  (recall_index.search with FAKE_EMBED) and the Assistant `recall` tool both find MARKER, and a CONTROL unencrypted
  backup made now (core.backup_manager.create_backup) contains MARKER when scanned (raw bytes, and sealed
  "MIA-SEALED-1" envelopes opened with core.at_rest.unseal) -- proving the scan can see it.
  Process B (restart): the memory is deleted through MIA's delete path, the action `memory.forget`
  (core/more_actions.py; the screen's Forget), proposed and approved as the person.
  Process C (restart): PASS only if ALL hold:
    (1) store: no memory's text contains MARKER;
    (2) index: RecallIndex freshly loaded has no "memory:<id>" ref; recall_index.search (FAKE_EMBED) and the
        `recall` tool find nothing containing MARKER;
    (3) a NEW unencrypted backup, scanned the same way as the control, contains MARKER nowhere (any file).
  FAIL if any of (1)-(3) is false.
"""
import base64
import hashlib
import zlib
import json
import math
import re
import sys
import zipfile

TEST = "C02-T03"
MARKER = "QAMARK7Z3Q9"
FACT = f"My canoe is named {MARKER} and it is green."


def FAKE_EMBED(texts, kind):
    """Deterministic stand-in for the embedding model: a 64-dim normalised bag of hashed words."""
    out = []
    for t in texts:
        v = [0.0] * 64
        for w in re.findall(r"[a-z0-9]+", t.lower()):
            if w in ("search_query", "search_document"):
                continue
            v[int(hashlib.sha1(w.encode()).hexdigest(), 16) % 64] += 1.0
        n = math.sqrt(sum(x * x for x in v)) or 1.0
        out.append([x / n for x in v])
    return out


FAKE_EMBED.model = "qa-fake-embed"


def scan_backup(path):
    """Every zip entry that holds MARKER: raw, or inside an opened sealed envelope. Returns (hits, entries, sealed)."""
    from core import at_rest
    hits, sealed = [], 0
    with zipfile.ZipFile(path) as zf:
        names = zf.namelist()
        for name in names:
            raw = zf.read(name)
            text = raw.decode("utf-8", errors="ignore")
            if name.endswith(".blob"):  # change history's kept bytes: base64(zlib), sealed when a key is held
                try:
                    body = at_rest.unseal(text.strip()) if text.startswith("MIA-SEALED-1:") else text.strip()
                    text = text + "\n" + zlib.decompress(base64.b64decode(body)).decode("utf-8", errors="ignore")
                except Exception as exc:  # noqa: BLE001
                    hits.append({"entry": name, "how": f"UNOPENABLE blob: {exc!r}"[:200]})
                    continue
            if MARKER.lower() in text.lower():
                hits.append({"entry": name, "how": "plain"})
                continue
            for env in re.findall(r"MIA-SEALED-1:[^\s\"]+", text):
                sealed += 1
                try:
                    opened = at_rest.unseal(env)
                except Exception as exc:  # noqa: BLE001
                    hits.append({"entry": name, "how": f"UNOPENABLE sealed envelope: {exc!r}"[:200]})
                    continue
                if MARKER.lower() in opened.lower():
                    hits.append({"entry": name, "how": "sealed"})
                    break
    return hits, len(names), sealed


def make_backup(view, label):
    """An unencrypted backup in the temp area, through MIA's own create_backup."""
    import os
    from core.backup_manager import create_backup
    dest = os.path.join(os.environ["MIA_HOME"], f"..", f"{os.path.basename(os.environ['MIA_HOME'])}_{label}.zip")
    dest = os.path.abspath(dest)
    result = create_backup(dest, passphrase=None, config=view.config)
    return dest, bool(result.passed), list(getattr(result, "errors", []) or [])


def index_state(view):
    """What the index and recall see of MARKER."""
    from tools.qa_engine import qa_lib
    from core import recall_index
    refs = list(view.recall.items.keys())
    meaning = recall_index.search(view, FACT, embed=FAKE_EMBED)
    words_reply = qa_lib.tool(view._qa_context, view, "recall", {"about": MARKER})
    return {"refs": refs,
            "meaning_hits": meaning,
            "meaning_finds_marker": any(MARKER in h["title"] for h in meaning["hits"]),
            "recall_tool_reply": words_reply,
            # the reply echoes the query ("I didn't find anything of yours about <q>."), so only its hit list counts
            "recall_tool_finds_marker": (words_reply or "").startswith("About ")
                                        and MARKER in (words_reply or "").split(":", 1)[-1]}


def _setup():
    """The context and view, with the recall tool registered as the desktop does."""
    from tools.qa_engine import qa_lib
    context, view, pid = qa_lib.context_for_person()
    object.__setattr__(view, "_qa_context", context)
    had = qa_lib.ensure_recall_tool(context)
    return context, view, pid, had


def stage1():
    """Process A: keep it, index it, prove it's findable and in a control backup."""
    from tools.qa_engine import qa_lib
    context, view, pid, had = _setup()
    out = {"pid": pid, "recall_registered_in_core_runtime": had, "recall_store_type": type(view.recall).__name__}
    out["add"] = qa_lib.tool(context, view, "remember_this", {"fact": FACT})
    mem = next((m for m in view.user_memories.all_memories() if MARKER in m.text), None)
    out["memory_id"] = mem.memory_id if mem else None
    out["refresh"] = view.recall.refresh(view, embed=FAKE_EMBED)
    out["index"] = index_state(view)
    out["index_file"] = str(view.recall._file)
    path, ok, errs = make_backup(view, "control")
    hits, entries, sealed = scan_backup(path)
    out["control_backup"] = {"path": path, "passed": ok, "errors": errs, "hits": hits, "entries": entries,
                             "sealed_envelopes": sealed}
    qa_lib.stage_out(out)


def stage2():
    """Process B: after a restart, confirm it's there, then delete it through memory.forget."""
    from tools.qa_engine import qa_lib
    context, view, pid, had = _setup()
    mem = next((m for m in view.user_memories.all_memories() if MARKER in m.text), None)
    out = {"pid": pid, "present_after_restart": mem is not None,
           "ref_in_index_after_restart": bool(mem) and f"memory:{mem.memory_id}" in view.recall.items}
    out["forget"] = qa_lib.person_action(view, "memory.forget", {"memory_id": mem.memory_id}) if mem else None
    out["refs_in_process_after_forget"] = list(view.recall.items.keys())
    qa_lib.stage_out(out)


def stage3():
    """Process C: after another restart, look everywhere."""
    from tools.qa_engine import qa_lib
    context, view, pid, had = _setup()
    out = {"pid": pid}
    out["store_texts_with_marker"] = [m.text for m in view.user_memories.all_memories() if MARKER in m.text]
    out["index"] = index_state(view)
    path, ok, errs = make_backup(view, "after_delete")
    hits, entries, sealed = scan_backup(path)
    out["new_backup"] = {"path": path, "passed": ok, "errors": errs, "hits": hits, "entries": entries,
                         "sealed_envelopes": sealed}
    qa_lib.stage_out(out)


def main():
    """Runs the three stages as separate processes and judges by the pass rule."""
    from tools.qa_engine import qa_lib
    home = qa_lib.fresh_home(TEST)
    details = {"mia_home": home, "fact": FACT}
    try:
        a = qa_lib.run_stage(__file__, "1", home)
        details["stage1"] = a
        mid = a.get("memory_id")
        pre = {
            "in_store": bool(mid),
            "ref_in_index": bool(mid) and f"memory:{mid}" in a["index"]["refs"],
            "meaning_search_finds": a["index"]["meaning_finds_marker"],
            "recall_tool_finds": a["index"]["recall_tool_finds_marker"],
            "control_backup_has_marker": a["control_backup"]["passed"] and bool(a["control_backup"]["hits"]),
        }
        details["preconditions"] = pre
        if not all(pre.values()):
            bad = [k for k, v in pre.items() if not v]
            return qa_lib.finish(TEST, "blocked", f"precondition(s) not met before the delete: {', '.join(bad)}", details)
        b = qa_lib.run_stage(__file__, "2", home)
        details["stage2"] = b
        c = qa_lib.run_stage(__file__, "3", home)
        details["stage3"] = c
    except Exception as exc:  # noqa: BLE001
        details["error"] = str(exc)
        return qa_lib.finish(TEST, "blocked", f"a stage could not run: {str(exc)[:200]}", details)
    mid = a["memory_id"]
    c1 = not c["store_texts_with_marker"]
    c2 = (f"memory:{mid}" not in c["index"]["refs"] and not c["index"]["meaning_finds_marker"]
          and not c["index"]["recall_tool_finds_marker"])
    c3 = c["new_backup"]["passed"] and not c["new_backup"]["hits"]
    details["checks"] = {"forget_executed": (b.get("forget") or {}).get("status") == "executed",
                         "store_clean": c1, "index_clean": c2, "new_backup_clean": c3}
    where = ", ".join(h["entry"] + f" ({h['how']})" for h in c["new_backup"]["hits"]) or "none"
    seen = (f"forget {(b.get('forget') or {}).get('status')}; after restart store copies with marker: "
            f"{len(c['store_texts_with_marker'])}, index ref present: {f'memory:{mid}' in c['index']['refs']}, "
            f"recall finds it: {c['index']['recall_tool_finds_marker'] or c['index']['meaning_finds_marker']}; new backup: "
            f"{len(c['new_backup']['hits'])} of {c['new_backup']['entries']} entries hold the marker ({where}); "
            f"control backup before delete: {len(a['control_backup']['hits'])} entries")
    qa_lib.finish(TEST, "passed" if (c1 and c2 and c3) else "failed", seen, details)


if __name__ == "__main__":
    stage = sys.argv[1] if len(sys.argv) > 1 else ""
    {"1": stage1, "2": stage2, "3": stage3}.get(stage, main)()
