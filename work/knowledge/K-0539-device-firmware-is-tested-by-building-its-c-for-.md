---
id: K-0539
kind: test-procedure
title: Device firmware is tested by building its C for the PC
status: confirmed
by: claude
created: 2026-12-04T08:53:55+00:00
concerns: devices/pocket/firmware/host/link_sim.c, tests/test_pocket_client_sim.py, devices/pocket/firmware/src/link.c
from: dec:DEC-0299
---
MIA Pocket (DEC-0299): the 3DS link code (net.c, json.c, store.c, link.c) has no libctru call outside socInit/socExit and osGetTime, so firmware/host gives a stand-in <3ds.h> and a driver (link_sim.c) and tests/test_pocket_client_sim.py builds them with gcc and runs them against the real server over a socket. It proves pairing, status, chat, a restart from the saved key and erasure on 410 before any emulator. Keep device code that talks to MIA free of platform calls beyond a thin edge so it stays testable this way. What went wrong: MSYS2 gcc mangled a -D define holding quotes passed from Python on Windows (gcc saw no input files); a plain -DMIA_HOST_BUILD switch inside the C file avoids quoting. MinGW gcc lacks poll(); use MSYS2 gcc (POSIX) on Windows.
