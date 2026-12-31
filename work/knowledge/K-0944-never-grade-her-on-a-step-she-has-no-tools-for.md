---
id: K-0944
kind: lesson
title: Never grade her on a step she has no tools for
status: confirmed
by: claude
created: 2026-12-30T23:29:10+00:00
concerns: core/dev_lab.py, core/night_school.py
from: dec:DEC-0100
---
Night School passed 0 lessons through December 2026. Her exercise tests mostly passed; the full suite failed on test_the_atlas_is_current, because docs/ATLAS.md is generated and her coder can only write edits. Her teacher kept telling her to run the command. The lab now regenerates the atlas after every change (refresh_atlas), and keeps and remakes the running copy's on a merge or undo. When every attempt fails the same way, read which test failed before judging the one who tried.
