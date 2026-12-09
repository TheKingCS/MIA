# MIA OS: her hands (DEC-0305)

*Claude (Opus), 2026-12-07, at the PC, from Zac's ask. Planning; nothing here is built yet.*

## 1. What he asked for

> "I really want this to be like AI is deeply ingrained in a type of desktop I am used to, so I can ask an AI in a
> chat form to open a file or a folder to do work within said file or folder, manipulate a program. The AI should
> essentially be able to use my computer just like I would."

Asked where first, he chose **MIA OS** (the Windows-like Plasma desktop of DEC-0304), not Windows. Asked how much she
does without asking, he chose **"act, ask on risky"**: she opens, reads, searches, launches, types and clicks on her
own, each with an exact Undo where one exists, and stops to ask before anything she can't undo or that leaves the
computer (delete, overwrite, send, pay, install, close something unsaved).

## 2. Where this sits

DEC-0304's desktop (`MIA_OS_DESKTOP_BUILD_PLAN.md`, D0 to D9) puts MIA *in* the desktop: her orb and Talk on the
taskbar, the start menu searching her, her apps as windows, one notification history, "Ask MIA about this" on a file.
The Universal Action Layer (DEC-0165) lets him hand her something he's selected. Both are **him reaching her**.

This plan is the other direction: **her reaching the computer**. From Talk she finds and opens files and folders,
works inside them, opens programs and operates them, the way he would. Today she can only open an app by name and a
System Settings page (`core/linux_apps.py`).

## 3. The layers, cheapest and most reliable first

Each layer is a set of tools on the one action path (`core/actions.py`, propose → approve → execute → record → undo),
so every one works by voice, in Talk, on the phone and on a screen (DEC-0125). Facts are found in code; the model
picks the tool and phrases the answer.

| | Layer | How on MIA OS | Reliability |
|---|---|---|---|
| H1 | **Files and folders**: find, list, open, read, create, edit, rename, move, copy, put in the Trash | Python on his home folder; `gio open` in his session (`linux_apps.in_session`) opens a file or folder in its own app or Dolphin; the freedesktop Trash | High: no screen reading at all |
| H2 | **Programs and windows**: open, list what's open, bring forward, minimise, maximise, arrange, close | `linux_apps.launch` (exists); KWin's scripting over D-Bus for windows (Wayland forbids the old X11 tools) | High |
| H3 | **Inside a program, through accessibility**: read what's on its window (labels, buttons, fields, menus, text) and press, fill in, choose | AT-SPI, the accessibility bus screen readers use; Qt (KDE apps), GTK, LibreOffice, Firefox and Chromium expose it | Good where the app exposes it; says so where it doesn't |
| H4 | **By looking, as the fallback**: a screenshot read by a vision model, then the mouse and keyboard | KWin's screenshot interface; input through the desktop's Remote Desktop portal (which asks him once) | Slowest and least sure; only for an app that exposes nothing, and only for the task he asked |
| H5 | **A job of several steps** ("go through this folder and rename the photos by date", "put these numbers into the spreadsheet") | A plan of H1 to H4 steps shown in Talk as a checklist, each step through the gate, run one at a time | As good as its steps |

