---
id: K-0765
kind: lesson
title: A home safety sweep: SAFETY first in house_fixes; the floor left wide
status: confirmed
by: claude
created: 2026-12-13T05:01:14+00:00
concerns: core/house_fixes.py, core/lesson_answer.py, core/assistant_turn.py
from: commit:7161f335
---
Home safety sent 22 of 40 questions to the model, and three got wrong answers: a fire escape plan got the bushcraft fire-making lesson (fixed in lesson_answer NOT_ASKS), where to put security cameras got the camera tool saying there are none (a route to house_fix wins), and a space heater on an extension cord got a tool cord gauge (now: never). SAFETY in house_fixes runs before the exclusion and never names one country emergency number. The emergency floor still answers carbon monoxide detector placement, preventing a chimney fire and checking for a gas leak with get out and call: its own doc says a false alarm is the accepted miss, so it was left wide.
