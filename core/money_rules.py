"""
core.money_rules
==================

A household's money rules of thumb, in code (a money sweep, 2026-12-02: each went to the model). A
hundred-and-nineteenth mixed sweep (2026-12-16) put `TROUBLES` last: money troubles said as they are (behind on a
bill or the rent, insurance gone up, card debt, groceries, a bill not recognized, a late paycheck, an overdraft or a
bounced check, saving up, a credit score, owing taxes, a lost or misused card, budgeting, a debt collector, feed
prices, a phone or internet bill, a late fee, paying a loan off early, eating out, a vet or hospital bill, his own
subscriptions and energy bills from his records, a raise); US programs only in the US. A hundred-and-twenty-first
sweep (2026-12-16) added shopping and errands said as they are to `TROUBLES`, and a store refusing his return to
`TROUBLES_FIRST`, before the shop's own returns policy. A content sweep
(2026-12-12) put `CONTENT` after `GROWTH`: how often and what to post, hashtags, reels, the time to post, captions,
filming, a camera, a time-lapse, YouTube, TikTok, Pinterest, Facebook, a blog, a content calendar and batching,
phone photos and editing, video editing, music and its rights, the process, comments, engagement, ads, influencers
and going live (growing an Instagram and the newsletter stay `MARKET`'s). A maker business
sweep (2026-12-12) put `GROWTH` after `ONLINE`: batching, working faster, time, burnout, hours, quitting a job,
scaling, hiring and an apprentice, teaching and pricing classes, galleries, consignment, wholesale, line sheets and
a minimum (`_wholesale_min`, in his currency), commissions and a contract, protecting designs, insurance, goals, a
plan, what earns and what to stop, raising prices, the holiday rush and slow season, press and juried shows. An online shop
sweep (2026-12-12) put `ONLINE` after `SHIPPING`: listing titles, tags and search, descriptions, photos, video, ads,
Etsy's fees (`_etsy_fees`, craft_rules' answer), the first sale, reviews and a bad one, setting up and naming a
shop, the About section, listing often, renewing, Star Seller (`_star_seller`), vacation mode, sales and coupons,
custom orders, their price and deposit (`_deposit`), refunds and hard customers, messages, a brand, a maker's
story, Amazon Handmade, a website, repeat buyers, what to make next and digital downloads. A shipping sweep
(2026-12-12) put `SHIPPING` first of all: shipping a board, fragile pieces, candles, soap, a knife (`_us_rule`),
furniture and framed work, the box, pricing shipping, free shipping, the cheapest way and the Postal Service's
services (US only, else `_SHIP_ELSE`), labels, weighing, dimensional weight, abroad, insurance, a lost or broken
parcel, returns, packaging, a thank-you note, processing time, faster, a PO box, reused boxes and supplies. A bookkeeping sweep
(2026-12-12) put `BOOKS` first of all: a small maker's books, cost of goods, inventory, deductions, mileage, a
separate account, a sole proprietor, a DBA, an EIN, Schedule C, a 1099-K, Etsy income and sales tax, a hobby, a
resale certificate, records, depreciation and Section 179 (`_min_item`, its figure in his currency), paying
yourself, margin, an hourly rate, a P&L, break-even and an accountant (tax rules for the US only, else
`_BOOKS_ELSE`). A market sweep
(2026-12-12) put `MARKET` before everything: selling at an honor stand, a CSA, finding and keeping customers, pricing
produce, a market's booth, cards and the cash float (`_float`, in his currency), display, restaurants, stores,
wholesale, a craft fair, an email list and Instagram, a name, a logo, product photos, selling online and shipping, a
complaint, a discount, whether a market day was worth it, tracking sales, how much to bring, firewood and honey;
selling and labeling soap went to `LOCAL` (the US rule there). A rules and permits
sweep (2026-12-12) put `LOCAL` first: chickens in town, selling at a farmers market and its insurance, permits for a
well, a septic, solar and a pond, rainwater's legality, an RV and a tiny house on the land, zoning and finding it,
property lines, a survey before a fence, right-to-farm, a rooster and the neighbors, animals per acre, a burn
permit, butchering at home, selling plants, a crafts business license and a fair's sales tax, a farm's records,
registering with the USDA, grants and selling honey (US rules only in the US, else `_LOCAL_ELSE`). `money_rule`
answers by what his words ask (`RULES`, each needing its own subject): an emergency fund (with his own month's spending
from the budget when he has logged it: `emergency_fund`), the 50/30/20 split, the tax on side income (the US figures
only where his country is the US, else his country's tax office), and selling eggs or baked goods from home (cottage
food rules, by state); starting a side business and keeping its books; and (a sweep, 2026-12-03) retirement savings,
a 401(k) and an IRA, debt or savings first, building credit and a good score, the house and the rent he can afford,
making a budget, groceries, tipping and an LLC's cost (US figures only in the US).
A land and starting sweep (2026-12-12) adds a farm as a business: a farm tax ID, a farm stand, selling meat, an
inspected processor, farm insurance, a farm LLC, farm records and a homestead exemption (US rules only in the US,
else `_FARM_ELSE`, the country's own offices).
And (a second money sweep, 2026-12-11, the last rows) tax on side income asked any way, paying off debt faster and the
snowball, a credit report and a freeze, compound interest, a Roth IRA and Roth or traditional, index funds and
starting to invest, business deductions, a sinking fund, groceries, a homestead's costs, buying or leasing, escrow,
refinancing, homeowners insurance, an umbrella policy, a deductible, spotting a scam, identity theft, a will, a
living trust and a farm tax exemption (US rules only in the US).

Usual rules, said as such; his own figures and his state's rules come first. Read only.
"""

from __future__ import annotations

import re
from datetime import date, timedelta
from typing import Optional

from core.logger import get_logger

log = get_logger(__name__)

DAYS_LOOKED_BACK = 90  # his last three months of expenses make "a month" of his own
MIN_DAYS = 30  # never fewer: a week of groceries is no month


def emergency_fund(context, words: str = "", today: Optional[date] = None) -> str:
    """For "how much should I have in an emergency fund?": 3 to 6 months of expenses, said in his own money when the
    budget holds his expenses (the last three months, or the days since his first in them, at least 30), else the
    rule and how to get his figure."""
    from core.region import money

    rule = ("An emergency fund is 3 to 6 months of your must-pay expenses (housing, food, utilities, insurance, debt "
            "payments), in savings you can reach in a day; 6 or more with one income, irregular or self-employed "
            "income, or animals and a homestead that can need a vet or a pump on short notice. Start with one "
            "month, then build it before investing.")
    budget = getattr(context, "budget", None)
    if budget is None:
        return rule
    today = today or date.today()
    try:
        went = budget.total_expenses((today - timedelta(days=DAYS_LOOKED_BACK)).isoformat(), today.isoformat())
    except Exception:  # noqa: BLE001  a budget that can't be read is the rule alone
        log.exception("Couldn't read the budget's expenses")
        went = 0
    if not went:
        return rule + " Log your expenses and I'll put your own figure on it."
    # a new budget's few weeks are its own span, never spread over three months (the review, 2026-12-02)
    start = today - timedelta(days=DAYS_LOOKED_BACK)
    days = DAYS_LOOKED_BACK
    try:
        dates = [date.fromisoformat(str(e.date)[:10]) for e in budget.all_expenses() if str(e.date or "")[:10]]
        first = min((d for d in dates if start <= d <= today), default=None)
        if first is not None:
            days = max(MIN_DAYS, (today - first).days + 1)
    except Exception:  # noqa: BLE001  no dates to read: the three months
        days = DAYS_LOOKED_BACK
    month = went / (days / 30.4)
    span = "the last three months" if days >= DAYS_LOOKED_BACK - 7 else f"from the last {days} days logged"
    return (f"Your logged spending runs about {money(month, ',.0f')} a month ({span}), so 3 to 6 months "
            f"is about {money(month * 3, ',.0f')} to {money(month * 6, ',.0f')}. " + rule)


# the US figures, said through core.region.money (`side_tax`)
_TAX_US = ("In the US: income from selling eggs, goods or side jobs is taxable once it's a profit (sales less what it "
           "cost you), and over {floor} of net profit a year also owes self-employment tax, about 15.3%, on top of "
           "income tax. Set aside about 25 to 30% of the profit, pay it as quarterly estimates (Form 1040-ES) once you "
           "expect to owe {quarterly} or more, and keep every receipt: feed, supplies, mileage and a share of tools "
           "count against it. A tax preparer is worth it the first year.")
_TAX_ELSE = ("Side income is usually taxable once it's a profit (sales less what it cost you). Keep every receipt, set "
             "aside a share of the profit as you go (a quarter is a common cushion), and check your country's tax "
             "office for the threshold and how often to pay.")


def side_tax(context, words: str = "") -> str:
    """For "how much should I set aside for taxes on my side income?": the US figures where his country is the US
    (`core.region.country_of`, the dollar figures through core.region.money), else the general rule and his
    country's tax office."""
    from core.region import country_of

    try:
        country = country_of(context)
    except Exception:  # noqa: BLE001  no settings: the general rule
        country = ""
    if country != "US":
        return _TAX_ELSE
    from core.region import money

    return _TAX_US.format(floor=money(400, ",.0f"), quarterly=money(1000, ",.0f"))


_FOOD_ELSE = ("Selling food you make or raise is ruled by each country (and often each region) differently: your local "
              "food safety authority or agriculture department has what's allowed from home and what needs a license.")


def _us_rule(text: str, elsewhere: str = _FOOD_ELSE):
    """Pure logic. A rule said only where his country is the US (states' rules), else `elsewhere`, his country's own
    office's (`core.region.country_of`; firewood's is forestry's, never food's: the review)."""
    def say(context, words: str = "") -> str:
        """The US rule, or the pointer to his country's food authority."""
        from core.region import country_of

        try:
            country = country_of(context)
        except Exception:  # noqa: BLE001  no settings: the general pointer
            country = ""
        if country == "US":
            return text
        return elsewhere
    return say


_QUARTERLY_ELSE = ("Your country's tax office sets its own dates and rates for self-employed income: ask it, or tell me the "
             "rule and I'll work your figures.")

# (what his words ask, the answer or a function of (context, words)), checked in order; each needs its own subject
_NOT_HIS_COUNTRY = ("That one's ruled by your country's own system: its tax or consumer agency has the figures for where "
                     "you live.")

_FARM_ELSE = ("A farm's business rules (registration, tax numbers, selling meat, exemptions) are your country's and "
              "region's own: your tax office and agriculture department have them.")

_LOCAL_ELSE = ("Building, land use and animal rules are set where you live: your council's planning or building office "
               "has them for your address, and your agriculture department the farm side.")

# the rules a homestead runs into: zoning, permits, animals in town, a rooster, neighbours and selling at a market or
# fair (a rules and permits sweep, 2026-12-12: 27 of 40 went to the model, and selling honey and a septic's and solar's
# permits got "Compliance isn't kept"), checked first; US rules only in the US (`_us_rule`), else `_LOCAL_ELSE`
def _float(context, said: str = "") -> str:
    """The cash float for a market day, in his currency (`core.region.money`): about 100 to 150 in small notes."""
    from core.region import money

    return (f"A market float: about {money(100, ',.0f')} to {money(150, ',.0f')} in small bills and coins, mostly the "
            "two smallest notes (most people pay with a bigger one), in a locked box or an apron that stays on "
            "you. Price in round numbers (whole or half amounts, tax included) so change is easy, count the float "
            "before and after, and take cards too: many shoppers carry no cash.")


_BOOKS_ELSE = ("Tax and business-registration rules are your country's: its tax office's guide for the self-employed "
               "has them, and a local accountant can check your case.")


def _min_item(context, said: str = "") -> str:
    """Section 179 and the small-item rule, the figure through `core.region.money` (US only)."""
    from core.region import country_of, money

    try:
        country = country_of(context)
    except Exception:  # noqa: BLE001
        country = ""
    if country != "US":
        return _BOOKS_ELSE
    return ("Section 179 (US) lets a business deduct the whole cost of equipment (a tool, a machine, a computer) in the "
            "year it's bought and put to use, instead of depreciating it over years, up to your business's profit. "
            f"Smaller items, up to about {money(2500, ',.0f')} each, can simply be expensed under the de minimis rule. "
            "Deducting it all now lowers this year's tax; spreading it helps more if your income will rise. If you sell "
            "the tool later, some of that deduction comes back as income. Ask an accountant for a big purchase.")


_SHIP_ELSE = ("Your country's post office lists its parcel services, sizes and what may be mailed: compare its rates "
              "with the couriers' online before you choose.")


# Shipping and packing handmade goods (a shipping sweep, 2026-12-12: 39 of 40 went to the model and processing time
# got canning's), checked before `MARKET`'s one general shipping row. Carriers' prices change, so none is said as
# fixed; the US Postal Service's services are said only in the US (`_us_rule`, else `_SHIP_ELSE`).
SHIPPING = (
    (r"\bship\w*\b[^?]*\b(?:cutting )?boards?\b|\bpack\w*\b[^?]*\bboards?\b[^?]*\bship\w*",
     "Shipping a cutting board: oil it a day or two before so it isn't tacky, wrap it in kraft paper (or a cloth bag) "
     "so it doesn't scuff, then a layer of bubble or corrugated wrap, in a box about 2 in bigger all round with paper "
     "packed in the gaps so it can't slide. Shake the closed box: nothing should move. Boards are heavy, so weigh the "
     "packed box before you set the shipping price."),
    (r"\b(?:ship|pack)\w*\b[^?]*\b(?:bowls?|pottery|ceramics?|mugs?|glass|fragile|breakables?)\b"
     r"|\b(?:bowls?|pottery|ceramics?|mugs?|glass|fragile|breakables?)\b[^?]*\b(?:ship|pack)\w*",
     "Packing something fragile (a bowl, pottery, glass): wrap it in two or three layers of bubble wrap, stuff any "
     "hollow with paper, and box it with 2 in of packing all round so it touches no wall. Then double-box: put that box "
     "in a bigger one with 2 in more padding. Shake it: nothing should move or rattle. Mark it fragile, but pack as if "
     "nobody will read that, and insure it for what it's worth."),
    (r"\bship\w*\b[^?]*\bcandles?\b|\bcandles?\b[^?]*\bship\w*",
     "Shipping candles: wrap the jar in bubble wrap, put the lid on (tape it), and box it with padding so it can't "
     "move. In summer, wax can soften in a hot truck: use a higher-melt wax, ship early in the week so it doesn't sit "
     "over a weekend, choose the faster service in heat waves, and tell buyers a little sweating is normal."),
    (r"\bship\w*\b[^?]*\bsoaps?\b|\bsoaps?\b[^?]*\bship\w*",
     "Shipping soap: fully cured bars only, each wrapped (paper band, box or shrink wrap) so the scent and labels stay "
     "clean, packed snug so the corners don't chip; a small padded mailer works for one or two bars, a box for more. "
     "Soap is heavy for its size, so weigh it packed before setting the shipping price."),
    (r"\bship\w*\b[^?]*\b(?:knife|knives)\b|\b(?:knife|knives)\b[^?]*\bship\w*|\bmail\w*\b[^?]*\b(?:knife|knives)\b",
     _us_rule("Shipping a knife (US): the Postal Service allows ordinary fixed blades and folders (switchblades "
              "and gravity knives only in limited cases): sheath it or wrap the edge with cardboard and tape so it "
              "can't cut through, pack it snug in a sturdy box (never a soft mailer), and nothing on the outside "
              "should say knife. Shipping abroad, check that country's rules first; many limit blades.",
              "Shipping a knife: sheath it or wrap the edge with cardboard and tape so it can't cut through, pack it "
              "snug in a sturdy box, never a soft mailer. Whether knives may be mailed at all is your post office's "
              "rule, and each country you ship to has its own.")),
    (r"\bship\w*\b[^?]*\b(?:furniture|chairs?|tables?|benches?|dressers?|cabinets?|large|big)\b|\bfreight\b",
     "Shipping furniture or something big: small pieces (a stool, a small chair) can go as a big parcel if it's under "
     "the carriers' size limit (length plus girth): wrap it in blankets or foam, corner protectors, and a double box "
     "or a crate. Bigger pieces go by freight (LTL), on a pallet or in a crate, through a freight broker or a "
     "furniture shipper; get quotes, since it can cost as much as the piece. Many makers offer local delivery or "
     "pickup for furniture instead, and price shipping on a quote."),
    (r"\bship\w*\b[^?]*\b(?:framed|frames?|art|prints?|paintings?)\b",
     "Shipping a framed piece: tape an X of painter's tape across the glass (it holds pieces if it breaks), corner "
     "protectors on all four corners, cardboard over the face, then bubble wrap, in a box with 2 in of padding all "
     "round. Bigger or valuable work goes in a double box or a mirror box, insured."),
    (r"\b(?:what )?box(?:es)? size\b|\bwhat (?:size|kind of) box\b|\bbox\b[^?]*\bfor shipping\b",
     "The right box: about 2 in bigger than the item on every side, room for padding but no empty space for it to "
     "shift. Too big costs more (carriers charge by size as well as weight) and lets it move; too tight and a knock "
     "goes straight to the piece. A few sizes that fit what you make most, bought in bundles, keep it simple."),
    (r"\bhow much\b[^?]*\bcharge\b[^?]*\bshipping\b|\bshipping\b[^?]*\b(?:price|cost|calculat\w*)\b"
     r"|\b(?:calculat|figur)\w*\b[^?]*\bshipping\b",
     "Pricing shipping: pack one of each kind of piece, weigh it and measure the box, and look up the rate to a far "
     "zone (the farthest you ship) on the carrier's site; that, plus the box and packing, is your shipping cost. "
     "Charge that at cost, or put part or all of it in the price. Recheck when carriers raise rates (usually once or "
     "twice a year)."),
    (r"\bfree shipping\b",
     "Free shipping: buyers favor it (Etsy also shows free-shipping listings more in the US), but it's never free: "
     "work your average shipping cost into the price. It suits light, small pieces; for heavy ones (boards, "
     "furniture) a free-shipping price can look too high, so charge shipping or offer it over a minimum order."),
    (r"\bcheapest\b[^?]*\bship\w*|\bship\w*\b[^?]*\bcheap(?:er|est|ly)?\b(?!\s+supplies)",
     _us_rule("The cheapest way to ship small (US): under about a pound, the Postal Service's Ground Advantage, "
              "bought online (Etsy, Pirate Ship, the carrier's site) at the discounted rate; a padded or poly mailer "
              "instead of a box when the piece can't break; a flat-rate box only when it's small and heavy. Compare "
              "rates on the packed weight and size every time.",
              "The cheapest way to ship small: compare your post office's small-parcel rates with the couriers' "
              "online, buy the label online (counter rates cost more), and use a padded mailer instead of a box when "
              "the piece can't break."+" "+_SHIP_ELSE)),
    (r"\bground advantage\b",
     _us_rule("USPS Ground Advantage is the Postal Service's everyday parcel service (it replaced First-Class "
              "Package and Parcel Select Ground in 2023): up to 70 lb, about 2 to 5 days, tracking and some "
              "insurance included, cheapest for light parcels. Bought online, it's cheaper than at the counter.",
              _SHIP_ELSE)),
    (r"\bflat[- ]rate\b",
     _us_rule("Flat-rate boxes (US Postal Service, Priority Mail): one price whatever the weight (up to 70 lb) or "
              "distance, and the boxes are free from the post office or usps.com. They pay off for small, heavy "
              "things going far; for light pieces, Ground Advantage by weight is usually cheaper. Compare both on "
              "the packed weight.",
              "Flat-rate boxes are one price whatever the weight, where your post office offers them; they pay off "
              "for small, heavy things going far. " + _SHIP_ELSE)),
    (r"\bprint\w*\b[^?]*\b(?:shipping )?labels?\b|\blabel printer\b",
     "Printing shipping labels at home: buy the label online (Etsy, Pirate Ship, the carrier's site) and print it on "
     "plain paper, taped on clear, or on half-sheet sticky labels. A thermal label printer (4x6 labels, no ink; Rollo, "
     "Munbyn, Zebra and others) is worth it once you ship a few a week. A small scale sets the weight exactly."),
    (r"\bweigh\w*\b[^?]*\b(?:packages?|parcels?|boxes|orders?)\b|\bshipping scale\b",
     "Weighing packages: a digital shipping or kitchen scale that reads to 0.1 oz and up to about 50 lb, weighing the "
     "box packed and taped, and rounding up (carriers do). Being a few ounces under costs you postage-due trouble; "
     "under a pound, an ounce can change the price."),
    (r"\bdim(?:ensional)? weight\b",
     "Dimensional weight: carriers charge for a big, light box as if it were heavier, by its size: length x width x "
     "height divided by a number they set (often 139 or 166 for inches and pounds). You pay whichever is more, that or "
     "the real weight. A box that fits closer keeps it down."),
    (r"\bship\w*\b[^?]*\b(?:internationally|international|abroad|overseas|another country|canada)\b"
     r"|\bcustoms (?:forms?|declaration)\b",
     "Shipping abroad: a customs form is needed for every parcel (buying the label online fills it in): what's in it, "
     "its value, and a tariff (HS) code. The buyer may pay duties and taxes on arrival; say so in your listing. Some "
     "things can't go (alcohol, many seeds and plants, some woods, knives to some countries); check the destination's "
     "rules. It costs more and takes longer, so price it on a real quote."),
    (r"\binsur\w*\b[^?]*\b(?:package|parcel|shipment|shipping)\b",
     "Insuring a package: some services include a little; add more when you buy the label for anything worth more "
     "than that, for the piece's value. Keep the receipt and photos of the packed piece, since a claim needs proof of "
     "value and of how it was packed. Pack fragile things well, because poor packing can void a claim."),
    (r"\b(?:package|parcel|order)\b[^?]*\b(?:lost|never (?:arrived|came|got)|missing|stolen)\b"
     r"|\bnever got (?:it|their order|the package)\b",
     "A package that hasn't come: check the tracking first. Shown delivered, ask the buyer to check around the door, "
     "with neighbors and the mailbox, and wait a day (scans often come early). Stuck in transit, wait the carrier's "
     "window, then open a missing-mail search or claim. Either way, reply kindly and quickly, and if it's truly lost "
     "replace or refund it; insurance or Etsy's purchase protection may cover it. I can draft the reply for you to send."),
    (r"\b(?:arriv|came|got)\w*\b[^?]*\b(?:broken|damaged|cracked|smashed)\b|\b(?:broken|damaged)\b[^?]*\b(?:in shipping|in the mail|arriv\w*)\b",
     "An item that arrived broken: say sorry, ask the buyer for photos of the piece, the box and the packing (keep it "
     "all for an insurance claim), then replace or refund it, without arguing. File the claim with the carrier if it "
     "was insured. Look at how it broke and pack the next one better: more padding, a double box."),
    (r"\b(?:accept|handle|take|offer|allow)\w*\b[^?]*\b(?:a )?returns?\b(?![^?]*\btax)|\breturn policy\b",
     "Returns: decide your policy before anyone asks and put it in every listing. Many handmade sellers take returns "
     "within 14 or 30 days, unused, with the buyer paying return postage; custom and personalized pieces, and things "
     "like soap and candles once opened, are final sale. Anything that arrived broken or not as described, you fix "
     "whatever the policy. Write it in plain words, short."),
    (r"\bpackaging\b[^?]*\b(?:nice|look|pretty|branded|beautiful)\b|\b(?:eco[- ]?friendly|plastic[- ]free|green)\b[^?]*\bpack\w*",
     "Good packaging that's kind: kraft paper and tissue, string or paper tape, a sticker or stamp with your name, "
     "and a card. For padding, crinkle paper, shredded paper, honeycomb paper wrap, or recycled boxes and corrugated "
     "cardboard, all recyclable; avoid foam peanuts. It should look cared for when opened and still protect the piece."),
    (r"\bthank[- ]you (?:note|card)s?\b",
     "A thank-you note: yes, it's cheap and buyers remember it. A short handwritten line with their name, how to "
     "care for the piece, and where to find you again (your shop, a discount code for next time, a review link). Keep "
     "a stack ready to sign."),
    (r"^(?![^?]*\b(?:can\w*|jars?|pints?|quarts?|beans|tomato\w*|pressure|water ?bath|altitude)\b)[^?]*\bprocessing time\b",
     "Processing time is how long you take to make or pack an order before it ships. Set it honestly to what you can "
     "always keep: 1 to 3 days for pieces in stock, longer (often 1 to 3 weeks) for made-to-order work, and longer "
     "still before markets and the holidays. Shipping late hurts a shop more than a longer time shown up front."),
    (r"\bship\w*\b[^?]*\bfaster\b|\bfaster\b[^?]*\bship\w*",
     "Shipping faster: keep pieces in stock and boxes, padding and labels ready; pack orders the day they come or set "
     "two shipping days a week; buy labels online and schedule a free pickup instead of the counter; and offer a paid "
     "faster service at checkout."),
    (r"\bp\.?o\.? box\b",
     "Shipping to a PO box: the post office delivers to it, but private carriers (UPS, FedEx) often can't. Use the "
     "postal service for those orders, or ask the buyer for a street address."),
    (r"\breus\w*\b[^?]*\bbox(?:es)?\b",
     "Reusing boxes: fine if they're sturdy, dry and uncrushed. Cover or remove every old label and barcode (a "
     "carrier can scan the old one), and don't reuse a carrier's own branded boxes for another service. Customers "
     "rarely mind a clean reused box; some like it."),
    (r"\b(?:shipping|packing) supplies\b|\bwhere\b[^?]*\b(?:boxes|mailers|bubble wrap)\b",
     "Shipping supplies cheap: buy boxes and mailers in bundles online (Uline, Amazon, Packola, or wholesale), the "
     "Postal Service's free Priority Mail boxes for that service, and save boxes and paper from your own deliveries. "
     "Shops and liquor stores often give boxes away."),
)

