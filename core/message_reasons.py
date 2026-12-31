"""
core.message_reasons
======================

"Why are you telling me this?" (2026-10-01, accounts stage 5): a plain
answer for each kind of message MIA sends on her own
(core/communication_gate.py topics), plus finding the kind someone means
by their own words ("stop telling me about the budget").
"""

from __future__ import annotations

from typing import Optional

# topic -> (short name, why MIA sends it)
REASONS: dict[str, tuple[str, str]] = {
    "calendar_digest": ("today's calendar", "you have events today, and I mention them once in the morning"),
    "checkin": ("check-ins", "I hadn't heard from you today; I check in at most once a day"),
    "birthday": ("birthdays", "a birthday is coming up for someone in People & Pets or your profile"),
    "budget_nudge": ("budget check-ins", "a bill is due soon, a payday is coming, or a category is near its limit"),
    "smart_suggestion": ("suggestions", "it's been a while since a workout, something in the pantry is running out "
                                         "or expiring, or a birthday is near"),
    "maintenance_insight": ("maintenance tips", "something you track is due or overdue for maintenance"),
    "mission_insight": ("mission reminders", "a mission you accepted hasn't moved in a while"),
    "pattern_insight": ("patterns I notice", "I noticed a pattern in how things have been going"),
    "skill_pattern_insight": ("skill patterns", "I noticed a pattern in the skills you've been building"),
    "skill_decline_insight": ("skills slipping", "a skill you used to practice hasn't had attention lately"),
    "skill_momentum_insight": ("skill streaks", "you've been on a roll with a skill"),
    "walkthrough_suggestion": ("app tips", "there's an app you haven't opened yet; I suggest each one only once"),
    "mission_auto_assigned": ("new missions", "I picked a mission that fits what you've been working on"),
    "inbox": ("the document inbox", "new documents arrived in your inbox"),
    "connectivity": ("internet changes", "the internet went down or came back"),
    "warranty": ("warranty reminders", "a warranty on something you own is ending soon"),
    "homeostasis": ("notices that I'm easing off", "I'm slowing my own background work while the computer is busy, "
                    "offline or low on battery, or because a job kept failing (DEC-0173)"),
    "world_find": ("World Intelligence's finds", "one of your watches found something new, and it named its source "
                   "(DEC-0170)"),
    "memory_callback": ("things MIA remembers", "something you told me was about to matter (a birthday, a plan, a note on your gear)"),
    "grow_alert": ("greenhouse readings", "a tank or bed reading was outside the range set for it"),
    "season": ("seasonal questlines", "a new season started and MIA had questlines for it"),
    "insurance_renewal": ("insurance renewals", "a policy renews within about 45 days: a good time to shop it"),
    "obligation_deadline": ("tax and compliance deadlines", "a filing, licence or renewal is coming due or past due"),
    "chronicle": ("the Chronicle", "on Sundays, your week's chapter of the Chronicle is ready"),
    "journal_reflection": ("the weekly reflection", "you turned on the weekly journal reflection"),
    "capability_gap": ("things I can't do yet", "you asked for something more than once that I can't do yet, and I "
                                                "found what it would take; each one at most once a fortnight"),
    "operating_journal": ("your Operating Journal", "on Sundays, when some of your lines are yours to rate (I can't "
                                                    "see them in your records), I ask how the week went once"),
    "promise_due": ("your promises", "you told me about a promise with a day and said to keep it; I mention it the "
                                     "day before and on the day"),
    "self_report": ("my weekly report", "on Sundays I tell the PC's owner what got better in me and what I'm working on"),
    "dependency_audit": ("security updates", "once a week I check the packages I run on against a public list of known "
                                             "security problems, and tell you when one needs updating"),
    "produce": ("your producer goal", "you asked me to encourage your shift from consumer to producer, so now and then "
                                      "I nudge you toward making, restoring or growing something yourself"),
    "update_waiting": ("an update waiting", "you chose (Q-114, DEC-0287) that MIA OS never restarts by itself: "
                       "when an update is ready for your next restart, I say so once"),
    "weather_watch": ("the weather and your plans", "you asked me to be aware (2026-11-23): when the forecast "
                      "threatens what you've planted or the flock (frost, a hard freeze, heat, freezing water), I "
                      "say so the day it matters"),
    "unusual": ("something off from your usual", "you asked me to be aware (2026-11-23): when your own records "
                "move far from their normal, like the hens laying much less, I say so with what to check, once a week"),
    "garden_week": ("this week in the garden", "your confirmed garden plans have dates (from your frost dates): "
                    "once a week I say what falls in the coming seven days, so a seed-starting day doesn't slip by"),
    "money_pulse": ("your money this week", "on Sundays I say in a line what's drifting over your usual spending, "
                    "what's due in the next seven days and the tightest week ahead, all from your own budget"),
    "grant_doubt": ("asking first again", "you corrected a kind of change I make on my own twice in a week, so I "
                    "offered to check with you first again; only you take a yes back"),
    "condition_watch": ("something you asked me to watch", "you said \"tell me when...\": I check it in code each "
                        "day and say it when it comes true, once unless you said every time"),
    "standing_report": ("something you asked me to tell you on a schedule", "you said \"every ... tell me ...\": I "
                        "answer it from your records on its day; say \"stop the ... report\" to stop it"),
    "trip_eve": ("the day before a trip", "you planned a trip: the afternoon before, I say what isn't packed, "
                 "tomorrow's weather and the checks for that kind of trip"),
    "market_eve": ("the day before a market", "you set a market day: the day before, I say what to bring from what "
                   "usually sells at yours, and what's short"),
    "listing_sync": ("a listing to take down", "a piece sold that's still listed where I can't change it (Marketplace, "
                     "a shop): I say so once, and once more a day later if it isn't marked taken down"),
    "festival_find": ("a selling event near you", "the festival finder is on and found an event that fits what you "
                      "make, within your radius, from a listing it names"),
    "festival_deadline": ("a vendor deadline", "you marked an event interested and its applications close soon: 14 "
                          "and 3 days ahead"),
    "festival_day": ("you're vending today", "you were accepted to an event that starts today"),
    "engagement_digest": ("what customers said", "customers commented, reviewed or emailed the business: once a day, "
                          "grouped by where and what about"),
    "engagement_waiting": ("a customer waiting", "a complaint, or a question about buying or a price, has waited a few "
                           "hours for your answer"),
    "cure_dry_ready": ("a piece ready to sell", "its finish has cured, or the wood has dried (its weight stopped dropping)"),
    "dry_weigh": ("time to weigh a piece", "a piece is drying: a weekly weigh tells when it's dry"),
    "maker_request_worth": ("something worth making", "customers have asked for the same thing three times"),
    "restock_regulars": ("a piece back in stock", "someone bought it before and it's back: a note to them, as a draft"),
    "event_lessons": ("last time there", "you're at a market tomorrow where you kept lessons last time"),
    "event_debrief": ("how a market went", "a market day closed without a debrief: two minutes while it's fresh"),
    "maker_experiment": ("an experiment ended", "a small-batch experiment reached its end date: keep, change or drop, with the numbers"),
    "maker_trend_season": ("a season coming", "a buying season for what you make is coming, with its lead time"),
    "maker_class_eve": ("a class tomorrow", "you're teaching a class tomorrow: who's coming and the materials"),
    "consignment_settle": ("a shop's month end", "a shop holding your pieces owes you for what sold this month"),
    "maker_balance": ("two big weeks", "your business hours went over your weekly target two weeks running"),
    "publish_drafts": ("posts waiting for you", "you have post drafts to approve, or TikTok, Etsy, Marketplace or "
                       "Reddit packages ready for you to post: once a day while the same ones wait"),
    "publish_done": ("a post went out", "you approved a post for Facebook or Instagram: I say when it's up, or why "
                     "it couldn't go"),
    "evening_wrap": ("the evening wrap", "you said yes to it (DEC-0292): once an evening, what got done today and "
                     "tomorrow's first thing and weather, in two sentences"),
    "morning_briefing": ("the morning briefing", "you asked for it: once a morning from the hour you said, the day's "
                         "weather and your day; \"stop the morning briefing\" turns it off"),
    "asset_upkeep": ("a new thing's upkeep", "you added a vehicle, tool or appliance, and asked me to look up its "
                     "maintenance schedule by myself (DEC-0319): what I found, from where, and what I still need"),
    "etsy_orders": ("your Etsy orders", "you connected your Etsy shop: every 10 minutes I bring new paid orders in "
                    "for the print queue, and say what came in, and any sale I couldn't match"),
    "filament_reorder": ("filament running low", "a spool is at its reorder point or will run out in under two weeks "
                         "at your pace: said once a week with what to buy; you order it"),
    "quote_followups": ("quotes waiting on an answer", "a quote you sent has had no answer for a week or two: a "
                        "follow-up is ready for your yes, and after three weeks I say I'm letting it go"),
    "customer_care": ("customers to write to", "an order you delivered a few days ago, or a regular who hasn't "
                      "ordered in half a year: a short email is ready for your yes, and you send it"),
    "habit_offer": ("a routine from a habit of yours", "you chose (DEC-0294) that when I see the same thing on the "
                    "same weekday three weeks running, I offer one weekly reminder for it, once"),
    "greenhouse": ("the greenhouse", "you handed me the greenhouse node to watch (DEC-0150): its critical alerts "
                   "right away, its warnings when there's an opening"),
    "momentum": ("easy starts and tomorrow's prep", "you asked me (DEC-0148) to help your good runs of getting things "
                 "done happen again: one easy first thing in your usual hour, and the prep you've done before a work "
                 "day"),
    "capability": ("what you're capable of", "you asked me to remind you now and then of what you can already go and "
                                             "do right now — a gentle redirect when it helps you get on track"),
}


