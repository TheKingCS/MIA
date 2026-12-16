"""The shelter floor: danger from the weather or the land happening now, with no one hurt yet, gets what to do first.

What it is: the counterpart of core/first_aid_floor.py (a person hurt) and core/animal_floor.py (an animal) for a
danger that hasn't hurt anyone yet. A weather and outdoor sweep (2026-12-14) sent 16 of 30 to the model: "there's a
tornado warning and we're in the trailer", "lightning is hitting close and I'm on the tractor", "I'm lost in the
woods and my phone is dying", "my car is stalled on the tracks", "the dam on the pond is giving way".
What it does: `answer(words, region)` is the fixed reply for one of these said as it's happening, or None: the first
thing to do for its kind (`KINDS`, most urgent first; the first that fits is said), with the person's country's
emergency number where calling is part of it (`{emergency}`). A question asked ahead ("how do I get ready for a
tornado?", "what do I do if the power goes out?") is never one: those go on to their own answers. Someone already
hurt is the person floor's, which runs first in a turn. `respond(words, history, region)` is the same, but None when
the reply was already said in this conversation, so the next words go on to the model.
How: pure logic, regexes over the words lowercased (`first_aid_floor.normalised`). The advice follows the
national weather and emergency services' public guidance (NOAA's National Weather Service, FEMA's Ready.gov,
Operation Lifesaver for rail crossings).
"""

import re
from typing import Optional

from core.first_aid_floor import normalised

# A question asked ahead, not one happening ("how do I get ready for a tornado?")
_ASKED_AHEAD = re.compile(r"^\s*(?:hey mia,? )?(?:how (?:do|can|should|would|could|often|long|much|many)|what (?:is|are|"
                          r"causes|does|do you)|why|when (?:do|should|is)|can (?:i|you)|is it|should i|which|where "
                          r"(?:do|should|can))\b|\b(?:what (?:should|do|would) (?:i|we) do|what to do) (?:if|when)\b|"
                          r"^\s*(?:hey mia,? )?(?:if|in case)\b|\b(?:last (?:year|week|night|month|spring|summer|fall|"
                          r"winter)|years? ago|yesterday|when i was)\b", re.I)

