---
id: K-0551
kind: implementation
title: Chats like ChatGPT's, with projects as folders (DEC-0306)
status: confirmed
by: claude
created: 2026-12-08T05:28:08+00:00
concerns: core/conversation_manager.py, core/web_conversations.py, core/assistant_chat_project_actions.py, server/app.py, web/assistant.js
from: commit:bb83ba6, dec:DEC-0306
---
Projects are ChatProject records in chat_projects.json beside the conversations (ConversationManager._projects_file, a real attribute so undo_log finds the store and calls _load). A conversation carries project_id. web_conversations.history gives the projects, date groups (when_group) and search (matches); actions conversation.rename/move and chat_project.create/update/delete (named chat_project.* because project.* already belongs to core/record_actions.py, and ACTION_TYPES is one global dict). project_note adds the project's name and instructions to the system message. Server: fresh_project starts the next chat in a project; opened keeps an opened old chat continued past the 6 h idle split; pick_up no longer bumps updated_at (opening a chat used to move it to Today). Test pitfalls: a test helper's parameter named name clashed with the tool's own name argument; the undo test needs change_history.DATA_DIR monkeypatched. Demo mode filters conversations by project client-side in web/mia.js.
