"""
tests.test_ninety_sixth_sweep
===============================

A canning sweep (2026-12-02): "can I water bath green beans?" went to the model, and the pressure canner's lesson
then answered without ever saying no; "what pressure for canning at 3000 feet?" and "how many jars of tomatoes from a
bushel?" went to the model. Now a low-acid food asked of a water bath is core/canning_times' plain no first, for
botulism, then its pressure canning; a pressure asked alone is the gauges' at his altitude; and the bushel's jars
reach core/canning_yield. And its fresh review's cases: every low-acid food named, beside an acid one or not in the
table, a plain no with its cautions; acidified recipes never a no; tires, pipes and cheesecake never canning. And its
second review's: no shorter time for a near miss or a mixed jar, an Instant Pot no canner with any food, a recipe
cancelling only itself, every way of asking reaching the no. And its third review's: creamed corn and corn on the
cob without a time, pickled green beans no false no, collards, open-kettle, oven and steam canning.
"""

from __future__ import annotations

from types import SimpleNamespace as E

from core import assistant_turn, canning_times


def _route(words):
    """The own-tool route his words take, or None."""
    return assistant_turn._own_tool_for(E(), words)


def test_a_water_bath_for_a_low_acid_food_is_a_plain_no():
    """Green beans, carrots and corn: no, for botulism, then the pressure canner's time; tomatoes stay the acid
    lesson's; each routed, never the lessons first."""
    beans = canning_times.say(E(), "can I water bath green beans?")
    assert beans.startswith("No: green beans are low-acid") and "go in the pressure canner" in beans
    assert canning_times.say(E(), "is it safe to water bath corn?").startswith("No: corn is low-acid")
    for words in ("can I water bath green beans?", "should I water bath carrots?", "is it safe to water bath corn?"):
        assert _route(words) == ("canning_time", True), words
    from core import lesson_answer

    assert lesson_answer.NOT_ASKS[("preserving", "canner")].search("can i water bath green beans?")
    assert not lesson_answer.NOT_ASKS[("preserving", "acid")].search("can i water bath tomatoes?")


def test_the_pressure_at_an_altitude_and_a_bushels_jars():
    """3,000 ft is 15 lb weighted and 12 lb dial; with no altitude, the table; the bushel's jars routed."""
    at = canning_times.say(E(), "what pressure for canning at 3000 feet?")
    assert at.startswith("At 3,000 ft (the altitude you said): 15 lb on a weighted gauge, or 12 lb on a dial gauge")
    assert canning_times.say(E(), "what pressure should I use for canning?").startswith(
        "The pressure depends on your altitude (USDA)")
    assert _route("what pressure for canning at 3000 feet?") == ("canning_time", True)
    assert _route("how many jars of tomatoes from a bushel?") == ("canning_yield", True)


def test_the_review_of_the_canning_round():
    """The fresh review's cases (2026-12-02): a low-acid food named beside an acid one is still a no first, never
    the acid food's water-bath time; pumpkin, squash, soup, fish, mushrooms, okra and turkey (not in the USDA table)
    get a plain no with their cautions, never only "use a tested recipe"; acidified recipes (dilly beans, relish,
    pickled carrots, salsa) are never a no; tires', a pipe's and a cheesecake's pressure or bath never canning's; an
    Instant Pot is no canner; jam asked of pressure is a water bath's; the other ways of asking reach the no."""
    from core import lesson_answer

    for words in ("can I water bath tomatoes and green beans together?", "can I water bath peaches and corn",
                  "can I water bath pumpkin?", "how do I water bath can pumpkin?", "can I water bath squash?",
                  "can I water bath soup?", "can I water bath fish?", "can I water bath mushrooms?",
                  "can I water bath okra?", "can I water bath turkey?", "can I can green beans in a water bath?",
                  "can I use a water bath for green beans?", "can I process green beans in boiling water?"):
        said = canning_times.say(E(), words)
        assert said.startswith("No: ") and "botulism" in said, words
        assert lesson_answer.find(words) is None and _route(words) == ("canning_time", True), words
    assert "In one jar with tomatoes or fruit, the low-acid food decides" in canning_times.say(
        E(), "can I water bath tomatoes and green beans together?")
    assert "only in 1-inch cubes, never mashed or pureed" in canning_times.say(E(), "can I water bath pumpkin?")
    for words in ("can I water bath dilly beans?", "can I water bath corn relish?", "can I water bath pickled carrots?",
                  "can I water bath salsa?"):
        assert not canning_times.say(E(), words).startswith("No: "), words
    for words in ("what pressure can my tires handle?", "how much pressure can a PEX pipe take?",
                  "water bath for cheesecake"):
        assert _route(words) is None, words
    assert canning_times.say(E(), "what pressure for canning at 3000 feet in my instant pot").startswith(
        "An Instant Pot or an electric pressure cooker isn't a canner")
    assert canning_times.say(E(), "how much pressure for canning jam at 2000 feet").startswith(
        "Jam, fruit and tomatoes are acid foods")
    assert "only in 1-inch cubes" in canning_times.say(E(), "what pressure for canning pumpkin at 3000 ft")


