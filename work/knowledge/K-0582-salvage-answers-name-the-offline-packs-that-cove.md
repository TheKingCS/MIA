---
id: K-0582
kind: implementation
title: Salvage answers name the offline packs that cover each build
status: confirmed
by: claude
created: 2026-12-10T06:57:56+00:00
concerns: core/improvise.py, core/web_power.py
from: commit:3b20c6e4, dec:DEC-0310
---
improvise.READ_MORE maps each build to a search topic and the offline_library pack keys that cover it; read_more() names only the packs installed (offline_library.installed) and says nothing when none are, so MIA never points at a book he doesn't have. _with_more() appends it to every rig_* handler and web_power.salvage. Mind subject-verb agreement: one pack 'covers', several 'cover'.
