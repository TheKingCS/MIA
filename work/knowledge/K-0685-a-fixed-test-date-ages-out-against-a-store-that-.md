---
id: K-0685
kind: lesson
title: A fixed test date ages out against a store that prunes by the real clock
status: confirmed
by: claude
created: 2026-12-12T00:19:50+00:00
concerns: core/skill_manager.py, tests/test_context_assembler.py, tests/test_discovery_manager.py
from: commit:8dfaf4f8
---
SkillManager._save_xp_log drops events older than 90 days by datetime.now(); tests dating an XP burst from a fixed 2026-09-14 passed until 2026-12-12, then failed (test_context_assembler growing skills, test_discovery_manager momentum). A test whose data goes through a store that prunes by the real date must date that data from date.today().
