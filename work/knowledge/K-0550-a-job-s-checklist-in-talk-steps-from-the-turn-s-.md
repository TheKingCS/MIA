---
id: K-0550
kind: implementation
title: A job's checklist in Talk: steps from the turn's own changes
status: confirmed
by: claude
created: 2026-12-08T03:23:14+00:00
concerns: core/job_steps.py, core/assistant_turn.py, web/shell.js
from: commit:549d310
---
No job engine: assistant_turn already runs a reply's changes in order, so core/job_steps.py marks each one. Status is worked out in code: failed by the registry's own failure sentences, waiting when the person's pending cards grew while the step ran (ActionCenter.pending before and after), else done. The words are her confirmation's first sentence (the undo hint dropped), so the list never says something different from her reply. Live progress reuses orb_state.doing, which every orb and Talk's thinking line already show. One change gives no checklist.
