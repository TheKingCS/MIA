---
id: K-0553
kind: lesson
title: A simulated device answers after it changes state
status: confirmed
by: claude
created: 2026-12-08T11:19:23+00:00
concerns: core/bambu_sim.py, tests/test_printer.py
from: commit:4c75c52, dec:DEC-0304
---
core/bambu_sim.py used to answer a command (success) and then send the changed report. bambu.Link.send returns on the answer, so on a slow machine (the MIA OS VM) a test read the old state: test_printer saw 'printing' after a stop. The simulator now changes state, sends the report, and only then answers, as a caller that waits on the answer expects. Write any new device simulator the same way.