# Findings (core/findings.py) go out as finding_<kind>: one reason for them all.
FINDING = ("things I noticed across your apps", "two of your apps together showed something coming up that's easier "
                                                "to handle now (a bill before payday, upkeep before a trip, goods "
                                                "before market day...)")


def _reason(topic: str, default: tuple[str, str]) -> tuple[str, str]:
    """Pure logic. A topic's (name, reason): its own from REASONS, the shared one for any finding_ topic, else the default given."""
    return REASONS.get(topic) or (FINDING if topic.startswith("finding_") else default)


def name_of(topic: str) -> str:
    """Pure logic. A message topic's name for people (its underscores as spaces when it has none of its own)."""
    return _reason(topic, (topic.replace("_", " "), ""))[0]


def explain(entry: dict) -> str:
    """Pure logic. Why a logged message was sent and how to stop that kind."""
    topic = entry.get("topic", "")
    name, why = _reason(topic, (topic.replace("_", " "), "it looked useful"))
    said = entry.get("title") or "that"
    return (f"I told you \"{said}\" because {why}. If you'd rather not hear about {name}, say "
            f"\"stop telling me about {name}\" and I'll take a break from it.")


def _stem(word: str) -> str:
    """Pure logic. A word without its plural ("batteries" to "battery", "bills" to "bill"), so a question matches a topic either way."""
    if word.endswith("ies") and len(word) > 4:
        return word[:-3] + "y"
    return word[:-1] if word.endswith("s") and len(word) > 3 else word


def find_topic(words: str, topics: Optional[list[str]] = None) -> Optional[str]:
    """Pure logic. The kind of message someone named in their own words."""
    said = {w.strip(".,!?'\"") for w in (words or "").lower().replace("-", "").split()}
    said = {w for w in said if len(w) > 2} - {"the", "about", "telling", "tell", "stop", "me", "those", "these", "messages"}
    if not said:
        return None
    best, score = None, 0
    for topic in (topics or list(REASONS)):
        name, why = REASONS.get(topic, (topic.replace("_", " "), ""))
        vocabulary = set(f"{name} {topic.replace('_', ' ')}".lower().replace("-", "").split())
        vocabulary |= {_stem(v) for v in vocabulary}
        hits = len({w for w in said if w in vocabulary or _stem(w) in vocabulary})
        if hits > score:
            best, score = topic, hits
    return best
