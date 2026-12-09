# MIA OS on a drive you carry (DEC-0308)

*Claude (Opus), 2026-12-09, from the cloud while Zac waits for the new USB drive. A plan: nothing in it is built yet.*

## 1. What he asked for

Zac, 2026-12-09: "I want all of my work and info that is used in MIA OS saved and stored on the same USB she is
booted from so that I could take it to any PC and boot with all my info like I am on the same device on any device
with none of my info or MIAs getting saved to the host device unless its an embedded MIA project of mine."

In November he'd already said of the first stick: "it will be for the linux fedora thing and then eventually will
house the whole program/OS we build" (WAITING_ON 0m).

So **the drive is the computer.** MIA OS is installed on it (a real install, updated and rolled back like the one
planned for his PC's SSD, not a live stick that forgets), and any PC it's plugged into lends its screen, keyboard,
processor and graphics card. Everything of his and hers lives on the drive: his files, her stores, her models, his
settings, Wi-Fi passwords, the logs. The PC it's plugged into keeps nothing. The one exception is a device that is
one of his own MIA projects (an ESP32 for the greenhouse, a Pi's SD card, a homestead controller): MIA may write to
that, as she does today, when he asks.

## 2. What changes from today's plan

Today's plan installs MIA OS on his PC's own SSD (MV-01) and ties two locks to that PC's security chip (the TPM).
Both locks have to move to the drive itself, or MIA's data won't open anywhere else.

| | Today's plan (one PC) | On the drive he carries |
|---|---|---|
| Opening the drive at start | the TPM plus his PIN (DEC-0277) | **a passphrase** typed at each start, plus the printed recovery key; no TPM, because every PC's chip is different |
| MIA's own data key (core/at_rest.py) | wrapped by systemd's credential, sealed by the TPM where there is one (core/key_unlock.py) | **sealed by the drive's own key** (`systemd-creds --with-key=host`: a key file on the encrypted drive), so it opens on any PC once the drive is open; never the TPM |
| Starting up | the PC's firmware gets a boot entry | **no boot entry written to the PC**: installed with `bootc install --generic-image` (the drive's own EFI partition, the removable-media path `EFI/BOOT/BOOTX64.EFI`), chosen from the PC's boot menu (F12 and the like); Secure Boot through Fedora's signed shim, so most PCs start it as they are |
| The PC's own drives | his to use | **never mounted by themselves** (a polkit rule refuses the desktop's automount of the PC's internal disks); swap stays in memory (zram) and never on them, no hibernation. **Read or written only when he asks and approves** (Zac, 2026-12-09): her file tools mount a PC disk only through an approval card (`act_with_approval`), and each write to it is a card too; nothing of hers (logs, caches, models) ever goes there |
| Devices of his projects | written to as now | the same, but only a device he has marked as his (by its serial number) and only through MIA's tools with his OK |
| Graphics and models | one known card (his 7900 XTX) | **found at each start**: her models sized to the card she finds (AMD and Intel work as they are; an NVIDIA card needs a driver Fedora doesn't ship, so she'd run smaller models on the processor there until that's decided) |

Everything else (the desktop, her apps, updates staged at night and applied at the next start, rollbacks, greenboot's
checks) works as built, because the drive is simply where the system is installed.

## 3. What it needs from the drive

- **A USB SSD, not a thumb stick.** Her models are 9 to 20 GB each and load from the drive at start; her stores write
  all day. A USB 3.2 Gen 2 (10 Gb/s) SSD with its own controller (Samsung T7 or T9, Crucial X9 or X10, SanDisk
  Extreme) loads them in seconds and lasts years; a thumb stick would be slow and wear out. 1 TB holds MIA OS, her
  models and years of his data, with room.
- **A 10 Gb/s port on the PC** (USB-C or a blue/red USB-A); a slower port works, just slower to start.
- **Shut down before unplugging.** Pulled out while running, the last seconds of writing can be lost (Btrfs keeps
  the rest whole); she'll say so on the screen if it happens.

## 4. Lost or broken drive

The drive is encrypted, so a lost one shows nothing without the passphrase. But it is the only copy of his life, so
**at home it backs itself up** (the backup plan's snapshot, sent to his PC's internal drive or a second drive at home,
encrypted): the only time anything is written off the drive, and only to a place he named as his backup. A new
drive is made from the newest backup (`MIA_OS_RESTORE_AND_DISASTER_RECOVERY.md`'s steps, with the recovery key).

## 5. How it's built and checked (cloud first, as D9 was)

1. **Install to a removable drive**: the image installed with `--generic-image` onto a virtual USB disk in the MIA
   OS VM test, LUKS2 with a passphrase (no TPM enrolment), the data key's credential made with the host key.
2. **Two different PCs**: the same virtual drive started on two virtual machines with different firmware, a different
   virtual TPM and a different "internal" disk each. Checks: it starts on both; the passphrase opens it; her sealed
   stores open on both (the data key isn't tied to either PC); the internal disk is never mounted and no boot entry
   was added to either PC's firmware (`efibootmgr` before and after); swap never on it.
3. **His project devices**: a virtual USB device marked as his can be written to through her tool, an unmarked one
   can't.
4. **Then his hardware**: the real drive on his PC, then on a second PC.

Code it touches: `os/Containerfile` (the polkit rule, zram, no hibernation), `os/files/mia-disk-enrol` (a passphrase
mode for the drive), `core/key_unlock.py` (`--with-key=host` on the drive), `core/computer_files.py` (refuse the PC's
own disks, allow his marked devices), a first-start check that sizes her models to the card found, and the VM workflow.

### Built so far (2026-12-09, in the cloud; not yet run)

- `core/key_unlock.py`: on the drive (the image's mark, `/usr/share/mia/portable`) her unlock secret is sealed with
  `--with-key=host`, never a TPM; made at her first start (`ExecStartPre` in `os/files/mia-runtime.service`).
- `os/files/mia-disk-enrol portable`: recovery key shown once and typed back, his passphrase enrolled and checked,
  then the install's passphrase and any TPM enrolment removed. One run, no restart.
- `os/files/50-mia-host-disks.rules`: the desktop can't mount or unlock the PC's own disks; `mia-no-hibernate.conf`.
- `.github/workflows/mia-os-portable.yml`: the drive on PC A and PC B (step 2 above), every result a
  "PORTABLE ...: yes|NO" line. Its first run also shows whether shim's fallback (`fbx64.efi`) writes a boot entry
  into a PC's firmware; if it does, the drive's EFI partition needs it taken out.
- The PC's own disks: `list_pc_disks`, `open_pc_disk` (only his card, `system.open_pc_disk`, for reading or for
  writing, then his password) and `close_pc_disk`; the system helper's `OpenPCDisk`/`ClosePCDisk` decide from lsblk
  themselves (never her drive, a removable one or a BitLocker one), mount under /run/mia-pc read-only unless writing
  was approved, never running programs from it. A Windows disk left hibernated by Fast Startup is refused with that
  reason. Writing is one approval until he closes it, not a card per file.
- `core/model_fit.py`: at her start on the drive she reads the card (AMD's memory from Linux; Intel and NVIDIA
  without its driver run her on the processor) and steps down from his choice to what fits: 14b at 32k, 14b at 16k,
  7b, then 3b on the processor. For that start only; his setting is never changed. The drive should carry qwen2.5:7b
  and 3b beside 14b, so a step down has its model.
- Still to build: his marked project devices.

## 6. Questions for Zac (only he decides)

**His answers, 2026-12-09:** (1) a USB SSD; (3) the passphrase at every start, on every PC; (4) a PC's own disks
read or written only when he asks and approves each. (2) he leaned to the drive only but wondered whether her model
depends on the PC: it does use the PC's graphics card wherever the drive is plugged in, but its files load from the
drive (a few seconds once per start from a USB SSD), so installing on the PC's SSD wouldn't make her faster or
smarter there. Planned as the drive only unless he says otherwise. (5) and (6) keep their recommendations until he
says.


1. **Which drive is coming?** (Its make and size: a USB SSD as in §3, or a stick? A stick works for trying it, not
   for living on.)
2. **Does MIA OS still go on his PC's own SSD too (MV-01)?** Recommended: no, the drive is her one home; his PC's SSD
   keeps Windows (and becomes the at-home backup place). Or both, kept in sync.
3. **The passphrase at every start**, on every PC, including his own? (Recommended: yes. Optional later: on his own
   PC, the TPM opens it without typing, and only there.)
4. **The PC's own disks**: never touched at all (recommended), or readable, never written, when he asks for a file
   from one?
5. **Which devices count as "an embedded MIA project of mine"?** Recommended: any device he marks once, by voice or
   in Settings ("this ESP32 is mine"), kept by its serial number on the drive.
6. **A PC with an NVIDIA card**: smaller models on the processor there (works today), or add NVIDIA's driver to the
   image (bigger image, a separate signing step for Secure Boot)?

## 7. Fit with the other plans

- DEC-0015 (where MIA runs): his new computer stays the main place she runs, but as the PC the drive is usually
  plugged into, not where she's installed.
- DEC-0277 (TPM and PIN): for the drive, replaced by the passphrase (question 3); the recovery key stays.
- The phone and glasses reach her wherever the drive is plugged in, the same way they reach the home computer now
  (core/home_link.py), once that PC is on the network.
- D9 (the desktop's acceptance) is unchanged; the drive install becomes its last step on his hardware.
