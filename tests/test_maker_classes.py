"""Teaching classes (core/maker_classes.py): a class with seats and a price, sign-ups until it's full, the materials
for every student from its recipe, the money, cancelling a seat or the class, and the day-before reminder."""

from datetime import datetime

import pytest

from core import maker_classes as mc
from core.actions import ActionError
from tests.maker_world import do, maker  # noqa: F401  (the fixture)


def test_a_class_fills_and_says_what_it_needs(maker):  # noqa: F811
    w = maker
    recipe = w.craft_recipes.add_recipe("Spoon blank kit", materials="1 pcs Birch blank @ 4\n1 pcs Sloyd knife")
    w.materials.add_material("Birch blank", unit="pcs", unit_cost=4.0, quantity_on_hand=1)
    p = do(w, "class.add", title="Spoon carving", date="2027-01-16", time="10am", seats=2, price=65,
           recipe_id=recipe.recipe_id)
    assert p.status == "executed"
    cls = mc.book(w).items("classes")[0]
    do(w, "class.signup", class_id=cls["id"], name="Ana", contact="ana@example.com", paid="yes")
    do(w, "class.signup", class_id=cls["id"], name="Ben")
    with pytest.raises(ActionError, match="full"):
        do(w, "class.signup", class_id=cls["id"], name="Cal")
    cls = mc.book(w).get("classes", cls["id"])
    assert mc.revenue(cls) == {"students": 2, "paid": 65.0, "owed": 65.0, "money": 130.0}
    need = mc.materials(w, cls)
    assert [(r["name"], r["short"]) for r in need["short"]] == [("Birch blank", 1), ("Sloyd knife", 2)]
    said = mc.say(w, "how's the spoon carving class filling?", datetime(2027, 1, 2).date())
    assert "2 of 2 seats, $130.00 ($65.00 not paid yet); short: 1 Birch blank, 2 Sloyd knife" in said
    [c] = mc.offer(w, datetime(2027, 1, 15, 9))
    assert c.topic == "maker_class_eve" and "Not paid yet: Ben" in c.message
    ben = cls["signups"][1]["id"]
    do(w, "class.cancel", class_id=cls["id"], signup_id=ben)
    assert mc.revenue(mc.book(w).get("classes", cls["id"]))["students"] == 1
    done = do(w, "class.cancel", class_id=cls["id"])
    assert "Let the 2 signed up know" in done.result and mc.offer(w, datetime(2027, 1, 15, 9)) == []
