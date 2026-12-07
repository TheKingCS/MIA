---
id: K-0544
kind: debugging
title: Never write his files through atomic_write_text
status: confirmed
by: claude
created: 2026-12-07T16:16:04+00:00
concerns: core/computer_files.py, core/atomic_write.py
from: dec:DEC-0305, file:core/computer_files.py, file:core/atomic_write.py
---
core/atomic_write.atomic_write_text seals (encrypts) a file whose NAME matches one of MIA's stores (at_rest.SEALED) and keeps a .prev copy on a big shrink. Writing his own Documents/journal.json through it would have scrambled it. computer_files._plain_write writes his files exactly (temp beside, os.replace) and calls undo_log.before_write/after_write itself. Also: read his text with open(..., newline="") or an edit silently turns CRLF into LF (the test caught it); append uses the file's own line ending.