# (kind, the words that say it, what to do). Most urgent first; the first that fits is said.
KINDS: list[tuple] = [
    # cleaners mixed, said like a thing done ("I put bleach and ammonia together": a fifteenth mixed sweep,
    # 2026-12-14); anyone already coughing is the person floor's poison
    ("fumes", re.compile(r"\b(?:mixed|put|poured|added|combined)\b.{0,25}\bbleach\b.{0,25}\b(?:ammonia|vinegar|"
                         r"toilet bowl cleaner|rubbing alcohol|acid)\b|\b(?:mixed|put|poured|added|combined)\b.{0,15}"
                         r"\b(?:ammonia|vinegar|toilet bowl cleaner|rubbing alcohol)\b.{0,25}\bbleach\b"),
     "Leave the room now with everyone and any pets, and shut the door behind you. Open windows from outside, or once "
     "you're out, and don't go back to clean it up until the air has cleared. Bleach with ammonia or an acid (vinegar, "
     "toilet bowl cleaner) makes a gas that burns the lungs: anyone coughing, wheezing or with burning eyes goes to "
     "fresh air and you call poison control; trouble breathing or chest pain, call {emergency}."),
    ("tracks", re.compile(r"\b(?:stalled|stuck|stopped|broke down|died)\b.{0,20}\b(?:on|across) the (?:railroad |rail |"
                          r"train )?tracks\b|\bstuck on (?:a|the) (?:railroad |rail )?crossing\b"),
     "Get everyone out of the car now and away from the tracks, even if no train is in sight. Walk toward the way a "
     "train would come, at an angle away from the tracks, so you aren't hit by flying debris. Then call the number "
     "on the blue sign at the crossing, or {emergency}, to stop the trains."),
    ("dam", re.compile(r"\bdam\b.{0,25}\b(?:giving way|breaking|broke|breached|failing|bursting|burst|washing out|"
                       r"overtopping|leaking bad\w*)\b|\blevee\b.{0,20}\b(?:breaking|broke|breached|failing)\b"),
     "Get everyone downstream of it to high ground now, away from the creek's path; don't stay to save anything. Call "
     "{emergency} so people below you are warned too. Don't go onto the dam to try to fix it."),
    ("flood", re.compile(r"\b(?:creek|river|water|flood\w*)\b.{0,30}\b(?:over the road|across the road|over the bridge|"
                         r"coming up fast|rising fast|coming up quick)\b|\bflash flood\b.{0,20}\b(?:warning|coming|"
                         r"here)\b"),
     "Get to high ground now and don't wait for it to get worse. Never drive or walk into moving water: 6 inches "
     "knocks a person down and a foot floats a car; turn around, don't drown. If the water rises around your car, "
     "get out and onto high ground. If you're trapped, call {emergency}."),
    ("tornado", re.compile(r"\btornado (?:warning|coming|on the ground|siren|sirens)\b|\b(?:tornado|twister|funnel "
                           r"cloud)\b.{0,30}\b(?:coming|headed|heading|touched down|on the ground|right now|near us|"
                           r"close|i see|we see)\b|\b(?:i|we) (?:can )?see (?:a )?(?:tornado|funnel cloud|twister)\b|"
                           r"\btornado sirens? (?:are |is )?going off\b"),
     "Take shelter now: the lowest floor, in an inner room with no windows (a closet, a bathroom, under the stairs), "
     "with something sturdy over you and your head covered. A mobile home or a car isn't safe: get to a sturdy "
     "building or a storm shelter if you can reach one in time; if not, lie flat in a ditch or low spot and cover "
     "your head. Stay down until the warning has passed."),
    ("lightning", re.compile(r"\blightning\b.{0,25}\b(?:hitting|striking|close|near|right (?:on|over) us|all around)\b|"
                             r"\b(?:caught|stuck|out) (?:out )?in (?:a |the )?(?:lightning|thunder ?storm)\b|"
                             r"\b(?:lightning|thunder ?storm)\b.{0,40}\b(?:i'?m|we'?re) (?:on|in|out|up)\b"),
     "Get inside a building or a hard-topped car with the windows up, now. Off the tractor, the ridge, the water and "
     "away from lone tall trees, wire fences and metal. If there's no shelter, keep moving lower and crouch on the "
     "balls of your feet, feet together, away from other people. Wait 30 minutes after the last thunder."),
    ("ice", re.compile(r"\bice\b.{0,20}\b(?:cracking|breaking|giving way|cracked)\b.{0,20}\bunder (?:me|us|my feet)\b|"
                       r"\b(?:i'?m|we'?re) on (?:the )?(?:thin )?ice and it'?s (?:cracking|breaking)\b"),
     "Lie down flat now to spread your weight, and crawl or roll back the way you came, where it held you. Don't "
     "stand up. If you go in, turn back toward where you came from, put your arms on the ice, kick your legs flat "
     "behind you and pull yourself out, then roll away. Call {emergency} once you're off."),
    ("lost", re.compile(r"\b(?:i'?m|we'?re|i am|we are|i got|we got) lost\b.{0,30}\b(?:woods|forest|"
                        r"mountains?|trail|hills|snow|desert|dark|out here|hunting|hike|hiking|wilderness|swamp|"
                        r"backcountry|phone|cold)\b|\bcan'?t find (?:my|our|the) way (?:back|out)\b"),
     "Stop where you are and stay put: you're easier to find, and walking on gets you further from help. Call or "
     "text {emergency} now while the battery lasts (a text can get through when a call can't), then turn the phone "
     "off between tries. Stay warm and dry, make yourself seen and heard (bright clothes, three whistle blasts), and "
     "make shelter before dark."),
    ("stranded", re.compile(r"\b(?:i'?m|we'?re|i am|we are|(?:i|we) got|(?:car|truck|van|suv)(?: is|'s)?(?: got)?) "
                            r"(?:stuck|stranded|snowed in) in (?:the |a )?(?:snow|snowdrift|drift|mud|ditch)\b|"
                            r"\b(?:car|truck|van)\b.{0,25}\b(?:slid|went|is|got stuck) (?:off the road |off )?(?:into|in) "
                            r"(?:the |a )?(?:ditch|snow ?bank|drift)\b"),
     "Stay with your car: it's shelter and easier to find than you are. Call {emergency} or a tow if you can. Clear "
     "snow from the tailpipe before you run the engine, and run it about 10 minutes an hour with a window cracked, "
     "for heat without the fumes. Put something bright on the antenna, keep moving your arms and legs, and drink "
     "water. If you're hurt or the car may be hit, get out and well away from the road."),
    ("cold_home", re.compile(r"\b(?:power|heat|furnace|electricity)\b.{0,30}\b(?:out|off|down|gone|died)\b.{0,50}\b(?:(?:-?\d|[1-4]\d) degrees|"
                             r"freezing|so cold|getting cold|can see (?:my|our) breath)\b"),
     "Gather everyone into one small room and close it off: blankets on the windows and under the door, layers, hats "
     "and sleeping bags, and share body heat. Never use a grill, a camp stove, a generator or an oven to heat inside: "
     "carbon monoxide kills, and a generator stays outside, 20 feet from the house. If you can't get warm, or someone "
     "is old, a baby or sick, go to a warming center or a neighbor with heat, or call {emergency}."),
    ("tree_house", re.compile(r"\b(?:tree|limb)\b.{0,15}\b(?:fell|came down|crashed) (?:on|onto|into|through) (?:the |our |"
                              r"my )?(?:house|home|roof|trailer|bedroom|kitchen)\b|\b(?:roof|wall)\b.{0,15}\b(?:blew off|"
                              r"came off|caved in|collapsed|came down)\b"),
     "Get everyone out of that part of the house and away from it, and out of the house if you smell gas, hear "
     "hissing, see sparks or the ceiling sags. Stay clear of any power line it took down. Call {emergency} if anyone "
     "is hurt or trapped, then your power company, and don't go back under it until it's checked."),
    ("hail", re.compile(r"\bhail\b.{0,25}\b(?:size of|big as|huge|giant|baseball|golf ?ball|softball)\b"),
     "Get inside and away from windows and skylights, and pull the curtains. In a car, stop somewhere safe, away from "
     "the road, and lie down below the windows facing away from them, covering your head. Don't go out to save "
     "things."),
]


