---
id: K-0528
kind: lesson
title: Words that name an animal also name people: 'kid' is a child unless a goat word is said
status: confirmed
by: claude
created: 2026-12-02T17:03:54+00:00
concerns: core/animal_care.py, core/animal_facts.py
from: commit:27afb67d, commit:3b017180
---
The animal care round (core/animal_care.py, 2026-12-02) first listed bare 'kid/kids' as a goat, so 'my kid won't get up' got a goat's first aid and 'a normal temperature for a kid' a goat's 101.5 to 103.5 F, which would read a child's fever as normal. Fixed with a guard (_CHILD / _GOAT_WORD): a 'kid' counts as a goat only with a goat word in the same words (goat, doe, buck, kidding, bottle kid). The same care applies to any word shared by people and animals ('does' the verb, 'birds' wild or pet), and to young animals whose care differs from the grown one's (a calf's milk bloat is a vet now, never the cow's oil drench; a lamb takes lamb replacer). Test the human phrasings as negatives whenever an animal route is widened.
