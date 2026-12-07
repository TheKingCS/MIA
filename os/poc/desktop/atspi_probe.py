"""
os.poc.desktop.atspi_probe
============================

The spike for her hands inside a program (DEC-0305 H3, docs/mia_os/MIA_OS_HANDS_PLAN.md), run with the system's
Python (GLib's bindings, as her system helper) inside the KWin session os/poc/desktop/windows.sh starts, after
accessibility is switched on (org.a11y.Status IsEnabled). With a test window open ("Order form — probe": a name
field, a Save button that writes "saved" into a label, a Send button), it checks what the plan assumes:

- AT-SPI's library loads (gi.repository.Atspi) and sees the Qt window by its title;
- the window reads as an outline: roles, names, states, actions;
- a text field can be filled (EditableText), a button pressed (Action "Press"), and the result read back.

Prints one "H3 <check>: yes|no (...)" line each; never raises.
"""

import sys
import time


def say(check, ok, detail=""):
    """One finding line."""
    print(f"H3 {check}: {'yes' if ok else 'no'}" + (f" ({detail})" if detail else ""), flush=True)


def walk(node, depth=0, out=None):
    """Every node under `node` with its depth (bounded)."""
    out = [] if out is None else out
    if node is None or depth > 25 or len(out) > 400:
        return out
    out.append((depth, node))
    try:
        count = node.get_child_count()
    except Exception:  # noqa: BLE001 - a node that went away
        return out
    for i in range(count):
        try:
            walk(node.get_child_at_index(i), depth + 1, out)
        except Exception:  # noqa: BLE001
            pass
    return out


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
    nodes = walk(frame)
    outline = []
    for depth, node in nodes:
        try:
            role, name = node.get_role_name(), node.get_name()
        except Exception:  # noqa: BLE001
            continue
        if name or role in ("push button", "text", "entry"):
            outline.append(f"{'  ' * depth}{role}: {name!r}")
    print("\n".join("  " + line for line in outline[:30]), flush=True)
    say("outline", any("push button" in line for line in outline), f"{len(outline)} named nodes")

    def find(role, name):
        """The first node with that role and name."""
        return next((n for _, n in nodes if n.get_role_name() == role and (name is None or n.get_name() == name)),
                    None)

    field = next((n for _, n in nodes if n.get_role_name() in ("text", "entry")), None)
    if field is not None:
        try:
            editable = field.get_editable_text_iface()
            editable.set_text_contents("Zac's order")
            time.sleep(0.5)
            text = field.get_text_iface()
            value = text.get_text(0, text.get_character_count())
            say("fill-field", value == "Zac's order", repr(value))
        except Exception as problem:  # noqa: BLE001
            say("fill-field", False, str(problem))
    else:
        say("fill-field", False, "no text field found")
    save = find("push button", "Save")
    if save is not None:
        try:
            action = save.get_action_iface()
            names = [action.get_action_name(i) for i in range(action.get_n_actions())]
            action.do_action(0)
            time.sleep(1)
            label = next((n for _, n in walk(frame) if n.get_role_name() == "label" and "saved" in (n.get_name() or "")),
                         None)
            say("press-button", label is not None, f"actions={names}")
        except Exception as problem:  # noqa: BLE001
            say("press-button", False, str(problem))
    else:
        say("press-button", False, "no Save button found")
    send = find("push button", "Send")
    say("send-button-seen", send is not None, "a commit-like button is visible to classify (never pressed here)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
