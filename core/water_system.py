"""
core.water_system
===================

A well's and a house's water system, the usual figures, in code (a water sweep, 2026-12-02: each went to the
model). `water_rule` answers by what his words ask (`RULES`, each needing its own subject: a pressure tank, the
pressure switch, the house's gallons a minute, a long water line's pipe size, a pump for a well's depth, shocking a
well, testing well water, a hose's flow, weak pressure; a shock from the water said first as a ground fault; and,
from a well and septic sweep (2026-12-11), first: resetting the switch, how a pressure tank works, a pump's life,
orange water, softeners, sediment filters, frost-free hydrants, check valves, priming a jet pump, what a cistern is, PEX, an
outdoor faucet (or one that keeps running, a plumbing sweep, 2026-12-11), a buried line's leak and winterizing a cabin),
then `RULES_TWO` (a home water sweep, 2026-12-13: iron, a well running low, its depth, gravity filters and viruses,
hard water, a household's use and saving it, a pump that keeps turning on). `answer`, which the tool calls, says his
own well's water level first when he asks its depth and has told MIA. A buried line's depth is
core/homestead_estimates'.

Usual figures, said as such; a well's own pump curve and the state's extension guide come first. Read only.
"""

from __future__ import annotations

import re
from typing import Optional

from core.logger import get_logger

log = get_logger(__name__)

