---
id: K-0562
kind: implementation
title: Portable drive: the PC's own disks open only on his approval card
status: confirmed
by: claude
created: 2026-12-09T17:09:09+00:00
concerns: os/files/mia-system-helper, core/system_helper.py, core/computer_files.py, core/assistant_computer_files_actions.py
from: commit:080a299, dec:DEC-0308
---
On MIA OS's portable drive the PC's internal disks are not his, so the desktop can't mount them (polkit rule) and MIA reaches one only via the system.open_pc_disk card, then the helper's OpenPCDisk (polkit pc-disk, auth_self). The helper re-decides from lsblk JSON (pc_disk): her own drive is detected as 'anything on this disk is mounted outside /run/mia-pc', checked BEFORE removable/USB because her drive is USB too (the first test caught that order). ntfs mounts with ntfs3 and uid/gid of the D-Bus caller; always nosuid,nodev,noexec; ro unless write was approved. ClosePCDisk needs no password (pc-disk-close allow_active yes). On Windows list_pc_disks says every drive is already his.
