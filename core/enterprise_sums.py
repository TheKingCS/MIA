"""
core.enterprise_sums
======================

What a homestead enterprise usually brings in, less its usual costs, in code (a money sweep, 2026-12-02: "how much can
I make raising pigs?", "...from honey?", "...with meat chickens?", "how much does hay sell for?" each went to the
model, which can only guess). `enterprise(context, words)` says the one his words name (`ENTERPRISES`, each a function
of the money formatter so every figure goes through core.region.money), or None; `best_bets` answers "what are the most
profitable crops (or animals)?" for a small place.

Typical late-2026 US figures, said as such: prices swing by region and year, the first year earns least, and his own
records (core/goods_price, the Business app) come first once he has them. Read only.
"""

from __future__ import annotations

import re
from typing import Callable, Optional

from core.logger import get_logger

log = get_logger(__name__)


def _meat_chickens(m: Callable) -> str:
    """Pure logic. A batch of 50 broilers' usual sums."""
    return (f"Meat chickens, a batch of 50 Cornish Cross over 8 weeks: chicks about {m(2)} to {m(3)} each, about 15 lb "
            f"of feed a bird (about {m(6)} to {m(8)}), and processing yourself or about {m(4)} to {m(6)} a bird at a "
            f"custom plant: about {m(12)} to {m(17)} a bird all in. A 5 lb dressed bird sells for about {m(20)} to "
            f"{m(30)} at {m(4)} to {m(6)} a pound, so about {m(5)} to {m(15)} a bird clear, {m(250)} to {m(750)} a "
            "batch if every bird sells. Plan on a few losses, check your state's poultry exemption (often up to 1,000 "
            "birds a year sold from the farm), and sell them before you raise them.")


LAYER_EGGS_A_YEAR = 250  # a laying hen in her first two years
EGG_DOZEN = (4, 6)  # sold from the farm, a dozen
LAYER_FEED_LB = (0.25, 0.35)  # layer feed a pound, by the 50 lb bag
CARTON = (0.30, 0.50)


def _layers(m: Callable, words: str = "") -> str:
    """Pure logic. Laying hens' usual sums a year, for the flock his words count (one hen's when none is said): eggs
    sold by the dozen (one hen said as "her") against layer feed (core/animal_facts.HEN_FEED_LB_DAY) and cartons (a whole-turn sweep,
    2026-12-03: "how much can I make with 50 laying hens?" went to the model)."""
    from core.animal_facts import HEN_FEED_LB_DAY

    found = re.search(r"\b(\d{1,4})\s+(?:laying\s+)?(?:hens|layers|chickens)\b", str(words or ""), re.I)
    hens = int(found.group(1)) if found else 1
    dozens = LAYER_EGGS_A_YEAR / 12 * hens
    feed = HEN_FEED_LB_DAY * 365 * hens
    sales = (dozens * EGG_DOZEN[0], dozens * EGG_DOZEN[1])
    costs = (feed * LAYER_FEED_LB[0] + dozens * CARTON[0], feed * LAYER_FEED_LB[1] + dozens * CARTON[1])
    clear = (sales[0] - costs[1], sales[1] - costs[0])
    who = f"{hens} laying hens" if hens != 1 else "A laying hen"
    return (f"{who} in {'their' if hens != 1 else 'her'} first two years: about {dozens:,.0f} dozen eggs a year (about {LAYER_EGGS_A_YEAR} a hen), "
            f"selling for {m(sales[0])} to {m(sales[1])} at {m(EGG_DOZEN[0])} to {m(EGG_DOZEN[1])} a dozen; layer feed "
            f"({feed:,.0f} lb) and cartons about {m(costs[0])} to {m(costs[1])}; so about {m(max(clear[0], 0))} to "
            f"{m(clear[1])} a year clear, before the coop, the chicks or pullets, and bedding. Lay drops in winter "
            "without light and about a fifth a year after the second year, and every dozen has to find a buyer.")


