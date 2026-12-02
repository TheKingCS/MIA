"""
tests.test_fifty_sixth_sweep
==============================

A seasons sweep (2026-12-02): the homestead's work asked by season ("in winter", "before winter", "get the homestead
ready for winter", "in spring") to core/homestead_year.this_month with the season's month, the winter's own work
(the well house and generator, feed stored, a winter kit, tools, pruning) and spring's, summer's and fall's general
work in its `SEASON`; and the hens' water in a freeze, when to order chicks and bees through winter in
core/animal_facts.
"""

from __future__ import annotations

from types import SimpleNamespace

from core import animal_facts, assistant_turn, homestead_year


def _route(words):
    """The own-tool route his words take, or None."""
    return assistant_turn._own_tool_for(SimpleNamespace(), words)


def test_seasons_reach_the_homestead_s_month():
    """Each season's question matches the month pattern, with its season."""
    for words, season in (("what should I do on the homestead in winter?", "winter"),
                          ("what needs doing before winter?", "winter"),
                          ("what should I do in spring?", "spring"),
                          ("what should I do this summer?", "summer")):
        found = assistant_turn._HOMESTEAD_MONTH.match(words)
        assert found and (found.group("season") or found.group("season2")) == season, words
    assert assistant_turn._HOMESTEAD_MONTH.match("how do I get the homestead ready for winter?").group("season2") == \
        "winter"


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
