"""
tests.test_hundred_twenty_seventh_sweep
=========================================

Producing things, through a whole turn (a sweep, 2026-12-03): "how much yeast for 5 gallons of beer?" got a loaf's
yeast (now core/kitchen_sums.BREW_YEAST), "what welder should I buy for the farm?" got the projects' needs (now the shop
rule it already had), and a maple boil's hours, hard cider, a simple forge (its rule too), welding a crack, a workbench's wood, a garden's compost
and making leather went to the model. And the self-check of 35b7f2ea: egg profit "per dozen eggs" and a "guardian
dog for goats" said their other ways. Its fresh review narrowed the crack, cider, leather, beer bread, boil and
workbench rows.
"""

from __future__ import annotations

from core import assistant_turn, craft_rules, kitchen_sums, maple_syrup, making_facts, shop_facts


def _routes(said):
    """The routes whose words match, in order."""
    return [name for name, rx, *rest in assistant_turn._OWN_TOOLS if rx.search(said)]


def test_each_reaches_its_route():
    """Each question's route."""
    for said, name in (("what welder should I buy for the farm?", "shop_rule"),
                       ("how do I weld a crack in a trailer?", "shop_rule"),
                       ("what's the best wood for a workbench?", "shop_rule"),
                       ("how long to boil down maple sap?", "maple_syrup"),
                       ("how do I make hard cider?", "making_rule"),
                       ("how do I make leather?", "making_rule"),
                       ("how do I build a simple forge?", "craft_rule"),
                       ("how much compost does a garden need?", "compost_needed"),
                       ("how much profit per dozen eggs?", "enterprise_sums"),
                       ("what's the best guardian dog for goats?", "animal_care"),
                       ("which dog is best to protect chickens?", "animal_care")):
        assert name in _routes(said), said


def test_a_brews_yeast_is_never_a_loafs():
    """Beer, cider and wine get the brewer's figure; bread keeps its own."""
    for said in ("how much yeast for 5 gallons of beer?", "how much yeast for a gallon of cider?"):
        assert kitchen_sums.bread_yeast(None, said) == kitchen_sums.BREW_YEAST, said
    assert kitchen_sums.bread_yeast(None, "how much yeast for a loaf of bread?").startswith("For a loaf")


def test_the_new_rules():
    """The welder, the crack (a road load to a certified shop), the boil, cider, a forge and leather."""
    assert shop_facts.shop_rule("what welder should I buy for the farm?").startswith("A welder by what you'll weld")
    crack = shop_facts.shop_rule("how do I weld a crack in a trailer?")
    assert crack.startswith("Welding a crack") and "certified welding shop" in crack
    assert maple_syrup.say(None, "how long to boil down maple sap?") == maple_syrup.BOIL
    assert making_facts.making_rule("how do I make hard cider?").startswith("Hard cider")
    assert making_facts.making_rule("how do I make leather?").startswith("Tanning a hide")
    assert making_facts.making_rule("how much apple cider vinegar for a recipe?") is None
    assert craft_rules.craft_rule(None, "how do I build a simple forge?").startswith("A forge needs a fire")


def test_the_eleventh_reviews_cases():
    """A crack in glass, concrete or cast iron is never the steel weld; plain cider, vinegar and leather care are never
    brewing or tanning; beer bread is bread; syrup kept or sap waiting is never the boil (a fresh review of 764ee24c)."""
    for said in ("how do I weld a crack in my windshield?", "how do I weld a crack in concrete?",
                 "how do I weld a crack in a cast iron skillet", "how do I fix a crack in my workbench top",
                 "what is the best workbench top finish"):
        assert shop_facts.shop_rule(said) is None, said
        assert "shop_rule" not in _routes(said), said
    for said in ("how do I make cider?", "how do I make apple cider vinegar?", "how do I make mulled cider",
                 "how do I make leather soft again", "how do I make leather conditioner"):
        assert making_facts.making_rule(said) is None, said
    assert making_facts.making_rule("how much sugar for 5 gallons of hard cider?").startswith("Hard cider is usually")
    assert kitchen_sums.bread_yeast(None, "how much yeast for a loaf of beer bread?").startswith("For a loaf")
    for said in ("how long does syrup keep after boiling?", "how long can sap sit before boiling?",
                 "how long should I boil the syrup to sterilize jars"):
        assert maple_syrup.say(None, said) != maple_syrup.BOIL, said
