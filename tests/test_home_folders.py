"""
tests.test_home_folders
=========================
D-010 and D-013 (docs/qa/DEFECT_REGISTER.md): with MIA_HOME set, the music library, the inbox's folder, the
textbooks, the pending restore and the config file a backup carries are all in the person's MIA folder, never the
code's, and a backup of a MIA that never saved a setting still restores. Each module is imported in a fresh Python
process with MIA_HOME pointing at a temporary folder, because core/data_root.py reads it once, at import.
"""

import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

PROBE = """
import json
from core import backup_manager, inbox_manager, music_manager, textbook_manager
print(json.dumps({
    "music": str(music_manager._DEFAULT_ROOT), "inbox": str(inbox_manager._DEFAULT_FOLDER),
    "textbooks": str(textbook_manager._DEFAULT_ROOT), "pending": str(backup_manager.PENDING_RESTORE),
    "config": str(backup_manager._CONFIG_FILE),
}))
"""


def _where(home):
    """Where each folder would be, read in a fresh process with MIA_HOME set to `home` (unset when None)."""
    env = dict(os.environ, QT_QPA_PLATFORM="offscreen")
    env.pop("MIA_HOME", None)
    if home is not None:
        env["MIA_HOME"] = str(home)
    out = subprocess.run([sys.executable, "-c", PROBE], cwd=ROOT, env=env, capture_output=True, text=True, timeout=120)
    assert out.returncode == 0, out.stderr[-2000:]
    return {k: Path(v) for k, v in json.loads(out.stdout.strip().splitlines()[-1]).items()}


def test_with_mia_home_set_every_folder_mia_writes_is_inside_it(tmp_path):
    home = tmp_path / "mia-home"
    where = _where(home)
    for name, path in where.items():
        assert home.resolve() in path.resolve().parents, f"{name} is at {path}, outside MIA_HOME"


def test_with_no_mia_home_the_folders_stay_beside_the_code_as_before():
    where = _where(None)
    assert where["music"] == ROOT / "music_library" and where["inbox"] == ROOT / "inbox"
    assert where["textbooks"] == ROOT / "textbooks" and where["config"] == ROOT / "config" / "config.json"
    assert where["pending"] == ROOT / "restore_pending.zip"


def test_a_backup_of_a_mia_that_never_saved_a_setting_still_restores(tmp_path):
    home = tmp_path / "fresh"
    probe = """
from pathlib import Path
from core import backup_manager
from core.data_root import DATA_DIR
Path(DATA_DIR).mkdir(parents=True, exist_ok=True)
(Path(DATA_DIR) / "marker.txt").write_text("kept", encoding="utf-8")
archive = Path(DATA_DIR).parent / "backup.miab"
assert backup_manager.create_backup(archive, passphrase="pw").passed
(Path(DATA_DIR) / "marker.txt").unlink()
result = backup_manager.restore_backup(archive, passphrase="pw")
print("RESTORED", result.passed, (Path(DATA_DIR) / "marker.txt").exists(), result.errors)
"""
    env = dict(os.environ, QT_QPA_PLATFORM="offscreen", MIA_HOME=str(home))
    out = subprocess.run([sys.executable, "-c", probe], cwd=ROOT, env=env, capture_output=True, text=True, timeout=120)
    assert "RESTORED True True []" in out.stdout, out.stdout[-1500:] + out.stderr[-1500:]
