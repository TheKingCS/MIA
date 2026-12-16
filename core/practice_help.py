"""
core.practice_help
====================

Practice and learning troubles said as they are, in code (a hundred-and-twenty-second mixed sweep, 2026-12-16: 27 of
30 learning and hobby sentences went to the model). What it does: gives the usual first steps for a guitar's
everyday troubles (sore fingertips, the F chord, buzzing strings, tuning, changing chords, small hands, rhythm, reading
music) and for learning anything (motivation, time, forgetting what you read or learned, a plateau, quitting hobbies,
reading more, distraction, age, too many hobbies, learning by doing, drawing, bread that isn't improving,
photography). Where her own course covers it (core/guitar.py's program, core/paths.py's learning paths) the answer
says how to start it; it never starts one itself (DEC-0112: a path starts on his say-so).

How: `practice_help(context, words)` checks `RULES` in order and returns the first answer, else None, so a sentence it
has no row for goes to her model as before. Read only: nothing is logged or changed.
"""

from __future__ import annotations

import re
from typing import Optional

_GUITAR = r"(?:guitar|guitars|chords?|strings?|fretboard|frets?|ukulele|banjo|mandolin)"

RULES = (
    # a guitar's everyday troubles
    (rf"(?=.*\b(?:fingers?|fingertips?|hands?)\b)(?=.*\b(?:hurt|sore|ache|aching|burn|burning|painful|blisters?)\b)"
     rf"(?=.*\b(?:{_GUITAR}|playing|practicing|practice)\b)",
     "Sore fingertips are normal for the first few weeks: calluses come in 2 to 4 weeks of steady practice. Play 15 "
     "to 20 minutes a few times a day rather than an hour at once, press only as hard as it takes to ring, and lighter "
     "strings or a lower action (a shop setup) make it easier. Stop for sharp pain, numbness, or pain in the wrist or "
     "forearm: that's strain, not calluses."),
    (r"\b(?:f chord|f barre|barre chords?|bar chords?)\b",
     "The F barre takes most people weeks, so you're on schedule. Start with the small F (the top four strings only), "
     "then add the barre. Put your thumb behind the neck about level with your index finger, roll the index slightly "
     "onto its bony side, and keep it close to the fret. Play each string one at a time to find the dead one, and "
     "adjust that finger. Two minutes a day beats twenty once a week. Her Guitar course has a lesson on it: say "
     "\"teach me guitar\"."),
    (rf"(?=.*\b(?:{_GUITAR})\b)(?=.*\b(?:out of tune|won'?t stay in tune|keeps going out of tune|tune it|tuning)\b)",
     "Tune every time you pick it up: a clip-on tuner or a tuner app, and always tune up to the note (if you go past "
     "it, drop below and come back up). New strings stretch for a few days, so they drift until they settle. If it "
     "won't hold at all, check the tuning pegs aren't slipping and the strings are wound neatly at the post; heat, cold "
     "and a cold truck change it too."),
    (rf"(?=.*\b(?:{_GUITAR})\b)(?=.*\b(?:buzz|buzzes|buzzing|rattle|rattles|rattling)\b)",
     "A buzz on one fretted note: press just behind the fret (not on top, not halfway between) with enough pressure, "
     "and keep other fingers off that string. If open strings buzz too, or the same spot buzzes whatever you do, the "
     "action is too low, the neck needs adjusting or a fret is high: a setup at a guitar shop fixes it for not much."),
    (r"(?=.*\b(?:switch|change|changing|switching|move between|moving between)\b)(?=.*\bchords?\b)",
     "Faster chord changes come from slow, clean ones. Pick two chords and change between them for one minute, "
     "counting the clean changes, and beat it tomorrow. Lift all the fingers together, keep a finger that's shared "
     "between the chords anchored on the string, and look at the next chord before you need it. Strum on time even "
     "if the change isn't perfect."),
    (rf"(?=.*\b(?:hands?|fingers?)\b)(?=.*\b(?:too small|small|short|stubby)\b)(?=.*\b(?:{_GUITAR}|play)\b)",
     "Small hands play guitar fine: it's technique more than reach. A short-scale or 3/4-size guitar, a slim neck and a "
     "low action make it easier, and so does keeping the thumb behind the neck instead of over the top. Pick songs in "
     "open chords first."),
    (r"\b(?:can'?t|cannot|hard to|trouble) (?:keep|keeping|stay|staying|hold|holding) (?:a |the |in )?(?:rhythm|beat|"
     r"time|tempo)\b|\bno rhythm\b",
     "Rhythm is learned: play with a metronome slowly (60 beats a minute), count out loud \"one, two, three, four\", "
     "and tap your foot with it. Strum down on every beat first, then add the ups. Playing along to recordings of "
     "songs you know trains it fastest."),
    (r"\b(?:can'?t|cannot|don'?t know how to) read (?:music|sheet music|notes)\b",
     "You don't need to read music to play guitar: chord charts and tabs (numbers on six lines, one for each string) "
     "are how most guitarists learn. If you want to read later, learn the notes on one string at a time; it comes "
     "with use."),
    # learning anything
    (r"\b(?:los(?:e|ing)|lost|no|don'?t have|lack(?:ing)?|keep losing)\b.*\bmotivation\b|\b(?:don'?t|can'?t) (?:feel like|"
     r"make myself) (?:practic|study|play)\w*\b",
     "Make it smaller instead of waiting to feel like it: 10 minutes a day at the same time, after something you "
     "already do (coffee, supper). Work toward something you care about, a song or a project, not just exercises. "
     "Keep a streak where you see it. On a learning path of hers, the weekly homework in Missions gives each week a "
     "small target: \"how is my learning going?\" shows where you are."),
    (r"\b(?:don'?t|do not|never) have (?:the )?time to (?:learn|practice|study|read)\b|\bno time (?:to|for) (?:learn|"
     r"practice|study|read)\w*\b",
     "Fifteen minutes a day beats three hours on a Sunday, and it fits in. Pair learning with time you already have "
     "(an audio lesson in the truck, reading at lunch), keep the guitar or the book out where you'll see it, and drop "
     "one evening screen habit. A small, daily slot is what makes it stick."),
    (r"\bforget (?:what|everything|most of what|things) i (?:read|learn|study|studied)\b|\b(?:forgot|forget) everything "
     r"(?:from|i learned in) (?:the |my )?(?:class|course|lesson|book)\b",
     "Rereading feels like learning but fades fast. Close the book and say or write the three things you remember, "
     "then check; do it again the next day and a week later. Put it in your own words, use it on something real, or "
     "explain it to someone. Relearning something forgotten goes much faster than the first time."),
    (r"\bplateau(?:ed|ing)?\b|\bstuck (?:at|on) (?:the )?same (?:level|place|spot)\b|\b(?:stopped|not|i'?m not) "
     r"(?:getting better|improving|progressing) (?:at|with|on)\b",
     "A plateau means it's time to practice differently, not more. Find the one thing that's hardest and work on just "
     "that, slowly, until it's clean, then speed it up. Record yourself and listen or look back. A lesson or two with "
     "someone better, or a harder piece or project, breaks it open."),
    (r"\bquit (?:every|each|all my|most) hobb(?:y|ies)\b|\bgive up on (?:every|each) hobby\b|\bnever stick with\b",
     "Trying things and moving on is normal. To make one stick: pick one, commit to a small amount for eight weeks "
     "(it gets fun once you're past the beginner wall), buy gear used until you know you'll stay, and give it a "
     "project with an end you'll see, like a song to play for someone or a box to finish."),
    (r"\b(?:want|need|wish i could|trying) to read more(?: books)?\b|\bread more books\b",
     "Ten pages a day is a book or two a month. Keep a book by the bed instead of the phone, have audiobooks for the "
     "truck and the chores (the library lends them free), and stop a book you aren't enjoying. A list of what you want "
     "to read next keeps it going."),
    (r"\b(?:get|getting|easily) distracted\b.*\b(?:study|studying|learn|learning|read|reading|practic\w*)\b|\b(?:can'?t|"
     r"cannot) (?:focus|concentrate) (?:when|while) (?:i )?(?:study|read|practice)\w*\b",
     "Put the phone in another room, not just face down. Set a 25-minute timer for one task with a clear goal (this "
     "chapter, these two chords), then take 5. Same place, same time, a cleared table. A few short sessions do more "
     "than one long one you spend half distracted."),
    (r"\btoo old to (?:learn|start|play|pick up)\b",
     "You're not too old: adults often learn faster at the start than children, because they practice on purpose. What "
     "matters is a little every day and songs or projects you love. People start instruments in their sixties and "
     "seventies and play for years."),
    (r"\b(?:too many|so many) hobbies\b",
     "Pick one or two to focus on for this season and park the rest with a note of where you left off. Keep the ones "
     "that feed each other or the homestead, and come back to the others in another season. Having many isn't a "
     "problem unless none get time."),
    (r"\blearn (?:better|best) (?:by|from) doing\b|\bi'?m a hands[- ]on learner\b",
     "Then learn just enough to start, and do a small project right away, learning the next piece when you need it. "
     "Her learning paths work that way: a short lesson, then practice you log, then the next stage when you've done "
     "it."),
    (r"\bmy (?:drawings?|sketch(?:es)?|art|painting)\b.*\b(?:looks? bad|is bad|are bad|terrible|isn'?t good|not good|"
     r"ugly)\b",
     "Everyone's early drawings look bad; they get better by volume. Draw something real for 10 minutes a day (a cup, "
     "your hand, a chicken), start with simple shapes and lightly, and look more at the subject than the paper. "
     "Compare with the subject and fix one thing each time. Copying drawings you admire teaches a lot too."),
    (r"\b(?:bread|baking|loaves|sourdough)\b.*\b(?:isn'?t improving|not improving|not getting better|keeps failing|always "
     r"fails)\b",
     "Change one thing at a time and write down what you did: weigh the flour and water instead of cups, check the "
     "dough's temperature, and judge rising by the dough, not the clock (a floured finger poke springs back slowly when "
     "it's ready). Make sure the oven is fully hot, and bake the same recipe until it's right before trying others."),
    (r"\b(?:get better at|improve (?:my|at)|learn) photography\b|\bmy (?:photos|pictures) (?:look bad|are bad|aren'?t "
     r"good)\b",
     "Light first: shoot in soft light (early morning, late afternoon, a window), with the light behind you or to the "
     "side. Get closer, keep the background simple, and put the subject off center. Hold still or brace your arms, take "
     "several and keep the best. Each day, look at one photo you love and ask why it works."),
)