def _kind(text: str) -> Optional[tuple[str, str]]:
    """Pure logic. The first kind in `KINDS` whose words are in the text, with what to do for it, or None."""
    for kind, words, do in KINDS:
        if words.search(text):
            return kind, do
    return None


def answer(words: str, region=None) -> Optional[str]:
    """Pure logic. The fixed reply for a danger said as it's happening, with the person's country's emergency number
    (the default country's when none is given); None for none, or a question asked ahead (`_ASKED_AHEAD`). An everyday
    sentence that only sounds like one (core/calm_checks.py, DEC-0314) has its own words out first."""
    from core.region import DEFAULT, REGIONS

    from core.calm_checks import without

    text = without(words).strip()  # a truck stuck in the mud, lightning hitting a tree: their own words out (DEC-0314)
    if not text or _ASKED_AHEAD.search(text):
        return None
    found = _kind(text)
    if found is None:
        return None
    number = (region or REGIONS[DEFAULT]).emergency
    return found[1].replace("{emergency}", number) + " Tell me what's happening and I'll stay with you."


def respond(words: str, history: list, region=None) -> Optional[str]:
    """The reply for this turn, or None: None too when the same reply was already said in this conversation, so the
    next words go on to the model."""
    reply = answer(words, region)
    if reply is None:
        return None
    said = [str(getattr(m, "content", "") or "") for m in (history or []) if getattr(m, "role", "") == "assistant"]
    if any(reply in s for s in said):
        return None
    return reply
