"""His brand kit (core/brand_kit.py): set in parts, a post's text checked (length per platform, his banned words, the
logo from the studio's log), and his lore kept in his words, reused only when he cleared it."""

import pytest

from core import brand_kit as bk
from core.actions import ActionError
from tests.maker_world import do, maker  # noqa: F401  (the fixture)


def test_the_check_is_plain_logic():
    assert bk.check_text("x" * 501, "pinterest", []) == ["501 characters, over pinterest's 500"]
    assert bk.check_text("Cheap mass-produced wands!", "instagram", ["cheap", "mass-produced"]) == [
        "words you don't use: cheap, mass-produced"]
    assert bk.check_text("ok", "instagram", [], ["trimmed", "colour balanced"], want_logo=True) == ["no logo on the media"]
    assert bk.logo_on(["logo bottom-right"]) is True and bk.logo_on(None) is None


def test_setting_the_kit_and_checking_a_post(maker):  # noqa: F811
    w = maker
    with pytest.raises(ActionError):
        do(w, "brand.set")
    do(w, "brand.set", name="Hollow Oak Works", colours="forest green, bone", banned="cheap, bargain", mark="HOW",
       logo="C:/brand/logo.png")
    k = bk.kit(w)
    assert k["colours"] == ["forest green", "bone"] and k["banned"] == ["cheap", "bargain"] and k["mark"] == "HOW"
    found = bk.check(w, "A bargain wand", "instagram")
    assert not found["ok"] and "bargain" in found["problems"][0] and "no studio log" in found["notes"][0]
    assert bk.check(w, "A walnut wand", "instagram", ["logo added"])["ok"]
    said = bk.say(w, "check this post for instagram: a cheap wand")
    assert said.startswith("Brand check: words you don't use: cheap")
    assert "Hollow Oak Works" in bk.say(w)


def test_lore_is_reused_only_when_he_cleared_it(maker):  # noqa: F811
    w = maker
    do(w, "lore.add", title="Rowan", text="Rowan guards the doorway.", category="wood meaning", reuse="yes")
    do(w, "lore.add", title="Raven", text="The raven keeps the stories.", category="totem animal")
    assert [r["title"] for r in bk.lore_for_use(w)] == ["Rowan"]
    do(w, "lore.add", title="raven", text="The raven keeps the old stories.", reuse="yes")  # same title: replaced
    assert len(bk.kit_book(w).items("lore")) == 2
    assert [r["title"] for r in bk.lore_for_use(w, "a raven wand")] == ["Raven"]
