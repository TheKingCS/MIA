---
id: K-0569
kind: implementation
title: Salvage builds S1: rigging water from salvaged parts
status: confirmed
by: claude
created: 2026-12-10T03:39:07+00:00
concerns: core/improvise.py, core/salvage_parts.py, core/water_sums.py, core/assistant_turn.py
from: commit:707e1793, dec:DEC-0310
---
core/salvage_parts.py holds each part with numbers (suction_ft, head_ft, gpm, rpm, volts, watts) and its needs/never_for/dangers/prep tuples (a bare string there iterates as letters: keep the trailing comma). core/improvise.py reads the job from his words, each number by the words right beside it (a lookahead on the next words and a lookbehind on the last ones; 'water at 40 ft' beats 'well is 80 feet deep'), and judges each pump at its operating point (bisect where a straight-line pump curve meets static head plus Hazen-Williams friction on the pipe's schedule 40 inside diameter: nominal sizes undercount friction by half). Safety stops (STOPS) are chosen in code and said first. Routes rig_water and salvage_part are anchored at the question's end (test_route_anchors) and gated: rig_water only with rigging words (RIGGING) and never a running cost or a fault (NOT_RIGGING; the 103rd sweep's 'how much power does my well pump use'), salvage_part only with a part's noun (raw-pattern sweeps check 'scrap wood' and '3d printer').
