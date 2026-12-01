# A business desk, a sharper local model, and verified building blocks

*From three videos Zac sent on 2026-11-29: an AI-run business (53 agents, every change approved, one page each
morning), distilling a big model's skill into a small open one (Qwen), and a "100x engineer" skill that splits work
into small blocks and verifies each. What each means for MIA, what exists, and the order to build. Written by Claude.*

## 1. A business desk (the AI-run business)

The video's business runs on four AI "executives": a CMO (posts and ads), a CRO (answers every lead in minutes,
books the call, follows up until they decide, spots who's ready to buy more, asks for reviews, wins back past
customers), a COO and CFO (delivery, support, invoices, payments, cash watched for anything odd), and a CEO (weekly
goals, each team's tasks). Nothing goes live until the owner approves it; every morning there's one page of what
came in and what went out.

**What MIA has already**: every action on an approval tier, nothing she reads granting her anything, email only
drafted (core/email_drafts.py); the business book (customers, quotes, orders, payments: core/business_book.py), the
Workshop ledger, business charges sorted (core/business_tagging.py), best customers and who's gone quiet
(core/best_customers.py), the morning briefing (weather and the day: core/morning_briefing.py), the weekly check-in,
missions, and the specialists (another session is building them).

**What's missing**, in the order to build it, everything drafted and nothing sent or charged on its own:

1. **The morning page's business part**: what came in (new customers, payments), what went out (quotes, orders
   delivered), what's waiting on him (quotes with no answer, orders due, payments late), and anything odd in the
   business's money. One section of the morning briefing, from the records, worked out in code.
2. **Leads answered fast**: a new lead (once the inbox work lands: core/email_inbox.py, in progress in another
   session) gets a drafted reply and a time to talk, for his press.
3. **Follow-up until they decide** (built 2026-11-30, core/quote_followups.py): a quote with no answer after a week
   gets a follow-up drafted, a last one at two weeks, then at three she lets it go and says so; MIA proposes each as
   a card for his yes, and he presses Send.
4. **Reviews and win-backs** (built 2026-11-30, core/customer_care.py): an order delivered gets a review request
   drafted three days on (not Etsy's own orders: Etsy asks its buyers itself); a regular gone quiet (already found)
   gets a note drafted, once in half a year; each a card for his yes, and he presses Send.
5. **Business cash watched** (built 2026-11-30, core/business_cash.py): a charge out of the business's pattern, a
   payment late, a month heading short, each against his own ledger; through the daily check `unusual`, the
   Business page's Money Watch and by voice ("how's the business money?").
6. **Ready to buy more** (built 2026-11-30, core/ready_to_buy.py): a customer's repeat orders and how recent,
   said as a score with why, and the next offer; on the Business page's customers and by voice ("who's ready
   to buy again?").
7. **Posts drafted** (built 2026-11-30, core/post_queue.py) from his finished builds and products, kept in a queue
   for his yes: one post a build, or a recipe's first; he copies it, posts it, and marks it posted or skips it.

## 2. A sharper local model (distillation)

MIA's model is Qwen 2.5 14B on his PC. Distilling trains it on examples of one skill done well by a stronger
"teacher", so it gets better at that skill and stays offline. MIA suits it: facts are worked out in code and the model
only routes and phrases, a narrow skill.

**The teacher can't be Claude**: Anthropic's terms don't allow Claude's outputs to train another AI model. Clean
teachers:
- **His own record**: every conversation, the tool MIA chose, and every time he corrected her
  (core/corrections.py, the turn traces). A correction is a labeled example about him.
- **A larger open model** whose licence allows training on its outputs (a bigger Qwen), run locally or rented.

**The steps**: (a) build the training set from his own record (safe now, nothing leaves the PC); (b) a fine-tune
(LoRA) of Qwen on it, on his graphics card if it has the memory, else a rented one; (c) the live checks
(tests/live_model_check.py) and the model bench (data/model_bench_cases.json) run on old and new, and the new one is
kept only if it's better. Q-0022 asks him whether to start.

## 3. Verified building blocks (the "100x engineer" skill)

The skill splits coding work into small blocks, verifies each formally, then checks they fit. Every change to MIA
already gets the full test suite, a separate Fable review and the documentation checks. What to take from it:
**whole-range checks** for the calculators and simulators: every size, every height, asserting what must always
hold, rather than a few sizes picked by hand. The first is in tests/test_wall_sim.py (every wall from 8 to 24 ft at
each height: never more than 16 in between studs, the plate joints on the wall); it found a dropped layout stud the
picked sizes missed. Next: the house calculator (every size from 12 x 12 to 60 x 120: no blank sizes, every board
length a stock length, the cut list adding up) and the shed and deck drawings. The skill itself isn't installed: a
third-party skill runs inside the coding session on his PC, so any one would be read in full first.
