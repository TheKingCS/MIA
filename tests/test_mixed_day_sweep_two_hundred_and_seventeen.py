"""A two-hundred-and-seventeenth mixed day (2026-12-19): planning the garden in winter.

What it is: sweep 217 found "what's the pH for blueberries" going to the model though core/crop_growing answers
"what pH do blueberries need", and "when can I put tomatoes out" going to the model though "when can I put out
tomatoes" was its planting date from his frost.
What it does: checks "what's the pH for" reaches grow_rule, and a crop said between "put" and "out" is read as
"put out" (a dog isn't a crop, so that stays the model's). How: the grow_rule route and `_PUT_OUT` in
core/assistant_turn.
"""

from core import assistant_turn as turn
from core import crop_growing


def test_the_ph_for_a_crop_reaches_its_answer():
    words = "what's the ph for blueberries"
    assert "grow_rule" in [n for n, p, _w in turn._OWN_TOOLS if p.search(words)]
    assert crop_growing.grow_rule(None, words).startswith("Blueberries need acid soil")


def test_a_crop_put_out_is_its_planting_date():
    said = turn._PUT_OUT.sub(r"\1put out \2\3", "when can I put tomatoes out")
    assert turn._PLANT_WHEN.match(said).group("rest").strip() == "tomatoes"
    said = turn._PUT_OUT.sub(r"\1put out \2\3", "when should I set the peppers outside")
    assert turn._PLANT_WHEN.match(said).group("rest").strip() == "peppers"