def _egg_dozen(m: Callable) -> str:
    """Pure logic. A dozen eggs' usual costs and profit from laying hens (`_layers`' figures), and the share of the
    eggs that pays the feed (a whole-turn sweep, 2026-12-03: "how much profit on a dozen eggs?" went to the model)."""
    from core.animal_facts import HEN_FEED_LB_DAY

    feed_lb = HEN_FEED_LB_DAY * 365 / (LAYER_EGGS_A_YEAR / 12)  # a dozen's share of a hen's year of feed
    cost = (feed_lb * LAYER_FEED_LB[0] + CARTON[0], feed_lb * LAYER_FEED_LB[1] + CARTON[1])
    profit = (EGG_DOZEN[0] - cost[1], EGG_DOZEN[1] - cost[0])
    share = (feed_lb * LAYER_FEED_LB[0] / EGG_DOZEN[1], feed_lb * LAYER_FEED_LB[1] / EGG_DOZEN[0])
    return (f"A dozen eggs from laying hens takes about {feed_lb:.1f} lb of layer feed ({m(feed_lb * LAYER_FEED_LB[0])} "
            f"to {m(feed_lb * LAYER_FEED_LB[1])}) and a carton, about {m(cost[0])} to {m(cost[1])} in all, so at "
            f"{m(EGG_DOZEN[0])} to {m(EGG_DOZEN[1])} a dozen about {m(profit[0])} to {m(profit[1])} a dozen clear; selling "
            f"{share[0]:.0%} to {share[1]:.0%} of the eggs pays the feed. That's in their first two years and before the "
            "coop, the birds and bedding; log your own feed and eggs and I'll work out yours.")


def _pigs(m: Callable) -> str:
    """Pure logic. A feeder pig raised to 250 lb and sold by the half."""
    return (f"Pigs, a feeder raised to about 250 lb in about 6 months: the piglet about {m(75)} to {m(150)}, about 700 lb "
            f"of feed (about {m(250)} to {m(350)}), and fencing, water and a little bedding. Sold by the half at about "
            f"{m(3.5)} to {m(5.5)} a pound hanging (about 180 lb), a pig brings about {m(630)} to {m(990)}, the buyers "
            f"paying the butcher: about {m(150)} to {m(450)} a pig clear, more with free feed (whey, spent grain, "
            "garden waste) and less in your first year. Two at a time is no more work than one.")


def _honey(m: Callable) -> str:
    """Pure logic. An established hive's honey year."""
    return (f"Honey, an established hive: about 40 lb to take a year (none the first year, 60 or more in a good one), "
            f"sold at about {m(10)} to {m(16)} a pound jar, so about {m(400)} to {m(640)} a hive, less about {m(50)} to "
            f"{m(100)} for jars, labels and mite treatment: about {m(300)} to {m(550)} a hive clear once it's going. "
            f"Starting a hive costs about {m(400)} to {m(700)}, so it pays back in its second or third year; wax, "
            "nucs and pollination fees add to it.")


def _garlic(m: Callable) -> str:
    """Pure logic. Garlic by the 100 ft bed, the seed heads kept, and the beds an acre holds."""
    return (f"Garlic, by the 100 ft bed planted 4 rows 6 in apart: about 750 to 800 cloves from about 25 to 30 lb of seed "
            f"garlic ({m(250)} to {m(450)} the first year; save your biggest heads after that). Sold at about {m(1.5)} "
            f"to {m(3)} a head or {m(10)} to {m(16)} a pound, a bed brings about {m(1000)} to {m(2000)}, and about "
            f"{m(800)} to {m(1800)} clear from the second year on (less the fifth or so of the heads you keep for seed). An "
            "acre is about 80 to 100 such beds with their paths, but harvest and "
            "curing take hands; most small growers start with one or two.")


def _market_garden(m: Callable) -> str:
    """Pure logic. A small market garden's usual range."""
    return (f"A market garden: experienced growers on a quarter acre of intensive beds often gross about {m(15000)} to "
            f"{m(40000)} a season, and a first year a fraction of that while the soil, the customers and the systems "
            f"come together. Costs run about a third (seed, compost, irrigation, market fees, packaging), and the "
            "work is the most of it. The money is in quick, high-value crops sold direct: salad greens, herbs, "
            "tomatoes, garlic, cut flowers. Start small, at one market or a CSA of 10 to 20 shares.")


