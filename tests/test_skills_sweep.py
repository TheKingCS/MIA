"""
tests.test_skills_sweep
=========================

The skills live sweep's fixes (brainstorm round 19, 2026-11-26): her lessons for tying down a load, the chainsaw and
storing roots, and a business's structure (sole proprietor or LLC); "the sheet itself shows" never said; a week-long outage asked ahead; garlic from his first fall frost.
"""

from datetime import date
from types import SimpleNamespace

from core import lesson_answer, outage_plan, planting_now
from core.response_composer import without_sheet_words


def test_the_new_lessons_are_found():
    assert lesson_answer.find("What knot should I use to tie down a load?") == ("bushcraft", "knots")
    assert lesson_answer.find("How do I sharpen my chainsaw?") == ("carpentry", "chainsaw")
    assert lesson_answer.find("how do I cure onions for storage") == ("gardening", "dry_store")  # potatoes: land_rules
    assert lesson_answer.find("how do I tie a fishing hook?") != ("bushcraft", "knots")
    for words in ("how do I store sweet potatoes?", "how do I store roasted potatoes?", "how do I store onions in the "
                  "fridge?", "how do I cure squash bugs?", "best knot for tying a hook while camping",
                  "how do I sharpen the chain on my bike?", "how do I use a chainsaw to fell a tree?",
                  "how do I file my chain of title?"):
        assert lesson_answer.find(words) not in (("gardening", "dry_store"), ("bushcraft", "knots"),
                                                 ("carpentry", "chainsaw")), words


def test_sheet_words_and_the_outage():
    said = without_sheet_words("The most pressing thing the sheet itself shows is the node. Cut the sheet of plywood.")
    assert "your records show is the node" in said and "sheet of plywood" in said
    assert without_sheet_words("What the sheet says is 12.") == "What your records say is 12."
    assert without_sheet_words("Put the cookies on the sheet, then bake.") == "Put the cookies on the sheet, then bake."
    assert outage_plan._ASKED.search("What should I do if the power is out for a week?")
    assert not outage_plan._ASKED.search("when the power was out for a week last year we lost the freezer")


def test_garlic_from_his_first_frost():
    config = SimpleNamespace(get=lambda k, d=None: "October 15" if k == "garden.first_frost" else d)
    said = planting_now.say_garlic(SimpleNamespace(config=config), date(2026, 9, 20))
    assert said.startswith("Garlic goes in this fall, from about your first frost (Oct 15) to Nov 12")
    late = planting_now.say_garlic(SimpleNamespace(config=config), date(2026, 11, 26))
    assert late.startswith("Garlic's window this fall was about Oct 15 to Nov 12")
    assert "Tell me your first fall frost" in planting_now.say_garlic(SimpleNamespace(), date(2026, 9, 20))


def test_the_business_structure_lesson():
    for words in ("Should I form an LLC for my woodworking?", "do I need an LLC to sell furniture?",
                  "is an LLC worth it for a small shop?", "LLC or sole proprietor for my shop?"):
        assert lesson_answer.find(words) == ("business", "biz_structure"), words
    assert lesson_answer.find("should I get a new truck?") is None
    for words in ("how do I write a quote for Oak Ridge LLC?", "how do I work out the tax to set aside for my LLC?",
                  "should I start a fire in the woodstove tonight?", "should I get a dovetail jig?",
                  "should I get a multimeter?"):
        assert lesson_answer.find(words) != ("business", "biz_structure"), words
    assert lesson_answer.find("how do I write a quote for Oak Ridge LLC?") == ("business", "biz_terms")
    for words in ("should I start a fire in the woodstove tonight?", "should I get a dovetail jig?"):
        assert lesson_answer.find(words) is None, words