def _etsy_fees(context, said: str = "") -> str:
    """Etsy's fees for "how do Etsy fees work?": core/craft_rules' own answer (its figures in his currency)."""
    from core.craft_rules import _etsy_money

    return _etsy_money(context)


def _star_seller(context, said: str = "") -> str:
    """Etsy's Star Seller bar, its sales floor in his currency (core.region.money)."""
    from core.region import money

    return ("Star Seller is Etsy's badge for shops that look after buyers, checked each month over the last 3 months: "
            "replying to 95% of first messages within 24 hours, shipping 95% of orders on time with tracking, and an "
            f"average review of 4.8 or more, with at least 5 orders and {money(300, ',.0f')} in sales in that time. To "
            "get it: saved replies on your phone, a processing time you always keep, tracked labels bought on Etsy, and "
            "careful packing. Etsy changes the bar now and then, so check your shop's Star Seller page.")


def _deposit(context, said: str = "") -> str:
    """A deposit on custom work, the small-order line in his currency (core.region.money)."""
    from core.region import money

    return ("A deposit on custom work: 25 to 50% up front, not refundable once you've bought materials or started, and "
            "the rest before it ships or at pickup. Custom materials you'd never use otherwise (a special slab, a "
            f"client's own design) are worth asking full payment for. On small orders (under about {money(100, ',.0f')}) "
            "many makers just take it all up front. Write the deposit, the price, the timeline and the changes "
            "allowed in a short note you both agree to.")


# Running an online shop (an online shop sweep, 2026-12-12: 38 of 40 went to the model), checked after `SHIPPING`:
# listings and search, photos and video, ads, fees (`_etsy_fees`), reviews, the shop itself, Star Seller
# (`_star_seller`), sales and coupons, custom work and its deposit (`_deposit`), refunds and hard customers, a
# brand and story, other places to sell, and what to make next. A platform's rules change, so none is said as fixed.
ONLINE = (
    (r"\b(?:good|write|best)\b[^?]*\b(?:etsy |listing |product )?titles?\b",
     "A good listing title: say plainly what it is first, the words a buyer would type (\"Walnut cutting board, "
     "end grain, large\"), then one or two details that matter (size, wood, personalized). Keep it short and readable, "
     "not a pile of keywords: Etsy now favors clear titles and uses your tags and attributes for the rest."),
    (r"\btags?\b[^?]*\betsy\b|\betsy\b[^?]*\btags?\b|\bhow many tags\b",
     "Etsy tags: use all 13, each up to 20 characters, as phrases buyers search (\"walnut cutting board\", \"gift for "
     "cook\", \"housewarming gift\") rather than single words. Don't just repeat the title: add materials, styles, who "
     "it's for and occasions. Fill in the attributes (color, material, occasion) too; they count as tags."),
    (r"\b(?:get|be|being)\b[^?]*\bfound\b[^?]*\b(?:etsy|online)\b|\betsy seo\b|\bseo\b[^?]*\betsy\b",
     "Getting found on Etsy (its SEO): clear titles in buyers' words, all 13 tags as phrases, the attributes filled in, "
     "good first photos (the thumbnail sells the click), fair prices and shipping (free shipping helps in the US), and "
     "a shop that gets sales and good reviews, since Etsy shows listings that convert. New listings get a short boost, "
     "so list regularly. Search your own words and see what ranks."),
    (r"\b(?:write|good)\b[^?]*\b(?:product |listing |item )?descriptions?\b",
     "A product description: the first line says what it is and why someone wants it (Etsy and Google show it), then "
     "the facts in short lines: size, materials, finish, care, what's included, and that it's handmade (each one "
     "varies). Add how you made it in a sentence or two, and answer the questions buyers ask before they have to."),
    (r"\bhow many (?:photos|pictures)\b|\b(?:photos|pictures)\b[^?]*\blisting\b",
     "Listing photos: use every slot Etsy gives (at least 5, ideally 10): the whole piece on a clean background "
     "first, then close-ups of the detail and grain, it in use, one showing size (a hand, a known object), the back or "
     "underside, and any options. Daylight, no flash. Share one with me and I'll make a clean stock photo of it."),
    (r"\bvideo\b[^?]*\b(?:listing|etsy|product)\b",
     "A listing video: yes, Etsy shows them and they help. 5 to 15 seconds, no sound needed: turn the piece in your "
     "hands, show it in use, or show the finish catching the light. A phone in daylight is plenty."),
    (r"\betsy ads\b|\bads\b[^?]*\betsy\b|\boffsite ads\b",
     "Etsy Ads: wait until a listing has good photos, reviews and some sales on its own, then try a small daily budget "
     "on your best sellers for a few weeks and compare what you spent with what those sales earned. Many small shops "
     "lose money on ads. Offsite Ads (Etsy advertising you elsewhere) are different: you pay only when they bring a "
     "sale, a share of it, and shops under a set yearly sales level can opt out."),
    (r"\betsy\b[^?]*\bfees?\b|\bfees?\b[^?]*\betsy\b",
     _etsy_fees),
    (r"\bfirst sale\b",
     "Your first sale: 20 or more listings (more listings, more ways to be found), clear photos and titles, prices a "
     "little below where you'll settle, and tell people you know: friends, family, your local groups and your email "
     "list. A first few sales and reviews from real buyers get the shop moving in Etsy's search."),
    (r"\bmore reviews\b|\bget\b[^?]*\breviews\b",
     "More reviews: ship fast and pack well (most bad reviews are about shipping), a handwritten thank-you card with a "
     "line asking for a review, and a message a few days after delivery checking it arrived well. Never offer "
     "anything for a review; Etsy forbids it."),
    # sweep 603: more Etsy sales and the time to post (each went to the model)
    (r"\b(?:more|increase|boost|get)\b[^?]*\b(?:sales|buyers|orders|views)\b[^?]*\betsy\b|\betsy\b[^?]*\b(?:more|increase|boost)\b[^?]*\b(?:sales|views|orders)\b",
     "More Etsy sales, in order of what helps most: photos first (daylight, a plain background, the first photo the "
     "whole piece, then details, scale and it in use; ten of them); titles and tags in the words a buyer types "
     "(\"walnut cutting board\", not a clever name), all 13 tags used; a clear description with size, wood and care; "
     "more listings (each is a door in, so list variations separately); prompt replies and fast shipping for "
     "reviews; and a shop that looks finished (banner, about, policies). Free shipping over 35 dollars in the US gets "
     "a boost. Check the Stats each month for which searches bring views, and copy what sells."),
    (r"\b(?:best|good|what) time\b[^?]*\bpost\b[^?]*\b(?:instagram|facebook|tiktok|social)\b|\bwhen (?:should|do) (?:i|we) post\b[^?]*\b(?:instagram|facebook|tiktok|social)\b",
     "When to post: when your own followers are on, which Instagram and Facebook show you (Insights, or Professional "
     "dashboard, then when your followers are most active). Without that, weekday mornings and evenings (about 7 to 9 "
     "and 6 to 9) and Sunday afternoons are common peaks. It matters less than posting steadily and good pictures: "
     "pick a time you can keep, test a few weeks, and keep what gets the most saves and shares."),
    (r"\b(?:bad|negative|poor|unfair|1[- ]star)\b[^?]*\breviews?\b",
     "A bad review: wait a day before answering. Message the buyer privately, kindly, and offer to put it right "
     "(replace, repair, refund); many change the review after. Then reply once in public, short and calm: thank them, "
     "say what you did or offered, no arguing. Buyers read how you answer more than the review. If it breaks Etsy's "
     "rules (abusive, about something else), report it."),
    (r"\bset up\b[^?]*\b(?:etsy |online )?shop\b|\bstart\b[^?]*\betsy shop\b",
     "Setting up an Etsy shop: a shop name, your bank and tax details for payment, a few listings ready (photos, "
     "titles, tags, prices, shipping profiles), your policies (returns, processing time), a shop banner and photo, "
     "and the About section. Open with 10 to 20 listings so buyers see a real shop. A separate business account "
     "keeps the money clean."),
    (r"\bname\b[^?]*\b(?:my |our )?(?:etsy )?shop\b",
     "A shop name: short, easy to spell and say, not too narrow (you'll make more than you do now), and free as an "
     "Etsy shop, a web address and on Instagram. Your own name or your land's name works well for handmade. Say a "
     "few out loud to friends before choosing."),
    (r"\babout (?:section|page|me)\b",
     "An About section: who you are and where you make things (a sentence or two), how you make them and why, and a "
     "few photos of your workshop and you at work. Buyers of handmade want the maker; keep it warm and short."),
    (r"\bhow often\b[^?]*\blist\b|\blist new\b",
     "Listing new items: a few a week does more than a big batch once in a while, because each new listing gets a "
     "short boost in search. A steady 1 or 2 a week, or a new variation of a best seller, keeps the shop fresh."),
    (r"\brenew\w*\b[^?]*\blistings?\b|\blistings?\b[^?]*\brenew\w*\b",
     "Renewing listings: each listing runs 4 months, then auto-renews (if you left that on) for the listing fee. "
     "Renewing a slow listing by hand bumps it a little in search, but better titles, tags and photos do more. Turn "
     "auto-renew off for anything you've stopped making."),
    (r"\bstar seller\b",
     _star_seller),
    (r"\bvacation mode\b",
     "Vacation mode: turn it on if you can't ship for more than a few days. It hides your listings but can cost "
     "search ranking when you return. For a short break, lengthen the processing time instead and add a note in the "
     "shop announcement."),
    (r"\b(?:run|have|hold)\b[^?]*\bsale\b[^?]*\b(?:etsy|shop|online)\b",
     "Running a sale on Etsy: Shop Manager, Marketing, Sales and discounts. Pick a percent off (15 to 25% is common), "
     "the listings and the dates; tie it to an occasion (a holiday, your shop's birthday) and tell your email list. "
     "Raise no prices just to mark them down. Sales help at slow times; too many teach buyers to wait."),
    (r"\bcoupon\b|\bdiscount code\b",
     "A coupon code on Etsy: Shop Manager, Marketing, Sales and discounts, Create a coupon. Choose the amount (a "
     "percent or free shipping), a name buyers can type, and an end date. Put it on your thank-you card for a "
     "next order, or send it to your email list or to people who favorited an item."),
    (r"\bprice\b[^?]*\bcustom\b",
     "Pricing custom work: your normal price for the piece, plus time for the back-and-forth and design (often an "
     "hour or more), plus any special materials, plus a little for the risk of a redo. Custom is worth more than "
     "stock, so charge more, take a deposit, and set how many changes the price includes."),
    (r"\bdeposits?\b[^?]*\b(?:custom|orders?|commissions?)\b",
     _deposit),
    (r"\b(?:take|accept|do|offer)\b[^?]*\bcustom (?:orders?|work|pieces?)\b",
     "Taking custom orders: say on your listing what can change (size, wood, a name) and what can't, ask for the "
     "details in one message, then confirm it all in writing (price, deposit, timeline, what's allowed to change) "
     "before you start. Make a custom listing for that buyer on Etsy, and send a photo before it ships."),
    (r"\b(?:wants?|asks?|asking)\b[^?]*\b(?:a )?refund\b|\brefund\b[^?]*\bcustomer\b",
     "A customer who wants a refund: ask kindly what went wrong and look at your policy. Broken, lost or not as "
     "described: refund or replace it, quickly, whatever the policy. A change of mind: follow your returns policy "
     "(often a refund once it's back, the buyer paying postage). Keep it polite and in Etsy's messages, where "
     "there's a record."),
    (r"\b(?:difficult|rude|demanding|hard)\b[^?]*\bcustomers?\b",
     "A difficult customer: stay calm and short, answer the facts, and put what you'll do in writing. Set limits on "
     "changes and timelines before you start custom work. If it goes badly, refund and part ways politely; one "
     "customer isn't worth weeks of stress. Keep it all in Etsy's messages so there's a record. I can draft a reply "
     "for you to send."),
    (r"\b(?:reply|respond|answer)\w*\b[^?]*\b(?:messages?|customers?)\b[^?]*\b(?:fast|quick\w*|faster)\b",
     "Answering messages fast: the Etsy Seller app's notifications on, saved replies for the questions you get most "
     "(shipping times, custom orders, care, sizes), and two set times a day to clear them. A short \"thanks, I'll "
     "check and reply tonight\" counts as answering."),
    (r"\b(?:build|make)\b[^?]*\bbrand\b",
     "Building a brand: one name and logo everywhere (shop, labels, cards, Instagram), a look your photos share (the "
     "same background and light), a few materials or styles you're known for, and your story. It's mostly being the "
     "same, well, for a long time."),
    (r"\b(?:tell|share|write)\b[^?]*\bstory\b",
     "Telling your story as a maker: where you are, how you learned, why you make what you do, and where your "
     "materials come from (a walnut from a neighbor's farm sells better than walnut). Show the work: photos and "
     "short videos of you making things. Keep it true and short, in your About section, on cards and online."),
    (r"\bamazon handmade\b",
     "Amazon Handmade: you apply and are approved as a maker, there's no listing fee, and Amazon takes a larger share "
     "of each sale (about 15%). Huge reach, but less room for your brand and story, and stricter shipping. Try it "
     "with your best sellers once Etsy runs smoothly."),
    (r"\b(?:own|my own)\b[^?]*\bwebsite\b|\bwebsite\b[^?]*\b(?:my own|own)\b",
     "Your own website: worth it once you have regulars and your own audience (Instagram, an email list, markets): "
     "lower fees and your brand, but no buyers find you there unless you bring them. Square Online, Shopify or Big "
     "Cartel run it simply. Many makers keep Etsy for new buyers and their site for regulars."),
    (r"\brepeat customers?\b[^?]*\bonline\b|\bonline\b[^?]*\brepeat customers?\b",
     "Repeat customers online: a thank-you card with a coupon for next time, an email list (a monthly note with new "
     "pieces), new things often enough to come back for, and remembering people: a note to a past buyer when you make "
     "something like what they bought."),
    (r"\bwhat to make next\b|\bwhat (?:should|do) (?:i|we) make next\b",
     "What to make next: look at what sells and what people ask for (your sales, favorites and messages), what you "
     "like making and can make well and quickly, and what fits next season's occasions. Make a few, list or bring "
     "them to a market, and let the sales decide. Ask \"what's my best seller?\" for your own numbers."),
    (r"\b(?:know|tell)\b[^?]*\b(?:product|item|it)\b[^?]*\bwill sell\b",
     "Will it sell: search Etsy for it and see if others sell it (reviews show real sales), at what price, and "
     "whether yours is better or different. Then make a few and test them at a market or as a listing for a few "
     "weeks before making many. People asking for it is the best sign."),
    (r"\bdigital downloads?\b|\bsell\b[^?]*\b(?:plans|patterns|printables)\b",
     "Selling digital downloads (plans, patterns, printables): make it once, sell it many times, no shipping. Your "
     "build plans with a cut list and clear drawings sell well to woodworkers. Clear photos of the finished piece, an "
     "honest skill level, and a PDF that prints well. Price low (often a few to twenty or so) and make many."),
)

def _wholesale_min(context, said: str = "") -> str:
    """A wholesale minimum, its figures in his currency (core.region.money)."""
    from core.region import money

    return (f"A wholesale minimum: often {money(150, ',.0f')} to {money(300, ',.0f')} for a first order and less for "
            "reorders, or a set number of each piece (6 or 12). High enough that packing and invoicing one order is "
            "worth your time; low enough that a small shop will try you. Put it on your line sheet.")


