---
id: K-0712
kind: lesson
title: Check-then-stat races a background download
status: confirmed
by: claude
created: 2026-12-12T09:50:12+00:00
concerns: core/local_model.py
from: commit:0bcdd738
---
LocalModels.status() did part.exists() then part.stat(); the download thread renames .part to .gguf when done, so on Windows (run 48958251232) the stat raised FileNotFoundError and test_download_carries_on_after_a_break failed. Read a file another thread may move in one try/except, not exists() then read.
