---
id: K-0627
kind: lesson
title: A new course's start words must not repeat another's
status: confirmed
by: claude
created: 2026-12-11T00:08:35+00:00
concerns: core/salvage_cellar_path.py, core/preserving_path.py, tests/test_hobby_programs.py
from: commit:cfa08711
---
tests/test_hobby_programs.py fails when two programs share a start word; the root cellar walkthrough's 'root cellar' was already Food preservation's (core/preserving_path.py). Run tests/test_hobby_programs.py with any new paths.Program, and check with Counter over every PROGRAMS' words. find_program takes the first program whose word is in the text, so a longer word ('build a root cellar') only wins when the shorter one isn't also present in the other program's list. Separately: tests that set TODAY = date.today() at import fail when a CI run crosses midnight UTC (tests/test_upkeep_missions.py, tests/test_web_more.py's people page); rerun rather than chase them.