# Growing a maker business (a maker business sweep, 2026-12-12: 37 of 40 went to the model), checked after
# `ONLINE`: batching, time, burnout, quitting a job, scaling and help, teaching classes, galleries and consignment,
# wholesale, line sheets and a minimum (`_wholesale_min`), commissions, protecting designs, insurance, goals and a
# plan, what earns and what to stop, raising prices, the busy and slow seasons, press and big shows. A quote and an
# LLC stay the Small business basics course's lessons.
GROWTH = (
    (r"\bbatch\w*\b[^?]*\b(?:work|making|production|pieces)\b|\bbatch work\b",
     "Batching: make several of a piece at once, doing each step for all of them before the next (cut all the "
     "boards, then glue all, then sand all, then finish all). Setups are done once, you get fast at each step, and "
     "drying time overlaps. Batches of 5 to 20 suit most small shops. Keep one or two one-offs going for interest."),
    (r"\b(?:make|making|work|working)\b[^?]*\bfaster\b[^?]*\b(?:shop|studio|workshop)\b",
     "Making things faster: time each step once and attack the slowest; batch; build jigs and templates for anything "
     "you make often; keep tools sharp and set up where you use them; buy material already closer to size; and "
     "design pieces with fewer steps. Faster is how handmade pays."),
    (r"\b(?:manage|plan)\w*\b[^?]*\btime\b[^?]*\bmaker\b|\btime management\b",
     "Time as a maker: block the week (making days, a selling and admin morning, a photo and listing afternoon), "
     "keep making time protected from email, and track hours on a few pieces so you know what they really take. "
     "Ask me to log hours on a piece and I'll keep it in your workshop's records."),
    (r"\bbalance\b[^?]*\bmaking\b[^?]*\bselling\b",
     "Balancing making and selling: most makers find selling (photos, listings, messages, markets, packing) takes "
     "as much time as making. Plan it in: a set time each week for it, batching that too (photograph a batch, list "
     "it in one sitting). If you only make, nothing sells; if you only sell, you run out."),
    (r"\bburn(?:ed)?[- ]?out\b",
     "Avoiding burnout as a maker: set hours and stop at them, say no to custom work you don't want, price so you "
     "aren't working twice as much for the same money, take real days off, and keep one thing you make just for "
     "joy. When it stops being fun for weeks, change something: fewer products, higher prices, or less selling."),
    (r"\bhow many hours\b[^?]*\b(?:business|shop)\b",
     "Hours on the business: as many as you can keep up steadily alongside the rest of life; 10 to 20 a week as a "
     "side business, 40 or more full time. Steady beats bursts. Track them for a month to see what the business "
     "actually pays per hour."),
    (r"\bquit\b[^?]*\bjob\b",
     "Quitting a job for the business: when the business has paid steadily for a year or so at a level near what you "
     "need, you have 6 to 12 months of living costs saved, you know how you'll cover health care, and the work is "
     "limited by your hours, not by demand. Going part time first is a safer step."),
    (r"\bscal(?:e|ing)\b[^?]*\b(?:business|shop)\b|\bgrow\b[^?]*\b(?:my|our|the|a) (?:maker |craft )?business\b",
     "Scaling a maker business: raise prices first (it's the cheapest growth), then make faster (batches, jigs, "
     "better tools), then add products made from the same setups, then more places to sell (wholesale, a second "
     "market), and only then help. Grow what already sells and earns."),
    (r"\bhire\b[^?]*\b(?:help|employees?|staff|an? (?:assistant|helper))\b",
     "Hiring help: when you turn down work you'd like, and the work that could be handed off (sanding, finishing, "
     "packing, photos, bookkeeping) eats your best hours. Start with a contractor or part-time help on one task. "
     "Employees bring payroll, taxes and insurance; look up your local rules before hiring anyone."),
    (r"\bapprentices?\b",
     "An apprentice: a good fit when you like teaching, have steady work to share and the time to train. Set the "
     "terms plainly (hours, pay or the trade, what they'll learn, safety rules), and check the law where you are: in "
     "many places an unpaid apprentice doing real work counts as an employee."),
    (r"\bteach\w*\b[^?]*\b(?:class|classes|workshops?)\b|\b(?:class|workshop)\b[^?]*\bteach\w*\b",
     "Teaching a class: one project people finish and take home in the time (2 to 4 hours, or a weekend), a small "
     "group (4 to 8), materials cut and ready, tools enough for all, safety rules up front, and a written handout. "
     "Practice it on friends first. Liability insurance and a signed waiver are worth having before strangers use "
     "your tools."),
    (r"\bcharge\b[^?]*\b(?:class|classes|workshop)\b|\b(?:class|workshop)\b[^?]*\b(?:charge|price|cost)\b",
     "Pricing a class: materials for each person, plus your time (prep, teaching and cleanup, at your hourly rate), "
     "plus the space and insurance, divided by the people, then compare with classes nearby. A good class often "
     "brings in more per hour than making, and the students become buyers."),
    (r"\b(?:into|in) a galler(?:y|ies)\b|\bgaller(?:y|ies)\b[^?]*\b(?:sell|show|carry|take)\w*\b[^?]*\b(?:work|art|pieces?)\b",
     "Getting into a gallery: visit and see if your work fits what they show, then ask how they take submissions "
     "(usually a short email with 5 to 10 good photos, prices and a line about you). Galleries usually take 40 to 60% "
     "on consignment, so your retail price has to allow for it, and must match your own shop's price."),
    (r"\bconsign\w*\b",
     "Consignment: a shop shows your work and pays you when it sells, keeping a share (often 30 to 50%, 40% is "
     "common). You keep owning it until then. Get a written agreement (the split, when they pay, who pays for damage "
     "or theft, how long it stays), keep a list of every piece left, and check in monthly. Say \"consigned 3 boards to "
     "the gift shop\" and I'll keep track."),
    (r"\bwholesale minimum\b|\bminimum\b[^?]*\bwholesale\b",
     _wholesale_min),
    (r"\bline sheets?\b",
     "A line sheet is a one- or two-page catalog for shops: a photo of each piece, its name or number, size, wholesale "
     "price and suggested retail, your minimum order, how long orders take, payment and shipping terms, and your "
     "contact details. Make it as a simple PDF in a document or design app, and update it each season."),
    (r"\bwholesale\b[^?]*\bstores?\b|\bsell\w*\b[^?]*\bto (?:stores|shops|retailers)\b",
     "Selling wholesale to stores: price it at about half your retail price (so your retail must allow that), make a "
     "line sheet and a minimum order, then visit or email shops whose customers fit your work, with a sample if you "
     "can. Start with two or three nearby. Terms: payment up front for a first order, net 30 after that."),
    (r"\b(?:get|find|land)\b[^?]*\bcommissions?\b",
     "Getting commissions: show custom work you've done (photos with the story), say plainly that you take it and "
     "how (your shop, social posts, cards at markets), and tell past buyers. Interior designers, builders and "
     "restaurants are good sources for larger pieces."),
    (r"\bcontract\b[^?]*\bcustom\b|\bcustom\b[^?]*\bcontract\b",
     "A contract for custom work: yes, even a short one: what you'll make (size, materials, a sketch), the price, the "
     "deposit and when the rest is due, the timeline, how many changes are included, what happens if they cancel, "
     "and that natural materials vary. Both of you sign or agree by email."),
    (r"\b(?:copyright|protect)\w*\b[^?]*\bdesigns?\b|\bcopied\b[^?]*\bdesign\b|\bdesign\b[^?]*\bcopied\b",
     "Protecting designs: in most countries a drawing, pattern or artwork is copyrighted as soon as you make it, but "
     "a useful object's shape (a chair, a board) usually isn't, unless you register a design right or patent, which "
     "costs more than most small makers spend. Your name, photos, descriptions and plans are yours: if someone copies "
     "those, report it to the platform (Etsy and others have an IP report form). Mostly, a brand and being first "
     "protect you best."),
    (r"\bproduct liability\b|\bbusiness insurance\b|\binsurance\b[^?]*\bbusiness\b",
     "Business insurance for a maker: general liability (if someone is hurt at your booth or by a product; many "
     "markets require it), product liability (if something you made hurts someone: a cutting board, a toy, a "
     "candle), and cover for your tools and stock, since home insurance often excludes a business. Craft-business "
     "policies bundle these at a small yearly cost; ask an agent."),
    (r"\bgoals?\b[^?]*\bbusiness\b",
     "Business goals: one for money (a monthly sales or profit figure), one for growth (a new market, wholesale, a "
     "product), and one for you (hours, days off). Make each measurable, with a date, and look at them monthly. "
     "Ask \"how's the business doing?\" and I'll show this month's numbers."),
    (r"\bbusiness plan\b",
     "A business plan for a maker, a few pages: what you make and for whom, where you'll sell it, your prices and "
     "costs, how much you need to make a month, what you'll need to buy (tools, insurance, booth fees), and your "
     "goals for the year. Write it for yourself first; a bank or grant wants more numbers."),
    (r"\b(?:which|what) products?\b[^?]*\bmake money\b|\btrack\b[^?]*\bproducts?\b[^?]*\bmoney\b",
     "Which products earn: for each, the price, materials, hours and fees, giving profit per piece and per hour; then "
     "how many sold. A popular piece that pays little an hour may be worth less than a slow one that pays well. Ask "
     "\"what's my best seller?\" for your own numbers."),
    (r"\b(?:what|which \w+) to stop making\b|\bdecide\b[^?]*\bstop making\b",
     "What to stop making: anything that earns little per hour and doesn't bring buyers in, anything you dread "
     "making, and slow sellers taking shelf space. Raise its price first; if it still doesn't sell, retire it."),
    (r"\braise\b[^?]*\bprices?\b|\bprice increase\b",
     "Raising prices: raise them when you sell out, have a waiting list, your costs went up, or you're working for "
     "less than you'd accept an hour. Do it once a year or with new work, 10 to 20% at a time, without apologizing. "
     "Tell regulars ahead and give them a last chance at the old price. Most buyers don't notice, and some leave; "
     "you need fewer sales for the same money."),
    (r"\bholiday rush\b|\bbusy season\b",
     "The holiday rush: build stock from late summer, set cut-off dates for custom orders and shipping and post them, "
     "lengthen processing time in December, keep boxes and supplies stocked, and keep the easy gifts (small, "
     "ready-made) up front. Plan your rest for January."),
    (r"\bslow season\b",
     "The slow season: build stock and new designs, photograph and list, fix tools and the shop, take classes, plan "
     "next year's markets, and do the books. A small sale or new collection keeps buyers in touch. Save some of the "
     "busy months' money for it."),
    (r"\bpress coverage\b|\b(?:get|in) the (?:press|news|paper)\b|\bmedia coverage\b",
     "Getting press: local first: newspapers, radio, magazines and blogs love a local maker with a story. Send a short "
     "email with the story (what's new or unusual), 3 good photos, and how to reach you. Holidays and events are good "
     "hooks. Keep a page with your story and photos ready to send."),
    (r"\bbooth\b[^?]*\b(?:big|large|major)\b[^?]*\b(?:show|fair)\b|\bjuried\b",
     "Getting into a big show: most are juried: you apply months ahead with 3 to 5 photos of your work and one of your "
     "booth, and a fee. Jurors look for consistent, original work and a clean booth, so photograph both well. Do "
     "smaller shows first to practice your booth and stock levels."),
)

# Making content as a maker (a content sweep, 2026-12-12: 40 of 40 went to the model), checked after `GROWTH`:
# what and how often to post, hashtags, reels and their length, the time to post, captions, filming and its light,
# a time-lapse, YouTube, TikTok, Pinterest, Facebook, a blog, planning and batching content, phone photos and
# editing, music and its rights, the process, comments, engagement, ads, influencers and going live. Growing an
# Instagram and the newsletter stay `MARKET`'s rows. Platforms change, so no feature or figure is said as fixed.
CONTENT = (
    (r"\bhow often\b[^?]*\bpost\b",
     "How often to post: what you can keep up, steadily. 3 to 5 times a week on Instagram is plenty for a maker, with "
     "stories in between; once a week done well beats daily for a month then nothing. Batch it: film and photograph "
     "while you work, then write a week's posts in one sitting."),
    (r"\bwhat\b[^?]*\bpost\b[^?]*\b(?:instagram|social|facebook|tiktok)\b|\bpost ideas\b",
     "What to post as a maker: the making (hands, tools, shavings, glue-ups), the finished piece in daylight, it in "
     "use in someone's home, your land and workshop, before and after, mistakes and fixes, and you. Tell where to buy "
     "in every few posts. Process sells handmade better than polish."),
    (r"\bhow many hashtags\b|\bhashtags?\b",
     "Hashtags: a few that fit, 3 to 5, now matter less than clear captions and keywords (Instagram reads both). Mix "
     "what it is (#walnutcuttingboard), the craft (#woodworking, #handmade), and where (#yourtownmade). Skip the huge "
     "generic ones. Put the words people search in the caption itself."),
    (r"\b(?:make|film|shoot)\b[^?]*\breels?\b|\breels?\b[^?]*\b(?:how long|length)\b|\bhow long\b[^?]*\breels?\b",
     "A reel: vertical, 7 to 30 seconds (short ones get watched through, and that's what spreads), the best moment in "
     "the first second, quick cuts every one or two seconds, a few words on screen since most watch muted, and the "
     "finished piece at the end. Film clips as you work. Share your clips with me and say \"make a reel\": I'll trim "
     "them into a draft for you to approve."),
    (r"\bbest time to post\b|\bwhen (?:should|do) (?:i|we) post\b",
     "The best time to post: when your own followers are on; your account's insights show it (often early morning, "
     "lunchtime or evening). Try a few times for a month and compare. Posting steadily matters more than the hour."),
    (r"\bcaptions?\b",
     "A good caption: the first line hooks (a question, a surprise, what it is), then a few lines of story (the wood, "
     "who it's for, how long it took), what to do next (where to buy, ask a question, save it), and the words people "
     "search. Write like you talk. Say \"draft a post about\" a piece and I'll write one for you to approve."),
    (r"\bfilm\w*\b[^?]*\b(?:my work|making|workshop|process)\b|\b(?:lighting|light)\b[^?]*\b(?:filming|videos?)\b",
     "Filming your work: a phone on a cheap tripod or a clamp arm, a few fixed angles (over the bench, the hands up "
     "close, the whole shop), and daylight from a window or two soft LED panels to the side, never just the overhead "
     "shop lights. Film the steps in short clips as you go, and the finished piece last. Clean the lens; keep the "
     "background tidy."),
    (r"\bcamera\b[^?]*\b(?:videos?|filming|youtube)\b",
     "A camera for videos: the phone you have is enough to start, in good light with a tripod. Spend first on light and "
     "sound (a clip-on mic), which matter more than the camera. A mirrorless camera comes later, if you outgrow the "
     "phone."),
    (r"\btime[- ]?lapse\b",
     "A time-lapse: the phone's time-lapse mode on a steady tripod or clamp, framed wide over the bench, with steady "
     "light (daylight changes and flickers over hours). Long jobs (a glue-up, a carving) make the best ones. Trim it "
     "to 10 to 20 seconds."),
    (r"\byoutube\b",
     "YouTube for a maker: worth it if you like making longer videos; it builds slowly but lasts (videos keep being "
     "found for years), unlike posts. Start with a build video: the piece, the main steps, what went wrong, the "
     "result, 8 to 15 minutes, with a clear title and a bright thumbnail of the finished piece. Views come from titles "
     "and thumbnails people click and videos they watch to the end; post on a steady schedule. Shorts (vertical, "
     "under a minute) reach new people."),
    (r"\btiktok\b",
     "TikTok for a maker: it reaches new people fastest, with short vertical videos of the making, satisfying moments "
     "and the finished piece. It's the same clips as a reel, so post both. Whether it's worth it depends on your "
     "buyers: younger and online, yes; local markets, less so."),
    (r"\bpinterest\b",
     "Pinterest for a maker: it's a search engine for ideas, and pins keep bringing visitors for months. Pin your best "
     "photos (tall ones show best) with clear titles and links to your shop listings, in boards by kind (cutting "
     "boards, gifts, home decor). Good for home goods, gifts and DIY plans."),
    (r"\bfacebook\b[^?]*\bbusiness\b|\bbusiness\b[^?]*\bfacebook\b",
     "Facebook for a maker business: a page for the shop, local groups (buy-and-sell, your town's, makers'), "
     "Marketplace for local pickup, and events for your markets. Local, older buyers are still there. Post what's "
     "ready and where you'll be."),
    (r"\b(?:start|write)\b[^?]*\bblog\b|\bblog about\b",
     "A blog for a maker: posts that answer what buyers and makers search (how to care for a cutting board, how I "
     "built this table, choosing wood), each with photos and links to your shop. It builds slowly and keeps working for "
     "years. On your own website it helps people find you; once or twice a month is plenty."),
    (r"\bcontent calendar\b|\bplan\b[^?]*\bcontent\b",
     "Planning content: a simple calendar (a spreadsheet or paper) with the next month's posts by day: what's new, "
     "markets and holidays, process clips, and one story a week. Plan around what you're making anyway. A content "
     "calendar is just that list, so you're never stuck on what to post."),
    (r"\bbatch\w*\b[^?]*\bcontent\b",
     "Batching content: film and photograph a whole batch of work in one go, then sit once a week to edit and write "
     "the week's posts and schedule them (Meta's planner does Instagram and Facebook). Share the photos and clips with "
     "me and I'll draft the posts for you to approve."),
    (r"\b(?:take|good)\b[^?]*\bphotos?\b[^?]*\bphone\b",
     "Good photos with a phone: daylight by a window or outside in shade, never the flash; a plain background; the "
     "lens wiped; the phone at the item's height; tap to focus and slide exposure down a little; and several angles. "
     "Share one with me and I'll make a clean stock photo of it."),
    (r"\bedit\w*\b[^?]*\bphotos?\b",
     "Editing photos on a phone: the built-in editor does most of it: straighten and crop, brighten a little, warm or "
     "cool it so whites look white, and stop there; true color matters when people buy wood. Snapseed and Lightroom "
     "Mobile (free) do more. Keep every photo of a shop edited the same way."),
    (r"\b(?:app|software)\b[^?]*\bedit\w*\b[^?]*\bvideos?\b|\bedit\w*\b[^?]*\bvideos?\b",
     "Editing videos: CapCut (free, phone and computer) or the platform's own editor for short ones; DaVinci Resolve "
     "(free) on a computer for longer YouTube videos. Cut tight, add a few words on screen, and keep the color true. Or "
     "share the clips with me and say \"make a reel\"."),
    (r"\bmusic\b[^?]*\bvideos?\b|\badd music\b",
     "Music in videos: you can't use any song you like. Popular music is copyrighted, and a video with it can be muted "
     "or taken down; business accounts get only a limited library. Use the platform's own sound library inside the "
     "app, or royalty-free music (YouTube Audio Library, or a paid library), or the shop's own sounds, which suit "
     "making videos well."),
    (r"\bshow\b[^?]*\bprocess\b",
     "Showing your process: short clips of each stage (the rough board, cutting, glue-up, sanding, the finish going "
     "on), before-and-after, the tools, mistakes and fixes, and the hours it took. It shows why handmade costs what it "
     "does. Share clips with me and I'll draft a post."),
    (r"\b(?:negative|mean|rude|bad|hateful)\b[^?]*\bcomments?\b",
     "Negative comments: a fair criticism, thank them and answer once, calmly. A rude one, ignore or delete it; "
     "abusive ones, block and report. Never argue in public. Most people reading see a calm maker and side with you."),
    (r"\bengagement\b(?![^?]*\brings?\b)|\b(?:likes|comments)\b[^?]*\bposts?\b",
     "Engagement: ask a question in the caption, answer every comment soon (the first hour helps most), reply to "
     "stories, show faces and hands, post reels, and comment on other makers' and local accounts. People engage with "
     "people more than products."),
    (r"\b(?:instagram|facebook|social media)\b[^?]*\bads\b|\bads\b[^?]*\b(?:instagram|facebook)\b|\bboost\w*\b[^?]*\bposts?\b",
     "Instagram ads: wait until you have posts that do well on their own, then boost one of those with a small budget "
     "for a week, aimed at your area or people interested in your craft, and see if sales follow. Many small makers "
     "find their time pays better than ads."),
    (r"\binfluencers?\b",
     "Working with influencers: small, real accounts whose followers fit your buyers (local, home, cooking, "
     "woodworking) do better than big ones. Offer a piece in exchange for an honest post, agree what they'll post, "
     "and they must say it was gifted. Track it with a code for their followers."),
    (r"\b(?:go|going)\b[^?]*\blive\b[^?]*\b(?:instagram|facebook|tiktok)\b",
     "Going live: from the app's camera, pick Live. Tell followers a day ahead, have something to show (finishing a "
     "piece, a shop tour, new work for sale), set the phone on a stand with good light, greet people by name, and "
     "answer questions. 15 to 30 minutes is plenty; save it after for people who missed it."),
)

