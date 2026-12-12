---
id: K-0745
kind: lesson
title: Check new trigger phrases against every sweep question
status: confirmed
by: claude
created: 2026-12-12T21:32:18+00:00
concerns: core/assistant_goods_actions.py, core/assistant_actions.py
from: commit:53a93fb3
---
Running all 2,538 sweep questions through AssistantActionRegistry.direct_lookup found 45 that a lookup would take if their route missed. get_deadlines had permit and license as triggers, so any rules question about a license reached his deadlines; now only due, expiring or renewing ones do. A one-word trigger that names a topic, not a request, takes questions it was never for.
