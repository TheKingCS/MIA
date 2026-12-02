"""
tests.test_fifty_sixth_sweep
==============================

A seasons sweep (2026-12-02): the homestead's work asked by season ("in winter", "before winter", "get the homestead
ready for winter", "in spring") to core/homestead_year.this_month with the season's month, the winter's own work
(the well house and generator, feed stored, a winter kit, tools, pruning) and spring's, summer's and fall's general
work in its `SEASON`; and the hens' water in a freeze, when to order chicks and bees through winter in
core/animal_facts. A fresh review then found a bare season ("this summer") taken as chores, "before" for winter only,
and a tool's cut ("a clean saw cut") given first aid: each case is here.
"""

from __future__ import annotations

from types import SimpleNamespace

from core import animal_facts, assistant_turn, homestead_year


def _route(words):
    """The own-tool route his words take, or None."""
    return assistant_turn._own_tool_for(SimpleNamespace(), words)


def test_seasons_reach_the_homestead_s_month():
    """Each season's question about the homestead matches the month pattern, with its season; a bare season ("what
    should I do this summer?": a vacation, a workout) never does (the review)."""
    for words, season in (("what should I do on the homestead in winter?", "winter"),
                          ("what needs doing before winter?", "winter"),
                          ("what should I do on the homestead in spring?", "spring"),
                          ("what should I get done before winter?", "winter")):
        found = assistant_turn._HOMESTEAD_MONTH.match(words)
        assert found and (found.group("season") or found.group("season2")) == season, words
    assert assistant_turn._HOMESTEAD_MONTH.match("how do I get the homestead ready for winter?").group("season2") == \
        "winter"
    for words in ("what should I do in winter?", "what should I do this summer?", "what should we do for spring?",
                  "what's there to do in winter?", "what should I wear this summer?"):
        assert not assistant_turn._HOMESTEAD_MONTH.match(words), words
    assert assistant_turn._BEFORE_MONTH["spring"] == "march" and assistant_turn._BEFORE_MONTH["winter"] == "october"


def test_the_season_s_work_has_more_than_the_garden():
    """The winter kit, the well house and generator, and each season's general work."""
    work = " ".join(what for _m, what, _w in homestead_year.SEASON)
    for words in ("winter kit", "well house", "generator", "walk the fences", "weed every week", "save seed"):
        assert words in work, words


def test_the_hens_water_chicks_and_bees_in_winter():
    """Each fact by its words, routed to animal_facts."""
    assert animal_facts.say(None, "how do I keep my chickens' water from freezing?") == animal_facts.WATER_FROZEN
    assert animal_facts.say(None, "when should I order chicks?") == animal_facts.ORDER_CHICKS
    assert animal_facts.say(None, "how do I winterize my bees?") == animal_facts.BEES_WINTER
    for words in ("how do I keep my chickens' water from freezing?", "when should I order chicks?",
                  "when should I put my bees to bed for winter?"):
        assert _route(words) == ("animal_facts", True), words


def test_the_review_s_animal_phrasings():
    """Bees "to bed" without winter, meat chicks, and water that keeps freezing (the review)."""
    for words in ("when should I put my bees to bed?", "when should I order meat chicks?",
                  "my chickens' water keeps freezing, what do I do?"):
        assert _route(words) == ("animal_facts", True), words
    assert _route("do bees sleep in winter?") is None


def test_a_tool_s_cut_needs_a_person_to_be_first_aid():
    """Treated or on a body part: the bleeding steps; a clean saw cut, a mower's cut lawn or a knife cut on bread
    never (the review)."""
    from core import first_aid_floor

    assert first_aid_floor.teach("how do I treat a hatchet gash?")
    for words in ("how do I make a clean saw cut?", "how do I prevent chainsaw injuries?", "how do I fix a mower cut in "
                  "the lawn?", "how do I make a straight grinder cut in steel?", "how do I get a clean knife cut on bread?",
                  "how do I learn knife cuts like julienne?"):
        assert first_aid_floor.teach(words) is None, words