def _hay(m: Callable) -> str:
    """Pure logic. Hay's yield (tons and the bales they make a cutting) and price."""
    return (f"Hay: a good grass or grass-mix field gives about 2 to 4 tons an acre a year in 2 or 3 cuttings (about 40 to "
            f"100 small square bales of 40 to 50 lb an acre a cutting). Small squares sell for about {m(5)} to {m(12)} a "
            f"bale, rounds about {m(40)} to {m(100)}, about {m(150)} to {m(300)} a ton, more in a drought. Making it "
            f"costs about {m(80)} to {m(150)} an acre a cutting in fuel, twine and wear, or custom work at about "
            f"{m(20)} to {m(35)} an acre to cut and {m(1)} to {m(2)} a bale to bale. Many fields are hayed on "
            "shares: half the bales to the landowner, half to whoever makes it.")


def _timber(m: Callable) -> str:
    """Pure logic. An acre of standing timber."""
    return (f"Standing timber varies more than anything here: about {m(500)} to {m(5000)} an acre or more, by the "
            "species (white oak, walnut and cherry top it), the trees' size and quality, the volume and how easy it is "
            "to log. Before selling, have a consulting forester cruise it and put it to sealed bids: landowners who "
            "do often get far more than a logger's first offer, and the forester writes a contract that protects the "
            "land. Your state forestry agency has lists.")


def _cow_calf(m: Callable) -> str:
    """Pure logic. A cow-calf herd's year: a calf's price, a cow's keep, the acres a pair takes."""
    return (f"Cow-calf: each cow raises a calf a year sold at about 500 to 600 lb at weaning; at about {m(3)} to "
            f"{m(4)} a pound (cattle prices swing hard, and are high now) a calf brings about {m(1500)} to {m(2400)}. "
            f"A cow costs about {m(700)} to {m(1200)} a year to keep (hay most of all, then minerals, vet and the "
            f"bull's share), so about {m(300)} to {m(1200)} a cow clear in good years, less for every cow that doesn't "
            "wean a calf, and little in bad years. It takes about 2 to 5 acres of pasture a pair in most places, plus "
            "hay ground, and buying the cows is the big cost.")


def _plants(m: Callable) -> str:
    """Pure logic. Selling vegetable and flower starts, and the nursery license many states ask for."""
    return (f"Plant starts: a 4-pack or a 4 in pot of vegetables or herbs sells for about {m(3)} to {m(6)}, costing about "
            f"{m(0.50)} to {m(1)} in soil, pot and seed, so about {m(2)} to {m(5)} each clear. A greenhouse bench or "
            f"two in spring can bring {m(1000)} to {m(5000)}; tomatoes, peppers and herbs sell first. Many states "
            "need a nursery license to sell plants (some exempt small vegetable-start growers); it's usually cheap.")


def _wood_goods(m: Callable) -> str:
    """Pure logic. Small woodworking goods' usual prices."""
    return (f"Woodworking goods usually sell for: cutting boards about {m(30)} to {m(80)} (end-grain {m(80)} to "
            f"{m(200)}), serving boards and charcuterie boards {m(40)} to {m(120)}, birdhouses {m(20)} to {m(50)}, "
            f"rustic shelves {m(40)} to {m(150)}, benches and stools {m(80)} to {m(250)}, live-edge slab tables "
            f"{m(400)} to {m(1500)} or more. Price from your wood and hours first (ask \"how do I price my crafts?\" "
            "once a recipe's in Crafting): a board that takes 3 hours wants more than its wood.")


