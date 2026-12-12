# MIA OS status

*Updated 2026-11-18 by Claude (Opus), after Prompt 17.*

**Phase:** planning.

**2026-12-07: the desktop (DEC-0304).** MIA OS becomes a normal Windows-style desktop (KDE Plasma in the Aquatic
look, MIA's orb on the taskbar, her search in the start menu, her apps as real windows) with full-screen MIA a mode of
it; DEC-0227 amended. The mockup: https://claude.ai/artifact/MzBQM21UzP6WPy8UhSgueH. The plan: D0 to D9 in
`MIA_OS_DESKTOP_BUILD_PLAN.md` (task T-0070). Zac answered its four questions. D0 is done (2026-12-07, in the
base image on GitHub): every extension point is there, and MIA's D-Bus service works from PySide6. The QML
widget's own D-Bus call is to be proven in a live session at D2, where it has a fallback. The login screen is
plasma-login-manager. Next: D1, the look.
The SSD is needed only for the install (MV-01), not for any of D0 to D8.

**Where we are:**
- Prompt 01 is done and reviewed.
- Prompt 02 (the feature ecosystem) is done.
- Prompt 03 (the application framework) is done: `MIA_OS_APPLICATION_FRAMEWORK.md` and sixteen supporting documents.
- Prompt 03 reviewed (DEC-0175 to 0177 approved). Prompt 22 (the runtime-owned app ecosystem) is planned in
  `MIA_OS_APPLICATION_REGISTRY.md`; DEC-0178 approved, and M1 is built: every app has a manifest in `apps/<id>/`,
  and a test checks they claim everything in the code exactly once. M2 is built: she answers questions about her
  apps by voice and on the Apps page. M3 is built: the app list is read from the manifests. M4 is built (DEC-0156 approved): every tool and action has a tier, the
  grant check is on, and her grants are listed and taken back in one place.
- **Prompt 04 (requirements and system philosophy) is done** (Opus, 2026-11-15): `MIA_OS_SYSTEM_REQUIREMENTS.md`
  and fifteen supporting documents; 194 requirements, traced and tested; DEC-0179 to DEC-0182 proposed.
- Prompt 04 reviewed by Zac (DEC-0179 to DEC-0182 approved) and by Fable.
- **Prompt 23's architectural review is done** (Fable, 2026-11-16): `MIA_OS_UNIVERSAL_INTELLIGENCE_REVIEW.md`,
  DEC-0188 proposed; Opus's independent review is next.
- **Prompt 05 (the core operating system architecture) is done** (Fable, 2026-11-16):
  `MIA_OS_CORE_ARCHITECTURE.md` and fourteen supporting documents; DEC-0189 to DEC-0195 proposed; six proofs of
  concept described, none run. Nothing was installed, built or migrated.
- Prompt 05 reviewed by Zac (Q-47 to Q-51 answered); PoC 2, 4 and 6 passed, PoC 1 waits on a USB stick.
- **Prompt 06 (hardware and platform) is done** (Opus, 2026-11-17): `MIA_OS_HARDWARE_AND_PLATFORM_STRATEGY.md` and
  twenty supporting documents; the PC's hardware read from the machine; DEC-0201 to 0205 proposed; REQ-HW-007 to
  031 added.
- Prompt 06 reviewed by Zac (Q-63 to Q-67 answered; DEC-0202 approved).
- **Prompt 07 (intelligence infrastructure) is done** (Opus, 2026-11-17): `MIA_OS_INTELLIGENCE_ARCHITECTURE.md` and
  twenty supporting documents; DEC-0206 to 0212 proposed; REQ-INT-001 to 036 added.
- Prompt 07 reviewed by Zac (Q-68 to Q-72 yes; DEC-0206 to 0212 approved; knowing who's talking not planned).
- **Prompt 08 (autonomy, agents and execution) is done** (Opus, 2026-11-17): `MIA_OS_AUTONOMY_ARCHITECTURE.md` and
  twenty-three supporting documents; DEC-0213 to 0219 proposed; REQ-AGT-001 to 034 added.
- Prompt 08 reviewed by Zac (DEC-0215 amended: Approve Once or Approve From Now On on every card; DEC-0217 approved;
  no quiet hours).
- Approve From Now On built on every card (DEC-0215).
- **Prompt 09 (self-awareness, inspection and self-development) is done** (Opus, 2026-11-17):
  `MIA_OS_SELF_AWARENESS_ARCHITECTURE.md` and twenty-one supporting documents; DEC-0220 to 0226 proposed;
  REQ-SLF-001 to 021 added.
- Prompt 09 reviewed by Zac (Q-76 to Q-78 yes; DEC-0222 and DEC-0225 approved).
- Built: her own changes on Claude's pass with a daily summary and Undo, her self-repair, the protected list shown
  (DEC-0222, DEC-0225).
- **Prompt 10 (the desktop and primary interface) is done** (Opus, 2026-11-17): `MIA_OS_DESKTOP_ARCHITECTURE.md`
  and twenty-four supporting documents; DEC-0227 to 0233 proposed; REQ-DSK-001 to 032 added.
- Prompt 10 reviewed by Zac: Q-79 to Q-81 yes; she adapts when a monitor is turned off (REQ-DSK-033); the household
  display is for him and his wife (Q-82, REQ-DSK-034). DEC-0227, 0228 (amended), 0231 approved.
- **Prompt 11 (visual identity, themes and spatial interfaces) is done** (Opus, 2026-11-17):
  `MIA_OS_VISUAL_IDENTITY.md` and twenty-four supporting documents; DEC-0234 to 0240 proposed; REQ-VIS-001 to 026.
- Prompt 11 reviewed by Zac (2026-11-18): Q-83 to Q-85 yes; Zeta Astralis first on an old Android or the Pi 5.
- **Prompt 12 (one MIA across many devices) is done** (Opus, 2026-11-18): `MIA_OS_DISTRIBUTED_ARCHITECTURE.md` and
  twenty-five supporting documents; DEC-0241 to 0247 proposed; REQ-DST-001 to 033 added.
- Prompt 12 reviewed by Zac (2026-11-18): the Pi 5 first the household display on the TV; Tailscale only away;
  the laptop (he has it) a full engine; a lost phone erases itself on reconnecting.
- **Prompt 13 (security, privacy and permissions) is done** (Opus, 2026-11-18): `MIA_OS_SECURITY_ARCHITECTURE.md` and
  twenty-nine supporting documents; DEC-0248 to 0254 proposed; REQ-SEC-011 to 039 added; specifics in `audit/`.
- Prompt 13 reviewed by Zac (2026-11-18): sensitive data never to a cloud model; two-step offered, not required; a
  lockdown phrase; add-ons only from MIA's repository, and everything local once she's built out.
- **Prompt 14 (boot, updates, recovery and reliability) is done** (Opus, 2026-11-18):
  `MIA_OS_BOOT_AND_STARTUP_ARCHITECTURE.md` and twenty-five supporting documents; DEC-0255 to 0261 proposed;
  REQ-REL-015 to 037 added.
- Prompt 14 reviewed by Zac (2026-11-18): as recommended (night updates, an external drive and the laptop for the
  second backup, a UPS when convenient, a monthly drill).
- **Prompt 15 (development, builds and releases) is done** (Opus, 2026-11-18): `MIA_OS_DEVELOPMENT_INFRASTRUCTURE.md`
  and twenty-five supporting documents; DEC-0262 to 0268 proposed; REQ-DEV-010 to 030 added.
- Prompt 15 reviewed by Zac (2026-11-18): yes to all (public for now; her merges pushed; a monthly release).
- **Prompt 16 (implementation phases, migration and the roadmap) is done** (Opus, 2026-11-18):
  `MIA_OS_IMPLEMENTATION_MASTER_ROADMAP.md` and twenty-one supporting documents; DEC-0269 to 0274 proposed;
  REQ-IMP-001 to 006 added.
- Prompt 16 reviewed by Zac (2026-11-18): yes, with R1 doing every PC piece first, then the display, then the laptop.
- **Prompt 17 (the final blueprint and independent review) is done** (Opus, 2026-11-18, reviewed by Codex):
  `MIA_OS_FINAL_MASTER_IMPLEMENTATION_BLUEPRINT.md` and sixteen more; DEC-0275 to 0279 proposed; REQ-IMP-007 to
  013. Ready for the foundation work in a VM, not for the install.
- Prompt 17 reviewed by Zac (2026-11-18): yes to all; the 53 proposed decisions approved (Q-110).
- **FW-01 accepted, FW-02 built** (2026-11-18). **Prompt 21 done** (Opus, reviewed by Fable and Codex): DEC-0280 to
  0286 proposed; REQ-LS-001 to 012; LS-01 to LS-10.
- Prompt 21 reviewed by Zac (2026-11-18): yes to all; DEC-0280 to 0286 approved. LS-02 built (his memories, life notes, the history and links say how they're known).
- **Next:** FW-03 (MIA's session in the VM); to build: the Theme Studio from a picture,
  interface sounds, a Light theme.
- Prompts 18–20 (World Intelligence, Procurement, the Living System) are approved and being built; Prompt 21 waits for 17.

**Changes outside the planning documents, on Zac's say-so:**
- The Companion app was retired (DEC-0160).
- The phone app's signing key now comes from the repository's secrets when they're set (DEC-0160).
- Smart Closet is being built (DEC-0162).

**Last verified test result:** the Linux run on 2026-11-15 (see `MIA_OS_TESTING_AND_QUALITY_AUDIT.md`).

**Waiting on Zac:**
- Q-47 to Q-51 (Prompt 05's review), above all Q-49: the proofs of concept, one of which needs him at the PC
  with a USB stick; then the go for Prompt 06;
- Q-43 to Q-46 (prompt 23's review);
- add the two signing secrets (steps in the hub);
- Q-08 and Q-09 in `MIA_OS_OPEN_QUESTIONS.md`.
