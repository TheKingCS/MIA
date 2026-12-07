"""
os.poc.desktop.atspi_probe
============================

The spike for her hands inside a program (DEC-0305 H3, docs/mia_os/MIA_OS_HANDS_PLAN.md), run with the system's
Python (GLib's bindings, as her system helper) inside the KWin session os/poc/desktop/windows.sh starts, after
accessibility is switched on (org.a11y.Status IsEnabled). With a test window open ("Order form — probe": a name
field, a Save button that writes "saved: ..." into a label, a Send button), it prints the window's whole tree (role,
name, states, actions), then drives the real helper (os/files/mia-atspi): outline, fill the field, press Save, and
reads the label back.

The first run (2026-12-07) found the window and its field and label, but no buttons, and reading text failed: these
bindings take AT-SPI's interface functions as `Atspi.Text.get_text(node, start, end)`, not as the node's methods.
The second passed (read, fill, press, refuse). Then: a program opened before accessibility was switched on, a GTK
form (zenity) and LibreOffice Writer, each read through the helper.

Prints one "H3 <check>: yes|no (...)" line each; never raises.
"""

import json
import subprocess
import sys
import time

HELPER = "/repo/os/files/mia-atspi"


def say(check, ok, detail=""):
    """One finding line."""
    print(f"H3 {check}: {'yes' if ok else 'no'}" + (f" ({detail})" if detail else ""), flush=True)


def helper(*args):
    """The real helper's answer to one command."""
    done = subprocess.run(["/usr/bin/python3", HELPER, *args], capture_output=True, text=True, timeout=30)
    try:
        return json.loads(done.stdout.strip().splitlines()[-1])
    except (ValueError, IndexError):
        return {"ok": False, "why": (done.stderr or done.stdout)[-300:]}


def dump(Atspi, node, depth=0, lines=None):
    """Every node under the window: role, name, states that matter, action names, child count."""
    lines = [] if lines is None else lines
    if node is None or depth > 12 or len(lines) > 60:
        return lines
    try:
        role, name, count = node.get_role_name(), node.get_name(), node.get_child_count()
        st = node.get_state_set()
        flags = [s for s in ("SHOWING", "VISIBLE", "ENABLED", "EDITABLE", "FOCUSABLE")
                 if st.contains(getattr(Atspi.StateType, s))]
        try:
            acts = [Atspi.Action.get_action_name(node, i) for i in range(Atspi.Action.get_n_actions(node))]
        except Exception:  # noqa: BLE001 - no Action interface
            acts = []
        lines.append(f"{'  ' * depth}{role}: {name!r} {flags} actions={acts} children={count}")
        for i in range(count):
            dump(Atspi, node.get_child_at_index(i), depth + 1, lines)
    except Exception as problem:  # noqa: BLE001
        lines.append(f"{'  ' * depth}(error: {problem})")
    return lines


def main():
    """The checks."""
    try:
        import gi

        gi.require_version("Atspi", "2.0")
        from gi.repository import Atspi
        say("atspi-library", True)
    except Exception as problem:  # noqa: BLE001
        say("atspi-library", False, str(problem))
        return 0
    frame = None
    for _ in range(20):
        desktop = Atspi.get_desktop(0)
        for i in range(desktop.get_child_count()):
            app = desktop.get_child_at_index(i)
            for j in range(app.get_child_count() if app else 0):
                child = app.get_child_at_index(j)
                if child is not None and "Order form" in (child.get_name() or ""):
                    frame = child
        if frame is not None:
            break
        time.sleep(1)
    say("sees-window", frame is not None, frame.get_name() if frame else "no frame named Order form")
    if frame is None:
        return 0
    print("\n".join("  | " + line for line in dump(Atspi, frame)), flush=True)
    title = frame.get_name()
    outline = helper("outline", title)
    controls = outline.get("controls") or []
    print("  helper outline: " + json.dumps(controls, ensure_ascii=False)[:1500], flush=True)
    say("helper-outline", bool(controls), outline.get("why") or f"{len(controls)} controls")
    field = next((c for c in controls if "editable" in c.get("states", [])), None)
    if field:
        filled = helper("fill", title, field["path"], field["role"], field["name"], "Zac's order")
        say("helper-fill", filled.get("ok") and filled.get("value") == "Zac's order", json.dumps(filled))
    else:
        say("helper-fill", False, "no editable control in the outline")
    save = next((c for c in controls if c.get("name") == "Save"), None)
    if save:
        pressed = helper("press", title, save["path"], save["role"], save["name"])
        time.sleep(1)
        after = helper("outline", title).get("controls") or []
        label = next((c for c in after if str(c.get("name", "")).startswith("saved")), None)
        say("helper-press", pressed.get("ok") and label is not None, f"{json.dumps(pressed)} label={label and label['name']}")
    else:
        say("helper-press", False, "no Save in the outline")
    stale = helper("press", title, save["path"] if save else "0", "push button", "Not what it was")
    say("helper-refuses-changed", not stale.get("ok"), stale.get("why", ""))
    # A program open before accessibility was switched on (most of his will be).
    look("early-program", "Early form", "Save")
    return 0


TOOLKITS = {"gtk": ("gtk", "GTK form", "Pickup day"), "writer": ("libreoffice-writer", "LibreOffice Writer", "Bold")}


def look(check, words, want):
    """One window read through the real helper: whether a control named like `want` is among its controls."""
    found = {}
    for _ in range(10):
        found = helper("outline", words)
        if found.get("controls"):
            break
        time.sleep(2)
    controls = found.get("controls") or []
    sample = ", ".join(f"{c['role']}:{c['name'][:20]}" for c in controls[:8])
    hit = any(want.lower() in (c.get("name") or "").lower() for c in controls)
    say(check, hit, (found.get("why") or f"{len(controls)} controls; {sample}")[:300])


if __name__ == "__main__":
    step = sys.argv[1] if len(sys.argv) > 1 else "qt"  # qt (the order form and the early one), gtk or writer
    if step in TOOLKITS:
        look(*TOOLKITS[step])
        sys.exit(0)
    sys.exit(main())