# A small maker's books and taxes (a bookkeeping sweep, 2026-12-12: 36 of 40 went to the model), checked first. The
# money sense is everyone's; tax rules are said for the US only (`_us_rule`), else `_BOOKS_ELSE`, and a figure that
# changes yearly is never said as fixed.
BOOKS = (
    (r"\b(?:keep|do|set up)\b[^?]*\b(?:books|bookkeeping|accounts)\b|\bbookkeeping\b",
     "Keeping the books for a small business: a separate bank account and card for it, every sale and every expense "
     "written down the week it happens (date, who, what, amount, which category), receipts kept (a photo is fine), and "
     "a monthly look at income, expenses and profit. A spreadsheet or a simple app does it; Wave is free, QuickBooks "
     "and others cost. I keep your workshop's sales and costs: ask \"how's the business doing?\" for the month."),
    (r"\bcost of goods(?: sold)?\b|\bcogs\b",
     "Cost of goods sold (COGS) is what the things you sold cost you to make: materials, packaging, and the share of "
     "supplies each piece used, but not your tools, booth fees or advertising (those are expenses). For a year: "
     "inventory at the start, plus materials bought, minus inventory at the end. Sales minus COGS is your gross "
     "profit, the money left to pay your other costs and you."),
    (r"\b(?:track|keep track of|count|manage)\w*\b[^?]*\binventory\b|\binventory\b[^?]*\b(?:track|crafts?|goods)\b",
     "Tracking inventory for crafts: a list of every finished piece (name, materials cost, price, where it is: home, "
     "a shop on consignment, listed online), and of your materials by what you paid. Count it all at year's end for "
     "the taxes. Mark each piece sold the day it sells, including at markets. I keep your workshop's goods and "
     "what's on hand: ask \"what do I have on hand?\"."),
    # sweep 382: a maker's year-end books (each went to the model)
    (r"\b(?:file|pay|report|owe)\w*\b[^?]*\btax\w*\b[^?]*\b(?:etsy|ebay|online|craft|side|market|fair|shop)\b[^?]*\b(?:sales?|income|"
     r"money|business)\b|\b(?:etsy|craft|online|side) (?:sales?|income)\b[^?]*\btax\w*\b",
     side_tax),
    (r"\b(?:make|create|write|send|do)\w*\b[^?]*\binvoices?\b|\binvoice\b[^?]*\b(?:template|look like|include)\b",
     "An invoice: your business name and contact, the customer's, an invoice number (in order, never reused) and the "
     "date, what you sold (each item, quantity, price), the total, tax if you charge it, when payment is due (\"due "
     "in 14 days\") and how to pay. Keep a copy. A spreadsheet template, Wave (free), Square or PayPal invoices all "
     "work. Ask for a deposit on custom work before you start."),
    (r"\bwhen (?:are|is) (?:my |the |our )?(?:income )?tax(?:es)?(?: return)? due\b|\b(?:tax day|tax deadline)\b|\bdeadline\b[^?]*\b(?:file|filing)\b"
     r"[^?]*\btax\w*\b",
     _us_rule("Taxes are due April 15 (the next business day when it falls on a weekend or holiday) for last year's "
              "income; an extension to October 15 gives more time to file, not to pay. Self-employed quarterly estimates "
              "are due April 15, June 15, September 15 and January 15. Your state sets its own date, usually the same.",
              _QUARTERLY_ELSE)),
    (r"^(?![^?]*\b(?:tools?|equipment)\b)[^?]*\bdeduct\w*\b[^?]*\b(?:shop|workshop|home office|studio|part of my house)\b",  # shop tools: the tools row (sweep 382)
     _us_rule("Deducting your shop (US): a space used regularly and only for the business (a separate shop building, or "
              "a room used for nothing else) can be deducted: the simplified way is a set amount a square foot up to "
              "300 sq ft, or the actual share of rent or mortgage interest, utilities, insurance and repairs by its "
              "share of the floor area. A shared space (the garage you also park in) doesn't count. A separate shop "
              "building's own costs are business costs.", _BOOKS_ELSE)),
    (r"\bdeduct\w*\b[^?]*\btools?\b|\btools?\b[^?]*\bdeduct\w*\b",
     _us_rule("Deducting tools (US): yes, tools bought for the business are deductible: small ones expensed in the year "
              "you buy them, a big one either depreciated over years or written off at once (ask about Section 179). "
              "A tool you also use at home: only the business share. Keep the receipt and note what it's for.",
              _BOOKS_ELSE)),
    (r"\bstandard mileage\b|\bmileage rate\b",
     _us_rule("The standard mileage rate (US) is set by the IRS each year (it has been around 65 to 70 cents a mile "
              "lately): look up this year's on irs.gov. You deduct business miles times the rate, instead of the "
              "car's actual costs, plus parking and tolls. Commuting to a regular job doesn't count; driving to markets, "
              "suppliers, the post office for orders and to customers does.", _BOOKS_ELSE)),
    (r"\b(?:deduct\w*|claim\w*|write off)\b[^?]*\b(?:mileage|miles|driving|gas)\b",
     _us_rule("Mileage to markets (US): yes, driving for the business (to markets and fairs, to buy supplies, to ship "
              "orders, to deliver) is deductible, at the IRS standard mileage rate for the year or by the car's "
              "actual costs times its business share. Keep a log: date, where, why, and the miles.", _BOOKS_ELSE)),
    (r"\b(?:track|log|record|keep)\w*\b[^?]*\bmileage\b|\bmileage log\b",
     "Tracking mileage: a log written at the time (a notebook in the car or an app), each trip with the date, where "
     "to and from, why (market, supplies, shipping) and the miles, plus the odometer at the start and end of the "
     "year. A log made up later won't stand up. Business trips only; commuting doesn't count."),
    (r"\bseparate\b[^?]*\b(?:bank )?account\b|\bbusiness (?:bank )?account\b",
     "A separate bank account for the business: yes, even as a sole proprietor. Every sale goes in, every business "
     "cost comes out, and you pay yourself by transfer: the books almost keep themselves, taxes are easy to show, "
     "and an LLC needs it to keep its protection. A free checking account is enough to start; a separate card for "
     "business buys helps too."),
    (r"\bsole proprietor\w*\b",
     _us_rule("A sole proprietorship (US) is the default: you and the business are the same, so there's nothing to "
              "file to start (beyond local licenses and a DBA if you use a business name). Profit goes on your own "
              "taxes (Schedule C), with self-employment tax. It's simple and cheap; the catch is that your own "
              "property isn't protected from the business's debts or a lawsuit, which is what an LLC and insurance "
              "are for.", _BOOKS_ELSE)),
    (r"\bdba\b|\bdoing business as\b|\bregister\w*\b[^?]*\bbusiness name\b|\bassumed (?:business )?name\b",
     _us_rule("A DBA (\"doing business as\", or assumed name) lets you trade under a name that isn't your own (\"Creek "
              "Hollow Woodworks\" rather than your name). Register it with your county clerk or your state (it "
              "varies), usually for a small fee; a bank needs it to open an account in that name. An LLC registers "
              "its name when it forms. A DBA gives no legal protection.", _BOOKS_ELSE)),
    (r"\bein\b|\bemployer identification\b",
     _us_rule("An EIN (US) is the business's tax number. A sole proprietor with no employees doesn't need one (your "
              "Social Security number works), but it's free from irs.gov in minutes and keeps your SSN off forms you "
              "give to shops and wholesale buyers. You need one with employees, a multi-member LLC, a corporation, or "
              "some retirement plans; many banks want one for a business account.", _BOOKS_ELSE)),
    (r"\bschedule c\b",
     _us_rule("Schedule C (US) is the form a sole proprietor or one-member LLC files with their Form 1040: income from "
              "sales at the top, then cost of goods sold and expenses by category (supplies, advertising, car, fees, "
              "the shop), and the profit or loss at the bottom, which goes on your income and Schedule SE for "
              "self-employment tax. Keep your books in its categories and it's quick to fill in.", _BOOKS_ELSE)),
    (r"\b1099[- ]?k\b",
     _us_rule("A 1099-K (US) is the form payment platforms (Etsy, PayPal, Square, Stripe) send you and the IRS showing "
              "the gross payments they handled for you, before fees and refunds. The threshold that triggers one has "
              "changed several times; either way, all your business income is taxable whether you get a form or "
              "not. Report the gross on Schedule C and deduct the fees and refunds as expenses.", _BOOKS_ELSE)),
    (r"\b(?:report|declare|pay tax\w* on)\b[^?]*\b(?:etsy|online|market|craft|side)\b[^?]*\bincome\b|\b(?:etsy|craft) income\b",
     _us_rule("Reporting Etsy income (US): yes, all of it, whether or not Etsy sends a 1099-K. As a business it goes "
              "on Schedule C: gross sales, minus Etsy's fees, shipping, materials and other costs; self-employment "
              "tax applies once your profit passes the yearly threshold. Etsy's sales tax collected for the states "
              "isn't your income. Download Etsy's yearly CSV reports for your books.", _BOOKS_ELSE)),
    (r"\bhobby loss\b|\bhobby\b[^?]*\bbusiness\b|\bbusiness\b[^?]*\bhobby\b",
     _us_rule("Hobby or business (US): the IRS looks at whether you run it to make a profit: keeping proper books, "
              "acting like a business (pricing, marketing, a separate account), the time you spend, and whether it "
              "makes a profit in some years (profit in 3 of 5 years makes it presumed a business). A business deducts "
              "its losses; a hobby's income is still taxed but its expenses can't be deducted. Run it like a business "
              "and keep the records that show it.", _BOOKS_ELSE)),
    (r"\betsy\b[^?]*\bsales tax\b|\bsales tax\b[^?]*\betsy\b",
     _us_rule("Etsy and sales tax (US): Etsy collects and pays the sales tax on Etsy orders to every state that has one, "
              "as a marketplace facilitator, so for those sales you don't. Sales outside Etsy (markets, your own "
              "website, in person) are yours: a seller's permit in your state and its tax collected at markets. "
              "Some states still want you registered even when Etsy remits.", _BOOKS_ELSE)),
    (r"\bsales tax\b[^?]*\bonline\b|\bonline\b[^?]*\bsales tax\b",
     _us_rule("Sales tax online (US): marketplaces (Etsy, Amazon, eBay) collect it for you. On your own website, you "
              "collect your home state's tax from buyers there (with a seller's permit), and another state's only "
              "once you pass that state's threshold of sales into it (often about 100,000 dollars or 200 orders a "
              "year). Shopify, Square Online and others can calculate it at checkout.", _BOOKS_ELSE)),
    (r"\bresale (?:certificate|permit|license)\b|\b(?:buy|purchase)\w*\b[^?]*\b(?:supplies|materials)\b[^?]*\btax[- ]free\b|\btax[- ]free\b[^?]*\b(?:supplies|materials)\b",
     _us_rule("A resale certificate (US) lets you buy materials that become part of what you sell (wood for a "
              "board, wax and wicks for candles, packaging) without paying sales tax, since your customer pays it "
              "when you sell. You need your state's seller's permit first; then give the supplier your state's form. "
              "Tools, sandpaper and anything you use up yourself aren't covered: you pay tax on those.", _BOOKS_ELSE)),
    (r"^(?![^?]*\bfarms?\b)[^?]*(?:\b(?:receipts?|records?)\b[^?]*\b(?:keep|save)\b)|^(?![^?]*\bfarms?\b)[^?]*(?:\b(?:keep|save)\b[^?]*\b(?:receipts?|records)\b|\bhow long\b[^?]*\brecords\b)",
     _us_rule("Business records (US): keep receipts for every expense (what, when, the business reason), your sales "
              "records and platform reports, bank statements, the mileage log and inventory counts. Keep them at least "
              "3 years after you file the return (6 if income was underreported by a lot, 7 for a bad-debt or "
              "worthless-property claim), and records for a tool or building until 3 years after you sell it. Photos "
              "of receipts are fine.", _BOOKS_ELSE)),
    (r"\bsection 179\b|\b(?:depreciate|write off)\b[^?]*\b(?:big|large|expensive)\b[^?]*\b(?:tool|machine|equipment)\b", _min_item),
    (r"\bdepreciat\w*\b",
     _us_rule("Depreciation (US) spreads a big purchase's cost (a lathe, a sawmill, a truck, a shop building) over the "
              "years it's used, a deduction each year, because it lasts. Tools and equipment usually over 5 to 7 "
              "years, buildings 39. Instead, Section 179 or bonus depreciation can take it all in the first year. "
              "Small purchases are simply expensed.", _BOOKS_ELSE)),
    (r"\bpay (?:myself|yourself)\b|\bowner'?s draw\b",
     "Paying yourself from a small business: as a sole proprietor or one-member LLC you take an owner's draw, a "
     "transfer from the business account to your own, not a paycheck; you're taxed on the profit whether you take "
     "it or not. Leave enough in for taxes (a quarter to a third of profit), materials and a cushion, then pay "
     "yourself a set amount on a set day. Your hours times a wage is the real test of the price."),
    (r"\bprofit margin\b|\bmargin\b[^?]*\bprofit\b",
     "Profit margin is the share of each sale you keep: (price minus cost) divided by price. A board that sells for "
     "100 and costs 40 in materials and fees has a 60% gross margin; take out your other costs and your time for the "
     "net margin. Handmade goods want about 50 to 70% gross margin at retail to leave room for wholesale at half."),
    (r"\bhourly (?:rate|wage)\b|\bper hour\b[^?]*\b(?:charge|make|earn)\b",
     "Figuring your hourly rate: decide what you want to earn in a year, add the business's yearly costs, and divide "
     "by the hours you can actually sell or make in a year (not 40 a week: some go to marketing, markets and admin). "
     "Then check each product: (price minus materials and fees) divided by the hours it takes is what it pays you an "
     "hour. If that's too low, raise the price, make it faster, or drop it."),
    (r"\bprofit and loss\b|\bp ?(?:&|and) ?l\b|\bincome statement\b",
     "Reading a profit and loss statement: sales at the top; minus cost of goods sold gives gross profit (and gross "
     "margin); minus the other expenses (fees, booth, shipping, advertising, tools, car) gives net profit. Compare it "
     "month to month and with last year: which products and markets carry you, and which costs grew. Ask \"how's "
     "the business doing?\" and I'll read yours from your workshop's records."),
    (r"\bbreak[- ]?even\b",
     "Break-even is where sales just cover costs. Break-even units = fixed costs (booth fees, insurance, the shop, "
     "tools) divided by what each piece leaves after its own cost (price minus materials and fees). A market with a "
     "60 booth fee, selling spoons at 30 that cost 8 to make: 60 / 22, about 3 spoons to break even; everything after "
     "is profit."),
    (r"\b(?:hire|need|get|use)\b[^?]*\baccountant\b|\b(?:cpa|bookkeeper)\b",
     "Hiring an accountant: worth it for the first year's setup (structure, what to deduct, quarterly taxes), when "
     "you add employees or form an LLC, after a big equipment purchase, or once the taxes take more of your time than "
     "they'd cost. Keep the books yourself and have an accountant check and file once a year: it's usually cheaper "
     "than the mistakes. An enrolled agent or a CPA who works with small businesses."),
)


# Selling at a farm stand, a market or a fair, and finding customers (a market sweep, 2026-12-12: 36 of 40 went to
# the model), checked first. Each says the general way; his own numbers stay her market-day tools' (a day's report,
# a debrief, the list for tomorrow).
MARKET = (
    # sweep 441: selling handmade work at a fair (each went to the model); pricing it is core/craft_rules' (the 100th sweep)
    (r"\b(?:display|show|arrange)\w*\b[^?]*\b(?:wooden |wood )?(?:bowls?|boards?|spoons?|cutting boards?|woodwork)\b",
     "Displaying wooden bowls and boards: put them at different heights (risers, crates, a stepped shelf), stand "
     "boards up on easels or a rail so the grain shows, nest a few bowls and stand the best one alone, and let people "
     "pick them up. A bowl of oiled spoons by the register sells extra. Warm lighting and a plain cloth (linen, burlap, "
     "dark) make wood glow; label each with the wood and the finish, and price everything."),
    (r"\bwhat (?:sells|sold|items sell|products sell) (?:the )?best\b[^?]*\b(?:craft|fairs?|markets?|shows?|booth)\b|"
     r"\bbest[- ]sell(?:ing|ers?)\b[^?]*\b(?:craft|fairs?|markets?|shows?)\b",
     "What sells at craft fairs: small, giftable things under about $30 move fastest (spoons, ornaments, coasters, "
     "candles, soap, small boards); a few bigger pieces draw people in and make the small ones look like a deal. Have "
     "price points from low to high, things people can use daily, and seasonal items before holidays. Your own sales "
     "log is the best guide: say \"what sold best\" after a few markets."),
    (r"\bhaggl\w*\b|\b(?:customer|people|someone)\b[^?]*\b(?:lowball\w*|asks? for a (?:discount|deal|better price)|wants? a discount)\b",
     "A customer haggling: smile and hold your price politely (\"that's my price, it's a fair one for the time in "
     "it\"); tell them what goes into the piece. If you want to give a little, offer a bundle instead of a cut (two "
     "spoons for a set price) so the discount buys you a bigger sale. Decide your rule before the show so you aren't "
     "deciding at the table."),
    (r"\b(?:make|design|need)\w*\b[^?]*\b(?:booth |market |shop |business )?(?:sign|banner)\b(?=[^?]*\b(?:booth|market|fair|show|stand|craft)\b)|"
     r"\bbooth (?:sign|banner)\b",
     "A booth sign: your business name big enough to read from 30 feet, and one line about what you make (\"handmade "
     "wooden kitchenware\"), up high where the crowd can see it over people's heads. A wood sign you made yourself "
     "shows your work; a vinyl banner is cheap and travels well. Add a small sign by the register for payments taken "
     "and your website or shop link, and price tags on everything."),
    (r"\bhonou?r (?:system|box|stand)\b|\b(?:steal\w*|theft|thie\w*)\b[^?]*\b(?:farm )?stand\b|\bstand\b[^?]*\b(?:steal\w*|theft)\b",
     "An honor-system farm stand: a locking cash box bolted down (or a slot into a locked box), emptied often so little "
     "sits in it; a payment code (a QR code for a card or payment app) so fewer people need cash; prices posted big; "
     "and a cheap trail camera in view, with a sign that says so. Most people pay; keep the costly things (meat, "
     "honey) for the stand's open hours or a cooler with a lock, and count what's taken each day so you see a pattern "
     "early. Check whether your road and county allow a stand there."),
    (r"\bcsa\b|\bcommunity[- ]supported agriculture\b",
     "A CSA (community-supported agriculture): members pay before the season for a weekly share, which pays for seed "
     "and work up front. Start small (10 to 20 members) with a season you're sure of, price a share from what the same "
     "food costs at the market over the weeks plus a little for the convenience, list what a typical week holds, set "
     "a pickup day and place, and send a short note each week with what's in the box and a recipe. Grow about 20% "
     "more than the shares need, for the bad weeks. A written agreement says members share the season's risk."),
    (r"\brepeat (?:customers?|buyers?|business)\b|\bcustomers? (?:to )?come back\b",
     "Repeat customers: the same day and place every week, the same quality, and remembering names and what they like. "
     "Get their email or number (a sign-up sheet or a card) and tell them when the new batch is ready; a punch card "
     "(the 10th dozen free) or a regulars' heads-up on something scarce; a thank-you note in the bag; and ask what "
     "they'd like you to make. Most of a small business's sales come from the people who already bought once."),
    (r"\b(?:find|get)\w*\b[^?]*\bcustomers?\b|\bwho (?:will|would) buy\b",
     "Finding customers: start with the people who already know you (neighbors, work, church, family) and ask each to "
     "tell one person; a sign at the road; your local Facebook groups and Marketplace; the farmers market; and a "
     "card or flyer at the feed store and the library board. Eggs, honey and bread sell best by word of mouth and a "
     "regular day. Ask every buyer for their number or email to tell them when you have more: repeat buyers are the "
     "business."),
    (r"\bpric\w*\b[^?]*\b(?:vegetables|veggies|produce|eggs|tomatoes|greens|fruit)\b",
     "Pricing produce and eggs: see what the farmers market, the grocery store's local or organic section and other "
     "stands near you charge, then price at or just above the store's organic price, not below the store's regular: "
     "fresh, local and yours is worth more. Know your floor too, what it costs you (seed, feed, water, packaging and "
     "your time), and never go under it. Round numbers sell faster at a stand. Ask \"what should I charge for my "
     "eggs?\" and I'll work it out from your own feed and eggs."),
    (r"\b(?:get|getting) (?:into|accepted (?:at|to|into))\b[^?]*\bmarkets?\b|\b(?:apply|join)\w*\b[^?]*\bfarmers'? markets?\b",
     "Getting into a farmers market: apply early (many take applications in winter for the season), read the rules (many "
     "are growers-only: you sell what you grew or made), and have what they ask for: a description and photos of what "
     "you'll sell, any license or permit it needs, and often liability insurance. Offer something the market lacks; a "
     "new vendor often starts on a waiting list or as a day vendor. Visit as a shopper first and ask the manager."),
    (r"\b(?:set|setting) up\b[^?]*\b(?:booth|stall|table)\b|\b(?:booth|stall)\b[^?]*\b(?:look|display|set ?up|layout)\w*\b|"
     r"\bmake my (?:market )?(?:booth|stall|table) look\b",
     "A market booth that sells: a 10x10 canopy weighted (25 to 40 lb a leg: wind takes canopies), tables at waist "
     "height or raised on risers, a tablecloth to the ground, and the goods stacked full and high in baskets or crates "
     "(a full table looks fresh; a sparse one looks picked over). Prices on everything, big; your name on a banner at "
     "eye level; the best seller at the front corner where people walk in; and you standing, not sitting behind the "
     "table. Take a photo of a good layout to repeat it."),
    (r"\b(?:first|1st)\b[^?]*\b(?:farmers'? )?market\b[^?]*\b(?:need|bring)\b|\bwhat (?:do|should) (?:i|we) (?:need|bring)\b[^?]*\b(?:first )?(?:market|fair|show)\b",
     "A first market: canopy and weights, tables and cloths, your goods (bring more than you think: a full table sells), "
     "price signs, a banner with your name, a cash float and a card reader (charged, with a backup battery), bags, a "
     "notebook for what sold, business cards, water, a chair you won't use much, sunscreen, tape, clips and zip ties, "
     "and any permit or license the market asked for. Get there early. Afterward, tell me how it went and I'll keep "
     "it for next time."),
    (r"\b(?:take|taking|accept\w*)\b[^?]*\b(?:cards?|credit|debit|card payments?)\b|\bcard reader\b",
     "Taking cards at a market: a phone card reader (Square, SumUp, PayPal Zettle or similar) is free or cheap and charges "
     "about 2.5 to 3% a sale; it works offline at most and syncs later, but test that before the day. Charge the reader "
     "and your phone, bring a battery pack, and post a sign that you take cards: card shoppers spend more. A QR code "
     "for a payment app covers the rest. Bring a day's export home and I'll read it into your sales."),
    (r"\b(?:how much|what) (?:change|cash)\b[^?]*\b(?:bring|take|float|start)\b|\b(?:cash )?float\b[^?]*\bmarket\b", _float),
    (r"\b(?:display|arrang\w*|stack\w*)\b[^?]*\b(?:produce|vegetables|veggies|fruit|eggs)\b",
     "Displaying produce: piled full and high (abundance sells), in baskets, crates or bins tilted toward the shopper, "
     "color beside color (red tomatoes by green beans), the same item kept together, and a few cut or opened to show "
     "the inside. Keep the bins topped up from boxes under the table, never empty. Prices on each, and a sign for "
     "what's unusual and how to cook it."),
    (r"\b(?:keep|keeping)\b[^?]*\b(?:produce|vegetables|veggies|greens|lettuce|fruit)\b[^?]*\bfresh\b[^?]*\b(?:market|stand|booth|day)\b",
     "Keeping produce fresh at the market: harvest in the cool of the morning (or the evening before for sturdy crops), "
     "cool it fast in cold water, and keep greens, herbs and berries in coolers with ice packs, out of the sun, putting "
     "out a little at a time. Shade the table (the canopy, and a light cloth over the display), mist greens now and "
     "then, and stand cut herbs and flowers in water. Tomatoes, potatoes, onions and squash stay out of the cooler."),
    (r"\bsell\w*\b[^?]*\b(?:to )?restaurants?\b|\b(?:restaurants?|chefs?)\b[^?]*\b(?:buy|sell)\w*\b",
     "Selling to restaurants: visit in the quiet afternoon (2 to 4), never at lunch or dinner, with a sample and a list "
     "of what you'll have and when. Chefs want the same quality every time, on a set day, at about wholesale price, "
     "with an invoice: start with one or two you can serve well. Herbs, salad greens, specialty items and eggs are the "
     "usual way in. Meat and some foods need licensed processing to be sold to a restaurant."),
    (r"\bsell\w*\b[^?]*\b(?:to )?(?:a |the )?(?:grocery|grocer|store|co-?op)\b",
     "Selling to a grocery store: start with a local or independent store or a food co-op (chains buy through "
     "distributors). Ask for the produce or grocery buyer, bring a sample and your wholesale prices, and expect to give "
     "about half the shelf price. They'll want steady supply, labels or packaging, invoices, sometimes liability "
     "insurance and, for food, the license your state needs. A co-op often has a local-grower program to start in."),
    (r"\bwholesale\b[^?]*\bretail\b|\bretail\b[^?]*\bwholesale\b",
     "Wholesale or retail: retail (market, stand, online, your own customers) gets the full price but costs your time "
     "selling; wholesale (a store, a restaurant, a co-op) sells more at once at about half, with no booth day. Most small "
     "makers do both: retail for the margin and the stories, wholesale for steady volume once the price still leaves a "
     "profit at half. Work out your cost first: if wholesale at half doesn't cover it plus a profit, stay retail."),
    (r"\bsell\w*\b[^?]*\b(?:craft (?:fair|show)|art (?:fair|show)|craft market)\b",
     "Selling at a craft fair: apply early (good fairs fill months ahead), pick ones whose shoppers fit your price, and "
     "bring a range: a few low-priced pieces that sell themselves, your main ones, and one or two showpieces that draw "
     "people in. A full, tidy table at standing height, prices on everything, cards taken, business cards in every "
     "bag, and you talking about how you made it. Afterward, tell me how it went and what sold."),
    (r"\b(?:email|mailing) list\b|\bnewsletter\b",
     "An email list and newsletter: a free plan on an email service (Mailchimp, MailerLite, Buttondown or similar), a "
     "sign-up sheet at the booth and a link on your page, and only people who said yes. Send about every week or two, "
     "short: what's ready now, a photo from the homestead, one story or tip, and where and when to buy. Write it like a "
     "letter to a regular customer; the people who open it are your best buyers."),
    (r"\b(?:market|promot\w*|advertis\w*|grow)\b[^?]*\b(?:on )?(?:instagram|facebook|social media|tiktok)\b|\binstagram\b[^?]*\bfarm\b",
     "Marketing on Instagram: post 3 to 5 times a week, real and close up: the work, the animals, the hands, the finished "
     "goods in good daylight, and you. Tell where and when to buy in every post, use a few local and craft tags, answer "
     "every comment, and post what's ready the day before a market. Short videos of making something reach the most "
     "new people. I can make stock photos and draft posts for you to approve: say \"draft a post about\" a product."),
    (r"\bbusiness cards?\b",
     "A business card: your farm or shop's name and logo, your name, one line of what you sell, a phone or email, your "
     "web page or Instagram, and where to find you (the market and day, or the stand's road). A QR code to your page or "
     "list helps. Keep it simple and readable; put one in every bag."),
    (r"\bname (?:my|our|a|the) (?:farm|homestead|business|shop|brand)\b|\b(?:farm|business|shop) name\b",
     "Naming the farm or shop: short, easy to say and spell, and true to you: the land's feature (a creek, a ridge, a "
     "tree), your family name, an animal, or what you make. Say it aloud, check it's free as a web name and an "
     "Instagram handle, search your state's business registry and the trademark database so nobody near you has it, "
     "and avoid a name tied to one product if you'll grow. Once it's chosen, I'll keep it with your brand."),
    (r"\blogo\b",
     "A logo: one simple mark that reads small (on a sticker or a card) and in one color: the farm's initial, an animal "
     "or a tree, with the name in a clean font. Sketch a few by hand first; a free design tool (Canva) or a local "
     "artist can finish it. Keep the colors and font the same everywhere: labels, signs, cards, posts."),
    (r"\bproduct photos?\b|\b(?:photos?|pictures?)\b[^?]*\b(?:products?|goods|listings?|things i (?:make|sell))\b",
     "Product photos: daylight by a window or outside in shade (never direct sun or the flash), a plain background (a "
     "board, linen, a white sheet), the phone at the item's height, and several shots: the whole piece, a close-up of "
     "the detail, one in use, and one with something for size. Wipe the lens. Share a photo with me and I'll make a "
     "clean stock photo of it."),
    (r"\bsell\w*\b[^?]*\bonline\b|\bonline (?:shop|store)\b",
     "Selling online from the homestead: Etsy for handmade goods (a ready audience, fees about 10% in all), a simple "
     "shop of your own (Square Online, Shopify, Big Cartel) for your regulars, and local pickup through Facebook "
     "groups and Marketplace. Food is the hardest online: most home-kitchen rules don't allow shipping. Good photos, "
     "honest descriptions and quick replies sell; ship within a few days. I can keep your listings in step across them."),
    (r"\bship\w*\b[^?]*\b(?:homemade|handmade|goods|products|orders?|soap|candles|crafts|wood)\b|\bpack\w*\b[^?]*\border\b",
     "Shipping handmade goods: weigh and measure the packed box first and compare the post office's flat-rate boxes, "
     "ground and the carriers' online rates (bought online, they're cheaper than at the counter); wrap each piece so "
     "it can't move (paper, cardboard, bubble wrap), double-box anything fragile, add a thank-you card, and charge "
     "shipping in the price or at cost. Candles may soften in summer heat. Home-kitchen food usually can't be shipped."),
    (r"\bcustomer\b[^?]*\b(?:complain\w*|unhappy|angry|upset)\b|\bcomplaint\b",
     "A customer complaint: listen to the end without arguing, say sorry that it happened, and ask what would make it "
     "right; then fix it fast (replace it, refund it, or redo it), even when it's a little unfair: one happy fix "
     "brings more customers than the cost. Write down what went wrong so it doesn't happen again. Online, answer in "
     "public calmly once and take it to a message. I can draft a reply for you to send."),
    (r"\bdiscount\w*\b|\b(?:sale|deal|bundle)\b[^?]*\bwithout losing\b",
     "A discount that doesn't lose money: work from your cost, never your price, so you know your floor. Better than a "
     "cut: a bundle (3 for the price of a little less), a gift with a bigger purchase, a punch card for regulars, or "
     "end-of-day prices only on what won't keep. A 20% cut on a 50% margin takes away 40% of the profit: you'd need to "
     "sell much more to stay even. Round prices stay easy at the booth."),
    (r"\b(?:market|fair|show)(?: day)?\b[^?]*\bworth (?:it|the time|going)\b|\bworth\b[^?]*\b(?:market|fair|show)\b",
     "Was a market day worth it: take the day's sales, minus the booth fee, the cost of the goods sold, gas, and any "
     "food, then divide by all the hours (packing, driving, the booth and the unpacking): that's what the day paid you "
     "an hour. Count what it gives besides (new customers, emails, orders later). Bring the day's sales in and ask "
     "\"how did the market go?\" for the report, and tell me how it went: I'll keep it with the numbers for next time."),
    (r"\b(?:track|log|record|keep (?:track of|count of))\w*\b[^?]*\bsales\b|\bsales\b[^?]*\b(?:track|log|record)\w*\b",
     "Tracking a market day's sales: a card reader keeps the card sales item by item; for cash, a tally sheet with each "
     "product and a stroke for each sale, or count what you brought and what's left. Bring them to me after: say \"end "
     "of day:\" and the sales (\"2 spoons 50 cash, walnut bowl 40\"), or bring in the Square export, and I'll give "
     "the day's report and keep it with the market."),
    (r"\bhow many\b[^?]*\b(?:items?|pieces?|things|products?|inventory)\b[^?]*\b(?:bring|take)\b",
     "How much to bring to a fair: enough for a full table at the end of the day (a sparse table stops selling), and "
     "about 3 to 5 times what you expect to sell of each thing at a first fair; after that, your own numbers. With "
     "market days kept, I'll say the evening before how many of each usually sell and how many you have on hand."),
    (r"^(?![^?]*\b(?:licen\w*|permit\w*|legal\w*)\b)[^?]*(?:\bsell\w*\b[^?]*\bfirewood\b|\bfirewood\b[^?]*\bsell\w*\b)",
     "Selling firewood: sell seasoned wood (split, stacked and dried 6 to 12 months, under 20% moisture), by the cord "
     "(4 x 4 x 8 ft stacked, 128 cubic feet) or a clearly stated fraction: a \"face cord\" or \"rick\" is only one row "
     "and many states require cord measures by law. Price from what others nearby charge, more for hardwood and "
     "delivered and stacked. Many states limit moving firewood (pests): sell it local, and check your state's rules."),
    (r"^(?![^?]*\b(?:licen\w*|permit\w*|legal\w*)\b)[^?]*(?:\bsell\w*\b[^?]*\bhoney\b|\bhoney\b[^?]*\bsell\w*\b)",
     "Selling honey: raw honey from your own hives is one of the easiest home foods to sell; many US states exempt small "
     "beekeepers from a license, but check your state's rules. Strain it, keep it under 18.6% moisture (capped frames), "
     "jar it in clean glass, and label it: \"Honey\", the net weight, your name and address, and no claim that it "
     "treats anything. Price like local honey at the market (often more than the store), and offer comb honey too."),
)