# (what his words name, the sums), the most exact first
ENTERPRISES = (
    (r"\b(?:meat chickens?|broilers?|cornish cross|meat birds?)\b", _meat_chickens),
    (r"\b(?:profit|make|clear|earn)\w*\b[^?]*\b(?:a|per|each|on a|on each) dozen eggs?\b|(?=[^?]*\beggs?\b)[^?]*\bpay "
     r"for (?:the |their )?"
     r"feed\b", _egg_dozen),
    # laying hens named or counted; "selling eggs" or "my hens" are his flock's own figures (get_eggs: the suite)
    (r"(?<!my )(?<!our )\b(?:laying hens?|layers|egg[- ]laying (?:hens|chickens)|\d+ hens)\b", _layers),
    (r"(?<!guinea )\b(?:pigs?|hogs?|feeder pigs?|pork)\b(?! (?:roast|ears|skin|rinds?|belly futures))", _pigs),
    (r"\b(?:honey|bees?|bee ?hives?|hives?|beekeeping)\b(?! ?(?:wax|pollen))", _honey),
    (r"\bgarlic\b(?! (?:powder|salt|bread|butter|press))", _garlic),
    (r"\bmarket gardens?\b|\b(?:vegetables?|veggies|produce) (?:farm|garden)\b", _market_garden),
    (r"\bhay\b(?! (?:rides?|wagons? rides?|mazes?))(?![^?]*\b(?:hauling|truck)\b)", _hay),
    (r"\b(?:timber|standing trees|woodlot)\b", _timber),
    (r"\bcow[- ]?calf\b|\bbeef cattle\b|\bcalves\b(?!'? milk)", _cow_calf),
    (r"\b(?:plant starts|vegetable starts|veggie starts|tomato starts|seedlings|transplants|vegetable plants|"
     r"(?:selling|sell) (?:plants|starts))\b(?! of sourdough)", _plants),
    (r"\b(?:woodworking|cutting boards?|charcuterie boards?|wood (?:items|goods|crafts|products)|slab tables?)\b",
     _wood_goods),
)
_NOT_THESE = re.compile(r"\b(?:stock|stocks|crypto|bitcoin|futures|my job|a job|an hour|per hour|salary|youtube|"
                        r"candles?|house ?plants?|sourdough|guinea pigs?)\b", re.I)
# his own takings ("how much do I make from my hives?") are his records' (money_made, product_margin), never typical
_HIS_OWN = re.compile(r"\bhow much (?:money )?do (?:i|we) (?:make|earn|net|clear)\b[^?]*\b(?:my|our|the)\b", re.I)


def enterprise(context, words: str = "") -> Optional[str]:
    """For "how much can I make raising pigs?": the enterprise his words name, its usual income less its usual costs
    (`ENTERPRISES`), every figure through core.region.money; None for one it doesn't have, a job, stocks or a craft
    (`_NOT_THESE`), or his own takings asked ("how much do I make from my hives?": `_HIS_OWN`, his records'). Laying
    hens are counted from his words (`_layers`)."""
    from core.region import money

    said = str(words or "")
    if _NOT_THESE.search(said) or _HIS_OWN.search(said):
        return None

    def m(v: float) -> str:
        """A figure as money: whole above ten, cents below."""
        return money(v, ",.2f") if v < 10 and v != int(v) else money(v, ",.0f")

    for pattern, sums in ENTERPRISES:
        if re.search(pattern, said, re.I):
            return sums(m, said) if sums is _layers else sums(m)
    return None


MAKE_MONEY = ("The usual ways a homestead earns, roughly from quickest to slowest: services with what you already own "
              "(firewood, brush hogging, mowing lawns, custom sawmilling or small engine repair: ask \"what should I "
              "charge for brush hogging?\"); eggs and meat chickens, and pigs sold by the half; high-value crops for a "
              "market or a stand (garlic, salad greens, cut flowers, plant starts); things you make: bread and jam under "
              "the home-food (cottage food) rules where you live (ask \"can I sell bread from home?\"), soap and "
              "candles under their own; and slower ones like bees, hay and timber. Start with what you already have and "
              "a buyer you can name; for the sums, ask \"how much can I make raising pigs?\" (or meat chickens, bees, "
              "garlic, a market garden, plant starts, hay or timber).")


MARKET_SELLERS = ("At a farmers market, the steady sellers are eggs, baked goods and bread (under your home-food rules), "
                  "salad greens, tomatoes in season, honey, cut flowers and plant starts in spring; the earliest and "
                  "the latest of a crop sell at the best price, and a few things done well with a sign and a price "
                  "on each beat a table of everything. Ask \"what does honey sell for?\" for a good's going price.")