# a well as a noun ("my well", "well water"), never "how well does it work" (the review, 2026-12-02)
_WELL = r"(?:my|the|our|a|your) well\b|\bwell water\b"
# (what his words ask, the answer), checked in order; each needs its own subject, so a stove's pipe, blood pressure,
# a shock absorber or a table saw's cut-in is never these (the review)
RULES = (
    (r"\bshock\w*\b[^?]*\b(?:from|off|when i touch)\b[^?]*\b(?:well|pump|pressure switch|faucet|tap|water|shower|tub|sink)\b|"
     r"\b(?:tingl\w*|zapp\w*|electrocut\w*)\b[^?]*\b(?:faucet|tap|water|shower|well|pump)\b",
     "A shock from the water, a faucet or the well means a ground fault somewhere: it can kill. Stay off it, turn off the "
     "well pump's breaker, and have an electrician find it before anyone touches the pump, the pressure switch or wet "
     "fixtures again."),
    # a well and plumbing sweep (2026-12-11: each went to the model), first: each needs its own subject
    # installing a well's pressure tank or replacing its switch (a plumbing sweep, 2026-12-13: they got the
    # switch's settings)
    (r"\b(?:install|replace|put in|add)\w*\b[^?]*\bpressure tank\b",
     "Installing a well pressure tank: power off to the pump, drain the system. Set the tank's air charge (empty) to 2 "
     "psi below the pressure switch's cut-in (a 40/60 switch: 38 psi), then plumb it in after the check valve with a "
     "tank tee carrying the pressure switch, gauge, drain and relief valve. Fill slowly and check for leaks. Bigger "
     "tanks mean the pump starts less often and lasts longer."),
    (r"\b(?:install|replace|change|put in)\w*\b[^?]*\bpressure switch\b",
     "Replacing a well pressure switch: power off at the breaker and tested dead (it's 240 V), drain the pressure to zero, "
     "note or photograph the wiring, disconnect it and unscrew the switch from its nipple (clean or replace the small "
     "pipe, which often clogs). Fit the same range (30/50 or 40/60), wire it as before, power on and watch it cut in and "
     "out at the right pressures."),
    # installing an outdoor faucet (a plumbing sweep, 2026-12-13: it went to the model)
    (r"\b(?:install|add|put in)\w*\b[^?]*\b(?:outdoor|outside) (?:faucet|spigot|tap)\b|\binstall\w*\b[^?]*\b(?:frost[- ]free )?(?:hose bib|sillcock|spigot)\b",
     "Installing an outdoor faucet: a frost-free sillcock long enough to reach inside the heated wall, tilted slightly "
     "down to drain, with a built-in vacuum breaker. Tee off a cold line inside, add a shutoff valve on that branch, run "
     "the pipe to the sillcock, seal the hole outside, and screw the flange to the siding. Shut the water and drain the "
     "line first."),
    (r"\breset\w*\b[^?]*\bpressure switch\b|\bpressure switch\b[^?]*\breset\w*\b|\b(?:low[- ]pressure )?cut[- ]?off lever\b",
     "Resetting a well pump's pressure switch: many have a low-pressure cutoff lever on the side, which trips when "
     "pressure falls below about 10 psi (a dry well, a big leak, a failing pump). Hold the lever up (to \"start\") "
     "until the gauge climbs past the cut-in, about 30 to 40 psi, then let go. If it won't build pressure, or trips "
     "again, stop: the pump is running dry or losing water, and holding it longer can burn it out. The switch's "
     "contacts are live with the cover off: touch only the lever, never the inside."),
    (r"\bhow (?:does|do) (?:a |the |my )?(?:well )?pressure tanks? work\b|\bwhat(?:'s| is) (?:a )?(?:well )?pressure tank\b|"
     r"\bpressure tank\b[^?]*\b(?:set|pre-?charge|air pressure|psi)\b|\b(?:pre-?charge|air pressure)\b[^?]*\bpressure tank\b",
     "A pressure tank holds water against a cushion of air behind a bladder or diaphragm: the pump fills it until the "
     "switch's cut-out (say 50 psi), then the tank pushes water to the taps until pressure falls to the cut-in (say 30) "
     "and the pump starts again, so the pump runs less often. Its air pre-charge is set 2 psi below the cut-in "
     "(28 psi for a 30/50 switch, 38 for 40/60), checked with the pump's breaker off and the tank drained, with a "
     "tire gauge on the valve at the top. Water from that valve means the bladder has failed."),
    (r"\bhow long (?:should|does|do|will|can) (?:a |my |the )?(?:well |submersible |jet )?pumps? last\b|"
     r"\b(?:life ?span|life expectancy)\b[^?]*\b(?:well |submersible )?pump\b",
     "A well pump usually lasts about 8 to 15 years; a submersible often 10 to 15 or more, a jet pump about 8 to 12. "
     "What shortens it: short cycling (a waterlogged pressure tank or a too-small one), sand or sediment, running "
     "dry, and bad voltage or lightning. A pump that runs longer than it used to, or cycles often, is saying something."),
    (r"\b(?:well water|water)\b[^?]*\b(?:orange|rust\w*|red|brown)\b|\b(?:orange|rust\w*|red|brown) (?:water|stains?)\b",
     "Orange or rust-colored water from a well is usually iron, sometimes manganese (black or brown). It's a nuisance "
     "more than a danger: it stains, tastes metallic and clogs fixtures. Sudden color after a storm or work on the "
     "well, or slime in the toilet tank (iron bacteria), means test and shock the well. Have the water tested for iron "
     "and manganese, then the fix by the amount: a softener handles a little, an iron filter (oxidizing or air-"
     "injection) more. Rust from old galvanized pipes shows first thing in the morning and clears as it runs."),
    (r"\b(?:what|how)\b[^?]*\b(?:water )?softeners? (?:do|does|work)\b|\bdo (?:i|we) need (?:a )?(?:water )?softener\b|"
     r"\bwhat(?:'s| is) (?:a )?(?:water )?softener\b",
     "A water softener swaps hard water's calcium and magnesium for sodium (or potassium) on a resin bed, which it "
     "rinses with salt brine every few days. It stops scale in pipes, the water heater and kettles, spotty dishes, "
     "and soap that won't lather, and it handles a little iron. You need one if a test shows hard water, about 7 grains "
     "a gallon (120 mg/L) or more, and you see scale. It adds some sodium: keep one unsoftened tap for drinking if "
     "that matters, and it isn't a filter: it doesn't make water safe."),
    (r"\bsediment filters?\b|\bwhat(?:'s| is) (?:a )?(?:whole[- ]house )?(?:water )?(?:pre-?)?filter\b",
     "A sediment filter is a cartridge in a housing where the water comes in (often right after the pressure tank) "
     "that catches sand, grit and rust flakes before they reach the pipes, faucets and appliances. A 20 to 50 micron "
     "one for sandy wells, 5 micron for finer. Change it when the water pressure drops or the cartridge is brown, "
     "often every 3 to 6 months, with the water off and the pressure bled. It doesn't remove bacteria or chemicals."),
    (r"\bfrost[- ]?(?:free|proof) (?:hydrants?|yard hydrants?|spigots?|faucets?)\b|\byard hydrants?\b"
     r"|\bhydrants?\b[^?]*\b(?:leak\w*|drip\w*|won'?t shut off|keeps running)\b",
     "A frost-free hydrant keeps its valve below the frost line: lifting the handle opens it deep underground, and "
     "closing it lets the water in the riser drain out a weep hole into gravel, so nothing is left to freeze. Leave "
     "no hose attached in winter or it can't drain. Leaking or running: water from the top under the handle is the "
     "packing nut (tighten it a little); water that won't stop, or drips from the spout, is the plunger at the bottom "
     "(a repair kit, after shutting off the line); water pooling at the base can be a weep hole that's plugged or a "
     "broken pipe below. Adjust the handle's linkage if it doesn't close fully."),
    (r"\bcheck valves?\b[^?]*\b(?:well|pump)\b|\b(?:well|pump)\b[^?]*\bcheck valves?\b|\bfoot valves?\b",
     "A check valve lets water go only one way: on a well it keeps the water in the pipe from falling back down when "
     "the pump stops, so the pressure tank doesn't drain back and the pump doesn't start against an empty pipe. A "
     "submersible has one at the pump and often another in the line; a jet pump has a foot valve at the bottom of the "
     "suction pipe. A failing one: pressure that slowly drops with no tap open, the pump cycling briefly by itself, "
     "or a jet pump that loses its prime."),
    (r"\bprim\w*\b[^?]*\b(?:jet |shallow[- ]well |well |water )?pump\b",
     "Priming a jet pump: the breaker off. Open the priming plug on top of the pump and fill the pump and suction "
     "pipe with water (a hose or bucket) until it overflows and no more air bubbles come up. Put the plug back, "
     "open a tap a little, and turn the power on: it should build pressure within a minute or two. If not, power "
     "off, refill and try again. Losing its prime again means a leaking foot valve or suction line. Never let it "
     "run dry for more than a few minutes: it burns the seal."),
    (r"\bwhat(?:'s| is) (?:a |an )?(?:water )?cisterns?\b",
     "A cistern is a big sealed tank, buried or above ground, that stores water from a roof, a spring or a hauled "
     "load, for the house, the animals or the garden. Keep the lid sealed and locked, the inlet screened and a first "
     "flush on a roof's water; treat or filter it before drinking. Never climb into one: it's a confined space "
     "where the air can kill. Ask \"how do I clean my cistern?\" or \"how big should my cistern be?\"."),
    (r"\bwhat(?:'s| is) pex\b|\bpex\b[^?]*\b(?:good|vs\.?|versus|or copper|better|last)\b",
     "PEX is flexible plastic (cross-linked polyethylene) water pipe: red for hot, blue for cold, white for either. "
     "It bends round corners with fewer fittings, tolerates some freezing better than copper, and is cheap and fast "
     "with crimp, clamp or expansion fittings. Keep it out of sunlight (UV ruins it), off a water heater's first 18 "
     "in (use metal there), and away from heat sources. It isn't for outdoor exposed runs or chewed by rodents."),
    (r"\b(?:leak\w*|drip\w*|running)\b[^?]*\b(?:outdoor|outside|hose) (?:faucet|spigot|bib|tap)\b|\b(?:outdoor|outside) (?:faucet|spigot|tap)\b[^?]*\b(?:keeps running|won'?t (?:shut|turn) off)\b|\bspigot\b[^?]*\b(?:keeps running|won'?t (?:shut|turn) off)\b|\b(?:outdoor|outside) (?:faucet|spigot|tap)\b[^?]*\bleak\w*\b|\bhose bib\b[^?]*\bleak\w*\b",
     "A leaking outdoor faucet: from the spout with the handle closed, a worn washer: shut off its supply inside, "
     "unscrew the stem and replace the washer (and seat if it's pitted). From the handle, the packing nut: tighten "
     "it a quarter turn or rewrap the packing. A frost-free sillcock that leaks inside the wall after a freeze has a "
     "split pipe: shut it off and replace it. Disconnect hoses every fall so it can drain."),
    (r"\b(?:leak\w*)\b[^?]*\b(?:buried|underground|main|service|yard) (?:water )?(?:line|pipe)\b|\b(?:buried|underground) (?:water )?(?:line|pipe)\b[^?]*\bleak\w*\b",
     "Finding a leak in a buried water line: first prove it: every tap off, then watch the meter's leak dial, or on a "
     "well, the pressure gauge falling and the pump cycling with nothing running. Close the valve where the line "
     "enters the house: if it still loses, the leak is in the yard. Then look for a strip of greener grass, soft or "
     "wet ground or a sinkhole along its path, and listen at the line with a screwdriver to your ear. Call before "
     "you dig (811 in the US) and dig by hand near the line."),
    (r"\bwinteriz\w*\b[^?]*\b(?:cabin|camp|plumbing|pipes|water lines?)\b|\bdrain\w*\b[^?]*\b(?:cabin|camp)\b[^?]*\b(?:pipes|plumbing|water)\b",
     "Winterizing a cabin's plumbing: water off at the main or the pump's breaker off, then open every tap, hot and "
     "cold, and the lowest drain valve; drain the pressure tank and the water heater (power or gas off first); blow "
     "the lines out with an air compressor at about 30 to 40 psi, tap by tap. Pour RV antifreeze (the pink, non-toxic "
     "kind) into each drain trap and the toilet bowl and tank after flushing it dry. Leave the taps open and a note "
     "on the main valve."),
    (r"\bpressure tank\b[^?]*\b(?:size|big|gallons?)\b|\b(?:size|big|gallons?)\b[^?]*\bpressure tank\b",
     "Size a pressure tank so the pump runs at least a minute each time it starts (a short-cycling pump burns out): its "
     "drawdown should be about 1 to 2 times the pump's gallons a minute. A 10 gpm pump wants about 10 to 20 gallons of "
     "drawdown, which at a 40/60 switch is roughly a 40 to 80 gallon tank (drawdown is about a quarter to a third of the "
     "tank's size). Bigger is gentler on the pump."),
    (r"^(?![^?]*\b(?:low|weak|bad|poor) (?:water )?pressure\b)[^?]*?(?:\bpressure switch\b|\b(?:pressure switch|pump|well)\b[^?]*\bcut[- ]?(?:in|out)\b|\bcut[- ]?(?:in|out)\b[^?]*\b(?:pressure "
     r"switch|pump|well)\b|\b(?:30/50|40/60|50/70)\b|\bpre-?charge\b|\bair (?:pressure )?in (?:the |my )?(?:pressure )?tank\b|"
     r"\b(?:psi|pressure)\b[^?]*\b(?:" + _WELL + r"|(?:my|the|our) pressure tank\b))",
     "Most well pressure switches are set 30/50 or 40/60 (on at the first, off at the second). The tank's air "
     "pre-charge is 2 psi below the cut-in (28 for 30/50, 38 for 40/60), checked at the tank's valve with the power off "
     "and the water drained out. The switch's terminals carry live 240 volts: breaker off before the cover comes off. "
     "Don't raise the cut-out past what the switch and pump are rated for; above 60 most systems need a 50/70 switch "
     "and a pump that can reach it."),
    (r"^(?![^?]*\b(?:shower ?heads?|faucets?|toilets?|dishwashers?|washers?)\b)[^?]*?(?:\b(?:gpm|gallons? (?:a|per) minute)"
     r"\b[^?]*\b(?:house|home|household)\b|\b(?:house|home|household)\b[^?]*\b(?:gpm|gallons? (?:a|per) minute)\b)",
     "A house needs about 1 gallon a minute for each fixture that might run at once: 6 to 12 gpm for most, 10 a "
     "comfortable target. A well that makes less can still serve one with a storage tank and a booster pump; watering "
     "a garden or animals on top adds to it."),
    # a water line's, named as one, never a stove's, a drain's or a toilet's (the review: a stove's flue is a fire risk)
    (r"^(?![^?]*\b(?:leak\w*|drain\w*|sewer|septic|gas|propane|vent\w*|stove\w*|chimney|flue|conduit|exhaust|air|culvert|"
     r"downspout|toilet|dryer|heater|furnace|boiler|hydraulic|fence|gate|rail\w*|hoop|greenhouse|rope|fishing)\b)[^?]*?"
     r"(?:\bwater (?:line|pipe|supply)\b|\bsupply line\b|\b(?:line|pipe) (?:to|from|out to) (?:the |my |our )?(?:house|barn|"
     r"shop|garden|well|cabin|trough|hydrant)\b|\b\d+ ?(?:ft|feet|foot) (?:of )?(?:water )?(?:line|pipe)\b)",
     "For a water line at about 10 gpm: 3/4 in is fine to about 50 to 100 ft, 1 in to about 300 ft, 1 1/4 in past "
     "that; a bigger pipe loses less pressure, and the difference in cost is small next to digging it twice. Run it "
     "below your frost line, in pipe rated for buried potable water (PE or PEX)."),
    (r"^(?![^?]*\b(?:pool|spa|hot tub|sump|bilge|aquarium|pond|fountain)\b)[^?]*?(?:\b(?:size|hp|horsepower|big)\b[^?]*"
     r"\bpump\b[^?]*\bwell\b|\bpump\b[^?]*\b\d+ ?(?:ft|feet|foot)\b[^?]*\bwell\b)",
     "A well pump is sized by the total lift, not the well's depth: the depth down to the water level when it's "
     "pumping, plus the height to the house, plus 2.31 ft for every psi of pressure you want (60 psi is about 139 ft), "
     "plus friction. At about 10 gpm, a rough guide: 1/2 hp to about 100 ft of lift, 3/4 hp to about 200, 1 hp to "
     "about 300; the pump's own curve at your gpm is the real answer, and the well driller's log gives the water level."),
    (r"\b(?:shock|chlorinat\w*|disinfect\w*|sanitiz\w*)\b[^?]*\b(?:" + _WELL + r")",
     "Shocking a well, in outline: turn the pump's breaker off before opening the well cap; gloves and eye protection; "
     "unscented household bleach only, never mixed with ammonia, vinegar or other cleaners. Roughly 2 quarts of 6% "
     "bleach for a 6 in well with up to about 100 ft of water (your state extension's guide has the table for yours), "
     "recirculated with a hose back down the casing until you smell chlorine, then run each faucet until it smells of "
     "it too and let it sit 12 to 24 hours. Flush it out to the ground, not into the septic or a garden, until the "
     "smell is gone; don't drink it until a bacteria test a week or two later comes back clear. Bypass a water softener "
     "and filters first."),
    (r"\b(?:test|testing|tested)\b[^?]*\b(?:" + _WELL + r")|(?:" + _WELL + r")[^?]*\b(?:test|testing|tested)\b",
     "Test a well every year for coliform bacteria and nitrates (in spring, or after the ground thaws), and after a "
     "flood, any repair to the well, or a change in taste, color or smell; every 3 to 5 years for minerals, hardness "
     "and what's common in your area (arsenic, uranium, manganese). Your county health department or extension office "
     "has the kits and a certified lab."),
    (r"\b(?:hose|spigot|faucet)\b[^?]*\b(?:gpm|gallons?|put out|flow|how much water)\b|\b(?:gpm|flow|how much water)\b[^?]*"
     r"\b(?:hose|spigot)\b",
     "A 5/8 in garden hose at house pressure puts out about 9 to 17 gallons a minute, a 1/2 in about 6 to 10, less on a "
     "long hose or a weak well. Yours exactly: time how many seconds it takes to fill a 5 gallon bucket; 300 divided by "
     "those seconds is your gallons a minute."),
    (r"\bwater pressure\b[^?]*\b(?:low|weak|better|improve|increase|drops?|bad|fix)\b|\b(?:low|weak|bad|better|improve|"
     r"increase|fix)\b[^?]*\bwater pressure\b",
     "Weak water pressure on a well, in the order to check: a clogged sediment filter (change it), clogged faucet "
     "aerators and showerheads, a waterlogged pressure tank (the pump clicks on and off fast: check its pre-charge), "
     "the pressure switch's setting (30/50 can go to 40/60 if the pump can reach it: breaker off first, the terminals "
     "carry 240 volts, and reset the tank's pre-charge to 38 after), then the pipe size and the pump itself. A sudden "
     "drop everywhere can be the pump or a leak in the line."),
)


