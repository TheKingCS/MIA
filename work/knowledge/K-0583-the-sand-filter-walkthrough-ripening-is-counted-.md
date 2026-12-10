---
id: K-0583
kind: implementation
title: The sand filter walkthrough: ripening is counted in days
status: confirmed
by: claude
created: 2026-12-10T07:19:38+00:00
concerns: core/salvage_filter_path.py, core/water_filter.py
from: commit:ab591834, dec:DEC-0310
---
core/salvage_filter_path.py follows salvage_wind_path's shape. PathBook.attempt takes passed from the caller, so a counted check's passes_at (14 days for ripened, matching water_filter.RIPEN_DAYS) is judged by whoever records it, not by attempt. A test ties the lessons' 'about 6 gallons an hour' and 'under 2' to water_filter.gallons_an_hour so the two can't drift apart.
