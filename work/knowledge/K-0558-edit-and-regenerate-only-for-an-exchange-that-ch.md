---
id: K-0558
kind: decision
title: Edit and Regenerate only for an exchange that changed nothing
status: confirmed
by: claude
created: 2026-12-09T15:20:59+00:00
concerns: core/chat_redo.py, server/app.py, web/assistant.js
from: commit:5d5c323, dec:DEC-0306
---
ChatGPT-style Edit (his last message) and Regenerate (her last answer) rerun a turn. A turn can change his records, leave a card, draft an email or run a job, and running it again would do that twice, so respond() snapshots before and after each turn (core/chat_redo.snapshot: newest undo entries, waiting cards, newest draft) and marks the exchange redoable only when nothing moved, it wasn't a fixed reply (the safety floor among them) or a journal session, and the model answered. app.state.redoable holds (conversation id, message count) so only the latest exchange qualifies; POST /api/talk/redo rewinds his last message and everything after it, then calls respond() again. Unknown after a restart, so not offered for chats opened from the list. Background follow-ups from the replaced turn (memories) aren't taken back.
