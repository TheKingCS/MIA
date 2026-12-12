---
id: K-0683
kind: lesson
title: A house row never reaches an outdoor spigot
status: confirmed
by: claude
created: 2026-12-12T00:01:37+00:00
concerns: core/house_fixes.py, core/water_system.py
from: commit:4486bed6
---
Plumbing sweep: house_fixes excludes spigot and outdoor faucet in _NOT_HOUSE (they are core/water_system), so a new spigot row there was dead code; widened water_system's leaking-faucet row to running instead. Also: a replace-a-faucet row took "replace a faucet cartridge" (repair sweep test) until a lookahead excluded cartridges, washers, aerators and O-rings; and "replace a toilet flapper" stays routed to shop_rule (building sweep test).
