---
id: K-0940
kind: lesson
title: A JSON null argument is a detail left out; folders MIA writes come from core.data_root
status: confirmed
by: claude
created: 2026-12-30T06:14:45+00:00
concerns: core/tool_args.py, core/backup_manager.py, core/music_manager.py, core/inbox_manager.py, core/textbook_manager.py
from: commit:4a67741
---
The certification checks (docs/qa, C03-T02 and C13-T05) found two things. A tool argument sent as JSON null reached handlers that wrapped it in str(), saving a note titled None and an alarm 'for None'; core/tool_args.is_placeholder now treats None as a placeholder, which is safe because no handler checks whether a key is present, only .get(). And four paths were built from the code's folder (music_library, inbox, textbooks, restore_pending.zip) plus backup_manager's own config.json path, so with MIA_HOME set they landed beside the code and a backup left config.json out and refused to restore. They now come from core.data_root (home_dir, HOME, CONFIG_DIR), which is the code's folder when MIA_HOME isn't set, so nothing moves on an install without it. tests/test_home_folders.py checks both ways in a fresh process, because data_root reads MIA_HOME once at import.
