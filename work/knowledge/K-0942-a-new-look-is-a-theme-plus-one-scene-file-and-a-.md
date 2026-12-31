---
id: K-0942
kind: lesson
title: A new look is a theme plus one scene file, and a copied theme must carry every field
status: confirmed
by: claude
created: 2026-12-30T06:21:54+00:00
concerns: core/themes.py, core/theme_actions.py, web/scene.js, web/day.js, core/day_line.py
from: dec:DEC-0318
---
The Valley look (DEC-0318) is data in core/themes.py plus web/scene.js, so every page got it at once and every other theme still works. What went wrong: build_theme and export rebuilt a theme field by field, so a person's own copy of Valley silently lost its scene; any new Theme field has to be added in clean_theme, as_data, build_theme and export. A shared class name (.empty) also drew a dashed box round the water glass: name a page's own states for that page.