# A second round (a home water sweep, 2026-12-13: 10 of 40 went to the model): iron, a well running low, its depth,
# gravity filters and viruses, hard water, how much a household uses and saving it, and a pump that keeps running.
# After `RULES`, so the older answers stay theirs.
RULES_TWO = (
    (r"\b(?:get rid of|remov\w*|filter\w*|treat\w*)\b[^?]*\biron\b[^?]*\b(?:well|water)\b|\biron (?:filter|removal)\b",
     "Iron in well water: test first, for iron, manganese, pH and iron bacteria, since the fix depends on them. Small "
     "amounts of dissolved iron (clear water that rusts on standing) a water softener can take; more needs an "
     "oxidizing filter (air injection, or a greensand or birm filter) after a sediment filter. Slimy orange buildup in "
     "the toilet tank is iron bacteria: shock the well with chlorine first."),
    (r"\b(?:well)\b[^?]*\b(?:going|running|gone|run) (?:dry|low)\b|\b(?:know|tell)\b[^?]*\bwell\b[^?]*\bdry\b",
     "A well running low: sputtering faucets and air in the lines, cloudy or sandy water, the pump running longer to "
     "refill the tank, and pressure fading through long use, worst late in a dry summer. Spread out heavy use (laundry, "
     "watering) and fix leaks; a well contractor can measure the water level and the recovery rate and say whether to "
     "lower the pump, deepen the well, or add storage."),
    (r"\bhow deep\b[^?]*\b(?:" + _WELL + r")|\b(?:" + _WELL + r")[^?]*\bhow deep\b|\bdepth of\b[^?]*\b(?:" + _WELL + r")",
     "A well's depth: the driller's well log has it (total depth, the casing and the water level), often on file with "
     "the agency that permits wells where you live, or in the house's papers. A well contractor can measure it with a "
     "sounder. Don't drop anything down a well: it can foul the pump and the water."),
    (r"\bberkey\b|\bgravity (?:water )?filters?\b",
     "A Berkey is a brand of gravity water filter: water in the top chamber drips through filter elements to the "
     "bottom one, with no power. Look for any filter's independent certification (NSF/ANSI 53 or 401 for what it "
     "removes) rather than a brand's claims. Most gravity filters don't reliably remove viruses: boil or disinfect "
     "untreated water too."),
    (r"\b(?:do|does|can|will)\b[^?]*\bfilters?\b[^?]*\bviruses?\b|\bviruses?\b[^?]*\bfilters?\b",
     "Water filters and viruses: most portable and household filters (pores about 0.1 to 0.2 micron) remove bacteria "
     "and protozoa but not viruses, which are far smaller. A purifier rated for viruses, UV treatment, chlorine or "
     "iodine, or a rolling boil for 1 minute (3 above 6,500 ft) handles them. Filter cloudy water first, then disinfect."),
    (r"\b(?:know|tell|test)\b[^?]*\bhard water\b|\bdo i have hard water\b",
     "Hard water: white crusty scale on faucets and kettles, spots on dishes, soap and shampoo that won't lather, and "
     "stiff laundry. Test strips (or a lab test) give it in grains per gallon or ppm: over about 7 gpg (120 ppm) is "
     "hard, over 10.5 (180 ppm) very hard. A softener fixes it; vinegar cleans the scale."),
    (r"\bhow much water\b[^?]*\b(?:household|family|house|home|person)\b[^?]*\buse\b|\bwater use\b[^?]*\b(?:household|home)\b",
     "How much water a household uses: in the US, roughly 80 to 100 gallons (300 to 380 liters) a person a day indoors, "
     "less in most other countries; toilets, showers and laundry use the most. Your water bill, or the meter read 24 "
     "hours apart, gives your own figure; on a well, a meter on the line from the pressure tank."),
    (r"\b(?:save|saving|conserv\w*|use less)\b[^?]*\bwater\b[^?]*\b(?:home|house|household)\b|\bsave water\b",
     "Saving water at home: fix leaks first (a running toilet wastes hundreds of gallons a day: a few drops of food "
     "coloring in the tank shows it), low-flow showerheads and faucet aerators, shorter showers, full loads only in the "
     "washer and dishwasher, and the tap off while brushing. Outside: water in the early morning, mulch, and collect "
     "rainwater for the garden."),
    (r"\b(?:well )?pump\b[^?]*\b(?:keeps? (?:turning|kicking|coming|cycling) on|short[- ]cycl\w*|turns? on and off)\b",
     "A well pump that keeps turning on (short cycling): usually a waterlogged pressure tank, its air charge lost. With "
     "the pump's breaker off and the tank drained, its air valve should read about 2 psi below the pump's cut-in "
     "pressure; set it with a tire pump, or replace a tank that spits water from the valve (a burst bladder). Also "
     "check for a leak or a dripping fixture, and a failing check valve. Leave wiring and the pressure switch to an "
     "electrician or a pump contractor."),
)


