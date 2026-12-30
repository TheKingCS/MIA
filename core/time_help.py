"""
core.time_help
================

Time and getting things done, said as they are, in code (a hundred-and-twenty-third mixed sweep, 2026-12-16: all 30
of 30 sentences like "I procrastinate too much", "I keep forgetting appointments" and "I never finish projects" went
to the model). What it does: gives the usual first steps for procrastinating, too much to do, forgetting things,
unfinished projects, mornings, the phone, interruptions, running late, saying no, working too much, a messy house,
oversleeping and late nights, a messy desk, a full inbox, a missed workout (sweep 164),
focus, weekends, email, getting organized, planning, deadlines and a routine, each pointing to what MIA already does
for it ("what should I do today?", a repeating reminder, her projects and missions), so the advice is something he
can use at once.

How: `time_help(context, words)` checks `RULES` in order and returns the first answer, else None, so a sentence it has
no row for goes to her model as before. Read only: it sets no reminder itself (he says the reminder, and it's made
where reminders are made).
"""

from __future__ import annotations

import re
from typing import Optional

_TODAY = "Ask me \"what should I do today?\" and I'll put what's overdue and due first."

RULES = (
    (r"\bprocrastinat\w*\b|\bkeep putting (?:it |things |stuff )?off\b|\bputting off\b",
     "Make the first step tiny and start it now: five minutes, a timer, and permission to stop after. Starting is the "
     "hard part; most of the time you keep going. Do the dreaded thing first in the day, and break it into steps you "
     "can see (\"find last year's papers\" instead of \"do taxes\"). Telling me \"remind me at 9 to start the taxes\" "
     "puts a time on it."),
    (r"\b(?:too much|so much|a lot) to do\b|\b(?:i'?m|i am|i feel|feeling) (?:so )?overwhelmed\b|\bto-?do list (?:never ends|is too long|keeps growing)\b|"
     r"\b(?:feel|i'?m|always) behind on everything\b",
     "Write it all down so it's out of your head, then pick three things that matter most today and do those first; "
     "the rest is a list, not a weight. Ask what can wait, be done roughly, or be dropped or handed off. " + _TODAY),
    (r"\b(?:keep |always )?forget(?:ting)? (?:my |about )?(?:appointments?|meetings?|dentist|doctor)\b|\bmiss(?:ing)? "
     r"(?:appointments?|deadlines?)\b",
     "Put every appointment in her calendar the moment it's made (\"the dentist is Tuesday at 2\"), with a reminder the "
     "day before and an hour before. Check tomorrow each evening: ask me \"what do I have tomorrow?\". For deadlines, put the "
     "date a few days early and a reminder to start, not just to finish."),
    (r"\b(?:never|don'?t|can'?t) finish (?:my )?projects?\b|\bstart (?:things|projects) and never finish\b|"
     r"\btoo many projects(?: going)?\b",
     "Finish before starting: pick the one closest to done and give it the next free hours, and keep a \"later\" list "
     "for new ideas instead of starting them. Define what done looks like, and break the rest into small steps with "
     "the very next one written down. Ask me \"what are my projects?\" to see them side by side and choose."),
    (r"\b(?:waste|spend) (?:too much|so much|all my|a lot of) time (?:on|scrolling) (?:my |the )?(?:phone|facebook|"
     r"youtube|tiktok|instagram|internet)\b",
     "Put friction in the way: move the time-wasting apps off the home screen, turn off their notifications, and set a "
     "daily limit in the phone's settings (Digital Wellbeing on Android, Screen Time on an iPhone). Charge the phone "
     "outside the bedroom and keep it in another room while you work. Decide what you'll do instead in those minutes."),
    (r"\b(?:can'?t|cannot|hard to) get (?:going|started) in the mornings?\b|\bslow (?:to get going|mornings?)\b",
     "Decide tonight what the first job tomorrow is, and lay out what it needs. In the morning: light, water, and that "
     "one job before the phone or the news. A short routine you always do (coffee, feed the animals, first task) gets "
     "you moving without deciding. Enough sleep is the base of it."),
    (r"\b(?:keep|always) getting interrupted\b|\btoo many interruptions\b",
     "Protect a block for the work that needs thinking: an hour, phone on Do Not Disturb, the door shut, and people told "
     "when you're free. Batch the small stuff (messages, calls, errands) into set times. Write down where you were "
     "before you answer an interruption, so getting back is quick."),
    (r"\b(?:have |got )?no (?:free|spare) time\b|\bnever have (?:any )?time for (?:myself|me)\b",
     "Look at where a normal week actually goes (a couple of days of noting it tells you). Then put free time on the "
     "calendar like an appointment, cut or shorten one thing that gives little back, and say no to the next new "
     "commitment. Even an hour a week that's yours, protected, helps."),
    (r"\b(?:i'?m|i am|i) (?:always|keep) (?:running )?late\b",
     "Most lateness is underestimating: time how long things really take (getting out the door, the drive) and add "
     "ten minutes. Set the reminder for when to leave, not when to arrive, and get ready the night before: keys, "
     "bag, what you'll wear. Plan to arrive early and bring something to do."),
    (r"\b(?:don'?t|do not) know (?:what to do|where to start) first\b|\bwhat to do first\b",
     "Do what's overdue first, then what has a deadline or something waiting on it (animals, weather, other people), "
     "then what moves your biggest goal forward. " + _TODAY),
    (r"\bforg[eo]t(?:ting)? (?:to )?(?:take )?(?:my )?(?:vitamins|pills|meds|medicine|medication)\b",
     "Tie it to something you never skip: put the bottle by the coffee maker or the toothbrush. And say \"remind me "
     "every day at 8 to take my vitamins\" and I'll make it a daily reminder. A weekly pill box shows at a glance "
     "whether today's is done."),
    (r"\b(?:can'?t|cannot|hard to|bad at) say(?:ing)? no\b",
     "You don't have to answer on the spot: \"let me check and get back to you\" buys time to decide. Then a short no "
     "is enough (\"I can't take that on right now\"), with no long reasons. Ask yourself what you'd have to drop to "
     "say yes. Offering a smaller yes (an hour, not a weekend) works for things you want to help with."),
    (r"\b(?:i )?work too much\b|\b(?:working|work) (?:all the time|too many hours|every day)\b",
     "Set a stopping time and treat it like an appointment; put something after it you look forward to. Keep one day "
     "a week mostly off. Notice which work gives the least back for its hours and cut that first. Rest is what keeps "
     "the work going; burnout costs more time than a day off."),
    (r"\b(?:house|place|kitchen) is (?:a mess|messy|a disaster)\b|\bcan'?t keep up with (?:the )?(?:house|cleaning|chores)\b",
     "Do small and daily instead of big and rare: 15 minutes a day on a timer, one room or one job. A short reset each "
     "evening (dishes done, counters clear, things back where they live) keeps it from piling up. Give things a home, "
     "get rid of what has none, and set chores as repeating tasks so they come round without remembering."),
    (r"\b(?:overslept|slept (?:in|through (?:my|the) alarm))\b|\b(?:keep|always) (?:snoozing|hitting snooze)\b",
     "Put the alarm across the room so you have to get up to stop it, and set one alarm, not a string of snoozes "
     "(snoozing leaves you groggier). Go to bed at the same time each night and get light first thing. If you "
     "overslept today: pick the one thing that has to happen and start with that; the rest can move."),
    (r"\bstayed up (?:too |way too )?late\b|\b(?:can'?t|never) go to bed on time\b",
     "Set a bedtime alarm an hour before bed: screens off, lights low, tomorrow's things laid out. Put the phone to "
     "charge outside the bedroom. Get up at the same time even after a late night, so the next night comes easier; a "
     "short nap before 3pm is fine if you need it."),
    (r"\b(?:been on|use|using|on) my phone too much\b|\bphone (?:all day|too much)\b",
     "Make it harder to pick up: notifications off except calls and messages from people, the apps that eat time off "
     "the home screen, and the phone in another room while you work or eat. Decide what you'll do instead (a book, a "
     "walk, a chore) so there's something to reach for. Your phone's screen time page shows where the hours go."),
    (r"\b(?:desk|workbench|office|shop) is (?:a mess|messy|a disaster|cluttered)\b",
     "Clear it in one go: everything off, wipe it down, put back only what you use every day. The rest gets a home "
     "in a drawer, a bin or the trash. Then a two-minute reset at the end of each day keeps it that way. A tray for "
     "papers that need doing stops piles from growing."),
    (r"\b(?:inbox|email) is (?:out of control|overflowing|a mess|too full)\b|\btoo many (?:emails|unread emails)\b",
     "Don't try to read it all: archive everything older than two weeks in one go (anything important comes back). "
     "Unsubscribe from what you never open as it arrives, answer what takes under two minutes, and turn the rest "
     "into tasks. Then check it at set times instead of all day."),
    (r"\b(?:can'?t|cannot) (?:decide|choose|pick) what to (?:work on|do)(?: first| next| today)?\b",
     "Pick by what's due, what's waiting on it (animals, weather, other people), then what moves your biggest goal. "
     "If two are still even, do the shorter one first to get going. " + _TODAY),
    (r"\bwasted (?:the|my) (?:whole |entire )?(?:afternoon|morning|day|evening)\b",
     "It happens; the day isn't gone yet. Pick one small thing you can finish in the next half hour and do it. "
     "Tomorrow, decide the night before what the first thing is, and start it before checking the phone."),
    # sweep 525: setting goals for the new year (the model's)
    (r"\bhow (?:do|can|should) (?:i|we) (?:set|make|pick|choose|plan) (?:my |our |good |some )?(?:goals|resolutions)(?: for (?:the |this |next )?(?:new )?year| this year| for \d{4})?\b",
     "Setting goals for the year: pick two or three, not ten. Make each one something you can see happen (\"walk 3 "
     "times a week\", \"save 200 a month\", \"finish the chicken coop by May\") instead of a wish (\"get fit\"). For each, "
     "write the first step you can do this week and when, and check in on them each month. One that matters gets a "
     "daily or weekly habit; the rest get a date."),
    (r"\b(?:can'?t|cannot|never) (?:stick to|keep) (?:a |my )?routine\b|\bhow (?:do|can) (?:i|we) (?:stick to|keep) (?:my |our |a )?(?:new year'?s?'? )?(?:resolutions?|goals?)\b|"
     r"\b(?:can'?t|cannot|never) (?:stick to|keep) (?:my |a )?(?:new year'?s?'? )?resolutions?\b",  # resolutions: sweep 525
     "Start smaller than seems worth it: one habit, tied to something you already do (after coffee, after feeding the "
     "animals), for two weeks before adding another. Missing a day is fine; missing two starts a new habit, so get "
     "back on the next day. Say \"remind me every day at 7 to ...\" and I'll make it a daily reminder."),
    (r"\bmissed my (?:workout|run|walk|exercise|gym)\b",
     "One missed workout doesn't matter; two in a row starts a new habit, so do something today, even ten minutes. "
     "Tell me \"log a 10 minute walk\" and it counts. Next time, set it for a time that's harder to skip, like first thing."),
    (r"\b(?:keep|always) (?:losing|forgetting|misplacing) (?:my )?(?:keys|wallet|glasses|phone)\b",
     "Give them one home: a hook or a bowl by the door, and put them there every time you come in, even when it feels "
     "like a bother. Keep a spare key somewhere safe. A small tracker tag finds keys and wallets from your phone."),
    (r"\bforg[eo]t(?:ting)? (?:to )?water (?:the |my )?(?:plants|garden|houseplants|seedlings)\b",
     "Water on a set day (Sunday and Wednesday, say) and say \"remind me every Sunday to water the plants\" (and "
     "another for Wednesday). Check the soil with a finger first: dry an inch down means water. Self-watering pots or a drip line on "
     "a timer for the garden take the remembering out of it."),
    (r"\b(?:hard time|trouble|can'?t) (?:focus|focusing|concentrat\w*)\b",
     "One thing at a time with a timer: 25 minutes on, 5 off. Phone in another room, one tab or tool open, and the next "
     "step written down before you start. Notice when you focus best (often morning) and save that time for the "
     "hardest work. Sleep, water and moving around help more than they seem to. If it's lasted years and gets in the "
     "way of everything, a doctor can talk it through."),
    (r"\b(?:get|got) nothing done on (?:the )?weekends?\b|\bweekends? (?:are|get) wasted\b",
     "Pick one or two things for the weekend on Friday, and do one Saturday morning before anything else. Leave the "
     "rest of the weekend for rest; you need it too. A loose plan beats none, and a full one never gets done."),
    (r"\bforg[eo]t(?:ting)? (?:to )?call (?:my )?(?:mom|mum|dad|mother|father|parents|grandma|grandpa|brother|sister|friends?)\b",
     "Put it on a rhythm: say \"remind me every Sunday at 4pm to call my mom\" and I'll make it a weekly reminder. A call "
     "on the drive or while doing chores counts. Short and often beats long and rare."),
    (r"\b(?:spend|waste) (?:all day|too much time|hours) on (?:email|emails|messages)\b",
     "Check email at set times (morning, after lunch, end of day) instead of all day, with notifications off between. "
     "Answer in a line or two, unsubscribe from what you never read, and turn anything that needs work into a task "
     "rather than leaving it in the inbox."),
    (r"\b(?:want|need) to (?:be|get) (?:more )?organi[sz]ed\b|\bi'?m (?:so )?disorgani[sz]ed\b|\bbad at planning\b|"
     r"\b(?:want|need) a better routine\b",
     "Keep it simple: one place for tasks (her missions and reminders), one calendar, and five minutes each evening to "
     "look at tomorrow and pick its three things. Once a week, look over the week ahead and your projects. Make the "
     "things you do every week repeating, so you stop carrying them in your head. " + _TODAY),
)


