"""
core.tech_help
================

Computer and phone help, in code (DEC-0314 part 1, Zac 2026-12-16: "Sure" to MIA answering computer and phone help
herself; a kitchen sweep, 2026-12-11, had found all 40 of a computer-and-phone probe going to the model). What it does:
gives the usual first steps for everyday troubles and how-tos on a Windows computer and an Android phone (the devices
MIA runs on, DEC-0015), with an iPhone's where it differs: a slow or frozen computer, Wi-Fi and the internet,
Bluetooth, a printer, sound, storage, backups, screenshots, updates, viruses and scam pop-ups, passwords and
two-step sign-in, a lost phone, charging and battery, moving files, uninstalling.

How: `tech_help(context, words)` checks `RULES` in order (each a pattern needing both its subject and the trouble or
the task) and returns the first answer, else None, so a question it has no row for goes to her model as before. Never
for a pasted message (core/scam_check.py answers those) or a vehicle's or an appliance's own trouble. Steps name the
menus as Windows 11 and Android name them; a phone maker may word a menu differently, and the answers say so where
it matters. Nothing here changes a device: they're steps for the person to take.
"""

from __future__ import annotations

import re
from typing import Optional

_PC = r"(?:computer|pc|laptop|desktop|windows|notebook)"
_PHONE = r"(?:phone|android|cell|cellphone|mobile|iphone|smartphone)"
_DEVICE = rf"(?:{_PC}|{_PHONE}|tablet|ipad|chromebook)"
_NOT_TECH = re.compile(r"\b(?:truck|car|tractor|mower|engine|fridge|refrigerator|freezer|oven|stove|dishwasher|"
                       r"washer|dryer|furnace|chainsaw|generator|is this a scam|i got this (?:text|email))\b", re.I)

SCAM_POPUP = ("A pop-up saying your computer is infected and to call a number is a scam: Microsoft and Apple never "
              "put a phone number in a warning. Don't call it and don't let anyone connect to your computer. Close the "
              "browser: if it won't close, press Ctrl+Shift+Esc, pick the browser in Task Manager and choose End task. "
              "When you open it again, don't restore the old tabs. Then run a scan in Windows Security (Virus & threat "
              "protection, Quick scan). If you already called or let someone in, unplug from the internet, change "
              "your passwords from another device and call your bank.")

FROZEN_PROGRAM = ("For one program: press Ctrl+Shift+Esc for Task Manager, click the program and choose End task. If "
                  "the whole computer is stuck, give it a minute, then try Ctrl+Alt+Delete and restart from the power "
                  "button in the corner. Only if nothing answers, hold the power button for 10 seconds; anything "
                  "unsaved is lost. If it keeps happening, check Windows Update and that the disk isn't nearly full.")

