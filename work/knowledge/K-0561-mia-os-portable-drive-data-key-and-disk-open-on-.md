---
id: K-0561
kind: implementation
title: MIA OS portable drive: data key and disk open on any PC
status: confirmed
by: claude
created: 2026-12-09T17:03:35+00:00
concerns: core/key_unlock.py, os/files/mia-disk-enrol, os/Containerfile, .github/workflows/mia-os-portable.yml
from: commit:1e3341e, dec:DEC-0308
---
On the portable drive (DEC-0308) the unlock secret is made with systemd-creds --with-key=host when the image's mark /usr/share/mia/portable is there (core/key_unlock.portable), because a TPM-bound secret would lock her files on every other PC. The runtime service makes it at first start (ExecStartPre protect, '-' so she still starts). mia-disk-enrol portable: recovery key shown and typed back, passphrase enrolled and checked, then the install's slot removed by its slot number (not --wipe-slot=password, which would also remove the new one). A polkit rule refuses udisks2's -system mount/unlock actions (the PC's own disks); removable devices untouched. Open: shim's fallback may write a boot entry into the PC's firmware; .github/workflows/mia-os-portable.yml measures it.