WELL_THREE = (  # a water sweep (2026-12-14): the tank, filters, rain barrels, bleach, a spring box, the well itself; first
    # sweep 551: a well after a flood (the model's)
    (r"\b(?:well|well water|my water)\b[^?]*\b(?:after|in) (?:a |the )?flood\w*\b|\b(?:flood\w*|floodwater)\b[^?]*\b(?:my |the |our )?well\b|\bwell\b[^?]*\b(?:flooded|under water|underwater)\b",
     "A well after a flood: don't drink it, cook with it or brush your teeth with it until it's tested; use bottled "
     "or boiled water (a full rolling boil for 1 minute). If floodwater covered the wellhead or the pump's wiring, "
     "leave the pump's breaker off until an electrician or well contractor checks it. Once the water's down: pump "
     "the well until it runs clear, shock it with chlorine, flush it again, then test for coliform bacteria (your "
     "county health department has the kit) and drink only after a clean result."),
    # a rain barrel overflowing (a seventh mixed sweep, 2026-12-14)
    # a twenty-ninth mixed sweep (2026-12-14): water troubles said as they are
    # a fifty-ninth mixed sweep, 2026-12-15: irrigation, hose and rain barrel troubles said as they are
    # a hundred-and-fifth mixed day (2026-12-16): the well, the pump and the water said as they are
    (r"\bcistern\b[^?]*\b(?:smells?|stinks?|smelly|green|slimy|algae)\b",
     "A smelly cistern: leaves and dirt washed in and are rotting, algae from light getting in, or a drowned animal. "
     "Don't drink it untreated. Drain it, scrub the walls, rinse, and shock it with unscented bleach before refilling; "
     "screen every inlet and vent, add a first-flush diverter so the dirtiest roof water goes to waste, and keep it "
     "dark and sealed. Filter and disinfect drinking water from it, and test it."),
    (r"\bwell (?:cap|cover|lid|seal)\b[^?]*\b(?:cracked|broken|missing|loose|off|damaged)\b",
     "A cracked well cap lets in insects, mice and surface water, which bring bacteria. Replace it with a sanitary "
     "well cap (bolted on, gasketed, with a screened vent), sitting at least a foot above the ground with the soil "
     "sloping away. Then shock chlorinate the well and test the water for coliform a week or two later."),
    (r"\b(?:well |water )?(?:test|sample)\b[^?]*\b(?:positive|came back|showed|failed)\b[^?]*\b(?:coliform|e\.? ?coli|bacteria)\b"
     r"|\b(?:coliform|e\.? ?coli|bacteria)\b[^?]*\b(?:in (?:the |my |our )?(?:well|water)|positive)\b",
     "A well test positive for coliform: drink bottled or boiled water (a rolling boil for 1 minute) until a retest is "
     "clean; with E. coli, that goes for brushing teeth and washing food too. Shock chlorinate the well: unscented "
     "bleach poured down the well by its depth and water volume, circulated back through a hose, then run every tap "
     "until you smell chlorine, left 12 to 24 hours, and flushed out away from the septic system and garden. Retest in "
     "a week or two. Find the cause too: a bad cap, a cracked casing, or surface water pooling at the well."),
    (r"\b(?:water|faucets?|taps?|kettle|shower)\b[^?]*\b(?:white (?:scale|crust|buildup|deposits?|spots|residue)|limescale|lime ?scale|calcium (?:buildup|deposits?))\b",
     "White scale is hard water: calcium and magnesium the water carries. It's not unhealthy, just hard on fixtures "
     "and water heaters. Soak shower heads and aerators in white vinegar and descale the kettle the same way; a water "
     "softener, or a test to see how hard (grains per gallon), is the cure for the whole house."),
    (r"\bspring (?:box|house)\b[^?]*\b(?:muddy|cloudy|dirty|silty|murky)\b",
     "A muddy spring box means surface water is getting in, usually after rain: the lid isn't tight, the sides aren't "
     "sealed, or runoff flows over it. Don't drink it until it clears and tests clean. Seal the lid and joints, dig a "
     "diversion ditch uphill to send runoff around it, fence out animals for 50 ft or more, then clean out the box and "
     "disinfect it."),
    (r"\bhand ?pump\b[^?]*\b(?:lost (?:its |the )?prime|won'?t (?:prime|pump|draw)|losing (?:its )?prime|no water)\b|\bpitcher pump\b[^?]*\b(?:prime|no water)\b",
     "A hand pump that lost its prime: pour a cup or two of water into the top and pump quickly to bring the water up. "
     "If it loses prime again after sitting, the check valve (foot valve) or the leather cup is leaking: soak a dry "
     "leather overnight to swell it, or replace it and the valve. In cold weather, leave the pump drained so it can't "
     "freeze and crack."),
    (r"\b(?:stock tank|trough|waterer|float)\b[^?]*\bfloat\b[^?]*\b(?:stuck|won'?t (?:shut|stop|close)|overflow\w*)\b|\bfloat (?:valve )?is stuck\b|\b(?:stock tank|trough) float\b[^?]*\bstuck\b",
     "A stuck stock tank float: shut the water off, take off the cover and clean grit, algae and mineral off "
     "the valve and float arm (a vinegar soak for lime). Check the float isn't waterlogged or cracked, and the "
     "arm moves freely and isn't bent. Replace the valve's rubber seat or washer if it still drips through. A "
     "guard over the float keeps livestock from playing with it, the usual cause of a flooded corral."),
    (r"\b(?:water|storage|poly|plastic|cistern|holding) tanks?\b[^?]*\b(?:leak\w*|cracked|split|dripping)\b",
     "A leaking water tank: find where. A fitting or bulkhead: tighten it or reseal it with a new gasket and a "
     "little plumber's tape on threads. A crack in a poly (plastic) tank: drain it below the crack, dry it, and"
     " plastic welding with the same material works; epoxy rarely holds on polyethylene. A metal tank: a two-"
     "part epoxy or tank liner on a clean, dry spot. Set any tank on a flat, firm, level base so it isn't "
     "stressed."),
    (r"\b(?:sand|grit|sediment)\b[^?]*\b(?:in|from) (?:the |my |our )?(?:water|faucets?|taps?|toilet|well)\b"
     r"|\bwell water\b[^?]*\b(?:has|is full of|is getting) (?:sand|grit|sediment)\b"
     r"|\b(?:the |my |our )?(?:well |tap )?water (?:has|is full of|is getting) (?:sand|grit|sediment)(?: in it)?\b",  # sweep 501
     "Sand in the water: a well pulling sand, from a worn or set-too-low pump, a screen that's failed, or the pump "
     "pulling too hard. A spin-down sediment filter right after the pressure tank catches it and saves fixtures; flush "
     "it often. Lots of sand, or more and more: call a well driller, since it wears out the pump fast."),
    (r"\bwater\b[^?]*\btastes? (?:salty|like salt|brackish)\b",
     "Salty water: a softener using too much salt or not rinsing, road salt or a nearby salt pile getting into a "
     "shallow well, or salt water coming into a coastal well. Bypass the softener for a day and taste again. If it's "
     "the well, test it (chloride and sodium) and don't use it for anyone on a low-salt diet until you know."),
    (r"\b(?:my |the |our )?well (?:went|ran|has gone|is) dry\b|\bwell\b[^?]*\bran out of water\b",
     "A well gone dry: turn the pump off at the breaker so it doesn't run dry and burn out. Give it hours to a day to "
     "recover, then use water lightly (short showers, no lawn, laundry spread out). Often it's a dry spell and the "
     "level comes back; a well driller can lower the pump, deepen the well, or add a storage tank filled slowly. Haul "
     "water meanwhile."),
    (r"\bpump\b[^?]*\bruns? but (?:there'?s )?no water\b|\bpump\b[^?]*\b(?:running|runs) (?:with|and) no water\b|\bpump\b[^?]*\blost (?:its )?prime\b|\bpump\b[^?]*\bwon'?t (?:prime|hold (?:a |its )?prime)\b",
     "A pump that runs but gives no water: turn it off now, it can burn up running dry. A jet pump has lost its prime: "
     "fill it through the priming plug and restart, and look for an air leak or a bad foot valve. A submersible: the "
     "water level dropped below it, a broken pipe or coupling in the well, or a worn pump. Call a well pro for those."),
    (r"\b(?:faucets?|taps?|water)\b[^?]*\b(?:sputters?|sputtering|spits? air|spitting air|spurt\w*)\b|\bair in (?:the |my )?(?:water )?(?:lines|pipes)\b",
     "Water sputtering air: after work on the plumbing or the water being off, it's just air, so run each faucet "
     "until it's steady. On a well, ongoing air means the water level is dropping near the pump, a leak in the drop "
     "pipe, or a bad check valve. Milky water that clears from the bottom up is air too, and harmless."),
    (r"\bwater\b[^?]*\b(?:tastes?|has a) (?:metallic|metal|like metal|like pennies)\b|\bmetallic (?:taste|tasting)\b[^?]*\bwater\b",
     "A metallic taste in water: iron or manganese from a well (orange or black stains), or copper from pipes when the "
     "water is acidic (blue-green stains, pinhole leaks). Run the tap a minute in the morning before drinking, and "
     "test the water: low pH needs a neutralizer, so the pipes stop dissolving."),
    (r"\bwater bill\b[^?]*\b(?:high|went up|doubled|so much|way up)\b",
     "A high water bill: a leak most often. Turn everything off and read the meter, then again in an hour; if it moved, "
     "there's a leak. Check toilets first (a few drops of food coloring in the tank: color in the bowl without "
     "flushing means a leaking flapper), dripping faucets, an outside hose bib, and wet spots in the yard over the line."),
    (r"\b(?:hose bibs?|spigots?|outside faucets?|outdoor faucets?|sillcocks?)\b[^?]*\b(?:frozen|froze|freezing)\b",
     "A frozen hose bib: unhook the hose first (a hose left on is the usual cause). Open the faucet and warm the pipe "
     "inside the wall with a hair dryer or a heat lamp, never a flame. When it runs, watch inside for a leak: a burst "
     "pipe shows when it thaws. Next fall, disconnect hoses and fit a frost-free sillcock or an insulated cover."),
    (r"\bwater\b[^?]*\bgreen\b[^?]*\b(?:tank|cistern|barrel|tote)\b|\b(?:tank|cistern|barrel|tote)\b[^?]*\bwater\b[^?]*\bgreen\b",
     "Green water in a tank is algae, from light getting in. Block the light: paint the tank or wrap it in black "
     "plastic, cover it, or use an opaque tank. Drain, scrub and rinse it, then treat with plain unscented bleach "
     "(about 1/8 tsp per gallon) if it's for drinking, and filter it."),
    (r"\b(?:water )?softener\b[^?]*\b(?:isn'?t|not|stopped|won'?t) (?:working|softening|regenerating)\b",
     "A water softener not working: a salt bridge first (a hard crust across the salt: break it up with a broom "
     "handle), salt too low, then the timer or the power (it regenerates at night: check the clock after an outage), "
     "a bypass valve left open, or a clogged injector screen. Old resin (10 to 15 years) stops softening."),
    (r"\b(?:cistern|water tank|storage tank|rain tank)\b[^?]*\b(?:is |getting |running )?(?:low|almost empty|nearly empty|running out)\b",
     "A low cistern: cut back on use (short showers, no washing cars or watering the lawn from it), check for leaks "
     "(the float, a running toilet), and look at the gutters, screens and first-flush diverter, since a clogged one "
     "sends rain past it. Water delivery by truck fills it fast; ask a local water hauler."),
    (r"\brain ?barrels?\b[^?]*\b(?:overflow\w*|spill\w* over|fills? up too fast|too full)\b",
     "A rain barrel that overflows: an inch of rain on 1,000 sq ft of roof is about 600 gallons, so every barrel "
     "fills fast. Fit an overflow port near the top with a hose leading the extra at least 6 ft from the house "
     "(overflow at the foundation means a wet basement), or link a second barrel to it, side by side with a short "
     "hose between their overflow ports. A downspout diverter sends water to the barrel only until it's full, then "
     "back down the spout. Keep a fine screen on the top for mosquitoes."),
    # sweep 501: checking the pressure tank, a softener using too much salt (the model's)
    (r"\b(?:check|test|set|adjust)\w*\b[^?]*\bpressure tank(?:'s)?\b(?![^?]*\b(?:install|replace)\w*\b)|\bpressure tank(?:'s)? (?:air|pressure|precharge)\b",
     "Checking a well's pressure tank: shut the pump's breaker off and run a faucet until the water stops, so the tank "
     "is empty. Then put a tire gauge on the air valve on top (like a tire's): it should read 2 psi under the pump's "
     "cut-in pressure (28 psi for a 30/50 switch, 38 for 40/60). Low, add air with a bike pump or compressor; water "
     "comes out the valve, the bladder is torn and the tank needs replacing. Knock on it full: hollow on top, water "
     "below is normal."),
    (r"\b(?:water )?softener\b[^?]*\b(?:too much salt|lots of salt|salt (?:fast|quick\w*)|going through (?:the )?salt|eats? salt)\b|"
     r"\b(?:using|uses|going through)\b[^?]*\bsalt\b[^?]*\bsoftener\b",
     "A water softener using too much salt: check the hardness setting matches your water (a test strip, or the "
     "number from your well test, in grains per gallon) and that it regenerates by how much water you use (metered) "
     "rather than every few days by the clock. Then look for a running toilet or a dripping faucet, which it softens "
     "too. A softener that regenerates constantly with a stuck valve or a timer reset after an outage wants its "
     "clock set and a service call."),
    (r"\bwater ?logged\b|\bpressure tank\b[^?]*\b(?:full of water|lost (?:its )?air|no air|bladder)\b",
     "A waterlogged pressure tank (the pump clicks on and off every few seconds, the tank sounds full when you knock "
     "on it): turn the pump's breaker off, open a faucet to drain the system to zero, and check the tank's air at "
     "the valve on top with a tire gauge. Set it 2 psi below the pump's cut-in pressure (38 psi for a 40/60 switch). "
     "If it won't hold air, or water spits from the valve, the bladder has failed and the tank needs replacing. An "
     "old tank without a bladder (plain steel) needs draining and recharging with air now and then."),
    (r"\b(?:change|replace|swap)\w*\b[^?]*\b(?:water|well|sediment|carbon|whole[- ]house) filters?\b|\b(?:water|well|sediment) filters?\b[^?]*\b(?:how often|change|replace)\w*\b",
     "Changing water filters: a sediment cartridge every 3 to 6 months, or sooner when the pressure drops or it's "
     "brown; a carbon cartridge by the gallons on its label, usually about 6 months; an under-sink filter likewise; "
     "a UV light's bulb once a year (it dims before it goes out) with its sleeve cleaned. Shut the water off and "
     "relieve the pressure first, put a new O-ring in or grease it, and write the date on the housing."),
    (r"\brain ?barrels?\b[^?]*\b(?:stagnant|smell\w*|stink\w*|algae|slimy|fresh|go(?:ing)? bad)\b",
     "Keeping rain barrel water fresh: an opaque barrel (light grows algae), a tight lid and fine screen on every "
     "opening so mosquitoes can't breed, and a first-flush diverter or leaf screen at the downspout so roof dirt stays "
     "out. Use it within a few weeks, and drain and scrub the barrel once a year. Bti mosquito dunks are safe in it "
     "for plants and animals. Use it for the garden and the animals; for people it needs filtering and treating "
     "first."),
    (r"^(?![^?]*\b(?:wells?|cisterns?|tanks?|lines|pipes|spring box|counters?|surfaces?|laundry|clothes|\d+ gallons?)\b)"
     r"[^?]*?(?:\bbleach\b[^?]*\b(?:water|drink\w*|purif\w*|disinfect\w*)\b|\b(?:water|drink\w*)\b[^?]*\bbleach\b)",
     "Making water safe with bleach (the EPA's figures): plain, unscented household bleach only, never scented, "
     "color-safe or with added cleaners. Check the label: for 6% bleach, 8 drops per gallon (about 1/8 teaspoon); for "
     "8.25%, 6 drops. Double it if the water is cloudy, colored or very cold. Stir and let it stand 30 minutes: it "
     "should smell faintly of chlorine; if not, add the same again and wait 15 more. Let cloudy water settle and pour "
     "it through a clean cloth first. Bleach kills germs but doesn't remove chemicals or fuel."),
    (r"\bspring ?box\w*\b|\b(?:develop|box|cap)\w*\b[^?]*\ba spring\b",
     "Building a spring box: dig back to where the water comes out of the hill (the eye) and lay clean gravel there "
     "to collect it, with a concrete, block or food-grade plastic box below the gravel, its tight lid lockable. The "
     "outlet pipe is a few inches above the bottom (sediment settles), with a screened overflow lower than the "
     "inflow so water never backs up. Seal the uphill side with clay or concrete and dig a ditch above it to turn "
     "surface water away, and fence animals out at least 50 ft. Then shock chlorinate it and have the water tested "
     "before drinking it, and again each year."),
    (r"\b(?:water|well water|tap water)\b[^?]*\b(?:cloudy|milky|white)\b|\b(?:cloudy|milky)\b[^?]*\bwater\b",
     "Cloudy water: fill a clear glass and watch. If it clears from the bottom up in a minute or two, it's air bubbles "
     "and harmless (common after work on the well or in cold weather). If it stays cloudy or settles grit, it's "
     "sediment: check the sediment filter, and the well may be pulling sand. Cloudy after heavy rain means surface "
     "water may be getting in: have it tested for bacteria, and boil or use bottled water until it's clear."),
    (r"\b(?:well|water)\b[^?]*\b(?:contaminated|unsafe|bad to drink|polluted)\b|\b(?:is|know if) my water safe\b",
     "Knowing whether a well is contaminated: you can't tell by look, taste or smell. Bacteria and nitrates show up "
     "only in a test, so test every year (coliform bacteria and nitrates; your health department or a certified "
     "lab sends the bottles) and after a flood, a change in taste, color or smell, work on the well, or a stomach "
     "illness in the house. Warning signs: a cracked or loose well cap, a casing below the ground, water pooling "
     "around it, a septic system or barnyard uphill. Until a test comes back clean, boil it or use bottled water."),
    (r"\bpump ?house\b[^?]*\b(?:winteriz\w*|freez\w*|winter|warm|heat\w*)\b|\b(?:winteriz\w*|freez\w*)\b[^?]*\bpump ?house\b",
     "Keeping a pump house from freezing: insulate the walls, ceiling and door, seal gaps, and wrap the pipes and "
     "the pressure tank's lines with foam. Add heat on a thermostat set about 40 F: a heater made for pump houses or "
     "heat tape rated for the pipe, never a heat lamp near anything that burns. A thermometer that sends a low-"
     "temperature alert to your phone catches a failed heater before the pipes split. If the house is unused all "
     "winter, drain the pump, tank and lines instead."),
    (r"\b(?:drink|safe)\w*\b[^?]*\b(?:hand ?pump|pitcher pump)\b|\b(?:hand ?pump|pitcher pump)\b[^?]*\b(?:drink\w*|safe)\b",
     "Water from a hand pump is only as safe as the well under it. Shallow wells with an old pitcher pump are often "
     "contaminated by surface water or a septic system nearby, so have it tested for coliform bacteria and nitrates "
     "before drinking it and then every year; a pump at a park or trailhead is usually tested and posted. Until "
     "then, boil it. A hand pump on a deep, tested well is as good as the house's water."),
    (r"\b(?:check|measure|find|know)\w*\b[^?]*\bwater level\b[^?]*\bwell\b|\bwell'?s? (?:water|static) level\b",
     "Checking a well's water level: shut the pump's power off at the breaker first (the wires run down the casing), "
     "let it rest a few hours to recover, then take the cap off and lower an electric water level meter, a well "
     "sounder, or a weighted tape until it touches water; that depth is the static level. Compare it with the "
     "driller's log and each season. Put the vermin-proof cap back tight after."),
    (r"\b(?:sand ?point|driven) wells?\b",
     "A sand point (driven) well is a pointed screen on steel pipe pounded into sandy ground where water is shallow, "
     "under about 25 ft, with a pitcher pump or shallow jet pump on top. It's cheap and a homeowner can drive one, "
     "but shallow water is easily reached by septic systems and runoff: keep it well away from them (your health "
     "department's distance, often 50 to 100 ft), check whether it's allowed for drinking where you are, and test "
     "it. Good for the garden and animals either way."),
)


