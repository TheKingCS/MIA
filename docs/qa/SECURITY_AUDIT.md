# Security Audit

*Baseline, 2026-12-21, commit `ed09178`. This repository is public, so this file lists what was checked and the
findings' ids and severity only. How to exploit a finding is never written here; details go in Zac's private
report.*

## Findings

| ID | Severity | Area | Status |
|---|---|---|---|
| S-1 (D-002) | High | Repository contents | Open; the fix waits on Zac |

## Checked in this baseline

- **Tracked files:** searched for credentials and personal data. One finding (S-1). `config/config.json` and
  `data/*` are ignored; only seed files under `data/` are tracked.
- **Upload file names:** `core/music_manager.save_upload` keeps only the file name and a safe character set, so a
  name can't climb out of the library folder.
- **Existing security tests that pass on Windows CI:** tests/test_no_secrets_in_logs.py, test_secrets_manager.py,
  test_greenhouse_secret.py, the server's sign-in and child-account tests.

## Not yet tested (benchmark C13)

Authentication bypass on every route (C13-T01), path traversal across all 19 upload routes (C13-T02), instructions
inside documents and pages triggering writes (C13-T03), backup encryption and restore (C13-T05), cross-profile
isolation through the API (C13-T06). These run in an isolated copy, never against Zac's real data.

## Notes

- Personal details in the public repo: the commit history carries the author's email (Q-0005 b), and
  `config/config.json.backup` holds a profile name. Low risk; Zac's call whether to clean.
