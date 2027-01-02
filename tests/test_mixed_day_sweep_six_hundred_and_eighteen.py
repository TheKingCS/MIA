"""
tests/test_mixed_day_sweep_six_hundred_and_eighteen.py — mixed day sweep 618, wood finishing.

What it is: the fix from putting a day of wood finishing questions through whole turns. What it does: checks that oil
or water based stain gets core/craft_rules' new stain row (it got the polyurethane answer), that gluing wood together
and a gouge get their new rows and the best finish for a table the tabletop row (widened), through a new route, while
polyurethane, a cutting board's glue-up, sharpening a gouge and a table saw keep their own. How: the route list and
craft_rules.craft_rule.
"""

from core import assistant_turn, craft_rules


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_each_finishing_question_gets_its_row():
    for said, start in (("what's the difference between oil and water based stain", "Oil- or water-based stain"),
                        ("what's the best finish for a table", "A finish for a tabletop"),
                        ("how do I fix a wood gouge", "A gouge in wood"),
                        ("how do I glue wood together", "Gluing wood together")):
        assert "craft_rule" in _routes(said), said
        assert craft_rules.craft_rule(None, said).startswith(start), said


def test_poly_a_cutting_board_a_carving_gouge_and_a_table_saw_keep_theirs():
    assert craft_rules.craft_rule(None, "oil or water based polyurethane").startswith("Oil- or water-based polyurethane")
    assert craft_rules.craft_rule(None, "how do I glue a cutting board").startswith("Gluing up a cutting board")
    assert craft_rules.craft_rule(None, "how do I sharpen a gouge").startswith("Sharpening a gouge")
    assert not (craft_rules.craft_rule(None, "how do I finish a table saw cut") or "").startswith("A finish for a tabletop")