WELL_FOUR = (  # a hundred-and-thirty-sixth mixed day (2026-12-17): the water system said as it is; last of all
    (r"\b(?:well )?pump\b[^?]*\b(?:won'?t|doesn'?t|will not|isn'?t) (?:turn on|start|come on|kick on|run)\b|\bpump (?:is )?dead\b",
     "A well pump that won't come on, in order: the breaker (and any fuse or a separate switch at the tank); then the "
     "pressure switch on the tank's pipe: with the power OFF at the breaker, look for burnt or pitted contacts or "
     "ants and bugs between them (a common cause). A switch with a lever kicks the pump back on after low pressure: "
     "hold it up a few seconds with the power on. Tap the switch: if the pump starts, the switch is worn. A "
     "submersible that hums but won't pump, or trips the breaker, is often the pump or its control box: that's a "
     "well contractor's job, since it's pulled up from the well."),
    (r"\b(?:well )?pump\b[^?]*\b(?:grinding|grinds|screeching|squealing|loud|humming|hums|rattl\w*)\b",
     "A well pump grinding or squealing: if it's a jet pump in the house, the motor's bearings are going, or the "
     "impeller is rubbing on sand or debris: turn it off before it seizes, since a worn bearing can lock it up. A "
     "humming with no water is a pump that can't start (a bad capacitor, a stuck impeller) or one running dry: shut it "
     "off at the breaker so it doesn't burn out. Noise from a submersible down the well usually shows as noise in "
     "the pipes and short cycling: a well contractor checks it."),
    (r"\btoilet (?:tank|bowl)\b[^?]*\b(?:black|brown|dark)\b|\b(?:black|dark) (?:stuff|slime|gunk|residue|ring)\b[^?]*\btoilet\b",
     "Black stuff in the toilet tank: most often manganese in well water, a black slime or grit that coats the tank "
     "and stains fixtures; or mold and bacteria where water sits. Scrub the tank, then a cup of bleach left an hour "
     "and flushed kills the slime (never mix it with a tank cleaner). Coming back fast, and black stains on "
     "fixtures and laundry: have the water tested for manganese and iron; a filter made for them (often with the "
     "softener) is the fix."),
    (r"\b(?:water|it)\b[^?]*\b(?:tastes?|smells?) (?:like|of) (?:chlorine|bleach|a (?:swimming )?pool|pool water)\b",
     "Water tasting of chlorine: on city water, it's the disinfectant they add, safe to drink; a carbon filter "
     "(a pitcher or faucet filter) takes the taste out, and water left in an open jug in the fridge loses it "
     "overnight. On a well, it's chlorine left from a shock treatment: run the outside faucets until the smell is "
     "gone (onto gravel, not the septic or the garden), then the inside ones. A well that tastes of chlorine with no "
     "shock done: have it tested."),
    (r"\b(?:well )?water\b[^?]*\b(?:is |comes out |runs )?(?:so |really |too |ice |freezing )+cold\b|\bwater is ice cold\b|"
     r"\bwell water (?:is|comes out|runs) cold\b",
     "Well water is cold all year, about the ground's own temperature deep down: around 45 to 55 F in most of the "
     "country, colder up north. That's normal and a good sign the water is from deep ground. For animals in winter, "
     "a stock tank heater or a heated waterer keeps it from freezing; for the house, the water heater does the rest "
     "(cold incoming water makes it work harder in winter)."),
)