LOCAL = (
    # selling soap (a soap and candle sweep, 2026-12-12: each went to the model): true soap, cosmetic claims, labels
    (r"\b(?:sell|selling)\b[^?]*\b(?:homemade |handmade |my |own )?soaps?\b|\bsoaps?\b[^?]*\b(?:license|legal\w*|"
     r"fda)\b",
     _us_rule("Selling homemade soap (US): no license for the soap itself in most places, beyond your state's sales tax "
              "permit and any local business license. A true soap (fats and lye, sold only to clean) is a consumer "
              "product, not an FDA cosmetic. Call it moisturizing, deodorizing or anything for the skin and it's a "
              "cosmetic (ingredients listed, FDA's rules); say it treats acne, eczema or anything and it's a drug, "
              "which you can't sell without approval. Product liability insurance is wise, and markets often ask for "
              "it.", "Soap, cosmetics and their labels have their own rules where you live: your country's consumer "
              "product or cosmetics authority has them, and your local council the business side.")),
    (r"\blabel\w*\b[^?]*\bsoaps?\b|\bsoaps?\b[^?]*\blabel\w*\b",
     _us_rule("Labeling soap (US): any soap sold needs, on the package, what it is (\"soap\"), its net weight (in ounces "
              "and grams), and your business name and city, state and zip. A true soap needs no ingredient list, "
              "though most makers give one. Once it makes a cosmetic claim (moisturizing, for the skin), it's a "
              "cosmetic: ingredients listed by their standard (INCI) names, most to least, on the outer label. No "
              "claim that it treats or cures anything.", "Soap, cosmetics and their labels have their own rules "
              "where you live: your country's consumer product or cosmetics authority has them.")),
    (r"\bchickens?\b[^?]*\b(?:in town|in the city|city limits|backyard|suburbs?|neighbou?rhood|allowed|legal)\b|\bbackyard chickens?\b",
     _us_rule("Chickens in town (US): many cities allow a few hens (often 3 to 6) and no roosters, with a coop set back "
              "from property lines (often 10 to 25 ft) and sometimes a permit; some ban them, and HOA rules can forbid "
              "them even where the city allows. Search your city's code for \"poultry\" or call its zoning office, "
              "and read your HOA covenants.", _LOCAL_ELSE)),
    (r"^(?![^?]*\binsur\w*\b)[^?]*(?:\b(?:sell\w*|vend\w*)\b[^?]*\bfarmers'? markets?\b|\bfarmers'? markets?\b[^?]*\bsell\w*\b)",
     _us_rule("Selling at a farmers market (US): raw fruit and vegetables you grew usually need no license; each market "
              "has its own rules, fee and application (many want growers only, and liability insurance). Eggs, meat, "
              "dairy, cut fruit and anything cooked or canned follow your state's food rules (cottage food or a "
              "license). Your state may also want a sales tax permit for taxable items.", _LOCAL_ELSE)),
    (r"\binsur\w*\b[^?]*\b(?:farmers'? markets?|craft (?:fair|show)s?|vendors?|booths?)\b",
     _us_rule("Insurance for a market or fair (US): most farmers markets and many craft fairs require vendor liability "
              "insurance, often 1 million dollars per claim, naming the market as additional insured. It's sold by "
              "the day or the year by vendor insurance companies, usually a few hundred dollars a year or less. Your "
              "homeowner's policy usually doesn't cover selling.", _LOCAL_ELSE)),
    (r"\b(?:permit|licen[cs]e)\b[^?]*\b(?:drill\w*|dig\w*)\b[^?]*\bwells?\b|\bwells?\b[^?]*\b(?:permit|licen[cs]e)\b",
     _us_rule("A well's permit (US): most states and counties require one before drilling, and a licensed driller who "
              "files the well log; the county health department often sets the distances from septic systems (often "
              "50 to 100 ft) and property lines, and tests the water after. Call your county health department or your "
              "state's water resources office.", _LOCAL_ELSE)),
    (r"\b(?:permit|licen[cs]e|inspect\w*)\b[^?]*\bseptic\b|\bseptic\b[^?]*\b(?:permit|licen[cs]e|inspect\w*)\b",
     _us_rule("A septic system's permit (US): needed almost everywhere, from the county health department: a soil or "
              "perc test, a designed system sized to the bedrooms, a licensed installer, and an inspection before it's "
              "covered. Repairs and replacements usually need one too.", _LOCAL_ELSE)),
    (r"\b(?:permit|licen[cs]e|inspect\w*)\b[^?]*\bsolar\b|\bsolar\b[^?]*\b(?:permit|licen[cs]e|inspect\w*)\b",
     _us_rule("Solar panels' permits (US): a building and an electrical permit almost everywhere for a system wired to "
              "the house, and the utility's interconnection approval before it ties to the grid. A small off-grid "
              "set-up (a panel, a charge controller and a battery for a shed) often needs none: ask your building "
              "office. An electrician should make the house connection.", _LOCAL_ELSE)),
    (r"\b(?:permit|licen[cs]e)\b[^?]*\bponds?\b|\bponds?\b[^?]*\b(?:permit|licen[cs]e|legal)\b",
     _us_rule("A pond's permit (US): many need none, but a pond in or near a stream or wetland needs the Army Corps of "
              "Engineers' and the state's permit; a dam over a set height or water volume needs the state dam safety "
              "office's; and some states require a water right for what it holds. Your county's soil and water "
              "conservation district can tell you, and often helps design it for free.", _LOCAL_ELSE)),
    (r"\b(?:legal|allowed|law|laws|illegal)\b[^?]*\brain ?water\b|\brain ?water\b[^?]*\b(?:legal|allowed|law|laws|illegal)\w*\b",
     _us_rule("Collecting rainwater (US): legal in every state; a few (Colorado, Utah) cap how much you may store "
              "(Colorado about 110 gallons in two barrels), and some states encourage it with rebates. Drinking it "
              "needs filtering and disinfecting; local codes may govern tying it into a house's plumbing.", _LOCAL_ELSE)),
    (r"\b(?:live|living|stay\w*)\b[^?]*\b(?:rv|camper|travel trailer|motorhome)\b[^?]*\b(?:land|property|lot)\b",
     _us_rule("Living in an RV on your own land (US): many counties allow it only while building a house with a permit, "
              "or for a limited time each year; others allow it in rural zones with an approved septic or sewer "
              "hookup, water and power; some ban it. Ask the county planning or zoning office before you buy or move in, "
              "and get it in writing.", _LOCAL_ELSE)),
    (r"\btiny (?:house|home)\b",
     _us_rule("A tiny house on your land (US): one on a foundation is a house: it must meet the building code, a minimum "
              "size in many places (some codes allow very small homes), and the zoning; one on wheels is usually an RV, "
              "often not allowed as a full-time home. Some counties now allow them as accessory dwellings. Ask the "
              "county planning office what your zone allows.", _LOCAL_ELSE)),
    (r"\b(?:how|where|find|check|look up)\b[^?]*\b(?:my |our |the )?(?:land|property|lot|parcel)\b[^?]*\bzon\w*\b",
     _us_rule("Finding your land's zoning (US): look up the parcel on your county's online GIS or zoning map (search "
              "\"your county GIS parcel\"), or call the county or city planning and zoning office with the address or "
              "parcel number; then read that zone's allowed uses in the zoning code. Also check for deed restrictions "
              "and HOA covenants, which can be stricter.", _LOCAL_ELSE)),
    (r"\bwhat\b[^?]*\bzoning\b|\bzoning\b[^?]*\bmean\w*\b",
     "Zoning is the local government's map and rules for what land may be used for: residential, agricultural, "
     "commercial and so on, and within each the lot sizes, setbacks from the lines, building heights, and what "
     "animals and businesses are allowed. Agricultural and rural zones usually allow the most livestock and farm "
     "buildings. A use that doesn't fit can sometimes get a variance or special permit."),
    (r"\bproperty (?:lines?|corners?|boundar\w*|pins?)\b",
     "Finding your property lines: start with the deed and the plat or survey from your closing papers, and your "
     "county's GIS map (close, but not exact). Look for the survey pins, iron rods at the corners, often a few inches "
     "underground: a metal detector helps. Only a licensed surveyor's survey is exact and holds up in a dispute; it "
     "usually costs several hundred to a few thousand dollars."),
    (r"\bsurvey\w*\b[^?]*\bfence\b|\bfence\b[^?]*\bsurvey\w*\b",
     "A survey before a fence: not always required, but wise on a line you aren't sure of: a fence on the neighbor's "
     "side can mean tearing it out. Many people set the fence a foot or two inside their line. Talk to the neighbor "
     "first, check whether a permit and a height limit apply, and call 811 before digging the posts."),
    (r"\bright[- ]to[- ]farm\b",
     _us_rule("Right-to-farm laws (every US state has one) protect an established farm from nuisance lawsuits over its "
              "normal noise, smells and dust, especially when neighbors moved in after the farm. They usually require "
              "the farm to follow good practice and laws, and they often don't cover a hobby flock in a residential "
              "zone or a new or changed operation. Your state's agriculture department has its text.", _LOCAL_ELSE)),
    (r"\broosters?\b[^?]*\b(?:neighbou?rs?|complain\w*|noise|loud|legal|allowed|ban\w*)\b|\bneighbou?rs?\b[^?]*\broosters?\b",
     "A neighbor and a rooster: many towns ban roosters or count crowing under noise rules, while rural and "
     "agricultural zones usually allow them and right-to-farm laws may protect a farm. Check your zoning first. "
     "Keeping him in a dark, insulated coop until a reasonable hour quiets the dawn crowing; talking with the "
     "neighbor (and a dozen eggs) does more than the law."),
    (r"\bhow many\b[^?]*\b(?:animals|livestock|chickens|goats|cows|horses|sheep)\b[^?]*\b(?:acre|acres|per acre|allowed)\b",
     "Animals per acre depend on your pasture and rainfall and on local rules. On good, well-managed pasture, a rough "
     "guide per acre: 1 to 2 cows or horses (often 2 acres each), 5 to 10 sheep or goats, or about 100 to 250 pastured "
     "chickens moved often; dry or poor land carries far less. Many counties also limit animal units per acre in "
     "smaller lots: check your zoning."),
    (r"\b(?:permit|allowed|legal|law)\b[^?]*\bburn\w*\b[^?]*\b(?:brush|leaves|yard waste|pile|trash)\b|\bburn\w*\b[^?]*\b(?:brush|pile)\b[^?]*\bpermit\b",
     _us_rule("Burning brush (US): many counties and states require a burn permit or a daily burn day, ban burning in "
              "dry or windy weather and in town, and never allow burning trash or plastic. Call the fire department "
              "or check the state forestry office's site for the day. Keep the pile small, away from buildings and "
              "trees, with water and a rake at hand, and never leave it.", _LOCAL_ELSE)),
    (r"\b(?:butcher\w*|slaughter\w*|process\w*)\b[^?]*\b(?:on|at) (?:my|our|the) (?:farm|land|property|homestead)\b",
     _us_rule("Butchering on your own farm (US): you may slaughter your own animals for your own family's table; "
              "selling the meat needs a USDA- or state-inspected processor (poultry has a small-farm exemption up to "
              "1,000 or 20,000 birds a year, with rules). Many towns limit slaughter in residential zones. Dispose of "
              "offal by burying it deep or composting it properly.", _LOCAL_ELSE)),
    (r"\bsell\w*\b[^?]*\b(?:plants|seedlings|starts|nursery stock|transplants)\b",
     _us_rule("Selling plants (US): many states require a nursery or plant dealer license (often cheap) and a pest "
              "inspection to sell live plants, trees and shrubs, even a few; vegetable starts at a farmers market are "
              "sometimes exempt. Your state's agriculture department has the license. Seeds have their own labeling "
              "rules.", _LOCAL_ELSE)),
    (r"^(?![^?]*\b(?:eggs?|honey|meat|milk|produce|food|baked|firewood|plants)\b)[^?]*(?:\bbusiness licen[cs]e\b|\blicen[cs]e\b[^?]*\bsell\w*\b[^?]*\bcrafts?\b)",
     _us_rule("A business license to sell crafts (US): many cities and counties require a general business license even "
              "for a home business, and most states a seller's (sales tax) permit to sell taxable goods; craft fairs "
              "often ask for that permit number. Using a name other than your own needs a DBA filing. Your city "
              "hall and state revenue office have them; they're usually inexpensive.", _LOCAL_ELSE)),
    (r"\bsales tax\b[^?]*\b(?:craft|fair|market|show|booth)\w*\b|\b(?:craft|fair|market|show|booth)\w*\b[^?]*\bsales tax\b",
     _us_rule("Sales tax at a craft fair (US): in most states yes, on taxable goods: you need your state's seller's "
              "permit and collect the rate for the fair's location (some events collect it for vendors, or you get a "
              "temporary permit for an out-of-state show). Food and unprocessed produce are often exempt. Keep "
              "each event's sales for your filing.", _LOCAL_ELSE)),
    (r"\b(?:what|which)\b[^?]*\brecords?\b[^?]*\bfarm\b|\bfarm\b[^?]*\brecords?\b[^?]*\bkeep\b",
     "A small farm's records: every sale and expense with receipts (for taxes and to see what pays); animals' "
     "births, purchases, treatments, withdrawal times and deaths; feed and yields; plantings, sprays and harvests "
     "by field; mileage for farm trips; and equipment and its repairs. Keep tax records 7 years. MIA keeps "
     "many of these for you: say what happened and she logs it."),
    (r"\bfsa\b|\b(?:farm )?service agency\b|\bregister\w*\b[^?]*\bfarm\b[^?]*\busda\b|\busda\b[^?]*\bregister\w*\b|\bfarm number\b",
     _us_rule("Registering a farm with the USDA: visit your county's USDA Service Center (Farm Service Agency) with "
              "your ID, deed or lease and tax ID, and fill in forms AD-2047 (customer data) and CCC-902 (farm "
              "operating plan). They give a farm and tract number, which is needed for FSA loans, disaster programs, "
              "NRCS cost-share and some state tax breaks. It's free.", _LOCAL_ELSE)),
    (r"\bgrants?\b[^?]*\b(?:farms?|farmers?|homestead\w*|agricultur\w*)\b|\b(?:farms?|farmers?)\b[^?]*\bgrants?\b",
     _us_rule("Grants for small farms (US): NRCS's EQIP and its high tunnel program pay toward hoop houses, fencing, "
              "water and soil work; FSA has microloans and beginning-farmer loans; SARE gives farmer research grants; "
              "USDA Rural Development's REAP helps with solar and efficiency; and states have their own. Start at your "
              "county USDA Service Center and extension office. Most are cost-share, paid back after the work.",
              _LOCAL_ELSE)),
    (r"\b(?:licen[cs]e|permit|legal|allowed|rules?|law)\b[^?]*\bsell\w*\b[^?]*\bhoney\b|\bsell\w*\b[^?]*\bhoney\b[^?]*\b(?:licen[cs]e|permit|legal|allowed|rules?|law)\b",
     _us_rule("Selling honey (US): most states let a small beekeeper sell raw honey without a license under a cottage "
              "food or honey exemption, often up to a set amount a year; the label must give \"honey\", the net "
              "weight, your name and address. Flavored or creamed honey and other hive products may need more. Your "
              "state's agriculture department has the limits, and some states want hives registered.", _LOCAL_ELSE)),
)