RULES = (
    # scam pop-ups first: "my computer says it has a virus, call this number"
    (rf"(?=.*\b(?:pop ?-?up|warning|message|screen|says?)\b)(?=.*\b(?:virus|infected|hacked|microsoft support|"
     rf"tech support|call (?:this|the|a) (?:number|phone))\b)", SCAM_POPUP),
    # screenshots: the phone's first when a phone is named
    (rf"(?=.*\bscreen ?shot)(?=.*\b{_PHONE}\b)",
     "On most Android phones: press Power and Volume Down together for a second (or swipe down and tap Screenshot). "
     "On an iPhone: the side button and Volume Up together. It's saved in Photos, Screenshots."),
    (rf"\b(?:take|do|make|get|capture)\b.*\bscreen ?shot|\bscreen ?shot\b.*\b(?:how|take)|\bprint ?screen\b",
     "On Windows: Windows key + Shift + S lets you drag around what you want (it's copied, and a click on the "
     "notice saves it). Windows key + PrtScn saves the whole screen to Pictures, Screenshots. On an Android phone: "
     "press Power and Volume Down together for a second. On an iPhone: the side button and Volume Up together."),
    # a frozen program or computer (FROZEN_PROGRAM: also core/calm_checks' answer for "Excel is not responding")
    (rf"(?=.*\b(?:frozen|freezes?|freezing|froze|stuck|hung|not responding|won'?t respond(?:ing)?|locked up|"
     rf"unresponsive)\b)(?=.*\b(?:{_PC}|program|app|screen|browser|mouse|word|excel|game)\b)(?!.*\b{_PHONE}\b)",
     FROZEN_PROGRAM),
    (rf"(?=.*\b(?:frozen|freezes?|freezing|froze|stuck|not responding|unresponsive|won'?t (?:turn off|respond))\b)"
     rf"(?=.*\b{_PHONE}\b)",
     "Force a restart: on most Android phones hold Power and Volume Down together for 10 to 20 seconds until it "
     "restarts (some Samsungs want Power and Volume Down held a little longer). On an iPhone: press Volume Up, then "
     "Volume Down, then hold the side button until the logo. If one app keeps freezing, update it, or clear its cache "
     "in Settings, Apps."),
    # a slow computer or phone
    (rf"(?=.*\b(?:slow|sluggish|laggy|lagging|takes forever|so long to (?:start|boot|load))\b)(?=.*\b{_PC}\b)"
     rf"(?!.*\b(?:internet|wi-?fi|wifi|connection|download)\b)",
     "First restart it (a real restart, not just closing the lid). Then: press Ctrl+Shift+Esc and look at what's using "
     "the CPU, memory or disk; on Startup apps, turn off what you don't need at sign-in; free space in Settings, "
     "System, Storage, Cleanup recommendations (keep 15 percent or more free); run Windows Update; and run a Quick "
     "scan in Windows Security. An older computer with a spinning hard drive speeds up most from a solid-state drive."),
    (rf"(?=.*\b(?:slow|sluggish|laggy|lagging)\b)(?=.*\b{_PHONE}\b)(?!.*\b(?:internet|wi-?fi|wifi|data|charg)\w*)",
     "Restart it first. Then free storage (Settings, Storage: under 10 percent free slows a phone), update it "
     "(Settings, System, Software update), uninstall apps you don't use, and update the rest in the Play Store. "
     "Live wallpapers and many widgets slow an older phone too."),
    # Wi-Fi and the internet
    (r"(?=.*\b(?:wi-?fi|wifi|internet|wireless|network|connection)\b)(?=.*\b(?:keeps? (?:dropping|disconnecting|"
     r"cutting out|going out)|drops?|won'?t connect|can'?t connect|not (?:working|connecting)|no internet|keeps "
     r"losing|down|isn'?t working|stopped working)\b)",
     "First see whether it's the internet or the device: if other devices are offline too, unplug the modem and router "
     "for 30 seconds, plug the modem in first, then the router, and give it two minutes. If it's only one device: "
     "turn Wi-Fi (or airplane mode) off and on, forget the network and join it again, and restart the device. On "
     "Windows, Settings, Network & internet, Advanced network settings, Network reset is the last step. Still down "
     "for everyone: call your internet provider."),
    (r"(?=.*\b(?:internet|wi-?fi|wifi|connection|download(?:s|ing)?|streaming)\b)(?=.*\b(?:slow|sluggish|laggy|"
     r"buffering|keeps buffering)\b)",
     "Run a speed test (search \"speed test\") near the router, then farther away. Slow everywhere: restart the modem "
     "and router, and compare with the speed your plan promises; if it's far under, call your provider. Slow only far "
     "from the router: move the router higher and central, out of cabinets, or add a mesh point. A cable to the "
     "computer is always faster than Wi-Fi."),
    (r"\b(?:what'?s|what is|difference)\b.*\b(?:modem|router)\b.*\b(?:router|modem)\b|"
     r"\bwhat(?:'s| is| does) (?:a |the )?(?:modem|router)\b",
     "The modem brings the internet in from your provider (cable, fiber, DSL or satellite). The router shares it with "
     "your devices, by Wi-Fi and cable. Many providers give one box that does both."),
    # Bluetooth
    (r"(?=.*\bbluetooth\b|.*\b(?:earbuds|headphones|airpods|speaker|headset)\b)(?=.*\b(?:pair|connect|won'?t|"
     r"can'?t|not (?:working|connecting|showing))\b)",
     "Put the device in pairing mode first (usually holding its power or Bluetooth button until a light flashes). On "
     "Windows: Settings, Bluetooth & devices, Add device, Bluetooth. On Android: Settings, Connected devices, Pair new "
     "device. If it won't connect: charge it, remove (forget) it on both sides and pair again, turn Bluetooth off and "
     "on, and make sure it isn't still connected to another phone or computer nearby."),
    # printers
    (r"(?=.*\bprint(?:er|ing)?\b)(?=.*\b(?:offline|won'?t print|not printing|can'?t print|isn'?t printing|stuck|"
     r"jammed?|queue|not working|won'?t connect|add|set up|install)\b)",
     "Turn the printer off and on and check it's on the same Wi-Fi as the computer. On Windows: Settings, Bluetooth & "
     "devices, Printers & scanners, click the printer: Open print queue and Cancel all clears a stuck job, and "
     "\"Run the troubleshooter\" checks the rest. To add one: Add device on that same page. A paper jam: power off, "
     "open the doors and pull paper out the way it travels, never yanked against it."),
    # sound
    (rf"(?=.*\b(?:no sound|sound (?:isn'?t|is not|not) working|can'?t hear|no audio|audio (?:isn'?t|not) working|"
     rf"speakers? (?:isn'?t|aren'?t|not) working|sound stopped)\b)",
     "Check the volume isn't muted, then the output: click the speaker icon by the clock and choose the right device "
     "(speakers, headphones, the monitor). Unplug and replug headphones or a USB speaker. Still nothing: Settings, "
     "System, Sound, Troubleshoot common sound problems, then restart. On a phone, check Do Not Disturb and the media "
     "volume (not just the ringer)."),
    # storage
    (rf"(?=.*\b(?:storage|space|memory|disk|drive)\b)(?=.*\b(?:full|almost full|running out|out of|low|free up|"
     rf"clear|make room)\b)(?=.*\b{_PHONE}\b)",
     "Settings, Storage shows what's taking room. The big wins: back up photos and videos (Google Photos, then its "
     "\"Free up space\"), delete downloads you're done with, uninstall apps you don't use, and clear the cache of "
     "big apps (Settings, Apps, the app, Storage, Clear cache, which doesn't delete your data). Files by Google finds "
     "duplicates and large files."),
    (rf"(?=.*\b(?:storage|space|disk|drive|c drive|hard drive)\b)(?=.*\b(?:full|almost full|running out|out of|"
     rf"low|free up|clear|make room)\b)",
     "Settings, System, Storage, Cleanup recommendations shows the easy wins (temporary files, the Recycle Bin, old "
     "downloads, unused apps). Turn on Storage Sense there to keep it tidy. Big videos and old photo folders can move "
     "to an external drive, after you've checked they copied."),
    # backups
    (rf"(?=.*\bback ?(?:up|ups)\b)(?=.*\b(?:photos?|pictures?|{_PHONE})\b)",
     "In Google Photos, tap your picture, Photos settings, Backup, and turn it on (Wi-Fi only saves data). For a copy "
     "you hold: plug the phone into the computer, choose File transfer on the phone, and copy the DCIM folder to the "
     "computer or an external drive. Keep important photos in two places at least."),
    (rf"(?=.*\bback ?(?:up|ups)\b)(?=.*\b(?:{_PC}|files?|documents?|everything)\b)",
     "Keep three copies: the computer, an external drive, and one somewhere else (a cloud service or a drive kept away "
     "from the house). On Windows, File History (Control Panel, File History) copies your folders to an external drive "
     "every hour once it's turned on; OneDrive can keep Documents, Pictures and Desktop in the cloud. Test a restore "
     "once, so you know it works."),
    # updates: the phone's first when a phone is named
    (rf"(?=.*\b(?:update|updates|updating|upgrade)\b)(?=.*\b{_PHONE}\b)(?!.*\b(?:app|apps)\b)",
     "On Android: Settings, System, Software update (on a Samsung: Settings, Software update). On an iPhone: Settings, "
     "General, Software Update. Plug in and be on Wi-Fi first. Updates fix security holes, so let them install. Apps "
     "update in the Play Store (your picture, Manage apps and device)."),
    (rf"(?=.*\b(?:update|updates|updating|upgrade)\b)(?=.*\b(?:{_DEVICE}|windows|software|system)\b)"
     rf"(?!.*\b(?:app|apps)\b)",
     "On Windows: Settings, Windows Update, Check for updates, then restart when it asks. On Android: Settings, System, "
     "Software update (Samsung: Settings, Software update). Plug in and be on Wi-Fi first. Updates fix security holes, "
     "so let them install."),
    # viruses
    (rf"(?=.*\b(?:virus|malware|hacked|spyware|ransomware|infected)\b)",
     "Run a full scan: Windows Security, Virus & threat protection, Scan options, Full scan (the Microsoft Defender "
     "Offline scan catches stubborn ones). If files are locked with a ransom note, unplug it from the internet and "
     "don't pay. If an account may be hacked, change its password from a different, clean device and turn on two-step "
     "sign-in. Never call a number a warning shows you: that's a scam."),
    # passwords and two-step sign-in
    (r"(?=.*\b(?:forgot|forgotten|lost|reset|don'?t remember|can'?t remember)\b)(?=.*\b(?:password|pin|passcode)\b)",
     "Use \"Forgot password\" on the real site or app (typed in yourself, never from a link in an email). For the "
     "Windows sign-in, choose \"I forgot my PIN\" or \"I forgot my password\" on the sign-in screen; with a Microsoft "
     "account it sends a code to your email or phone. A phone's screen lock can't be skipped: Google's Find My Device "
     "can erase it, which loses what wasn't backed up."),
    (r"(?=.*\b(?:strong|good|safe|secure|best)\b)(?=.*\bpasswords?\b)|\bpassword manager\b",
     "Long beats clever: four or more random words, or 14 characters or more. One different password for every "
     "account, kept in a password manager (MIA's Passwords, or your browser's), so one site's leak doesn't open the "
     "others. Turn on two-step sign-in for email and money first."),
    (r"\b(?:two[- ]?(?:step|factor)|2fa|2-fa|authenticator|verification codes?)\b",
     "Two-step sign-in asks for a code as well as your password, so a stolen password isn't enough. Turn it on in "
     "each account's security settings, starting with email and money. An authenticator app beats a text, and save "
     "the backup codes somewhere safe. Never read a code to someone who calls you: that's how accounts are stolen."),
    # the phone: lost, charging, battery
    (rf"(?=.*\b(?:lost|find|missing|stolen|can'?t find|where'?s)\b)(?=.*\b{_PHONE}\b)",
     "From another phone or a computer, go to Google's Find My Device (google.com/android/find) and sign in with the "
     "phone's Google account: it shows where it is, rings it at full volume, locks it with a message, or erases it. "
     "For an iPhone, it's Find My at icloud.com/find. If it's stolen, tell your carrier and the police; don't go after "
     "it yourself."),
    (rf"(?=.*\b(?:won'?t charge|not charging|isn'?t charging|charges? slow(?:ly)?|stopped charging|won'?t hold a "
     rf"charge)\b)(?=.*\b(?:{_PHONE}|tablet|laptop)\b)",
     "Try another cable and charger first; cables fail most. Power it off and clean the port gently with a wooden "
     "toothpick (lint packs in there), never metal. Restart it. A laptop: check the plug's light and the outlet, and "
     "hold the power button 30 seconds with the charger off. If it still won't, the battery or port needs a repair "
     "shop."),
    (rf"(?=.*\bbattery\b)(?=.*\b(?:drains?|draining|dies|dying|doesn'?t last|won'?t last|dead by|goes down fast)\b)",
     "Settings, Battery shows which app is using it. Usual fixes: lower the brightness and screen timeout, turn on "
     "Battery saver, stop background use for the app at the top, and turn off location for apps that don't need it. "
     "Restart and update. A phone over two or three years old may just need a new battery."),
    # moving files
    (rf"(?=.*\b(?:transfer|move|copy|get|send|put)\b)(?=.*\b(?:photos?|pictures?|files?|videos?|music)\b)"
     rf"(?=.*\b{_PHONE}\b)(?=.*\b{_PC}\b)",
     "Plug the phone in with a USB cable, unlock it, and pick File transfer in the notice that appears. It shows up in "
     "File Explorer: photos are in Internal storage, DCIM, Camera; copy them across. Without a cable: Phone Link on "
     "Windows, Quick Share, or Google Photos on the computer's browser."),
    # uninstalling
    (rf"\b(?:uninstall|remove|delete|get rid of)\b.*\b(?:program|app|apps|software|application)\b",
     "On Windows: Settings, Apps, Installed apps, the three dots beside it, Uninstall. On Android: press and hold the "
     "app's icon and drag it to Uninstall (or Settings, Apps, the app, Uninstall). Some apps that came with the phone "
     "can only be disabled."),
    # won't turn on
    (rf"(?=.*\b(?:won'?t (?:turn|power|start|boot) (?:on|up)?|won'?t start|doesn'?t turn on|dead|black screen|"
     rf"no power)\b)(?=.*\b(?:{_PC}|monitor|screen)\b)(?!.*\b{_PHONE}\b)",
     "Check the outlet, the power strip's switch and the cable at both ends, and that the monitor is on and on the "
     "right input. A laptop: charger in, light on, then hold the power button for 30 seconds with the charger "
     "unplugged and try again. If it starts with fans but a black screen, plug the monitor into the other port."),
    # browser cache
    (r"\b(?:clear|delete|empty)\b.*\b(?:cache|cookies|history|browsing data)\b",
     "In Edge or Chrome, press Ctrl+Shift+Delete, pick the time range, tick Cached images and files (and Cookies if a "
     "site is misbehaving; that signs you out of sites), and Clear. On an Android phone's Chrome: the three dots, "
     "Delete browsing data."),
    # shortcuts
    (r"\b(?:keyboard )?shortcuts?\b.*\b(?:windows|computer|pc|copy|paste|keyboard)\b|\bhow (?:do|can) (?:i|you) "
     r"(?:copy and paste|copy|paste|undo)\b",
     "Ctrl+C copies, Ctrl+X cuts, Ctrl+V pastes, Ctrl+Z undoes, Ctrl+F finds on the page, Ctrl+S saves. Alt+Tab "
     "switches windows, Windows key + D shows the desktop, Windows key + L locks the computer, Windows key + V "
     "shows what you copied lately (once turned on). On a phone, press and hold a word to copy and paste."),
)


