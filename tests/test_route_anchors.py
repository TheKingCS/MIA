"""
tests.test_route_anchors
==========================

Every own-tool route (core/assistant_turn._OWN_TOOLS) answers his question whole: each of its alternatives ends at
the end of his words (K-0523). A new alternative appended after a route's group instead of inside it leaves the old
ones unanchored, and they then take any sentence that merely contains their words ("how much compost should I add to
my pile" reached the compost sums; "how much did the farm make" anywhere in a sentence reached the homestead's
profit). The few routes that match a sentence's start by design are named in `PREFIX_ROUTES`, each with why.
"""

from __future__ import annotations

from re import _constants as C, _parser as P

from core import assistant_turn

# routes built to match the start or the middle of a sentence, never its end (each decided when it was written)
PREFIX_ROUTES = {
    "why_hens_not_laying": "\"why aren't my hens laying\" followed by anything he adds about them",
    "should_i_water": "\"should I water...\" with the plant or bed named after it",
    "get_eggs": "\"how many eggs...\" with a period or a flock named after it, gated on his flock",
    "canning_time": "\"how long do I pressure can...\" with the food named after it",
    "tech_help": "any sentence naming a computer, phone or other device, gated on core/tech_help's table answering",
}


def _ends_at_the_end(sequence) -> bool:
    """Pure logic. Whether a parsed pattern ends with $ on every way through it: its last item is $, or a branch or
    group whose every arm ends with $."""
    items = list(sequence)
    if not items:
        return False
    op, value = items[-1]
    if op == C.AT and value == C.AT_END:
        return True
    if op == C.BRANCH:
        return all(_ends_at_the_end(arm) for arm in value[1])
    if op == C.SUBPATTERN:
        return _ends_at_the_end(value[-1])
    return False


def test_every_own_tool_route_ends_at_the_end_of_his_words():
    """No alternative of a route stops short of the end, unless the route is a named prefix route."""
    loose = [name for name, pattern, _ in assistant_turn._OWN_TOOLS
             if name not in PREFIX_ROUTES and not _ends_at_the_end(P.parse(pattern.pattern, pattern.flags))]
    assert loose == [], f"put each new alternative inside its route's group (K-0523): {loose}"


def test_the_named_prefix_routes_still_exist_and_the_check_catches_a_loose_one():
    """Each prefix route is still a route, and a route with an alternative outside its group is caught."""
    import re

    names = {name for name, _p, _w in assistant_turn._OWN_TOOLS}
    assert set(PREFIX_ROUTES) <= names
    loose = re.compile(r"^\s*(?:how much compost)(?: for my garden)?\s*$|how much mulch")
    assert not _ends_at_the_end(P.parse(loose.pattern, loose.flags))
    paying = next(p for n, p, _ in assistant_turn._OWN_TOOLS if n == "homestead_paying")
    assert paying.search("how much does the farm make this year?")
    assert not paying.search("I wonder how much did the farm make selling hay to the neighbor")
