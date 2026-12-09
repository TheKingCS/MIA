---
id: K-0559
kind: decision
title: Chat names come from her model after the reply, cleaned in code
status: confirmed
by: claude
created: 2026-12-09T15:24:36+00:00
concerns: core/chat_titles.py, server/app.py, web/assistant.js
from: commit:fa85953, dec:DEC-0306
---
A new chat first gets phone_title(his first words) at once; respond() then queues name_chat as a background task when chat_titles.wanted() (still that first name, one message of his, not private). The model gets both messages as text to name, not to follow, with a 30 s wait; clean() keeps one line of at most 7 words and 48 letters, without a label, quotes, markdown or a full stop, else the first name stays. apply() runs under the turn lock and only while the title is still the first name (he may have renamed it), saves, and the server publishes conversation.updated on the main thread (the event bus isn't thread-safe, so not ConversationManager.set_title from the task). The web chat page re-reads its list on MIA.onChange (debounced 1 s).
