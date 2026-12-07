---
id: K-0543
kind: implementation
title: Her hands on his files: rules in computer_files, undo through undo_log
status: confirmed
by: claude
created: 2026-12-07T16:16:04+00:00
concerns: core/computer_files.py, core/assistant_computer_files_actions.py, core/undo_log.py
from: dec:DEC-0305, file:core/computer_files.py, file:core/assistant_computer_files_actions.py
---
DEC-0305 H1. core/computer_files.py holds where she may reach (his home and plugged-in drives; never hidden names, AppData, MIA's own HOME/CODE_ROOT, or secret-looking files; paths resolved before the check so a link can't escape) and the doing. Every change is undone exactly by core/undo_log: before_write keeps each file's bytes or that it didn't exist (moves keep both ends), and made_dir (new) records folders a change made, removed on undo while empty. What can't be undone exactly (the Trash, a folder move, a file of 50 MB or more) goes on an approval card (computer.trash, computer.move_folder). Tools are a separate domain (computer_files) from her own My Files tools so the two don't compete. Places come from XDG user-dirs on MIA OS and Explorer's User Shell Folders on Windows (his Desktop is in OneDrive). locate() finds a named file once beneath the place he said, never guessing among several. Live with qwen2.5:14b: 6/6 right tool, and a five-step Desktop job fully undone.