RULES = (
    # personal money's rules of thumb (a sweep, 2026-12-03: each went to the model); US figures only in the US
    # sweep 612: how to save for retirement, a car loan's rate and a lower bill (each went to the model)
    (r"^(?![^?]*\bhow much\b)[^?]*\b(?:how (?:do|can|should) (?:i|we)|best way to)\b[^?]*\b(?:save|saving|start saving|invest)\b[^?]*\bretire\w*\b",
     "Saving for retirement, in the usual order (general guidance, not advice for your situation): put in enough at "
     "work to get any employer match (free money); then an IRA (in the US, a Roth if your tax rate is low now); then "
     "more at work, aiming at about 15% of income in all. Invest it in low-cost, broad index or target-date funds, "
     "set it to go in automatically each payday, raise it a point a year, and leave it alone through the ups and "
     "downs. Self-employed: a SEP IRA or solo 401(k)."),
    (r"\b(?:good|fair|normal|average|decent)\b[^?]*\b(?:interest )?rate\b[^?]*\b(?:car|auto|truck|vehicle) loans?\b|\b(?:car|auto|truck) loan\b[^?]*\b(?:good|fair|normal) (?:interest )?rate\b",
     "A good car loan rate depends on your credit score and today's rates, so compare rather than guess: get a quote "
     "from a credit union and your bank before the dealer (they'll often beat it, or the dealer will match it), and "
     "look up the current average for your score and term (new cars are usually a few points lower than used). A "
     "shorter term costs less in all; keep it to 60 months or under, and bargain the car's price before the loan."),
    (r"\bnegotiat\w*\b[^?]*\b(?:bills?|rates?|lower|price)\b|\b(?:get|have)\b[^?]*\b(?:internet|phone|cable|insurance) bill\b[^?]*\b(?:lowered|down|reduced)\b",
     "Getting a bill lowered (internet, phone, TV, insurance): look up what new customers and competitors pay, then "
     "call and ask for the retention or loyalty department; say you're thinking of leaving and name the better price. "
     "Ask about promotions, a lower plan you'd be fine with, and dropping extras (equipment rental, add-ons). Polite "
     "and firm; if the first person says no, thank them and call again. For insurance, shop it every year or two."),
    # what one should have, never his own balance (the review)
    (r"^(?![^?]*\b(?:do (?:i|we) have|did (?:i|we)|balance|loan|withdraw\w*|cash(?:ing)? out)\b)[^?]*?(?:\bhow much\b[^?]*"
     r"\b(?:saved|save|have)\b[^?]*\bretire\w*\b|\bretirement\b[^?]*\b(?:how much|enough|on track)\b)",
     "A common yardstick for retirement savings: about 1 times your yearly income saved by 30, 3 times by 40, 6 times by "
     "50, 8 times by 60 and 10 times by 67, saving about 15% of income a year (an employer's match counts). Behind is "
     "common: what matters is raising the rate a little each year. A paid-off homestead that grows its food and makes "
     "its power needs far less."),
    (r"^(?![^?]*\b(?:do (?:i|we) have|did (?:i|we)|balance|loans?|withdraw\w*|cash(?:ing)? out|rollover|roll over)\b)"
     r"[^?]*?(?:\b401 ?\(?k\)?\b|\b(?:roth )?iras?\b[^?]*\b(?:how much|limit|contribut\w*|max)\b|\b(?:how much|limit|max)"
     r"\b[^?]*\b(?:roth )?iras?\b)",
     _us_rule("A 401(k): put in at least enough to get your employer's full match (it's free money), and work toward 15% of "
              "pay. The 2026 limits are $24,500 a year into a 401(k) ($8,000 more at 50 and up) and $7,500 into an IRA. "
              "A Roth puts after-tax money in and takes it out tax-free in retirement; a traditional one the other way "
              "round. For the balance, the usual yardstick is your yearly pay saved by 30, three times by 40, six by 50.",
              _NOT_HIS_COUNTRY)),
    (r"\b(?:pay (?:off|down) (?:my |the )?debts?|debt)\b[^?]*\b(?:or|vs\.?|versus|before|first)\b[^?]*\b(?:save|saving|"
     r"invest\w*)\b|\b(?:save|saving|invest\w*)\b[^?]*\b(?:or|vs\.?|versus|before|first)\b[^?]*\b(?:pay (?:off|down)|debt)\b",
     "Debt or savings, in the usual order: a small emergency cushion first (a month's spending), then any employer "
     "retirement match, then pay off high-interest debt (credit cards, anything over about 7 to 8%) as fast as you can, "
     "then build 3 to 6 months of expenses, then invest. Low-rate debt (a cheap mortgage or car loan) can ride while you "
     "save. Ask \"what do I owe?\" and I'll list yours by rate."),
    (r"\b(?:build|raise|improve|boost|fix|establish)\w*\b[^?]*\bcredit(?: score)?\b|\bcredit score\b[^?]*\b(?:higher|up|"
     r"better|improve)\b",
     "Building credit: pay every bill on time (the biggest part of the score), keep card balances under 30% of their "
     "limits (under 10% is best) and pay them in full, keep your oldest accounts open, and apply for new credit rarely. "
     "With little history, a secured card or a credit-builder loan used lightly and paid on time starts it. Check your "
     "credit reports for mistakes and dispute anything wrong."),
    (r"\b(?:good|bad|great|average|excellent|decent)\b[^?]*\bcredit score\b|\bcredit score\b[^?]*\b(?:good|bad|great|"
     r"average|excellent|decent)\b",
     _us_rule("Credit scores (FICO, 300 to 850): 800 and up exceptional, 740 to 799 very good, 670 to 739 good, 580 to "
              "669 fair, under 580 poor. About 740 and up gets the best loan rates; the US average is about 715.",
              "Credit scores are kept differently by country, each bureau on its own scale: your bureau's report says "
              "what's good on its scale, and paying on time and keeping balances low raise any of them.")),
    (r"\bhow much (?:house|home|mortgage)\b[^?]*\bafford\b|\bafford\b[^?]*\b(?:house|home|mortgage)\b",
     "How much house: the usual lender rule is a mortgage payment (with taxes and insurance) of no more than 28% of your "
     "gross monthly income, and all debt payments together under 36%; a price about 3 to 4 times your yearly income with "
     "20% down. Leave room for upkeep (about 1 to 2% of the price a year) and keep your emergency fund apart from the "
     "down payment. On land, a smaller house paid off sooner buys the most freedom."),
    (r"^(?![^?]*\b(?:do (?:i|we) pay|did (?:i|we)|owe|charge|pasture|land|field|acres?|rental|tenant|barn|storage)\b)"
     r"[^?]*?(?:\bhow much\b[^?]*\b(?:spend|pay|afford)\b[^?]*\brent\b|\brent\b[^?]*\bhow much\b[^?]*\b(?:afford|spend|"
     r"income)\b)",
     "Rent: the usual rule is about 30% of your gross income at most (some say 25% of take-home), so a yearly income of "
     "50,000 affords about 1,250 a month. Less leaves room to save toward land of your own."),
    (r"\bhow (?:do|can|should) (?:i|we) (?:make|start|set up|create|build|do) (?:a |my |our )?(?:new year'?s?'? |new |yearly |annual )?budget\b|\bbudget(?:ing)? "
     r"(?:tips|basics|for beginners)\b|\bhelp me (?:make|set up|create|build|plan|do) (?:a |my |our )?budget\b",  # sweep 411
     "A budget: list your take-home pay for the month, then your fixed bills, then the rest by category (groceries, "
     "fuel, the animals, savings), giving all of it a job until it's assigned; track what you spend against it "
     "and adjust next month. Pay savings first, like a bill. Here: tell me what you spend (\"I spent 30 on feed\") and "
     "ask \"how's my budget looking?\" or \"where is my money going?\" and I'll keep it with you."),
    # what one should spend, never what he did ("how much did I spend on groceries this month?" is his own)
    (r"^(?![^?]*\b(?:did|spent|this (?:month|week|year)|last (?:month|week|year)|chickens?|hens|animals|livestock|dogs?|"
     r"cats?|pets?|goats?|pigs?)\b)[^?]*?(?:\bhow much\b[^?]*\b(?:spend|"
     r"budget)\b[^?]*\bgrocer\w*\b|\bgrocer\w*\b[^?]*\bbudget\b)",
     "Groceries: many households spend about 10 to 15% of take-home pay, a thrifty one far less and a liberal one about "
     "twice a thrifty one's. A garden, hens and buying staples in bulk cut it the most. Ask \"how much did I spend on groceries this month?\" for your own."),
    (r"\bhow much (?:should|do) (?:i|we|you) tip\b|\btip(?:ping)?\b[^?]*\b(?:how much|percent|%|etiquette)\b",
     _us_rule("Tipping in the US: a sit-down restaurant 18 to 20% of the bill before tax (15% for so-so service), a bar "
              "$1 to $2 a drink, food delivery 15 to 20% (at least $3 to $5), a haircut 15 to 20%, movers or a tree crew "
              "$20 to $40 a worker for a half day, and counter service optional.",
              "Tipping differs by country: in much of Europe service is included and a small round-up is plenty; ask "
              "where you are.")),
    (r"^(?![^?]*\btax\w*\b)[^?]*?(?:\b(?:how much|cost|costs|price)\b[^?]*\bllc\b|\bllc\b[^?]*\b(?:how much|cost|costs|"
     r"fee|fees)\b)",
     _us_rule("An LLC costs its state's filing fee, about $50 to $500 (most $100 to $200), plus a yearly report or fee in "
              "most states ($0 to $300; California's is an $800 franchise tax). You can file it yourself on the state's "
              "website; a registered agent service is optional (about $50 to $300 a year). It separates the business's "
              "debts from you, not its taxes: a one-person LLC is taxed like a sole proprietor unless you choose "
              "otherwise.", _NOT_HIS_COUNTRY)),
    # a side business started and its books kept (a sweep, 2026-12-02: each went to the model); never its taxes
    (r"^(?![^?]*\b(?:tax\w*|eggs?|trucks?|cars?|plans?|documents?|accounts?|licen[cs]es?|permits?|did|when|llc)\b)"
     r"[^?]*\bhow (?:do|can|should|would) (?:i|we) (?:start|set up|begin|launch|get started with)\b[^?]*\b(?:side "
     r"(?:business|hustle|gig)|small business|(?:a |my |our )business)\b(?!'s)",
     "Starting a side business: pick one thing you can make or do well and a buyer you can name (a neighbor, a market, "
     "Etsy), and sell a few before you spend much: preorders tell you what people want. Price it from your costs, "
     "materials plus your hours at a fair wage plus 10 to 20% for the shop, then check what the same thing sells for. "
     "Check the rules where you live (a business license, the home-food rules for food, a sales tax permit), open a "
     "separate account or card for it, and keep its money and receipts apart from the first sale. Set some of each "
     "sale aside for taxes. Ask \"what should I charge for ...\" or \"how much should I set aside for taxes on my egg "
     "sales?\" and I'll work them out."),
    (r"^(?![^?]*\btax\w*\b)[^?]*\b(?:track\w*|keep(?:ing)? (?:track of|records? of)|record\w*|log\w*|organi[sz]e)\b"
     r"[^?]*\bbusiness\b[^?]*\b(?:expenses?|spending|costs?|receipts?|books?|money|income)\b",
     "Keeping a business's books: run every business charge through its own account or card, so the bank keeps the "
     "record; photograph each receipt the day you get it; put each expense in its category (supplies, feed, fuel, "
     "fees, tools, mileage) and each sale with its date; and keep them three years or more. Here: link your bank and "
     "ask \"which charges need a business?\" to sort them to it, tell me \"drove 34 miles to the feed store for the "
     "business\" to log mileage, and ask \"how's the business money?\" for how it's doing."),
    # a sweep, 2026-12-02: each went to the model; US rules, said only in the US
    (r"^(?![^?]*\b(?:set (?:aside|away)|save|on (?:my|our)|side|eggs?|sales|business|hustle|income)\b)[^?]*?(?:\b(?:"
     r"quarterly|estimated) (?:taxes|tax payments?|taxes due|tax)\b|\bwhen (?:are|is) (?:my )?(?:quarterly|estimated) "
     r"tax)",
     _us_rule("US quarterly estimated taxes are due April 15, June 15, September 15 and January 15 of the next year (the "
              "next business day when one falls on a weekend), with Form 1040-ES. Pay them if you'll owe $1,000 or more "
              "for the year; you're safe from the penalty paying 100% of last year's tax (110% if your income was over "
              "$150,000) or 90% of this year's.", _QUARTERLY_ELSE)),
    (r"\bhow much is (?:the )?self[- ]employment tax\b|\bwhat(?:'s| is) (?:the )?self[- ]employment tax(?: rate)?\b",
     _us_rule("US self-employment tax is 15.3% (12.4% Social Security, up to that year's wage cap, plus 2.9% Medicare) on "
              "92.35% of your net self-employment profit, on top of income tax; half of it is deducted from your "
              "income. Ask \"how much should I set aside for taxes on my egg sales?\" and I'll work out a set-aside.",
              _QUARTERLY_ELSE)),
    (r"\bemergency (?:fund|savings|money|cushion)\b|\brainy day (?:fund|savings)\b|\bsave\w*(?: aside| away)? for "
     r"emergencies\b", emergency_fund),
    (r"\b50 ?/? ?30 ?/? ?20\b|\bfifty thirty twenty\b",
     "The 50/30/20 rule splits take-home pay: about 50% to needs (housing, food, utilities, insurance, minimum "
     "payments), 30% to wants, and 20% to savings and paying debt down faster. It's a starting point: on a homestead, "
     "money put into what cuts a bill for good (a garden, hens, a wood stove) can count toward the 20."),
    # a side income's, never a house, car, land, stocks or timber sold (capital gains, no self-employment tax) or sales
    # tax (the review, 2026-12-02)
    (r"^(?![^?]*\b(?:property|sales tax|refund|return due|file|house|home|car|truck|vehicle|land|acres?|stocks?|shares|"
     r"crypto\w*|bitcoin|timber|inheritance|garage sale|yard sale)\b)[^?]*?(?:\btax\w*\b[^?]*\b(?:side (?:income|"
     r"hustle|business|gig|job)|(?:selling|sales of|sell) (?:my |our )?(?:eggs|honey|goods|produce|vegetables|crafts|"
     r"baked goods|bread|jam|plants|firewood|meat|soap|candles|on etsy)|egg sales|produce sales|farm income|"
     r"self[- ]employ\w*|1099|my business|extra income)\b|\b(?:side (?:income|hustle|business|gig)|self[- ]employ\w*|egg sales|farm income)\b[^?]*\btax\w*\b|"
     r"\bset (?:aside|away) for (?:taxes|tax)\b|\bself[- ]employment tax\b)", side_tax),
    (r"\b(?:licen[cs]e|permit|legal|allowed|law|rules?|regulations?|inspect\w*)\b[^?]*\b(?:sell\w*|sale)\b[^?]*\beggs?\b|"
     r"\bsell\w* eggs?\b[^?]*\b(?:licen[cs]e|permit|legal|allowed|law|rules?|regulations?)\b|"
     # "can I sell eggs from my farm?" (a rules and permits sweep, 2026-12-12)
     r"\bcan (?:i|we) sell (?:my |our )?(?:own |farm |fresh )?eggs\b",
     _us_rule("Selling your own hens' eggs: most US states let a small flock sell straight to customers without a license "
     "(the cutoff runs from about 150 to 3,000 hens by state), as long as they're clean, kept at 45 F or below, and "
     "labeled ungraded with your name and address; many states forbid reusing store cartons. Selling to a store or "
     "restaurant usually needs a license and grading. Your state's department of agriculture has its own rules.")),
    (r"\bcottage food\b|\b(?:sell\w*|sale)\b[^?]*\b(?:baked goods|bread|cookies|jams?|jelly|candy|pies?|cakes?|"
     r"canned goods|pickles|salsa)\b[^?]*\b(?:from (?:my |our )?(?:home|house|kitchen)|licen[cs]e|permit|legal|"
     r"allowed|law)\b|\b(?:licen[cs]e|permit|legal|allowed)\b[^?]*\bsell\w*\b[^?]*\b(?:baked goods|bread|cookies|jams?|"
     r"pies?|cakes?|food)\b",
     _us_rule("Cottage food laws (every US state has a version) let you make and sell shelf-stable foods from your home kitchen "
     "straight to customers: breads, cookies, cakes without cream fillings, jams and jellies, dry mixes, candy, often "
     "high-acid pickles. Meat, dairy, cream pies, low-acid canned goods and most things needing a fridge aren't "
     "allowed. Most states ask for a label (your name, address, ingredients, allergens and \"made in a home kitchen\"), "
     "some a permit, a food handler course or a yearly sales cap. Your state's department of agriculture or health "
     "has its list.")),
    # selling at a farmers market and starting a market garden (a whole-turn sweep, 2026-12-03: each went to the model)
    (r"\bhow (?:do|can|should) (?:i|we) (?:start )?(?:sell\w*|get into|become a vendor)\b[^?]*\bfarmers'? market\b|"
     r"\bfarmers'? market\b[^?]*\b(?:booth|stall|space|vendor)\b[^?]*\b(?:cost|fee|price)\b|\b(?:booth|stall|vendor) "
     r"(?:fees?|space)\b[^?]*\bfarmers'? market\b|\bhow much (?:is|does|do) (?:a |the )?(?:farmers'? market )?(?:booth|stall)\b",
     # US fees and permits only in the US (dollars said as typed: never to someone outside it)
     _us_rule("Selling at a farmers market: ask the market manager for a vendor application in winter or early spring "
              "(good markets fill and keep waiting lists); booth fees usually run about $10 to $50 a market day, or a "
              "season fee of a few hundred dollars; many want vendor liability insurance (a few hundred dollars a year, "
              "or a market group policy). Have your permits in order first: your state's cottage food or egg rules, "
              "and a sales tax permit. Bring a 10 by 10 canopy with weights, a table, clear price signs, change and a "
              "card reader; full tables and the same spot every week bring regulars.",
              "Selling at a farmers market: ask the market manager for a vendor application early in the year (good "
              "markets keep waiting lists); expect a pitch fee a market day or a season, and often public liability "
              "insurance. Your local food safety authority has what you may sell from home. Bring a canopy with "
              "weights, a table, clear price signs, change and a card reader; full tables and the same spot every week "
              "bring regulars.")),
    (r"\bhow (?:do|can|should) (?:i|we) start\b[^?]*\bmarket garden\b|\bstart\w*\b[^?]*\bmarket garden\b[^?]*\b(?:how|"
     r"where|what)\b",
     "Starting a market garden: start small, a quarter acre or less in permanent 30 inch beds you can reach across, "
     "with water at the beds (drip and a timer). Grow a few quick, high-value crops well (salad greens, radishes, "
     "herbs, cherry tomatoes, garlic) rather than everything, and line up who buys before you plant: a farmers "
     "market, a farm stand, a CSA of 10 to 20 families, or a restaurant. Keep your costs and sales by crop from the "
     "first season, and grow next year by what paid. Ask \"how much can I make from a market garden?\" for the sums."),
    # raw milk and firewood, each its own (a sweep, 2026-12-02)
    (r"\braw milk\b[^?]*\b(?:licen[cs]e|permit|legal|allowed|law|sell\w*|sale)\b|\b(?:can|may) (?:i|we|you) (?:legally )?"
     r"sell\b[^?]*\braw milk\b|\b(?:licen[cs]e|permit|legal|allowed)\b"
     r"[^?]*\bsell\w*\b[^?]*\braw milk\b|\bherd ?shares?\b",
     _us_rule("Raw milk is the most tightly ruled food there is: some US states allow it sold in stores, some only "
              "from the farm, some only through a herd share (buyers own part of the animal), and some ban its sale "
              "outright. Your state's department of agriculture has its rule; a permit and regular testing are usual "
              "where it's allowed.")),
    (r"\b(?:licen[cs]e|permit|legal|allowed|law|rules?)\b[^?]*\bsell\w*\b[^?]*\bfire ?wood\b|\bsell\w* fire ?wood\b[^?]*"
     r"\b(?:licen[cs]e|permit|legal|allowed|law|rules?)\b",
     _us_rule("Selling firewood rarely needs a license in the US, but most states require selling it by the cord or a "
              "stated part of one (128 cubic feet stacked), never by the \"load\" or \"face cord\" alone, and many "
              "restrict or advise against moving it far (across county or state lines) because of pests like the "
              "emerald ash borer: buy and sell it local, or kiln-dried and certified. Your state's forestry or "
              "agriculture department has its rules.",
              "Selling firewood: sell it by a stated measure (a cord or cubic metres stacked), and keep it local, since "
              "moving firewood spreads tree pests; your country's forestry or agriculture department has its rules.")),
    # a second money sweep (2026-12-11: 26 of 40 went to the model), each by its subject; US rules only in the US
    (r"\b(?:file|pay|owe|report)\b[^?]*\btax\w*\b[^?]*\bside (?:business|hustle|income|job|gig)s?\b|"
     r"\btax\w*\b[^?]*\b(?:on|for) (?:my )?side (?:business|hustle|income|job|gig)s?\b", side_tax),
    (r"\b(?:pay|paying)\b (?:off )?(?:my |the )?debts? (?:off )?(?:faster|quicker|sooner)\b|\bget out of debt\b",
     "Paying off debt faster: list every debt with its balance, rate and minimum. Pay every minimum on time, then put "
     "every extra dollar on one debt at a time: the highest rate first (the avalanche, cheapest overall) or the smallest "
     "balance first (the snowball, quickest wins). When one is paid, roll its payment onto the next. Stop adding new "
     "debt, find money in the budget (and sell what you don't use), and ask for a lower rate or a 0% balance transfer "
     "if your credit is good (watch the fee and the date it ends). Keep a small emergency cushion so a surprise doesn't "
     "go on a card."),
    (r"\b(?:debt )?snowball\b|\bdebt avalanche\b|\bavalanche method\b"
     r"|\bhow (?:do|can|should) (?:i|we) (?:pay off|get out of|knock out) (?:my |our |the )?(?:debts?|credit cards?|credit card debt|loans)(?: fast| faster| quickly| quick)?\b",  # paying off debt: sweep 572
     "The debt snowball: pay the minimum on everything, and put every extra dollar on the smallest balance until it's "
     "gone; then roll that payment onto the next smallest, and so on, so the payment snowballs. It costs a little more "
     "interest than the avalanche (highest rate first), but each early win keeps people going. Either works if you "
     "stick with it and stop adding new debt."),
    (r"\b(?:check|see|get|pull)\b (?:a copy of )?(?:my |a |your )?(?:free )?credit reports?\b", _us_rule(
     "Your credit reports in the US: free from each of the three bureaus (Equifax, Experian and TransUnion) at "
     "AnnualCreditReport.com, the only official site, weekly. Check them for accounts you don't know, wrong late "
     "payments or addresses, and dispute errors with that bureau online. Your score isn't on them: many banks and card "
     "companies show it free.",
     "Your country's credit bureaus give your report, usually free once a year or more: your consumer protection "
     "agency lists them. Check it for accounts you don't know and dispute errors with the bureau.")),
    (r"\b(?:freeze|lock)\b (?:my |your )?credit\b|\bcredit freeze\b", _us_rule(
     "Freezing your credit in the US: free, and it stops anyone opening new credit in your name. Do it with all three "
     "bureaus, online or by phone: Equifax, Experian and TransUnion. Each gives you a PIN or account to lift it; lift "
     "it for a day when you apply for a loan or card. Your score and current accounts are unchanged. It's the best "
     "single step against identity theft.",
     "Most countries let you place a freeze, lock or fraud alert on your credit file with the credit bureaus: your "
     "consumer protection agency says how where you live.")),
    # sweep 523: renting or buying, a first card, an IRA, impulse buying, paying a loan off early (the model's)
    (r"\b(?:better|smarter|cheaper)\b[^?]*\bto (?:rent or buy|buy or rent)\b|\b(?:should (?:i|we)|is it better to) (?:rent or buy|buy or rent|keep renting or buy)\b|"
     r"^\s*(?:hey mia,? )?(?:rent|renting) (?:or|vs\.?|versus) (?:buy|buying)(?: a (?:house|home))?\s*[?.!]*\s*$",
     "Renting or buying (general guidance, not advice for your situation): buying tends to win if you'll stay 5 years "
     "or more, have the down payment and 3 to 6 months of savings left over, and the whole monthly cost (mortgage, "
     "taxes, insurance, upkeep of about 1 to 2% of the price a year) fits. Renting wins if you might move, would empty "
     "your savings to buy, or the same home rents for much less than it costs to own. Buying builds equity; renting "
     "keeps the money free and the repairs someone else's."),
    (r"\bshould (?:i|we) (?:get|open|apply for) (?:a |my first |another )?credit card\b|\bis (?:it|a credit card) (?:a )?good (?:idea )?(?:to (?:get|have) (?:a )?credit card)?\b[^?]*\bcredit card\b",
     "A credit card helps only if you pay the whole balance every month: then it costs nothing, builds your credit and "
     "protects purchases better than a debit card. If a balance would carry, its interest (often 20 to 30%) costs more "
     "than any reward. A no-fee card, used for a bill or two and paid in full on autopay, is the safe way to start; "
     "if spending on it is a worry, a secured card or a debit card is better."),
    (r"^\s*(?:hey mia,? )?what(?:'s| is) (?:an |a )?(?:ira|traditional ira|individual retirement account)\s*[?.!]*\s*$|\bhow does (?:an |a )?(?:traditional )?ira work\b", _us_rule(
     "An IRA (US) is an individual retirement account: you open it yourself at a brokerage, separate from any job's "
     "401(k), and invest inside it (often in a low-cost index fund). A traditional IRA can lower your tax now and is "
     "taxed when you take it out in retirement; a Roth IRA is paid in after tax and comes out tax-free. Taking money "
     "out before 59 1/2 usually costs a 10% penalty plus tax. The year's limit is on IRS.gov.",
     _NOT_HIS_COUNTRY)),
    (r"\b(?:stop|quit|curb|cut (?:down|back) on)\b[^?]*\bimpulse (?:buy\w*|spending|purchases?|shopping)\b|\bimpulse (?:buy\w*|spending)\b[^?]*\b(?:help|stop|problem)\b",
     "Cutting impulse buying: wait before you buy anything not planned (24 hours, or 30 days for a big one), and most "
     "of the want fades. Take saved cards and one-click buying off shopping sites and apps, unsubscribe from store "
     "emails, and shop from a list. Give yourself a set fun-money amount each month so a treat is planned, not a slip. "
     "Ask how many hours of work it costs."),
    (r"\bshould (?:i|we) pay (?:off )?(?:the |my |our )?(?:truck|car|auto|vehicle|student|personal|mortgage|house)(?: loan| payment| note)? (?:off )?(?:early|faster|ahead)\b",  # a question only: "I want to pay off my truck early" is sweep 119's
     "Paying a loan off early (general guidance): it's a sure return equal to its rate. Over about 7 to 8%, paying it "
     "down usually wins; under about 4%, saving or investing the extra usually comes out ahead. First have an "
     "emergency fund and any employer retirement match, and check the loan has no prepayment penalty. Extra payments "
     "should go to the principal: ask the lender, or mark it on the payment."),
    (r"\bwhat(?:'s| is)\b[^?]*\bcompound(?:ing)? interest\b|\bhow does compound(?:ing)? interest work\b",
     "Compound interest is interest earning interest: each year's growth is added to what you have, and next year "
     "grows on the bigger amount. 1,000 at 7% a year is 1,070 after a year, about 1,967 after 10, 3,870 after 20 and "
     "7,612 after 30. The rule of 72: divide 72 by the rate for the years to double (7% doubles in about 10). It works "
     "against you on debt the same way, which is why a card at 25% grows so fast."),
    (r"\bdifference\b[^?]*\broth\b[^?]*\btraditional\b|\broth\b[^?]*\bor\b[^?]*\btraditional\b|\btraditional\b[^?]*\bor\b"
     r"[^?]*\broth\b|\broth vs\.? traditional\b", _us_rule(
     "Roth or traditional (US): a traditional IRA or 401(k) takes the money before tax now (a deduction), and you pay "
     "tax when you take it out in retirement. A Roth takes money already taxed, and it grows and comes out tax-free in "
     "retirement. Roth tends to win if you expect your tax rate to be the same or higher later (young, or in a low "
     "bracket now); traditional if it'll be lower. Many split between the two. The year's limits and income rules are "
     "on IRS.gov.",
     _NOT_HIS_COUNTRY)),
    (r"\b(?:how does|what(?:'s| is)) (?:a )?roth(?: ira)?\b(?! (?:vs|or))|\broth ira\b(?![^?]*\btraditional\b)", _us_rule(
     "A Roth IRA (US): you put in money you've already paid tax on, it grows, and in retirement (after 59 1/2 and 5 "
     "years from your first Roth deposit) it all comes out tax-free. You can take out what you put in (not the growth) "
     "any time without tax or penalty. There's a yearly limit and an income limit (on IRS.gov), and you need earned "
     "income. Open one at a brokerage and invest it inside, often in a low-cost index fund: an IRA is the account, not "
     "the investment.",
     _NOT_HIS_COUNTRY)),
    (r"\bwhat(?:'s| is| are)\b[^?]*\bindex funds?\b|\bhow do index funds work\b",
     "An index fund holds every company in a market index (like the S&P 500 or the whole stock market), so you own a "
     "small slice of all of them instead of picking. Fees are very low (look for an expense ratio around 0.1% or less), "
     "and over long periods they beat most funds run by pickers. They go down with the market too: money for the next "
     "few years belongs in savings, and an index fund is for 5 years or more."),
    (r"\b(?:start|begin|get started)\w*\b (?:investing|to invest|in (?:the )?stock market)\b",
     "Starting to invest, in the usual order (general guidance, not advice for your situation): an emergency fund and "
     "high-rate debt paid first. Then any employer retirement match (free money), then a retirement account (an IRA in "
     "the US), holding a low-cost broad index fund or a target-date fund. Invest a set amount every month whatever the "
     "market does, leave it for years, and don't put in money you'll need within about 5. Be wary of tips, crypto "
     "promises and anyone promising sure returns."),
    (r"\b(?:what|which)\b[^?]*\b(?:can|could) (?:i|we) (?:deduct|write off|claim)\b|\b(?:business|tax) (?:deductions|"
     r"write[- ]offs)\b", _us_rule(
     "Business deductions (US, Schedule C for a sole proprietor): what's ordinary and necessary for the business: "
     "materials and supplies, tools and equipment (often all in the first year), its share of phone and internet, "
     "selling fees (Etsy, card processing), shipping and packaging, advertising, a booth's fees, business miles (the "
     "IRS's rate a mile, logged), a home workshop used only for the business, insurance, and classes for the trade. "
     "Keep every receipt. Personal use doesn't count; a tax preparer is worth it the first year.",
     "What a business can deduct is set by your country's tax office: generally materials, tools, selling fees, "
     "shipping and the business's share of costs, with receipts kept. Its website lists them.")),
    (r"\bsinking funds?\b",
     "A sinking fund is money set aside a little each month for a cost you know is coming: car repairs, tires, "
     "property tax, Christmas, a new roof, feed for winter. Divide the cost by the months until it's due (1,200 for "
     "tires in a year is 100 a month) and move that into its own savings bucket. Then it's paid when it comes, not "
     "charged."),
    (r"\b(?:save|saving|spend less|cut)\b[^?]*\b(?:money )?(?:on|at) (?:the )?groceries\b|\bgrocery bill\b[^?]*\b(?:lower|cut|"
     r"reduce)\b",
     "Saving on groceries: plan the week's meals from what's on sale and in the pantry, shop with a list and stick to "
     "it, never hungry. Buy staples in bulk (rice, beans, flour, oats), store brands, and whole foods rather than "
     "prepared; cook big and eat the leftovers. Compare the price per pound or unit, not the package. Grow, can and "
     "freeze what you can, and track what you throw out: wasted food is the biggest leak."),
    (r"\b(?:save|saving)\b (?:money )?(?:on|at|running) (?:a |the |my )?homestead\b|\bhomestead\b[^?]*\bsave money\b",
     "Saving money on a homestead: start small and grow what pays (each animal or crop keeps records of feed and "
     "yield). Buy used tools and equipment, and fix rather than replace. Make your own compost, save seed, and grow "
     "feed or pasture to cut feed bills. Heat with your own wood if you have it, and catch rainwater for the garden. "
     "Trade work and surplus with neighbors. Watch the hidden costs: fuel, vet bills and gadgets."),
    (r"\b(?:buy|buying)\b[^?]*\bor\b[^?]*\blease\b|\blease\b[^?]*\bor\b[^?]*\bbuy\b",
     "Buying or leasing a vehicle: leasing gives lower payments and a new one every few years, but you never own it, "
     "mileage limits (often 10,000 to 15,000 a year) cost extra if you go over, and towing, hauling and farm wear show "
     "at turn-in. For hard use and long keeping, buying (a reliable used one, or new kept 10 years) usually costs much "
     "less over time. Compare the total cost over the years you'd drive it, not the monthly payment."),
    # sweep 589: cash or a credit card (it went to the model)
    (r"\b(?:cash|debit)\b[^?]*\bor\b[^?]*\bcredit(?: cards?)?\b|\bcredit(?: cards?)?\b[^?]*\bor\b[^?]*\b(?:cash|debit)\b",
     "Cash or a credit card: a card paid off in full every month is usually better: fraud protection (you dispute a "
     "charge instead of losing the money), rewards, and it builds your credit. Cash or debit is better if you carry a "
     "balance or spend more with a card, because card interest (often 20% or more a year) wipes out any reward. Never "
     "carry a balance to earn points."),
    (r"\bwhat(?:'s| is| does)\b[^?]*\bescrow\b|\bescrow account\b",
     "Escrow, on a mortgage, is an account the lender keeps for your property taxes and homeowners insurance: part of "
     "every payment goes into it, and the lender pays those bills when due. Each year they check it; if taxes or "
     "insurance went up, your payment rises (or you pay a shortage). In buying a house, escrow is a neutral party "
     "holding the money and papers until closing."),
    (r"\b(?:should|is it worth)\b[^?]*\brefinanc\w*\b|\bwhen (?:to|should i) refinance\b",
     "Refinancing is usually worth it when the new rate is about 0.75 to 1 point lower, and you'll stay long enough for "
     "the savings to pass the closing costs (often 2 to 5% of the loan). Divide the closing costs by the monthly savings: "
     "that's the months to break even. Watch that a new 30-year loan doesn't stretch payments you'd nearly finished, "
     "and that cash taken out isn't just new debt."),
    (r"\bhow (?:does|do) (?:a |my )?home ?owners? insurance work\b|\bwhat does home ?owners? insurance cover\b",
     "Homeowners insurance pays to repair or rebuild the house and replace your things after covered damage (fire, wind, "
     "hail, theft, a burst pipe), plus liability if someone's hurt on your place, minus your deductible. Floods and "
     "earthquakes need their own policies. Insure the house for what it'd cost to rebuild, choose replacement cost "
     "over actual cash value for your things, and tell them about barns, a workshop and a home business (often "
     "excluded unless added). Photograph your things for claims."),
    (r"\bumbrella (?:policy|insurance|coverage)\b",
     "An umbrella policy adds liability coverage, often 1 million or more, on top of your home and auto policies, for a "
     "lawsuit bigger than they cover: someone hurt on your land, by your animals or in a crash you cause. It's usually "
     "cheap for what it covers. Worth it with land, animals, a pond, visitors, a trailer or savings to protect. It "
     "doesn't cover business liability: that needs its own policy."),
    (r"\bwhat(?:'s| is| does)\b[^?]*\bdeductible\b(?! (?:expenses?|business))",
     "A deductible is what you pay yourself on a claim before insurance pays the rest: with a 1,000 deductible, a "
     "5,000 repair costs you 1,000 and the insurer 4,000. A higher deductible lowers your premium; pick one you could "
     "pay from savings tomorrow. On health insurance it's what you pay each year before the plan starts sharing costs."),
    (r"\b(?:spot|tell|recognize|avoid)\b[^?]*\bscams?\b|\bis (?:this|it) a scam\b",
     "Signs of a scam: they contact you first, it's urgent or secret, and they want payment by gift card, wire, crypto, "
     "a payment app or a check you're to cash and send back. A government agency, bank or tech company never asks for "
     "that or for your passwords and codes. Overpayment from a buyer, a prize you didn't enter, a relative in trouble "
     "on a new number: all scams. Hang up and call back on a number you look up yourself. Never give a verification "
     "code to anyone."),
    (r"\bidentity (?:was |is |got |has been )?(?:stolen|theft)\b|\bsomeone (?:stole|is using) my identity\b", _us_rule(
     "If your identity is stolen (US): report it at IdentityTheft.gov, which makes a recovery plan and the letters you "
     "need. Freeze your credit with Equifax, Experian and TransUnion, call the fraud department of each account that "
     "was used and close them, change passwords (and turn on two-step sign-in) starting with your email, check your "
     "credit reports, and file a police report if asked. A stolen Social Security number used for taxes: the IRS's "
     "identity theft affidavit.",
     "If your identity is stolen: report it to the police and your country's consumer protection or fraud agency, "
     "freeze or flag your credit with the bureaus, call each bank or company where it was used, and change your "
     "passwords, your email's first.")),
    (r"\b(?:make|write|do|get)\b (?:a |my )?(?:last )?will\b(?! (?:be|you|i|it|they|we|he|she))",
     "Making a will: list what you own and who gets it, name an executor to carry it out, and a guardian for any minor "
     "children. It must follow your state's (or country's) law to be valid: usually written, signed, and witnessed by "
     "two people who inherit nothing; a notary on a self-proving page helps. Simple ones can be done with your state's "
     "statutory form or a reputable online service; land, a business or a blended family is worth a lawyer. Keep it "
     "safe and tell the executor where. Update it after a marriage, a birth or a move."),
    (r"\bwhat(?:'s| is)\b[^?]*\b(?:living|revocable) trust\b|\bliving trust\b[^?]*\b(?:or|vs|need)\b",
     "A living (revocable) trust holds your property while you're alive, run by you as trustee; at your death the "
     "successor trustee hands it out without probate, privately and often faster. You can change it any time. It only "
     "covers what's retitled into it (the deed, accounts). It costs more to set up than a will, and you still need a "
     "simple will alongside. Worth it with land in more than one state or a costly probate; a lawyer sets it up right."),
    # a farm as a business (a land and starting sweep, 2026-12-12: each went to the model); US rules only in the US
    (r"\bfarm (?:tax ?id|ein)\b|\b(?:tax ?id|ein)\b[^?]*\bfarm\b", _us_rule(
     "A farm tax ID (US): an EIN comes free from the IRS online in minutes (search \"apply for an EIN\" on irs.gov); a "
     "sole proprietor can use their Social Security number, but an EIN keeps it off forms. Many states also issue an "
     "agricultural sales tax exemption number for farm inputs, from the state revenue department, which may need "
     "proof of farm income. The USDA's Farm Service Agency gives a farm number for its programs.", _FARM_ELSE)),
    (r"\bfarm stands?\b|\broadside stands?\b",
     "A farm stand sells what you grow or make at the road: a table or small shed with prices posted, a cash box or "
     "an honor box (and a payment app's QR code), shade, and a sign readable from a car. Fresh produce and eggs are "
     "allowed in most places; baked and canned goods follow your cottage food rules; meat needs inspection. Check "
     "zoning and the road setback, and restock it in the morning."),
    (r"\bcan (?:i|we) sell (?:the )?(?:meat|beef|pork|lamb|poultry)\b|\bsell\w*\b[^?]*\b(?:meat|beef|pork|lamb|chicken|poultry)\b[^?]*\b(?:legal\w*|license|rules?|law)\b|\b(?:legal\w*|rules? for|license to)\b[^?]*\bsell\w*\b[^?]*\b(?:meat|beef|pork|lamb|poultry)\b", _us_rule(
     "Selling meat (US): beef, pork, lamb and goat sold by the cut must be processed at a USDA-inspected plant (or a "
     "state-inspected one for sales inside the state), labeled, and kept frozen; selling the live animal by the "
     "share (a whole, half or quarter) before it's processed at a custom-exempt butcher is the common way around "
     "it: the buyers own the animal. Poultry has an exemption for up to 1,000 or 20,000 birds a year by state rules. "
     "Check your state's agriculture department for its rules and any license.", _FARM_ELSE)),
    (r"\busda[- ]inspected\b|\binspected (?:processor|plant|butcher)\b|\bcustom[- ]exempt\b", _us_rule(
     "A USDA-inspected processor has a federal inspector on site at slaughter, so its meat carries the USDA mark and "
     "can be sold by the cut anywhere. A state-inspected plant's meat can be sold within that state. A custom-exempt "
     "butcher processes your own animal for you (or for the people who bought it live by the share), marked \"not for "
     "sale\". Book slots months ahead: inspected plants fill up, especially in fall.", _FARM_ELSE)),
    (r"\bfarm insurance\b|\binsur\w*\b[^?]*\b(?:farm|homestead|livestock|farm stand)\b",
     "Farm insurance: a homeowner's policy usually doesn't cover farming, selling, or livestock's liability. Ask an "
     "agent who writes farm policies (a farm bureau or a rural insurer) about a hobby farm or small farm policy: the "
     "house, barns and equipment, livestock, and liability for animals getting out and for customers on the land. "
     "Selling at markets often needs product liability too (a few hundred a year for a small seller). Tell them "
     "every animal and sale."),
    (r"\bllcs?\b[^?]*\bfarm\b|\bfarm\b[^?]*\bllcs?\b", _us_rule(
     "An LLC for a farm (US): it separates the farm's debts and lawsuits from your own house and savings, if you keep "
     "its money in its own bank account and sign as the LLC. It's filed with your state (about $50 to $500, plus a "
     "yearly fee in many), and a single-owner LLC's taxes are still filed on your own return. It doesn't replace "
     "liability insurance. Worth it once you sell much or have customers on the land; ask an accountant.", _FARM_ELSE)),
    (r"\b(?:keep|track)\w*\b[^?]*\bfarm\b[^?]*\brecords?\b|\bfarm (?:records?|bookkeeping|accounting)\b",
     "Farm records: every sale and expense with its date (a spreadsheet or the Budget app does it), receipts kept, "
     "and per enterprise if you can (eggs, meat birds, the garden), so you know which pays. Then each animal's "
     "births, breeding, treatments and sales, and each crop's planting, yields and inputs. A mileage log for farm "
     "trips. These make taxes, an ag exemption and decisions much easier."),
    (r"\bhomestead exemption\b", _us_rule(
     "A homestead exemption (US) lowers the property tax on your main home (and protects some of its value from "
     "creditors in many states): a set amount or share of the home's value is exempt. You apply once with the county "
     "assessor or property appraiser, usually by a spring deadline, for the house you live in. Older, disabled and "
     "veteran owners often get more. It's not the same as farmland's agricultural valuation.", _FARM_ELSE)),
    (r"\b(?:farm|agricultural|ag) (?:tax )?(?:exemption|exempt|valuation|use)\b|\bag exemption\b", _us_rule(
     "A farm tax break (US) is set by your state and county: most have agricultural-use valuation, which taxes farmland "
     "at what it earns farming rather than its market value, often with a minimum acreage (like 5 or 10 acres) and "
     "farm income (often 1,000 or more a year) for several years. Many states also exempt farm inputs from sales tax "
     "with a certificate. Ask your county assessor's office or your state's revenue department, and keep records of "
     "sales and expenses.",
     "Farmland tax rules are your country's and region's own: your tax office or agriculture department says what "
     "counts as farming and what relief it gives.")),
)


