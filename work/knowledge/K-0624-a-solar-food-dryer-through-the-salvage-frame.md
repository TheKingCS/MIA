---
id: K-0624
kind: implementation
title: A solar food dryer through the salvage frame
status: confirmed
by: claude
created: 2026-12-10T22:22:22+00:00
concerns: core/solar_dryer.py, core/salvage_parts.py, core/improvise.py, core/web_power.py, core/junk_pile.py
from: commit:5331de8b
---
core/solar_dryer.py follows core/rocket_stove.py's shape: sums in pure functions (water_out from USDA water shares, fruit dried to 20% and vegetables to 8%; tray_sqft at 1.5 lb a sq ft; sunny_days at 1,000 BTU a pound of water over a quarter of 1,400 BTU a sq ft of clear-day sun), STOPS said first by what applies, each part's role from Part.extras['dryer']. A new build touches: the module, salvage_parts extras and parts, improvise (READ_MORE and the registration), assistant_turn (_OWN_TOOLS route and the gate tuple and map in _own_tool_for), apps/power/manifest.json (tool and observe tier), web_power (SALVAGE_BUILDS, _SALVAGE_LEAD and the answer map), junk_pile.BUILDS, and tests/test_web_power.py's list of build ids. Unlike the rocket stove, a bare 'how do I build a solar dryer' is answered here, since nothing else covers it.
