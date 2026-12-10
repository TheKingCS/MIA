---
id: K-0568
kind: lesson
title: systemd-creds --user ignores --with-key=host and binds to the TPM
status: confirmed
by: claude
created: 2026-12-10T03:10:12+00:00
concerns: core/key_unlock.py, tools/data_key.py, .github/workflows/mia-os-portable.yml
from: commit:6f0b9659, dec:DEC-0308
---
On Fedora's systemd, a user-scoped credential (systemd-creds --user encrypt, done through the io.systemd.Credentials varlink service) was bound to PC A's TPM although --with-key=host was passed: on PC B (another TPM) decrypt exited 1, so MIA's data key was locked and a file sealed on A wouldn't open. at_rest did the right thing (stopped, said locked, made no new key). Fix: on the portable drive (key_unlock.portable()) the unlock secret is a mode-600 file, ~/.config/mia/data-key.secret, inside the LUKS volume the drive's passphrase opens; find() reads it first, then the credential file, so an older secret still opens. Found by the two-PC workflow (mia-os-portable.yml), run 48432583962.
