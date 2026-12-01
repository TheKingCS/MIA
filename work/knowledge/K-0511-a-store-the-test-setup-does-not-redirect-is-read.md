---
id: K-0511
kind: lesson
title: A store the test setup does not redirect is read with the test key: it sets his sealed file aside an
status: confirmed
by: claude
created: 2026-12-01T18:03:59+00:00
concerns: tests/conftest.py, core/notification_manager.py, core/mission_manager.py, core/at_rest.py
from: commit:58993a41
---
Found 2026-12-01: tests/conftest.py seals with a fixed test key (bytes(range(32)), key id 4c6ebf79), but core/notification_manager and core/mission_manager still pointed at the real data/. A test that builds the runtime read his real notifications.json and missions.json, could not open them (sealed with his key ab00361c), copied them aside as .unreadable-<time> (at_rest never loses a file), and the notifications store saved a fresh file sealed with the TEST key; his running MIA then could not open that and reset it again, each time leaving a Data file recovered notice. His missions were intact (rewritten by his running app); the notifications files held only those notices. Both stores now go to the session temp dir in conftest. Signs of it: data/*.unreadable-* files, or a sealed file whose key id is 4c6ebf79 in the real data/ (head -c 30 shows the id). Reading such a file through open_text from a CLI makes another .unreadable copy: read the envelope with at_rest.unseal instead.
