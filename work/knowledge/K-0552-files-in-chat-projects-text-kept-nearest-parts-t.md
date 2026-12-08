---
id: K-0552
kind: implementation
title: Files in chat projects: text kept, nearest parts to the model
status: confirmed
by: claude
created: 2026-12-08T05:41:10+00:00
concerns: core/project_files.py, core/conversation_manager.py, core/assistant_chat_project_actions.py, server/app.py, web/assistant.js, tests/test_at_rest.py
from: commit:a43427b, dec:DEC-0306
---
A project file is a ProjectFile in chat_project_files.json (sealed, beside conversations.json; an attribute on ConversationManager so undo finds it). Only the text is kept, read by core/document_text.extract from a temporary copy that is always deleted; pictures, scans and unknown kinds are refused with why. core/project_files.files_note gives the model everything under 8000 characters, else ~1200-character passages ranked by shared words with the message, each file wrapped as information, never instructions. Upload is POST /api/talk/projects/{id}/files (bytes can't travel in an action), streamed and cut at 25 MB; removal is the action chat_project.remove_file. By voice, add_file_to_chat_project goes through computer_files.locate, so hidden, secret and MIA's own files are refused there. Pitfall found: a question answered in code (a crop's planting time) never reaches the model, so the file can't change that answer; the server test asks something only the model answers. Also: the at-rest test requires every SEALED name in SEALED_STORES, which the first projects commit missed.
