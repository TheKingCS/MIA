---
id: K-0600
kind: implementation
title: Rainwater to drink: a staged walkthrough beside the Off-grid course
status: confirmed
by: claude
created: 2026-12-10T12:59:31+00:00
concerns: core/salvage_rain_path.py, core/paths.py
from: commit:4d5f778d
---
core/salvage_rain_path.py takes roof water past the garden to drinking: roof materials, a first-flush diverter sized by first_flush_gallons (1 gal per 100 sq ft, never under 2; 4-inch pipe holds about 0.65 gal a foot), a food-grade opaque screened tank never entered, and a coliform test. find_program scores programs by how many of their words appear and keeps the first on a tie, so the drinking walkthrough carries plain "rainwater" too: a drinking question scores 2 and wins, while "teach me about rainwater" ties and stays with Off-grid (registered first). "safe to drink" alone was tried and dropped: it took creek-water questions.
