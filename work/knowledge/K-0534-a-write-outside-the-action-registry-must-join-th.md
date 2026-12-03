---
id: K-0534
kind: lesson
title: A write outside the action registry must join the undo log itself
status: confirmed
by: claude
created: 2026-12-03T08:50:21+00:00
concerns: core/assistant_turn.py, core/undo_log.py, core/assistant_actions.py
from: commit:53c2b63e
---
Every assistant tool run through assistant_actions.execute is recorded (core/undo_log.recording, context.undo.add), so "undo that" puts it back. Code that runs an action kind directly with core.actions.run_as_tool (here, a project marked Complete from "I finished the garage rewire") skips that, though its reply promised undo: a fresh review found "undo that" said there was nothing to undo, and the skill XP the completion paid stayed. Fix: wrap the run in undo_log.recording and context.undo.add as the registry does, or go through a registered tool. Check with a real UndoLog on throwaway data: the change, then "undo that", then the record. The same review found the project matched by a partial name ("the garage" for Garage Rewire) because project_named was called without whole=True, though the comment above it said whole: a write that pays must match the whole name.
