"""
core.tech_help
================

Computer and phone help, in code (DEC-0314 part 1, Zac 2026-12-16: "Sure" to MIA answering computer and phone help
herself; a kitchen sweep, 2026-12-11, had found all 40 of a computer-and-phone probe going to the model). What it does:
gives the usual first steps for everyday troubles and how-tos on a Windows computer and an Android phone (the devices
MIA runs on, DEC-0015), with an iPhone's where it differs: a slow or frozen computer, Wi-Fi and the internet,
Bluetooth, a printer, sound, storage, backups, screenshots, updates, viruses and scam pop-ups, passwords and
two-step sign-in, a lost phone, charging and battery, moving files, uninstalling; and (sweep 118, 2026-12-16) a
phone call's sound, a stuck update, a hacked account, a cracked or wet or hot phone, a loud fan, a TV with no signal,
a mouse, a keyboard's layout, spam, a phone that won't ring, router lights, a photo deleted by accident, a webcam
and a USB drive.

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

CALL_SOUND = ("During a call, press the volume up button (call volume is separate from media volume), and check "
              "the call isn't going to Bluetooth earbuds or a car: tap the speaker or audio button on the call screen "
              "to choose. Clean the earpiece and microphone holes gently with a soft dry brush, and take off a case or "
              "screen protector that covers them. Restart the phone. If calls sound bad only at home, it may be weak "
              "signal: try Wi-Fi calling (Settings, Connections or Network, Wi-Fi calling).")

UPDATE_STUCK = ("Give it time first: a big Windows update can sit at one percentage for an hour or more, so wait at "
                "least two hours if the drive light still flickers. Don't hold the power button mid-update unless "
                "nothing has changed for hours, because that can break Windows. If it's truly stuck, hold power for "
                "10 seconds, start it again, and Windows usually undoes the update by itself. Then Settings, System, "
                "Troubleshoot, Other troubleshooters, Windows Update, and try again with the charger in.")

ACCOUNT_HACKED = ("From a different device you trust: change that account's password at once (the real site, typed "
                  "in yourself), then sign out all other sessions in its security settings and turn on two-step "
                  "sign-in. Check its recovery email and phone haven't been changed, and look for forwarding rules in "
                  "email settings. Change the password anywhere else you used the same one. Warn your contacts not "
                  "to trust odd messages from it, and if money or a bank is involved, call the bank now. If you can't "
                  "get in, use the site's \"account hacked\" or recovery page.")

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
    # an update that won't finish, before a frozen computer (sweep 118: "windows is updating and stuck" got the frozen
    # program's steps, and holding the power button mid-update is the one thing to avoid)
    (r"(?=.*\b(?:update|updates|updating|upgrade|upgrading)\b)(?=.*\b(?:stuck|frozen|hung|won'?t finish|forever|"
     r"taking forever|for hours|not moving|same percent(?:age)?)\b)(?!.*\b(?:app|apps)\b)",
     UPDATE_STUCK),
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
     r"buffering|keeps buffering|faster|speed (?:it )?up)\b)",  # faster: sweep 591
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
    # sweep 591: a printer onto the Wi-Fi, the Wi-Fi's own password, blocking a number, forwarding an email, a VPN
    (r"(?=.*\bprinter\b)(?=.*\b(?:connect|hook up|get|put|add)\b)(?=.*\b(?:wi-?fi|wifi|wireless|network|internet)\b)",
     "A printer onto the Wi-Fi: on the printer's own screen or buttons, find Wireless (or Wi-Fi) setup, pick your "
     "network and type its password. No screen: press the router's WPS button, then the printer's Wi-Fi button within "
     "2 minutes, or use the printer maker's app, which walks you through it. Then on Windows: Settings, Bluetooth & "
     "devices, Printers & scanners, Add device. The printer and the computer have to be on the same Wi-Fi."),
    (r"(?=.*\b(?:find|see|get|what(?:'s| is)|forgot|show)\b)(?=.*\b(?:wi-?fi|wifi|wireless|network|router)(?: password| key"
     r"| security key)\b)",
     "Your Wi-Fi password: on Windows 11, Settings, Network & internet, Wi-Fi, Manage known networks, click your "
     "network, then View Wi-Fi security key. On an Android phone connected to it, Settings, Network & internet (or "
     "Connections), Wi-Fi, tap the gear beside the network, then Share: it shows the password under a QR code. If it "
     "was never changed, it's also on the sticker on the router."),
    (r"(?=.*\bblock\w*\b)(?=.*\b(?:number|caller|calls?|texts?|contact|spam calls?)\b)",
     "Blocking a number: on Android, open the Phone app, Recents, tap the number (or hold it), then Block (or Block "
     "and report spam); Settings in the Phone app, Blocked numbers, lists them and lets you add one. On an iPhone, "
     "Recents, tap the (i) beside it, Block this Caller. Blocked calls go quietly to voicemail."),
    (r"(?=.*\bforward\w*\b)(?=.*\b(?:e-?mails?|messages?|gmail|outlook)\b)(?!.*\b(?:to me|automatic\w*|all)\b)",
     "Forwarding an email: open it, then Forward (the right-pointing arrow; in Gmail it's under the three dots, or at "
     "the bottom of the message), type the address it's going to, add a note if you like, and Send. It goes with its "
     "attachments."),
    (r"\bwhat(?:'s| is| does)\b[^?]*\b(?:a )?vpn\b|\bdo (?:i|we) need a vpn\b|\bshould (?:i|we) (?:use|get) a vpn\b",
     "A VPN sends your internet through an encrypted tunnel to the VPN company's server, so the Wi-Fi you're on (a "
     "coffee shop's, a hotel's) can't see what you do and websites see the VPN's address instead of yours. It doesn't "
     "make you anonymous, stop scams or viruses, and the VPN company can see your traffic instead, so pick a known "
     "paid one (free ones often sell your data). At home on your own Wi-Fi, most people don't need one."),
    # sweep 606: an IP address and restarting the router (each went to the model)
    (r"\b(?:find|what(?:'s| is)|see|check|look up)\b[^?]*\b(?:my |the |our )?ip address\b",
     "Your IP address: there are two. The local one (on your home network, like 192.168.1.23): on Windows, Settings, "
     "Network & internet, then Wi-Fi or Ethernet, then the connection's Properties; on a phone, Wi-Fi settings, tap "
     "the network. The public one (what websites see, shared by everything in the house): search \"what is my ip\". "
     "Don't post either one publicly."),
    (r"\b(?:restart|reboot|power cycle|power-cycle|unplug|reset)\b[^?]*\b(?:router|modem|wi-?fi box)\b",
     "Restarting the router: unplug the modem and the router (or the one box) for 30 seconds, plug the modem in first "
     "and wait until its lights settle, then the router, and give it two minutes. That's a restart, and it's safe. "
     "The pinhole Reset button held for 10 seconds is different: it wipes the Wi-Fi name, password and settings back "
     "to the sticker's, so only do that if you mean to set it up again."),
    # printers
    (r"(?=.*\bprint(?:er|ing)?\b)(?=.*\b(?:offline|won'?t print|not printing|can'?t print|isn'?t printing|stuck|"
     r"jammed?|queue|not working|won'?t connect|add|set up|install|connect)\b)",  # connect: sweep 606
     "Turn the printer off and on and check it's on the same Wi-Fi as the computer. On Windows: Settings, Bluetooth & "
     "devices, Printers & scanners, click the printer: Open print queue and Cancel all clears a stuck job, and "
     "\"Run the troubleshooter\" checks the rest. To add one: Add device on that same page. A paper jam: power off, "
     "open the doors and pull paper out the way it travels, never yanked against it."),
    # a phone call's sound, before the computer's (a sweep 118, 2026-12-16: "I can't hear anyone on my phone calls"
    # got the computer's speaker steps)
    (rf"(?=.*\b(?:calls?|caller|callers|on the phone)\b)(?=.*\b(?:can'?t hear|cannot hear|no sound|can'?t be "
     rf"heard|can'?t hear me|muffled|too quiet|cuts? out)\b)",
     CALL_SOUND),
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
    # an account broken into, before viruses (sweep 118: "my account got hacked" got the virus scan alone)
    (r"(?=.*\b(?:account|email|e-mail|gmail|facebook|instagram|outlook|bank login|someone)\b)(?=.*\b(?:hacked|"
     r"compromised|broke into|broken into|(?:logged|signed) into my|got into my|changed my password)\b)",
     ACCOUNT_HACKED),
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
    (rf"(?=.*\bbattery\b)(?=.*\b(?:drains?|draining|dies|die|dying|doesn'?t last|won'?t last|dead by|goes down fast)\b)",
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
    # sweep 118 (2026-12-16): troubles that went to the model, checked last so no earlier row changes
    (rf"(?=.*\b(?:cracked|broken|shattered|smashed)\b)(?=.*\bscreen\b)(?=.*\b(?:{_PHONE}|tablet|ipad|laptop)\b)",
     "Back up the phone now (photos and contacts), in case the screen stops working. Put clear packing tape or a "
     "screen protector over the crack so glass doesn't cut your finger or spread. If the touch still works, it can wait "
     "for a repair; if it's black or touching does odd things, get it in soon. Check your carrier's insurance or the "
     "maker's repair first: a screen usually costs less than a new phone. A swollen battery pushing the screen up is "
     "different: stop charging it and get it out of the house to a repair shop."),
    (r"(?=.*\b(?:fan|fans|loud|noisy|noise|whirring|whining|grinding|buzzing)\b)(?=.*\b(?:computer|pc|laptop|"
     r"desktop)\b)"
     rf"(?!.*\b(?:speaker|sound|audio|music)\b)",
     "A loud fan means it's working hard or it's clogged. Press Ctrl+Shift+Esc and see what's using the CPU; end it if "
     "it shouldn't be. Keep a laptop on a hard surface, not a bed or blanket. Power it off, unplug it, and blow the "
     "vents out with short bursts of canned air (hold the fan still so it doesn't spin). Grinding or rattling means "
     "a fan is failing: back up your files and have it replaced before it overheats."),
    (r"(?=.*\b(?:tv|television)\b)(?=.*\b(?:no signal|no picture|black screen|blank screen|won'?t (?:turn on|work)|"
     r"isn'?t working|not working|no input|lost (?:the )?channels)\b)",
     "No signal usually means the wrong input: press Input or Source on the remote and step through HDMI 1, HDMI 2 "
     "and TV. Check the cable or box is on and its cable is pushed in at both ends; try another HDMI port. Unplug the "
     "TV and the box for a minute and plug them back in. On antenna, run a channel scan from the TV's menu."),
    (r"(?=.*\bmouse\b)(?=.*\b(?:not working|isn'?t working|won'?t (?:work|move|click|connect)|stopped working|"
     r"cursor|jumping|lagging|frozen|stuck|not moving|doesn'?t work)\b)(?!.*\b(?:trap|traps|pantry|caught|droppings|"
     r"nest|cat|attic|walls?)\b)",
     "Wireless: change the batteries (or charge it), check its switch is on, and plug its little USB receiver into "
     "another port. Bluetooth: turn Bluetooth off and on, or remove and pair it again. Wired: try another USB port. A "
     "jumpy cursor is often a glass or shiny desk: use a mouse pad. On a laptop, the touchpad works meanwhile, or "
     "Fn plus the touchpad key turns it back on."),
    (r"(?=.*\bkeyboard\b)(?=.*\b(?:wrong (?:letters|keys|characters|symbols)|typing (?:the )?wrong|not working|"
     r"isn'?t working|keys? (?:stuck|sticking|don'?t work|won'?t work)|sticky|stopped working|won'?t type)\b)"
     r"(?!.*\b(?:piano|tune|music)\b)",
     "Wrong letters or symbols usually means the layout changed: press Windows key + Space to switch back, or "
     "Settings, Time & language, Language & region, and remove the layout you don't use. Numbers where letters "
     "should be on a laptop is Num Lock (Fn + NumLk). A sticky key: power off and blow it out with canned air. "
     "Wireless: new batteries and re-pair it."),
    (rf"(?=.*\b(?:got wet|is wet|gets wet|wet {_PHONE}|soaked|spilled|water damage|fell in|dropped (?:it|my|the)? ?"
     rf"\w* ?in|in (?:the )?(?:water|toilet|sink|pool|puddle|creek|pond|rain|tub|bath))\b)(?=.*\b(?:{_PHONE}|tablet|"
     rf"laptop)\b)",
     "Turn it off now and don't charge it or press buttons. Take off the case and the SIM tray. Wipe it dry, then "
     "stand it up with the port down in a dry place with moving air, for at least a day; skip the rice, it puts dust "
     "in the port and dries no faster. Don't use a hair dryer. A phone in salt water or a laptop with a spilled drink "
     "should go to a repair shop soon; the sooner the better."),
    (r"^(?!\s*(?:hey mia,? )?(?:email|send|draft|write|tell)\b)(?=.*\b(?:spam|junk mail|junk email|scam emails)\b)",
     "Mark them as spam (in Gmail, tick them and press the stop-sign icon; in Outlook, Report, Junk) so the filter "
     "learns. Unsubscribe only from senders you know signed you up; for strangers, don't click anything, just mark "
     "spam. Never answer one. Filters (Gmail: Settings, Filters and blocked addresses) can send a sender straight to "
     "the bin. A lot of new spam can mean your address leaked: change the password and turn on two-step sign-in."),
    (rf"(?=.*\b{_PHONE}\b)(?=.*\b(?:won'?t ring|doesn'?t ring|not ringing|isn'?t ringing|no ring|missing calls|"
     rf"missed calls|straight to voicemail|never rings)\b)",
     "Check Do Not Disturb (swipe down from the top) and that the ringer isn't on silent or vibrate. Turn the ring "
     "volume up in Settings, Sound. Make sure calls aren't going to earbuds or a car over Bluetooth, and check the "
     "caller isn't blocked or sent to voicemail in the Phone app's settings. If calls go straight to voicemail, call "
     "forwarding may be on (Phone app, Settings, Calls); restart the phone, and call your carrier if it keeps up."),
    (r"(?=.*\b(?:router|modem)\b)(?=.*\b(?:lights?|blinking|flashing|orange|amber|red|blinks)\b)",
     "Orange, amber or red lights usually mean the box isn't getting internet from your provider. Unplug the modem "
     "and router for 30 seconds, plug the modem in first and give it two to five minutes, then the router. Check the "
     "cable into the wall is tight. Still orange: look at your provider's outage page from your phone's data, or call "
     "them; the box's manual or the provider's site says what each colour means."),
    (r"(?=.*\b(?:deleted|lost|erased|removed)\b)(?=.*\b(?:photos?|pictures?|videos?|files?|documents?|folders?)\b)"
     r"(?=.*\b(?:accident|accidentally|by mistake|didn'?t mean|get (?:it|them) back|recover|restore|undelete)\b)",
     "Look in the bin first. Google Photos keeps deleted photos in Bin (Library, Bin) for 30 days, and an iPhone's "
     "Photos in Recently Deleted for 30 days. On Windows, open the Recycle Bin on the desktop and choose Restore. "
     "For a file deleted from OneDrive, its own Recycle Bin online keeps it about 30 days, and File History can "
     "bring back older copies. Stop saving new things to that drive until you've looked."),
    (rf"(?=.*\b{_PHONE}\b)(?=.*\b(?:hot|overheating|overheats|heats up|getting warm|too warm|burning up)\b)",
     "Take it out of the case, out of the sun and out of the car, and stop charging and gaming until it cools. "
     "Don't put it in the fridge. Settings, Battery shows an app using a lot: close or update it. A phone that's hot "
     "while it sits idle, or a battery that's bulging, needs a repair shop: a swollen battery can catch fire, so "
     "keep it off the bed and away from anything that burns."),
    (rf"\bwebcam\b|(?=.*\bcamera\b)(?=.*\b(?:{_PC}|zoom|teams|video calls?|meeting)\b)",
     "Check the camera's privacy shutter or a key with a camera on it (on many laptops, F8 or F10). Close other apps "
     "that may be using it, then open the Camera app to test. Settings, Privacy & security, Camera: let apps (and "
     "the one you're using) use it. In Zoom or Teams, pick the right camera in its settings. Still nothing: restart, "
     "and run Windows Update for a new driver."),
    (r"(?=.*\b(?:usb|flash drive|thumb drive|external drive|external hard drive|sd card|memory card)\b)(?=.*\b(?:not "
     r"showing|won'?t show|isn'?t showing|not recogni[sz]ed|not detected|doesn'?t show|won'?t read|can'?t see|not "
     r"working|isn'?t working|won'?t open)\b)",
     "Try another USB port (a back port on a desktop) and another computer. Open Disk Management (right-click Start, "
     "Disk Management): if the drive is there with no letter, right-click it, Change Drive Letter, Add. If it shows "
     "as unallocated or asks to format, don't format it if it holds files you need; copy them off on another "
     "computer first. A drive that clicks or isn't seen anywhere may be failing."),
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
    """Registers tech_help (read only, his own words): the usual first steps for computer and phone help, the
    hacked accounts, stuck updates, wet phones and the rest of sweep 118's troubles named in its description."""
    from core.assistant_actions import AssistantAction

    registry.register(AssistantAction(
        name="tech_help", domain="inbox",
        description="Computer and phone help: a slow or frozen computer, Wi-Fi and the internet, Bluetooth, a printer, "
                    "sound, storage, backups, screenshots, updates, viruses and scam pop-ups, passwords and two-step "
                    "sign-in, a lost phone, charging and battery, moving photos to the computer, uninstalling, a hacked "
                    "account, a stuck update, a wet or cracked phone, spam, a TV, mouse, keyboard, webcam or USB drive.",
        parameters={"type": "object", "properties": {"question": {"type": "string", "description": "his words"}},
                    "required": []},
        handler=lambda c, a: tech_help(c, str(a.get("question") or "")) or (
            "What's the trouble? I know slow or frozen computers, Wi-Fi, Bluetooth, printers, sound, storage, "
            "backups, screenshots, updates, viruses and scam pop-ups, passwords, lost phones, charging and batteries."),
        prompt_arg="question", trigger_phrases=("screenshot", "wifi keeps dropping", "computer is slow",
                                                "printer offline", "phone storage full")))