def _subscriptions_add_up(context, said: str = "") -> str:
    """His own subscriptions and their month's total (core/bills_said.subscriptions), then how to cut them."""
    from core import bills_said

    return (bills_said.subscriptions(context) + " To cut them: cancel what you haven't opened this month, rotate "
            "streaming (one at a time, a month each), and switch yearly ones you keep to the yearly price. Tell me "
            "\"I still use\" one and I'll stop asking about it.")


def _energy_bill(context, said: str = "") -> str:
    """His own energy bill against last year and his recent months (core/utility_bills.say), for the kind his words
    name."""
    from core import utility_bills

    return utility_bills.say(context, utility_bills.kind_of(said) or "electric")


def _town_trip(context, said: str = "") -> str:
    """Going to town: his grocery list read out (what isn't checked off), then the trip's habits (sweep 169: "I'm
    heading to town" went to the model, and the row only said to ask for the list)."""
    kitchen = getattr(context, "kitchen", None)
    try:
        names = [g.name for g in kitchen.all_grocery_items() if not g.checked] if kitchen is not None else []
    except Exception:  # noqa: BLE001  no list to read: the habits alone
        log.exception("Couldn't read the grocery list")
        names = []
    listed = (f"On the grocery list: {', '.join(names)}. " if names else
              "Your grocery list is empty; say \"add milk to the grocery list\" for anything you need. ")
    return (listed + "Add the hardware, feed and errands, and group them by where they are. Call ahead for anything "
            "you can't do without, bring returns and receipts, and a cooler for cold food. Gas up while you're there.")


# a store refusing his return, before `ONLINE`'s returns policy for his own shop (sweep 121); statements only
TROUBLES_FIRST = (
    (r"\b(?:store|they|shop)\b.*\b(?:won'?t|wouldn'?t|refused to|didn'?t) (?:take|accept|let me) (?:my |the |it )?(?:return|back|"
     r"refund)\b|\bwon'?t (?:take|accept) my return\b",
     "Ask for a manager and say what's wrong with it, calmly. If it's defective, the maker's warranty is the next stop, "
     "and your card can dispute an item that's broken or not as described. Your country's or state's consumer agency "
     "says what a store must do. Keep the receipt, the box and photos."),
)

_LIST_TIP = ("Keep the list where you are: say \"add milk to the grocery list\" the moment you notice, and \"what's on "
             "my grocery list?\" in the parking lot.")

_ELSE_HELP = ("Your country's consumer or money-advice service (often free) can help with this, and most banks, "
              "landlords and utilities will talk about a payment plan if you call before it's due.")

_ASKED = re.compile(r"^\s*(?:hey mia,? )?(?:how|what|which|when|where|why|who|is|are|do|does|did|can|could|should|"
                    r"would|will|am)\b|.*\?\s*$", re.I)  # a question: never TROUBLES'