def test_the_second_review_of_the_canning_round():
    """The second fresh review's cases (2026-12-02): a near miss (black-eyed peas, cream-style corn, corned beef) and
    a mixed jar (carrots and chicken) never get a tested food's shorter time; an Instant Pot is no canner whatever the
    food; a bare "vinegar" never cancels the no, and an acid recipe named beside a low-acid food cancels only itself;
    every way of asking reaches the no in the turn's own lesson step, not only the route; the missing low-acid words
    (catfish, ham, broccoli) are a no, dairy and eggs never home canned; tested acid recipes (pepper jelly, three bean
    salad, chili sauce, apple butter) never a no, nor the pressure canner's lesson; salmon keeps its time; foods said
    together are one ("pinto beans"); the pressure asked as "what pressure do I can green beans at?" routes."""
    for words in ("can I water bath black-eyed peas?", "can I water bath cream style corn?",
                  "can I water bath corned beef?"):
        said = canning_times.say(E(), words)
        assert said.startswith("No: ") and "minutes for pints" not in said, words
    mixed = canning_times.say(E(), "can I water bath carrots and chicken together?")
    assert "never its shortest food's" in mixed and "25 minutes" not in mixed
    assert canning_times.say(E(), "how long do I pressure can carrots and chicken together?").startswith(
        "A jar of more than one low-acid food")
    assert canning_times.say(E(), "how long to pressure can green beans in an instant pot?").startswith(
        "An Instant Pot or an electric pressure cooker isn't a canner")
    for words in ("can I water bath corn with a splash of vinegar?", "can I water bath salsa and green beans?",
                  "can I water bath pickled beets and green beans?", "so can I water bath green beans?",
                  "is a water bath safe for green beans?", "can green beans be water bathed?",
                  "my grandma water bathed green beans, is that ok?", "quick question? can I water bath green beans?",
                  "can I water bath catfish?", "can I water bath ham?", "can I water bath broccoli?"):
        assert assistant_turn._lesson_reply(E(), words).startswith("No: "), words
    assert assistant_turn._lesson_reply(E(), "can I water bath milk?").startswith(
        "No: milk has no safe home canning at all")
    for words in ("can I water bath pepper jelly?", "can I water bath three bean salad?",
                  "can I water bath chili sauce?", "can I water bath apple butter?", "can I water bath jam?"):
        said = assistant_turn._lesson_reply(E(), words) or ""
        assert not said.startswith("No: ") and "The pressure canner" not in said, words
    assert "100 minutes for pints" in canning_times.say(E(), "can I water bath salmon?")
    assert canning_times.say(E(), "can I water bath pinto beans?").startswith("No: pinto beans are low-acid")
    assert _route("what pressure do I can green beans at?") == ("canning_time", True)
    assert _route("can I just boil the jars to sterilize them?") is None


def test_the_third_review_of_the_canning_round():
    """The third fresh review's cases (2026-12-02): creamed corn and corn on the cob get no whole-kernel time; pickled
    green beans are a tested recipe, never a no, while potatoes beside them still are; collards alone are a no;
    open-kettle and oven canning are never safe, a steam canner is for acid foods only; and no lesson question
    outside canning is answered by the no."""
    for words in ("water bath creamed corn quarts", "how long to pressure can creamed corn",
                  "how long to pressure can corn on the cob"):
        assert "55 minutes" not in canning_times.say(E(), words), words
    assert not (assistant_turn._lesson_reply(E(), "can I water bath pickled green beans") or "").startswith("No: ")
    assert assistant_turn._lesson_reply(E(), "water bath pickled green beans and potatoes").startswith(
        "No: potatoes are low-acid")
    assert assistant_turn._lesson_reply(E(), "can I water bath pickled beets and corn").startswith("No: corn")
    assert assistant_turn._lesson_reply(E(), "can I water bath collards").startswith("No: collards are low-acid")
    for words in ("can I open kettle can green beans", "can I oven can tomatoes"):
        assert assistant_turn._lesson_reply(E(), words).startswith("Never: open-kettle, oven"), words
    assert assistant_turn._lesson_reply(E(), "atmospheric steam canner for corn").startswith(
        "No: an atmospheric steam canner is tested only for acid foods")
    assert assistant_turn._lesson_reply(E(), "can I use a steam canner for peaches").startswith(
        "An atmospheric steam canner is tested for acid foods only")
    for words in ("how do I sharpen a chisel?", "how do I make sourdough starter?", "how much space do chickens need",
                  "how do I pickle eggs", "how do I make pickles", "how do I can peppers"):
        assert canning_times.bath_no(E(), words) is None, words
