---
id: K-0931
kind: lesson
title: Pig rows need a guinea-pig guard
status: confirmed
by: claude
created: 2026-12-16T08:56:20+00:00
concerns: core/animal_facts.py
from: commit:3d5cb2596d7dbd47c5e510460473f33bcce40c40
---
Sweep 109: twelve pig answers existed but matched only 'how do I...' questions; each was widened with the plain statement. Every new or widened pig pattern carries a lookahead that skips 'guinea', since 'the guinea pig is shaking' or 'has mites' would otherwise get livestock advice.
