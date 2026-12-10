---
id: K-0580
kind: implementation
title: Salvage builds on the Power screen: one answer for voice and screen
status: confirmed
by: claude
created: 2026-12-10T06:17:16+00:00
concerns: core/web_power.py, web/power.js, server/app.py
from: commit:5489c748, dec:DEC-0310, dec:DEC-0125
---
core/web_power.salvage(context, build, words) prefixes what he typed with a lead sentence per build (_SALVAGE_LEAD: 'could I build a windmill with ...') so the voice tools' own gates (RIGGING, BUILDING, HEAT) accept a bare parts list, and passes improvise.land_records where the tool takes them; /api/power/salvage serves it under turn_lock, nothing kept. power_page adds 'salvage' (builds with examples, land_options.say). The demo reads docs/schema/power.example.json, so the example gained 'salvage' too. To screenshot a demo page, serve a folder holding web/ and schema/ side by side (mia.js fetches ../schema/<name>.example.json).