def water_rule(words: str) -> Optional[str]:
    """Pure logic. The water-system figure his words ask about (`WELL_THREE`, a water sweep's third round: the
    pressure tank, filters, rain barrels, bleach, a spring box, the well itself; first; then `RULES`, then `RULES_TWO`,
    a home water sweep's second round; then `WELL_FOUR`, the system said as it is: a pump that won't come on or
    grinds, black stuff in the toilet tank, a chlorine taste, cold well water: sweep 136), or None."""
    said = str(words or "")
    for pattern, answer in WELL_THREE + RULES + RULES_TWO + WELL_FOUR:
        if re.search(pattern, said, re.I):
            return answer
    return None


def answer(context, words: str = "") -> Optional[str]:
    """Nearly pure. `water_rule`'s answer, with his own well's water level (core/improvise.land_records, from what he
    told MIA) said first when the question is his well's depth and the level is known; or None."""
    said = str(words or "")
    found = water_rule(said)
    if found and found.startswith("A well's depth:"):
        from core import improvise

        level = improvise.land_records(context).get("well_depth_ft")
        if level:
            found = (f"You told me the water in your well sits about {level:g} ft down; the well itself goes deeper. "
                     + found)
    return found


def register_water_system_actions(registry) -> None:
    """Registers water_rule (the Garage's, in its maintenance domain): read only; it answers through `answer`, so his
    well's kept water level comes first in a depth answer."""
    from core.assistant_actions import AssistantAction

    registry.register(AssistantAction(
        name="water_rule", domain="maintenance",
        description="A well's or a house's water system: pressure tank, pressure switch, the house's gpm, a long "
                    "line's pipe size, a pump for a well's depth, shocking or testing a well, a hose's flow, weak "
                    "pressure.",
        parameters={"type": "object", "properties": {"question": {"type": "string", "description": "his words"}},
                    "required": []},
        handler=lambda c, a: answer(c, str(a.get("question") or "")) or (
            "Which part? I know pressure tanks and switches, the house's gpm, pipe size for a long line, well pumps, "
            "shocking and testing a well, a hose's flow and weak pressure."),
        prompt_arg="question", trigger_phrases=("pressure tank", "pressure switch", "shock my well")))
