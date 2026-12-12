---
id: K-0543
kind: lesson
title: Tests that build the whole of MIA reached his real data, backups and photos
status: confirmed
by: claude
created: 2026-12-12T13:39:55+00:00
concerns: tests/conftest.py, core/backup_manager.py, core/web_backups.py, tests/test_data_root.py
from: commit:586cf546, dec:DEC-0305
---
What happened: a full test pass looked clean apart from 7 failures, but the run had written into his real files. Tests that build the whole of MIA (the runtime, the server, the core context, tools/export_state) each re-pointed a hand-kept list of stores; stores added later (craft recipes, obligations, materials) opened his real sealed files, which the test key can't open, so core/at_rest copied them aside as .unreadable- files (84 in one run). The daily checks' nightly backup wrote mia_auto_<date>.zip into his real ~/MIA Backups for weeks (only seed files and test photos), which took a real nightly's name and drove its rotation; a subprocess test with MIA_HOME set did it too, since backups go to the user's home whatever MIA_HOME says. Test photos (816) landed in trip_photos/. Separately his real nightly backups failed: Edge, his everyday browser, holds its profile files locked, and one locked file failed the whole backup.
How it was fixed: one shared move, tests/conftest.move_home, re-points data/ and the folders beside it in every loaded core and server module, seeding only git-tracked data/ files; the folders beside data/ and backup_manager's paths are redirected for the session; a subprocess that runs MIA gets its own USERPROFILE/HOME. Backups leave browser profiles out and skip-and-name a locked file; a restore keeps the live profiles (DEC-0305).
Lessons: a green suite isn't a clean run, so read the guard's message at the end ("Tests wrote into the real data/"). Find the writing test with a teardown hook that diffs the folder after each test. A new store needs no fixture edit now, but a test running MIA in a subprocess bypasses conftest: give it its own home and user folder. Check a backup's contents, not just that one exists.