def best_bets(context, words: str = "") -> str:
    """For "what are the most profitable crops / animals?": the small place's usual best earners per acre and per
    hour, as a short list said as typical, and his own records' answer once he logs sales against costs; animals for
    "raise" with no crop said ("the most profitable thing to raise": the review); "how do I make money on a
    homestead?" or "what can I make and sell from home?" the usual ways from quickest to slowest,
    each pointing at a question her own sums answer
    (`MAKE_MONEY`, a sweep, 2026-12-02; a side hustle too), with his own best seller when he's logged sales (core/money_periods);
    "what sells best at a farmers market?" the steady sellers (`MARKET_SELLERS`), only for what sells best, never a
    market garden or animals sold at market."""
    said = str(words or "")
    if re.search(r"\bsells? (?:best|well|the most) at\b|\bbest (?:things?|products?|items?) to sell at\b", said,
                 re.I) and not re.search(r"\bmarket garden\b|\b(?:animals?|livestock|critters)\b", said, re.I):
        return MARKET_SELLERS  # what sells best, never "my eggs at the market or a stand" (the review)
    animals = re.search(r"\b(?:animals?|livestock|critters)\b", said, re.I) or (
        re.search(r"\braise\b|\braising\b", said, re.I) and not re.search(r"\b(?:crops?|grow\w*|plants?)\b", said, re.I))
    if not animals and re.search(r"\b(?:make|earn) (?:money|a living|an income|extra money|some money|side income)\b|"
                                 r"\bways? to make money\b|\bmake (?:and|to) sell\b|\bside (?:hustles?|businesses|gigs?|"
                                 r"income)\b", said, re.I):  # a side hustle is the same (a sweep, 2026-12-03)
        try:
            from core.money_periods import best_sellers

            mine = best_sellers(context)
        except Exception:  # noqa: BLE001  no ledger or records: the usual ways alone
            mine = ""
        return MAKE_MONEY + (" " + mine if mine.startswith("Your best seller") else "")
    if animals:
        return ("For a small place, the animals that most often pay: laying hens for steady egg sales (small, but "
                "weekly), meat chickens (8 weeks to cash), pigs (6 months, sold by the half before they're raised), "
                "bees (honey and wax once established), and rabbits where people will buy them. Cattle and goats pay "
                "on more land and over years. Ask \"how much can I make raising pigs?\" (or meat chickens, or "
                "bees) for the sums.")
    return ("For a small place, the crops that most often earn the most per bed or acre: salad greens and microgreens "
            "(fast and repeated), garlic (high value, stores), cut flowers, herbs, cherry and heirloom tomatoes, and "
            "plant starts in spring. What sells is what your customers want, so ask at your market and grow toward "
            "it. Ask \"how much can I make growing garlic?\" for one's sums; once you log sales against costs, the "
            "Business app shows your own best.")


def register_enterprise_sum_actions(registry) -> None:
    """Registers enterprise_sums and best_bets (the Business app's): read only, his own words. best_bets is crops and
    livestock for money, its description saying it isn't what crafts to make for a holiday (season_trends)."""
    from core.assistant_actions import AssistantAction

    words = {"type": "object", "properties": {"question": {"type": "string", "description": "his words"}},
             "required": []}
    registry.register(AssistantAction(
        name="enterprise_sums", domain="business",
        description="What a homestead enterprise usually makes, less its costs: meat chickens, pigs, honey, garlic, "
                    "a market garden, hay, timber, cow-calf, plant starts, woodworking goods.",
        parameters=words,
        handler=lambda c, a: enterprise(c, str(a.get("question") or "")) or (
            "Which one? I know meat chickens, pigs, honey, garlic, a market garden, hay, timber, cow-calf, plant "
            "starts and woodworking goods."),
        prompt_arg="question", trigger_phrases=("make raising pigs", "make from honey", "make with meat chickens",
                                                "make growing garlic")))
    registry.register(AssistantAction(
        name="best_bets", domain="business",
        description="The crops or livestock that most often pay best on a small farm (what to grow or raise for "
                    "money); never what crafts or goods to make for a season or holiday (season_trends).",
        parameters=words, handler=lambda c, a: best_bets(c, str(a.get("question") or "")),
        prompt_arg="question", trigger_phrases=("most profitable crops", "most profitable animal")))