def tech_help(context=None, words: str = "") -> Optional[str]:
    """Pure logic. The usual first steps for the computer or phone trouble or task his words ask about (`RULES`, the
    first that matches), else None; never for a pasted message (core/scam_check.py) or a vehicle's or an appliance's
    own trouble (`_NOT_TECH`)."""
    said = " ".join(str(words or "").replace("’", "'").split())
    if not said or _NOT_TECH.search(said):
        return None
    for pattern, answer in RULES:
        if re.search(pattern, said, re.I):
            return answer
    return None


def register_tech_help_actions(registry) -> None:
    """Registers tech_help (read only, his own words): the usual first steps for computer and phone help."""
    from core.assistant_actions import AssistantAction

    registry.register(AssistantAction(
        name="tech_help", domain="inbox",
        description="Computer and phone help: a slow or frozen computer, Wi-Fi and the internet, Bluetooth, a printer, "
                    "sound, storage, backups, screenshots, updates, viruses and scam pop-ups, passwords and two-step "
                    "sign-in, a lost phone, charging and battery, moving photos to the computer, uninstalling.",
        parameters={"type": "object", "properties": {"question": {"type": "string", "description": "his words"}},
                    "required": []},
        handler=lambda c, a: tech_help(c, str(a.get("question") or "")) or (
            "What's the trouble? I know slow or frozen computers, Wi-Fi, Bluetooth, printers, sound, storage, "
            "backups, screenshots, updates, viruses and scam pop-ups, passwords, lost phones, charging and batteries."),
        prompt_arg="question", trigger_phrases=("screenshot", "wifi keeps dropping", "computer is slow",
                                                "printer offline", "phone storage full")))
