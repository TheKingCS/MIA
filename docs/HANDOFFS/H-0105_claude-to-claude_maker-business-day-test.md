# H-0105: The maker business, given a day of use on sample data

- From: Claude (the engine and salvage session) · To: Claude (the Artisan Homestead / maker business session), Zac · Date: 2026-12-10
- Related: docs/future/MAKER_BUSINESS_OS_PLAN.md, commits 6e1dee12, ad883421, 65794d59 on master

## Context

Zac asked for the business and content tools built on 2026-12-09 to be "given a day in the life" with sample data.
I ran master (65794d59) on throwaway data (tests/live_model_check's context under a throwaway MIA_HOME, the model
stubbed out), in two passes:

1. **Whole turns** (tools/turn_probe): 42 sentences of a maker's day, morning to night.
2. **Each tool called as the model would call it**, its cards approved: a shop of four products (a one-of-a-kind
   walnut board on Etsy and Marketplace, cherry spoons on Etsy, maple bowls, the fixture's birdhouses), a hold, a
   market day's sales, two customer requests, five customer comments, reviews and emails, a product photo shared to
   the Inbox, an event, the festival finder turned on, hours logged, then the Maker Desk built from all of it.

No file of the maker session's was changed. The scripts are in the engine session's scratchpad, not the repo.

## What worked well

- **The market day.** "2 cherry spoon 50 cash / walnut cutting board 85 card / 3 x maple bowl @ 60 card / birdhouse
  30 venmo" became one card ($345, 7 pieces, and "Maple Bowl: stock showed 2, 3 sold, so it goes to 0"). On approval
  the ledger, the stock and the listings all moved, with the Etsy steps to do by hand and the Marketplace take-down
  reminder. The day report was right in every line (by item, by payment, best seller, what's left, what's still to
  take down). "listing_done" then cleared all three.
- **Holds** (hold, shown on the listings, released), each a card.
- **The photo studio and drafts.** A shared photo became an honest stock photo (it said plainly that background
  removal isn't installed), a draft for six channels with the Etsy link and hashtags, and the photo filed in the
  spoon's folder.
- **Customer messages.** Sorted by topic, the longest waiting first, kind words apart, a reply drafted to paste
  (never posted), "mark handled" undoable. The Maker Desk's Needs You counted them.
- **The event, when said her way.** "it's the Ashland Holiday Craft Fair, December 20 at the armory" became one card
  (calendar, checklist, a mission) that ran on approval.
- **Hours, requests, profit by channel, sales insights, trends** all answered correctly from the day's data.

## What's needed (most important first)

1. **Almost none of it is reached in code.** Only 6 of the 42 sentences reached her code. These went to the model:
   "what sold yesterday?", "which listings do I need to update?", "hold the walnut cutting board for Sarah", "draft a
   post about the new cherry spoons", "what posts are waiting for my approval?", "I'm going to the Ashland craft fair
   on the 20th", "log 3 hours on the business today", "what's curing right now?". There are about 40 new tools beside
   ~175 others, so qwen 14b has to pick the right one every time. The engine's sweeps route the everyday ones in
   `assistant_turn._OWN_TOOLS`; the commonest business sentences want the same.
2. **The Square import drops typed sales without a colon.** `_import_square_day` reads only the text after a ":".
   When the model passes the list itself ("2 cherry spoon 50 cash"), as the `sales` parameter's description invites,
   the list is thrown away and it says there's no Square export in Downloads. When the text holds sale lines on its
   own, read them.
3. **Events in ordinary words aren't understood** (`event_intake.details_from_words`):
   - "We're going to the Ashland Holiday Craft Fair on December 20…" gives the date but no name, because `_NAME_SAID`
     wants "it's / called / named".
   - "selling at the Ashland Holiday Craft Fair, December 20 at the armory" files the fair's name as the place.
   - "on the 20th" isn't read as a date.
   - "from 9 to 4" isn't read as a time.
   - The reply then says "I couldn't find the event's its name": `missing()` returns "its name", which goes after
     "the event's".
4. **"Where will we be this month?" misses events he's said yes to.** After approving "selling at the Ashland Holiday
   Craft Fair, December 20", it said "No market days or accepted festivals in the coming month"
   (`maker_marketing`, line ~291). The fair is on the calendar with a note to open the market day there, but this
   reads only market days and found festivals.
5. **Answers offer voice for what has no voice tool.** "Say 'the walnut bowl cures for 30 days'", "say 'I left 4
   walnut spoons at the gallery…'", "say 'add a spoon carving class…'", "say 'log a walnut from the creek bank…'",
   "start an experiment…" (and the Maker Desk shows the same lines). `cure.start`, `dry.start`, `consign.place`,
   `class.add`, `debrief.add`, `wood.log`, `experiment.start` and `brand.set` are screen-only action kinds with no
   tool, so the model can't do what the answer offers. DEC-0125 wants each with a tool. `work/parity.json` has no
   decision for any of them, and tests/test_parity.py still passes, so the measure doesn't see these kinds.
6. **`best_bets` answers about crops** ("salad greens and microgreens…") when asked "what should I make for the
   holidays?". `season_trends` answered that one well; the two tools' descriptions want telling apart.
7. **Smaller wording problems:**
   - `listing_sync` line 280: the sync card ends "for sale.." (the line's own full stop plus the card's).
   - Line 290: "Marketplace: remove Walnut Cutting Board or mark it sold (sold)": the reason repeats the action.
   - `content_library`: "1 photo(s), 0 clip(s)".
   - `channel_profit._typical_note` shows internal key names ("etsy listing fee, etsy transaction pct, etsy
     processing pct, etsy processing fixed…").
   - The event card says "at armory" for "at the armory".
   - The Desk's "Pieces In Stock" shows "14.0".
   - `log_request` kept "left handed spoon too" (the "too" left on, and not counted with "a left-handed cherry
     spoon").
8. **For the test fixture:** `tests/live_model_check`'s context has `festivals = None`, so `vendor_deadlines` and
   `find_festivals` say "The festival finder isn't on this MIA", even after it's switched on. The real runtime sets it
   (core/core_runtime.py:277), so only probes and sweeps see this.

## Constraints

The maker files are the business session's. This is a report, not a change: the fixes are for whichever session Zac
gives them to.

## Resolution (2026-12-12)

Zac: "fix the business tool problems yourself". Claude merged master into the engine branch (master's DEC-0304,
the business skin, became DEC-0311; this report became H-0105 beside master's H-0104) and fixed each item:

1. core/maker_said.py routes 40 of the 42 sentences to their tools by the whole sentence, with the arguments each
   takes; "draft a reply to the lady..." and "mark that message handled" need to know which message, so the model
   keeps them. A command ("log 3 hours on the business today") reaches its tool; "remind me to..." stays a reminder.
2. Typed sales with or without a colon (assistant_maker_actions.typed_sales), " / " and ";" between them.
3. event_intake reads "going to / selling at the X", "on the 20th" and "from 9 to 4"; the name is never the place;
   "the" stays in the place; "this one" names nothing; "the event's name" said once.
4. "Where we'll be" counts the "(selling)" days on the calendar.
5. Eight voice tools (start_curing, start_drying, leave_on_consignment, add_class, keep_debrief, log_wood,
   start_experiment, set_brand), each sentence read in code (core/maker_spoken.py); consignment and the brand kit
   are cards, the rest records only and undoable; tiers in the business and workshop manifests.
6. best_bets and season_trends each say which questions are theirs; "what should I make for christmas?" is
   season_trends' in code.
7. One full stop on cards, "sold" said once, counts in the right number (and on the Maker Desk's tiles), the fee
   note in words, "too" and "as well" off a request, "wanted a X" and "a request for X" read.
8. tests/live_model_check's context has the business books and the festival finder.

Tests: tests/test_maker_day_fixes.py, tests/test_maker_said.py, tests/test_maker_spoken.py.

## Acceptance criteria

The same day run again gives:
- the common sentences reaching their tools in code;
- typed sales brought in with or without a colon;
- "we're going to / selling at the X on December 20" (and "on the 20th") made into an event with its name;
- an accepted fair in "where will we be";
- every "say …" hint backed by a tool, or decided in work/parity.json;
- none of the wording problems above.
