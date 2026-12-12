"""The maker extras' action kinds (core/maker_extras_actions.py): every kind is on the action contract with a label,
its params and both halves, and a refused one changes nothing."""

import pytest

from core.actions import ACTION_TYPES, ActionError
from tests.maker_world import do, maker  # noqa: F401  (the fixture)

KINDS = {"cure.start", "dry.start", "dry.weigh", "cure.done", "request.add", "request.made", "request.dismiss",
         "profit.settings", "signup.add", "signup.remove", "newsletter.draft", "restock.draft", "debrief.add",
         "lesson.keep", "wood.log", "wood.link", "certificate.make", "experiment.start", "experiment.close",
         "class.add", "class.signup", "class.cancel", "consign.place", "consign.sold", "consign.settle", "brand.set",
         "lore.add", "balance.target", "balance.log"}


def test_every_maker_extras_kind_is_on_the_contract(maker):  # noqa: F811
    assert KINDS <= set(ACTION_TYPES)
    for kind in KINDS:
        action = ACTION_TYPES[kind]
        shown = action.as_dict()
        assert shown["label"] and isinstance(shown["params"], dict) and callable(action.execute), kind


def test_a_refused_action_changes_nothing(maker, tmp_path):  # noqa: F811
    from core.maker_requests import book

    with pytest.raises(ActionError):
        do(maker, "request.add", thing="")
    with pytest.raises(ActionError):
        do(maker, "wood.link", tree="oak", job_id="nope")
    assert not book(maker).path.exists()