def time_help(context=None, words: str = "") -> Optional[str]:
    """Pure logic. The usual first steps for the time or getting-things-done trouble his words say (`RULES`, the first
    that matches), else None."""
    said = " ".join(str(words or "").replace("’", "'").split())
    if not said:
        return None
    for pattern, answer in RULES:
        if re.search(pattern, said, re.I):
            return answer
    return None


def register_time_help_actions(registry) -> None:
    """Registers time_help (read only, his own words): the usual first steps for time and getting things done."""
    from core.assistant_actions import AssistantAction

    registry.register(AssistantAction(
        name="time_help", domain="missions",
        description="Time and getting things done: procrastinating, too much to do, forgetting appointments or pills, "
                    "unfinished projects, mornings, the phone, interruptions, running late, saying no, working too "
                    "much, a messy house, focus, email, getting organized.",
        parameters={"type": "object", "properties": {"question": {"type": "string", "description": "his words"}},
                    "required": []},
        handler=lambda c, a: time_help(c, str(a.get("question") or "")) or (
            "What's getting in the way? I can help with putting things off, too much to do, forgetting things, "
            "unfinished projects, focus and routines."),
        prompt_arg="question", trigger_phrases=("i procrastinate", "too much to do", "i keep forgetting appointments",
                                                "i never finish projects", "i'm always late")))
