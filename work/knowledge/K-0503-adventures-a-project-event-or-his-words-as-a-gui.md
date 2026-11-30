---
id: K-0503
kind: implementation
title: Adventures: a project, event or his words as a guild quest
status: confirmed
by: claude
created: 2026-11-30T23:23:21+00:00
concerns: core/adventures.py, core/mission_manager.py
from: commit:8fa5f6e4
---
core/adventures.py turns a project (its open tasks as project_task objectives that tick themselves), a one-off event today, or his words ('today I'm building a bench') into a mission named for its guild and his rank. Steps come from the project's tasks, else a furniture plan (core/wood_plans) or trade job (core/trades), every step for an Apprentice, one per phase for a Journeyman or Master. What went wrong first: the Fable review found the voice route caught ordinary sentences ('I'm making dinner today'), one-word names matched inside other nouns ('bench grinder', 'windows on the truck'), repair verbs took build-from-scratch steps, a project name inside his words matched ('a bench for the chicken coop'), and deleting every task earned the mission. Fixed by: only BUILDS verbs take plan/job steps; a one-word name only as the whole thing; in passing his words must be in the project's name; Unnamed lets the turn answer; a deleted task counts only beside a really done one. A task done publishes task.completed so the mission is said ready.