def practice_help(context=None, words: str = "") -> Optional[str]:
    """Pure logic. The usual first steps for the practice or learning trouble his words say (`RULES`, the first that
    matches), else None."""
    said = " ".join(str(words or "").replace("’", "'").split())
    if not said:
        return None
    for pattern, answer in RULES:
        if re.search(pattern, said, re.I):
            return answer
    return None


def register_practice_help_actions(registry) -> None:
    """Registers practice_help (read only, his own words): the usual first steps for practice and learning troubles."""
    from core.assistant_actions import AssistantAction

    registry.register(AssistantAction(
        name="practice_help", domain="learning",
        description="Practice and learning troubles: sore fingertips from guitar, the F chord, buzzing strings, tuning, "
                    "chord changes, rhythm, reading music, motivation, time, forgetting what you read, a plateau, "
                    "quitting hobbies, reading more, distraction, age, drawing, bread that isn't improving, photography.",
        parameters={"type": "object", "properties": {"question": {"type": "string", "description": "his words"}},
                    "required": []},
        handler=lambda c, a: practice_help(c, str(a.get("question") or "")) or (
            "What's the trouble with your practice? I know sore fingers, chords, tuning, rhythm, motivation, time, "
            "forgetting what you learned and getting past a plateau."),
        prompt_arg="question", trigger_phrases=("my fingers hurt from guitar", "f chord", "strings buzz",
                                                "losing motivation to practice", "forget what i read")))
