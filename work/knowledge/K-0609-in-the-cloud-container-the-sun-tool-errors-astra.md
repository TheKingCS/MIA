---
id: K-0609
kind: test-procedure
title: In the cloud container the sun tool errors: astral is missing
status: confirmed
by: claude
created: 2026-12-10T16:43:02+00:00
concerns: core/assistant_turn.py, tools/turn_probe.py
from: commit:9e864795
---
tools/turn_probe answered "when does it get dark today" with her tool-failure message because this container has no astral package (requirements.txt has it; the PC and Windows CI install it; tests/test_sunset.py fails here for the same reason). Check sun answers by route in cloud sweeps and leave the reply to the Windows run or the PC.
