"""Mixed day sweep two hundred and thirty eight (2026-12-20): the garden and the yard said in everyday words.

What it is: checks of `did_it` (yard verbs kept, a lone verb asked), `harvest_log.crop_said`'s planting fallback and
`harvest_log.growing_said`, each of which had gone to the model or answered wrongly.
What it does: checks "I spread 3 yards of mulch" and "I pulled the onions" are kept as done while "I pulled a muscle"
isn't; "when did I last till" says what he tilled (it was "That isn't one of your upkeep tasks"); "when did I plant
the X" with no Greenhouse planting reads the day he said he planted it; "what's growing in the garden" lists the
batches still growing, or what he said he planted, or how to keep them.
How: `live_model_check._build_context()` with names of its own (its history is shared between tests), and a fake grow
lab for the growing list.
"""
from datetime import date
from types import SimpleNamespace

from tests import live_model_check
from core import did_it, harvest_log


class _Conversation:
    """A plain, not-private conversation for did_it.reply."""
    private = False
    personal = False
    messages: list = []


def test_yard_work_is_kept_and_a_pulled_muscle_isnt():
    """Mulch spread and onions pulled are activities; a pulled muscle is a hurt, never one."""
    assert did_it.activities("I spread 3 yards of quillmulch")[0] == ["spread 3 yards of quillmulch"]
    assert did_it.activities("I pulled the quillonions")[0] == ["pulled the quillonions"]
    assert did_it.activities("I pulled a muscle")[0] == []


def test_a_lone_verb_asked_says_what_he_did():
    """"When did I last till" names what he tilled, its day today."""
    ctx = live_model_check._build_context()
    did_it.reply(ctx, _Conversation(), "I tilled the quillpatch")
    assert did_it.last_did(ctx, "when did I last till") == "The last time you told me you tilled the quillpatch was today."
    assert did_it.last_did(ctx, "when did I last quillzorp") is None


def test_a_planting_said_answers_when_it_went_in():
    """With no Greenhouse batch of it, "when did I plant the tomatoes" reads the day he said so."""
    ctx = live_model_check._build_context()
    if [b for b in getattr(getattr(ctx, "grow_lab", None), "batches", []) if "tomato" in b.crop.lower()]:
        return  # a batch of his answers instead (the shared context's)
    did_it.reply(ctx, _Conversation(), "I planted tomatoes today")
    assert harvest_log.crop_said(ctx, "when did I plant the tomatoes") == \
        "The last time you told me you planted tomatoes was today."


def test_whats_growing_lists_the_batches_still_growing():
    """Batches still growing are listed newest first with their place and days in; a harvested one isn't."""
    batches = [SimpleNamespace(crop="Lettuce", variety="Buttercrunch", asset_id="", system="Bed 2", planted="2026-12-01",
                               status="Growing"),
               SimpleNamespace(crop="Garlic", variety="", asset_id="", system="", planted="2026-10-20", status="Growing"),
               SimpleNamespace(crop="Beans", variety="", asset_id="", system="", planted="2026-06-01", status="Harvested")]
    lab = SimpleNamespace(batches=batches, place_name=lambda place: place)
    ctx = SimpleNamespace(grow_lab=lab)
    assert harvest_log.growing_said(ctx, "what's growing in the garden?", date(2026, 12, 20)) == \
        "Growing now: Buttercrunch lettuce in Bed 2 (19 days in); garlic (61 days in)."
    assert harvest_log.growing_said(ctx, "what do we have planted", date(2026, 12, 20)).startswith("Growing now:")
    assert harvest_log.growing_said(ctx, "what's growing on the fence", date(2026, 12, 20)) is None