# money troubles said as they are (a hundred-and-nineteenth mixed sweep, 2026-12-16: 27 of 30 went to the model),
# checked last so no earlier rule changes; US programs only in the US (`_us_rule`)
TROUBLES = (
    (r"^(?=.*\b(?:behind on|can'?t pay|cannot pay|can'?t afford|late on|past due|shut ?off notice|disconnect\w*)\b)"
     r"(?=.*\b(?:electric|electricity|power|water|gas|propane|utility|utilities|heating|light)\s*(?:bill|bills|company)?\b)",
     _us_rule("Call the company before the shut-off date: most will set up a payment plan, and many have a hardship "
              "fund. LIHEAP (through your state or 211) helps with heating and power bills, and many states won't let "
              "power be cut in the coldest months. Pay what keeps the lights, heat, water and roof on before credit "
              "cards.", _ELSE_HELP)),
    (r"(?=.*\b(?:electric|electricity|power|propane|gas|heating oil|heating)\s+bill\b)(?=.*\b(?:too high|so high|"
     r"really high|high|went up|doubled|huge|expensive)\b)(?!.*\b(?:truck|car)\b)",
     _energy_bill),
    (r"(?=.*\b(?:can'?t pay|cannot pay|can'?t afford|behind on|late on|short on|forgot to pay|missed)\b)"
     r"(?=.*\b(?:rent|mortgage|house payment|landlord)\b)",
     _us_rule("Call the landlord or the lender now, before it's late: a partial payment and a date for the rest goes "
              "far. Lenders have hardship and forbearance options; a missed mortgage payment isn't reported until it's "
              "30 days late, so paying within the month limits the harm. 211 knows local rent help, and a HUD housing "
              "counselor is free. Housing comes before credit cards.", _ELSE_HELP)),
    (r"(?=.*\b(?:insurance|premium)\b)(?=.*\b(?:went up|going up|goes up|increased|raised|too high|so high|doubled)\b)",
     "Ask why first: a claim, a ticket, a new address or a rate change for everyone. Then get three quotes before the "
     "renewal date, ask about discounts (bundling home and auto, paying yearly, a safe-driver app), raise the "
     "deductible if you have it saved, and drop full coverage on an old vehicle worth little."),
    (r"(?=.*\b(?:too much|so much|lots of|a lot of|drowning in|buried in|behind on|maxed out|max(?:ed)? out)\b)"
     r"(?=.*\b(?:credit card|credit cards|debt|debts|cards)\b)",
     "Stop adding to the cards first (take them out of your wallet and saved logins). Pay every minimum, then put "
     "everything extra on the highest-rate card (it saves the most) or the smallest balance (it's paid off soonest "
     "and keeps you going). Call each card and ask for a lower rate. Tell me each one (its balance, rate and minimum) "
     "and I'll keep them and work out a payoff plan."),
    (r"(?=.*\b(?:can'?t afford|no money for|short on money for|can'?t buy|running out of)\b)(?=.*\b(?:groceries|food)\b)",
     _us_rule("Start with what's in the pantry and freezer, then cheap staples: rice, beans, oats, eggs, potatoes, "
              "cabbage and flour go furthest. A food pantry helps without questions (211 or findhelp.org finds one), "
              "and SNAP can be applied for online through your state. Your garden and hens count: tell me what you "
              "have and I'll suggest meals from it.",
              "Start with what's in the pantry and freezer, then cheap staples: rice, beans, oats, eggs, potatoes, "
              "cabbage and flour go furthest. A local food bank helps without questions, and your country's benefits "
              "office may help with food. Tell me what you have and I'll suggest meals from it.")),
    (r"(?=.*\b(?:bill|charge|invoice)\b)(?=.*\b(?:don'?t recogni[sz]e|didn'?t order|never ordered|unknown|strange|"
     r"weird|mystery)\b)",
     "Don't pay it from the bill's own link or number. Look the company up yourself and call them, and check your "
     "bank and card statements for the same charge. An invoice for something you never ordered is a common scam: "
     "you don't owe for what you didn't order. If it's on your card, dispute it with the card company."),
    (r"(?=.*\b(?:paycheck|pay ?check|wages|pay)\b)(?=.*\b(?:late|hasn'?t come|didn'?t come|missing|short)\b)"
     r"(?!.*\b(?:bill|rent|mortgage|fee)\b)",
     _us_rule("Ask payroll or your boss in writing (a text or email gives you a record), with the pay date and hours. "
              "Meanwhile call any bill due before it comes and ask for a few days. If it keeps happening or isn't "
              "paid, your state's labor department takes wage complaints for free.",
              "Ask payroll or your boss in writing (a text or email gives you a record). Meanwhile call any bill due "
              "before it comes and ask for a few days. If it isn't paid, your country's labour or employment office "
              "takes wage complaints.")),
    (r"\b(?:overdrew|overdrawn|overdraft|bounced|negative balance|nsf)\b",
     "Put money in today to stop more fees, then call the bank and ask them to waive the fee: a first one usually is. "
     "If a check bounced, call the person you paid, make it good and cover their fee. Then turn on a low-balance "
     "alert in the bank's app, and consider turning overdraft off so a card is declined instead of charged a fee."),
    (r"\b(?:need|want|trying|have|got|going|planning) to save (?:up )?(?:some )?(?:money |cash )?(?:up )?for\b",
     "Name the amount and the month you want it by, and divide: that's what to set aside each payday. Move it on "
     "payday automatically into a separate savings account, so it isn't spent first. Tell me the amount and the date "
     "and I'll keep it as a savings goal and count it as you add to it."),
    (r"(?=.*\bcredit score\b)(?=.*\b(?:dropped|went down|fell|low|bad|tanked|lower)\b)",
     _us_rule("Get your free reports at annualcreditreport.com and look for a mistake (dispute it with the bureau). "
              "The usual causes: card balances high against their limits (keep them under 30%, under 10% is best), a "
              "late payment, a new account or a hard check, or a closed old card. Paying balances down raises it "
              "fastest; a late payment fades over time.",
              "Get your free credit report from your country's credit bureaus and look for a mistake to dispute. The "
              "usual causes: high card balances against their limits, a late payment, a new account or a closed old "
              "card. Paying balances down raises it fastest.")),
    (r"(?=.*\b(?:owe|owing|have to pay|can'?t pay)\b)(?=.*\btax(?:es)?\b)",
     _us_rule("File on time even if you can't pay: the penalty for not filing is far bigger than for paying late. Pay "
              "what you can, then set up a payment plan at irs.gov (Online Payment Agreement). For next year, raise "
              "your withholding (a new W-4) or pay quarterly on side income.",
              "File on time even if you can't pay: penalties for not filing are usually bigger. Ask your country's tax "
              "office for a payment plan, and for next year set aside part of side income as it comes in.")),
    (r"(?=.*\b(?:lost|can'?t find|missing|stolen)\b)(?=.*\b(?:debit card|credit card|bank card|card|wallet)\b)"
     r"(?!.*\b(?:gift card|sd card|memory card|business card|birthday card|game)\b)",
     "Lock or freeze the card in your bank's app now (you can unlock it if it turns up), then call the number on the "
     "bank's website to cancel it and order a new one. Look over the last few days of charges. Once the new card "
     "comes, update anything that pays automatically from the old one."),
    (r"(?=.*\b(?:used my|charges? on my|stole my|fraud|fraudulent|unauthori[sz]ed)\b)(?=.*\b(?:card|account|bank)\b)",
     "Call the number on the back of your card (or in the bank's app) now and report fraud: they'll cancel the card "
     "and dispute the charges. Reporting quickly keeps what you owe at little or nothing. Change your online banking "
     "password, turn on alerts for every charge, and check your other accounts."),
    (r"\b(?:start|starting|make|making|need|want)\b.*\bbudget(?:ing)?\b(?!.*\b(?:for|left|target)\b)",
     "Start simple: write your monthly take-home pay, then the fixed bills (housing, utilities, insurance, debt "
     "minimums), then an amount for the things that vary (groceries, fuel, feed). Whatever's left goes to savings and "
     "debt first. Log your spending for a month and compare. The Budget screen keeps all of it, and I can tell you "
     "what's left in a category any time."),
    (r"(?=.*\b(?:debt collector|collections?|collection agency)\b)",
     _us_rule("Don't pay or agree to anything on the first call. Ask for their name, company and address, and ask "
              "them to send a validation notice in writing; you have 30 days to dispute the debt. You can tell them in "
              "writing to stop calling. Check it's real: look the company up yourself, never by the number they gave. "
              "Old debts can be past the time limit to sue, and paying a little can restart it.",
              "Don't pay or agree to anything on the first call. Ask for their name and company, and ask for the debt "
              "in writing; check the company yourself. Your country's consumer agency lists what collectors may and "
              "may not do.")),
    (r"(?=.*\bfeed\b)(?=.*\b(?:prices?|cost|costs|expensive|went up|going up)\b)",
     "Cut the waste first: a good feeder and a rat-proof bin save more than any coupon. Buy in bulk (split a pallet "
     "or a ton with a neighbor), store it dry, and compare price per pound of protein, not per bag. Let them forage "
     "and pasture more, feed kitchen and garden scraps that are safe for them, ferment grain to stretch it, and sell "
     "or cull animals that aren't producing."),
    (r"(?=.*\b(?:phone|cell|internet|cable|wi-?fi)\b)(?=.*\b(?:bill|plan)\b)(?=.*\b(?:too high|so high|too much|"
     r"cheaper|expensive|lower)\b)",
     "Call and say you're thinking of leaving: the retention line often finds a cheaper plan. Check what you really "
     "use (data, speed) against what you pay for, and drop add-ons like device insurance. For a phone, a prepaid "
     "carrier on the same network often costs half. For internet, ask about a slower tier and any low-income plan."),
    (r"\blate fees?\b",
     "Call and ask them to take it off: a first late fee is often waived if you ask. Then set up autopay for at least "
     "the minimum, or a reminder a few days before it's due, so it doesn't happen again."),
    (r"(?=.*\b(?:pay off|paying off|payoff)\b)(?=.*\b(?:early|faster|sooner|extra)\b)(?=.*\b(?:truck|car|loan|"
     r"mortgage|tractor)\b)",
     "Check the loan has no prepayment penalty, then pay extra and mark it \"principal only\" (or the lender may count "
     "it as next month's payment). First make sure you have an emergency fund and no higher-rate debt: paying off a "
     "card at 25% saves more than a truck loan at 6%."),
    (r"(?=.*\b(?:spend|spending|spent)\b)(?=.*\b(?:eating out|takeout|take-out|fast food|restaurants?|drive[- ]?thru)\b)",
     "Plan a few quick meals for the busy nights, cook double and freeze one, and eat before trips to town. Give "
     "eating out a set weekly amount instead of none at all, so it lasts. Logging each meal out for a month shows "
     "where it goes."),
    (r"(?=.*\b(?:vet|veterinary|animal hospital)\b)(?=.*\b(?:bill|cost|expensive|huge|so much)\b)",
     "Ask for an itemized bill and check it, and ask for a payment plan. Next time ask for an estimate before the work "
     "and which parts can wait. Set a little aside each month in an animal fund, and learn the routine care you can "
     "do yourself (shots, hooves, wormers) with your vet's okay."),
    (r"\bsubscriptions?\b.*\b(?:add up|adding up|too many|cost too much|so many|piling up)\b|\b(?:too many|so many) subscriptions\b",
     _subscriptions_add_up),
    (r"(?=.*\b(?:got|getting) a (?:raise|pay raise|bonus)\b)",
     "Well done. Before it becomes everyday spending, decide where it goes: putting at least half of the raise toward "
     "savings or debt keeps your life the same and your money growing. Update your budget's income with the new pay."),
    # shopping and errands said as they are (a hundred-and-twenty-first mixed sweep, 2026-12-16: 25 of 30 went to the
    # model, and "I got charged twice at the store" was kept as done)
    (r"\b(?:groceries|grocery bill|food prices|grocery prices)\b.*\b(?:expensive|so high|too high|went up|going up|"
     r"cost so much|crazy)\b",
     "Cutting the grocery bill: plan the week's meals around what's on sale and what's in the pantry, freezer and "
     "garden, and shop from a list. Compare the unit price (per pound or ounce), buy store brands, and buy staples "
     "(rice, beans, oats, flour) in bulk. Cook from scratch and use leftovers for lunches. Eggs, greens and herbs from "
     "your own place save the most. Set a weekly grocery amount in the budget and I'll tell you what's left."),
    (r"\b(?:spend|spending|spent)\b.*\btoo much\b.*\b(?:hardware store|lumber yard|home depot|lowe'?s|tractor supply|"
     r"farm store)\b",
     "Less at the hardware store: go with a written list from the project's cut list and parts, and nothing else. "
     "Buy fasteners in boxes (cheaper per piece), check the cull lumber cart, and buy used or borrow tools you'll "
     "use once. Keep a parts bin of leftovers and look there first, and return the extras within the window."),
    (r"\b(?:stock up|stocking up|stockpile|prepare|get ready)\b.*\b(?:winter|the storm|cold weather|the snow)\b",
     "Stocking up before winter: water for a few days (a gallon a person a day, plus the animals'), two weeks or more "
     "of food you'll eat, feed and hay to last until grass, fuel (propane filled, gas cans, firewood dry and close), "
     "medicines refilled, batteries, lamps and a charged power bank, a shovel, salt or sand, and a full truck tank. "
     "Ask me \"how long could we last?\" and I'll work it out from your records."),
    (r"\b(?:got|bought|grabbed)\b.*\bwrong (?:size|kind|type|length|thread|one|part|bolts?|screws?)\b",
     "Take the wrong ones back with the old part in hand and match it at the bin; most stores swap fasteners without "
     "fuss. A thread gauge and calipers (cheap) settle size and pitch before you go: metric and standard look alike "
     "until they bind. Keep the receipt in the bag with the parts until the job's done."),
    (r"\b(?:bought|got|picked)\b.*\btoo much\b.*\b(?:produce|vegetables|fruit|veggies)\b|\b(?:produce|vegetables|"
     r"fruit)\b.*\b(?:going bad|went bad|spoiling|rotting)\b",
     "Use it before it goes: soups, sauces and stir-fries take a lot at once. Freeze it (blanch vegetables a couple of "
     "minutes first; slice fruit onto a tray, then bag it), dehydrate it, or can a batch. Share or sell the extra, "
     "and what's past it goes to the hens or the compost. Next time, buy for the meals you've planned."),
    (r"\b(?:shop|go to (?:the )?(?:store|town))\b.*\bless (?:often)?\b",
     "Shopping less often: one big trip a month for staples, with a small top-up for milk and fresh food. Plan meals a "
     "week or two out, keep a pantry of what you use most (two of each, open the second and it goes on the list), and "
     "lean on the freezer and garden. " + _LIST_TIP),
    (r"\b(?:keep|always) forget(?:ting)?\b.*\b(?:things|stuff|my list|my shopping list|the list|at the store)\b|"
     r"\bforget my (?:shopping |grocery )?list\b",
     _LIST_TIP + " Sort it by the store's aisles, and check the pantry before you leave."),
    (r"\b(?:delivery|package|order|parcel)\b.*\b(?:never (?:came|arrived|showed)|didn'?t (?:come|arrive)|says? delivered|"
     r"marked delivered|missing|lost|not here)\b",
     "Look around the house, the mailbox, the barn and with neighbors, and give it a day: carriers sometimes mark it "
     "early. Then contact the seller, not the carrier: the seller is responsible for getting it to you and will "
     "usually resend or refund. If they won't, dispute the charge with your card."),
    (r"\bcharged (?:me )?(?:twice|double|two times)\b|\bdouble (?:charged|charge)\b",
     "A second charge that's only pending usually drops off in a few days (it's a hold). If both post, call the store "
     "with the receipt and ask them to refund one; if they won't, dispute the duplicate with your bank or card. Check "
     "your statement a week later to see it's gone."),
    (r"\b(?:lost|can'?t find|threw away|don'?t have)\b.*\breceipt\b",
     "Most stores can find the purchase from the card you paid with or your store account, so bring that card. "
     "Without it, many give store credit at the lowest recent price. Your card statement proves the purchase for a "
     "warranty. Next time, ask for an emailed receipt."),
    (r"\b(?:item|thing|it|tool|one) (?:i bought|we bought)\b.*\b(?:broken|broke|doesn'?t work|defective|stopped working)\b|"
     r"\bbought\b.*\b(?:is|was|came) (?:broken|defective|damaged)\b",
     "Take a photo, then return it within the store's window with the receipt or the card you used. Past the window, "
     "the maker's warranty covers a defect: their website has a claim form, and the card's purchase protection may "
     "help too. Don't keep using it if it's unsafe."),
    (r"\b(?:buy|buying|shop)\b.*\bin bulk\b",
     "Buy in bulk only what you'll use before it spoils, and compare the unit price (bulk isn't always cheaper). Store "
     "it so it lasts: grains and beans in food-grade buckets or mylar with oxygen absorbers, flour in the freezer a few "
     "days first, everything dated and used oldest first. Split a case with a neighbor for what you can't use."),
    (r"\b(?:gas|fuel|diesel) (?:prices?|is|went)\b.*\b(?:went up|going up|so high|too high|expensive|up)\b|"
     r"\bprice of (?:gas|fuel|diesel)\b.*\b(?:up|high)\b",
     "When fuel goes up: combine errands into one trip, keep tires at the right pressure, drive a little slower (55 "
     "uses noticeably less than 70), take the weight out of the bed, and don't idle. Logging fill-ups shows your miles "
     "per gallon and when something's off."),
    (r"\b(?:make|making|take|have to make) (?:a )?(?:trip|run) (?:to|into) town\b|\b(?:going|heading|driving|"
     r"running) (?:in)?to town\b",
     _town_trip),
    (r"\bwrong (?:paint )?colou?r\b|\bpaint\b.*\bwrong\b",
     "Tinted paint usually can't be returned, but ask: if it was mixed wrong, the store will remix it. If it's just not "
     "right, they can tint it darker, or use it as the primer coat or for a shed, barn or the shop. Next time, buy a "
     "sample and paint a big card first."),
    (r"\bbought\b.*\b(?:tool|gadget|thing|machine)\b.*\bnever (?:used|use)\b",
     "If it's still in the return window, take it back. If not, sell it on Marketplace or at a swap while it's like "
     "new (keep the box), lend it out, or trade it for something you'll use. A rule for next time: wait a week, or "
     "rent or borrow it first."),
    (r"\b(?:buy|buying|find|get)\b.*\bused (?:tools?|equipment|machinery|tractor)\b",
     "Used tools: estate sales, farm auctions, pawn shops and Marketplace have the best prices. Run it before paying: "
     "listen for grinding bearings, check the cord and switch, the chuck or blade for wobble, and rust in the moving "
     "parts. Old American-made hand tools are often better than new. Avoid cracked castings and anything with a "
     "spliced cord."),
    (r"\bco-?op\b.*\b(?:fee|dues|membership)\b|\b(?:fee|dues|membership)\b.*\bco-?op\b",
     "Weigh it: what you save there in a year (and any dividend it pays back) against the fee. If you only use it for "
     "a few things, compare them elsewhere. A co-op's annual meeting is where to say the fee's too high."),
    (r"\b(?:store|they|hardware store|parts store)\b.*\b(?:didn'?t have|don'?t have|was out of|were out of|out of stock)\b"
     r".*\b(?:part|parts|bolt|piece|filter|belt)\b",
     "Call ahead next time, or order online for pickup. For now: a farm store, a small-engine or auto parts shop, a "
     "salvage yard, or the maker's site with the model number. Bring the old part to match it, and ask whether "
     "another part fits (filters and belts often cross over)."),
    (r"(?=.*\b(?:hospital|medical|doctor|er|ambulance)\b)(?=.*\bbills?\b)",
     _us_rule("Don't pay it on a credit card yet. Ask for an itemized bill and check it against your insurer's "
              "Explanation of Benefits (errors are common). Ask about financial assistance (charity care): nonprofit "
              "hospitals must have it, and it can cut or erase the bill. Then ask for an interest-free payment plan.",
              "Ask for an itemized bill and check it, ask whether you qualify for help, and ask for a payment plan. "
              "Your country's health service or consumer agency can tell you what you should owe.")),
)


def _saving_for(context, said: str = "") -> str:
    """Saving toward one big thing: the amount and date divided into a monthly sum (in his currency), and how to keep
    it apart."""
    from core.region import money

    return (f"Name the amount and the date, then divide: {money(6000, ',.0f')} in 18 months is about "
            f"{money(335, ',.0f')} a month. Keep it in its own savings account so it isn't spent, add to it every payday, "
            "and put windfalls (a tax refund, a good sale) straight in. Price used ones while you save; the target "
            "often comes down.")


# everyday money said as it is (a hundred-and-sixty-fifth mixed sweep, 2026-12-18: 16 of 30 went to the model),
# checked after `TROUBLES`, statements only
TROUBLES_TWO = (
    (r"\b(?:spent|spending|spend) (?:way )?too much(?: money)?(?: this week| this month| lately| again)?\b",
     "See where it went first: ask me \"what did I spend this week?\" Most overspending is a few categories (eating "
     "out, the store, the farm store), so pick one and give it a weekly amount. Wait a day before any buy that isn't a "
     "need, and pay cash for the one you're cutting so you can see it go."),
    (r"\b(?:need|want|have) to save (?:more )?(?:money|more)\b|\b(?:can'?t|never) (?:seem to )?save (?:any )?money\b",
     "Pay yourself first: on payday, move a set amount to a separate savings account before anything else, even a "
     "small one, automatically if the bank can. Raise it a little each time you pay something off or get more. Keep it out of "
     "sight of your debit card so it isn't spent. Set a monthly budget for groceries with me and I'll keep count of the rest."),
    (r"\bbroke (?:until|till|til) (?:friday|payday|monday|the \w+|next week)\b|\bout of money (?:until|till) (?:payday|friday)\b",
     "Get to payday on what's here: pay what keeps the lights, heat, food and the animals going first, and call about "
     "anything else due before then (most will move a date if you ask first). Cook from the pantry and freezer, skip "
     "trips to town, and hold off on anything that can wait. Avoid payday loans and overdraft, which cost far more."),
    (r"\b(?:want|need|trying) to pay off (?:my |the )?(?:credit cards?|cards?|debt)\b",
     "Stop using the card first (take it out of your wallet and saved logins). Pay every minimum, then put every extra "
     "dollar on one card: the highest interest saves the most, the smallest balance feels best, and either works if "
     "you keep at it. Call and ask for a lower rate; a 0% balance transfer helps if you can clear it in time."),
    (r"\b(?:need|want|have|trying) to (?:cut back|spend less|stop spending)\b|\bstop buying (?:things|stuff) i don'?t need\b",
     "Track a month first: tell me as you spend and I'll keep count. Then cut what you won't miss: subscriptions you "
     "don't open, eating out, impulse buys online (delete saved cards, unsubscribe from store emails). Wait a day, or "
     "a week for anything big, before buying, and keep a list of what you want: most of it you'll stop wanting."),
    (r"\bforgot to pay (?:the |my )?(?:\w+ )?bill\b",
     "Pay it now, online or by phone, and ask them to waive the late fee: a first one usually is. Then say \"I just "
     "paid the phone bill\" (or whichever) and I'll mark it paid. Autopay for at least the minimum, or a reminder a "
     "few days before it's due, stops it happening again."),
    (r"\b(?:saving|save|saving up) (?:up )?for (?:a |an |the |my )?(?:new |used )?(?:tractor|truck|car|house|land|trip|"
     r"vacation|wedding|baler|mower|camper|boat|barn|greenhouse|\w+)\b",
     _saving_for),
    (r"\bneed (?:more )?money for (?:christmas|holiday|birthday) (?:presents|gifts|shopping)\b",
     "Set the total first and divide it by the people, then shop for that. Make what you can (jams, baked things, "
     "something from the shop), draw names in a big family, and give time or help instead of things. Pay cash or "
     "debit so nothing follows you into January, and start a little each month for next year."),
    (r"\b(?:my |the )?taxes (?:are|is) (?:due|coming up)(?: soon)?\b",
     _us_rule("Gather your W-2s and 1099s, last year's return and receipts for what you sold and spent. US returns "
              "are due April 15; free filing is offered by the IRS for most incomes. If you can't finish in time, file "
              "an extension (Form 4868): it moves the filing date, not the payment, so pay what you can by April 15.",
              "Gather your income papers, last year's return and receipts, and check your tax office's due date. If you "
              "can't finish in time, ask about an extension; paying what you can by the date keeps the interest down.")),
    (r"\b(?:want|need) to (?:make|earn) (?:some )?(?:extra|more) money(?: on the side)?\b|\b(?:want|need) a side "
     r"(?:hustle|income|job)\b",
     "Start with what you already have: eggs, produce, plants or firewood at a stand; something you make (woodwork, "
     "jams, soap) at a market or online; or a skill people pay for (mowing, welding, small engines, fixing things). "
     "Ask me \"what should I charge for ...\" and keep each sale and expense with me so you see what pays."),
)


def money_rule(context, words: str = "") -> Optional[str]:
    """Pure logic but for the budget and his country. The rule his words ask about (`SHIPPING`, shipping and packing
    a maker's goods, first, then `ONLINE`, running an online shop, then `GROWTH`, growing a maker business, then `CONTENT`, making posts and videos, then `BOOKS`, a maker's books and taxes, then `MARKET`, selling at a farm stand,
    a market or a fair and finding customers, first, then `LOCAL`, a homestead's rules and permits, then `RULES`, then
    `TROUBLES`, money troubles said as they are, only for a statement: `_ASKED`, with `TROUBLES_FIRST`, a store
    refusing his return, before all, and `TROUBLES_TWO`, everyday money said as it is, after them), or None."""
    said = str(words or "")
    rules = SHIPPING + ONLINE + GROWTH + CONTENT + BOOKS + MARKET + LOCAL + RULES
    if not _ASKED.match(said):
        rules = TROUBLES_FIRST + rules + TROUBLES + TROUBLES_TWO  # said as they are, never a question ("how much tax do I owe on selling my house": the review)
    for pattern, answer in rules:  # shipping, books, selling, then a homestead's rules first (2026-12-12)
        if re.search(pattern, said, re.I):
            return answer(context, said) if callable(answer) else answer
    return None


def register_money_rule_actions(registry) -> None:
    """Registers money_rule (the Budget app's): read only, his own words. Its description names US quarterly tax dates and self-employment tax too."""
    from core.assistant_actions import AssistantAction

    registry.register(AssistantAction(
        name="money_rule", domain="budget",
        description="A money rule of thumb: an emergency fund (with his own spending), the 50/30/20 split, taxes on "
                    "side income, US quarterly tax dates and self-employment tax, selling eggs or baked goods from "
                    "home.",
        parameters={"type": "object", "properties": {"question": {"type": "string", "description": "his words"}},
                    "required": []},
        handler=lambda c, a: money_rule(c, str(a.get("question") or "")) or (
            "Which one? I know emergency funds, the 50/30/20 rule, taxes on side income, quarterly tax dates, "
            "self-employment tax, and the rules for selling eggs or baked goods from home."),
        prompt_arg="question", trigger_phrases=("emergency fund", "50/30/20", "cottage food")))