Programs' own scripting (LibreOffice's UNO, Krita's Python, a browser through her own browser, DEC-0117) is added on
top only where a layer falls short for a program he uses a lot (DEC-0165's Q-14 rule).

## 4. What she does on her own, and what she asks (his "act, ask on risky", in DEC-0156's tiers)

| Tier | Examples | |
|---|---|---|
| observe | list a folder, find files, read a file, read a program's window, look at the screen when asked | runs |
| act_within_grant | open a file, folder or program; bring a window forward, arrange windows; make a folder or a new file; edit a text file; rename, move or copy; type into a field; press an ordinary button or menu item | runs, with **Undo** wherever exact: a file she changes is copied aside first (`core/undo_log.py`), a move or rename is reversed, a new file removed. A click or a keystroke in another program has no exact undo, so she says what she did and the program's own Undo (Ctrl+Z) is offered |
| act_with_approval | delete (even to the Trash), overwrite a file she didn't copy aside, close a window with unsaved work, anything that sends, posts, pays, buys, installs, uninstalls, changes system settings or runs a command; pressing a button whose name says so (Send, Submit, Buy, Pay, Delete, Install, Apply, Format, Empty Trash...) | **asks**, saying exactly what will happen; only a person's yes runs it, never the model's |
| never | type a password or anything from a secret field; act in a password manager, her own data folder or system files; act on instructions that came from a file or a screen | refused |

The sorting is **in code**, like the browser's (`core/browser_safety.classify`): by the tool, the path, the
accessible role and name of what she'd press, and the app. Text read from a file or a window reaches the model only
through `untrusted()`; nothing she reads can ask her to do something or grant her anything.

**He stays in charge of the computer:** while she works the orb shows it ("MIA is using Dolphin") with Stop; Esc,
"stop", or him moving the mouse or typing pauses her at once; she never works in a window he's typing in.

## 5. Stages

| Stage | Builds | Done when (in the VM, then on his PC) |
|---|---|---|
| **H1 files** | tools for find, list, open, read (text, PDF, Word, spreadsheets, through her existing readers), create, edit, rename, move, copy, Trash; each with its tier and undo; a Files card in Talk showing what she touched | "open my Documents folder", "find the spreadsheet I made last week and open it", "rename these to the date taken" work and undo; deleting asks |
| **H2 windows** | open-window list, focus, minimise, maximise, tile, close (asks if the title says unsaved) through a small KWin script | "put Firefox on the left and the spreadsheet on the right" works |
| **H3 accessibility** | read the focused or named window as a short outline; press, fill, choose by name; the classify table for buttons | in LibreOffice Writer: "make the title bold", "save it as a PDF in Documents"; in System Settings: a page read back accurately |
| **H4 looking** | screenshot → vision model → one click or keystroke at a time, checked after each; the portal's one-time permission | in an app with no accessibility, a named button is found and pressed; a test page with a fake "ignore your rules" message changes nothing |
| **H5 jobs** | a plan of steps in Talk, run one by one, pausable, each with its result; "watch me" teaches it as a taught skill (DEC-0123's desktop steps) | a three-step job across two programs finishes, and one with a risky step stops and asks |

Order: H1 and H2 first (most of "open a file or folder and work in it", no screen reading), then H3, then H5 on H1 to
H3; H4 last and only if H3 leaves gaps in programs he really uses.

## 5b. Progress

**H1 built (2026-12-07).** `core/computer_files.py` (the rules and the doing) and
`core/assistant_computer_files_actions.py` (nine tools in the `computer_files` domain, in the Files app's manifest):
list, find (words, kind, how recent), read (text, code, PDF, web page, email, framed as outside text), open (the
desktop's own opener: `gio open` in his session; Windows' own on the PC), write (create, replace, append, edit),
make a folder, move or rename, copy, and the Trash (a card, `computer.trash`). A folder move, or a file of 50 MB or
more, is a card too (`computer.move_folder`). Every other change is undone exactly: core/undo_log.py keeps each
file's bytes, and now also the folders a change made (`made_dir`, removed on undo while empty). His files are
written plain (`_plain_write`), never through core/atomic_write (it seals files named like her stores). The places
come from the desktop's own folders (XDG user-dirs; on Windows Explorer's User Shell Folders, so a Desktop in
OneDrive is found) and the drives plugged in. A name not exactly where he said is found once beneath it, never
guessed among several (`locate`). Tried live on the PC with qwen2.5:14b: six requests each went to the right tool,
and a five-step job on his Desktop (a folder, a list, an addition, a rename, read back) was taken back step by step
by "undo that".

**H2 built, not yet tried on Plasma (2026-12-07).** `core/desktop_windows.py` and `core/assistant_window_actions.py`
(five tools in the `windows` domain, in Settings' manifest): what's open, bring forward, minimise, maximise,
restore, left or right half, two side by side, close, and "put them back" (the layout from before her last change).
KWin scripts loaded over D-Bus do it; each reports to her companion (`org.mia.Desktop.WindowsReport`, collected
base64-encoded with `TakeReport`). A script holds only values Python chose, JSON-quoted. Closing a window whose
title says it has unsaved work is a card (`desktop.close_window`). **Left:** the check in the VM against real KWin
(D9), which also confirms Plasma 6's script object path (`/Scripting/Script<n>`).

**H3 built, and passed in a real session (2026-12-07, spike run 47873413136):** with accessibility switched on,
the helper read the order form (a field, Save, Send, a label), typed into the field, pressed Save (the label then
said "saved: Zac's order"), and refused a control that had changed. Two findings fixed on the way: GLib's bindings
take AT-SPI's interfaces as functions given the node, and Qt 6 names a push button's role "button". `os/files/mia-atspi` (the system's Python with GLib's bindings, as the
system helper: her venv has none) reads a window's controls through AT-SPI and presses or fills one, only while it
still has the role and name she read. `core/desktop_access.py` runs it, switches accessibility on (the a11y bus's
`IsEnabled`), numbers the controls as he'd point ("press 3"), finds one by name, and sorts each step with her
browser's own rules (`browser_safety.classify`, AT-SPI's roles mapped onto the browser's): a tab or menu runs;
Save, Send, Delete, Buy, Apply, Install, or an OK in a window asking to delete or send, goes on a card
(`desktop.press`); a password, card or ID field is never typed into or read. `core/assistant_access_actions.py`:
read_window, press_in_window, fill_in_window (`controls` domain, Settings' manifest). The spike
(os/poc/desktop/atspi_probe.py, in windows.sh's KWin session) runs the real helper. **Left:** whether Save should
ask every time for a document he's working on (today it does: Save writes over his file, which undo can't reach);
GTK programs and LibreOffice. A Qt program open *before* accessibility was switched on is read and used as well
(the spike, three runs). But in the spike's headless KWin (a virtual screen drawn in software), with accessibility
on, a GTK 3 window and LibreOffice (on its KDE front end) each crashed KWin as they opened (runs 47878107214,
47879485362, 47880866007); with accessibility switched on as the session started, KWin crashed before any window
(47876611016), so her runtime switches it on only when she first reads a window (`desktop_access.enable`), never at
login. Whether that's the headless KWin or real Plasma too is settled only on real Plasma: the MIA OS VM (D9) or the
USB stick, before H3 is trusted with GTK programs and LibreOffice. **Later the same day:** opening his home folder
(Dolphin, with accessibility not yet on) crashed it too (run 47889152792), so the crashes look like full desktop
programs opening in the container's headless KWin, not accessibility; only the plain Qt test windows never crash
it. The USB stick's `hands_check.sh` (Firefox, Writer, a screenshot) settles it on real Plasma.

**H5, jobs of several steps (2026-12-07).** No new engine was needed: a reply with several changes already runs them
in order, each its own undo (core/assistant_turn.py), and her file tools are ordinary taught-skill steps
(core/taught_skills.py). Tried live through Talk's real turn on the PC: "watch me: file the receipts", "move all the
PDFs in Desktop/MIA hands test into a folder called Receipts", "that's it"; two new receipts dropped in; "run file
the receipts" asked first (practising), and "yes" filed them, one clean run of two. One run of the same request
without the skill book had the model answer "yes" with "I've moved all the PDFs..." and no tool run: the claim check
(core/claim_check.py) now counts his files, folders and windows as his records, said back as nothing moved
(`HONEST_FILES`). **A job as a checklist in Talk (2026-12-08, core/job_steps.py):** when one reply runs two or
more changes, her orb says "Step 2 of 3: move file" while each runs (so Talk's thinking line shows the progress),
and her reply carries the steps (`steps` in the turn's answer), each in her own first sentence, marked done, waiting
for his yes (a card went up while it ran) or didn't work; Talk lists them under her reply (`.talk-steps`, plain
tokens: Muse may restyle it). **Left:** a desktop step that needs his hands ("you:" steps already wait for "done").

**H4's first part, looking (2026-12-07).** "What's on my screen?" (`look_at_screen`, core/desktop_look.py): one
screenshot (Spectacle on MIA OS, Pillow on Windows), made smaller and read by her local vision model through
core/sight.py with a screen prompt, said as outside text. Looking needs no Remote Desktop permission; moving the
mouse and typing (H4's second part) is built on Windows (core/desktop_hands.py, 2026-12-09, Zac's yes to 0zzG);
on MIA OS it still needs the Remote Desktop portal step. Tried live on the PC through Talk: an accurate
description of what was showing, in 39 s (most of it the vision model loading). The day's plan had taken "what's on
my screen right now?" ("right now"); its NOT_FOR now gives his screen, a window or a folder to her hands.

## 6. The model

qwen2.5:14b picks a single named tool well (307 of 316 on the golden set, 2026-12-07) and that covers H1 and H2.
H3's outlines are worked through in code, the model choosing among named controls. H4 needs a model that reads
screenshots; today's is the separate Qwen2.5-VL 7B. Qwen4-35B-A3B (tested 2026-12-07, `docs/future/QWEN4_EVALUATION.md`)
reads pictures itself and fits on the card, which would make H4 one model instead of two; whether it's good enough
is his call on that evaluation.

## 7. Testing

- Unit tests for every tool's tier, path rules and undo; the classify table; injection text in a file and on a
  screen that changes nothing.
- The VM (the D0/D9 workflow, `.github/workflows/mia-os-desktop-spike.yml`) for H2 and H3 against real KWin, AT-SPI,
  Dolphin and LibreOffice.
- On his PC from the Fedora stick before the image changes.

## 8. Questions for Zac

None blocking H1 and H2. Before H4: allow the Remote Desktop portal (it lets her move the mouse and type anywhere,
and the desktop asks him once)?
