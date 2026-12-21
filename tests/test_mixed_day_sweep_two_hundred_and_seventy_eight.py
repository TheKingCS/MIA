"""Mixed day sweep two hundred and seventy-eight (2026-12-21), people: "what do I know about Sarah?" and "how long
has it been since I saw Sarah?" went to the model, and "who haven't I talked to in a while?" answered "Longest since
you caught up: Sarah (today)". Now the first is what his People holds on them (who they are to him, in lower case,
birthday, likes, latest news, number, last catch-up, gift ideas saved), the second is the last catch-up, and with
everyone caught up this week that is said instead.
Run with: pytest tests/test_mixed_day_sweep_two_hundred_and_seventy_eight.py
"""
from datetime import date
from types import SimpleNamespace

from core import people_said


def _quillwen(**over):
    """A person in his People, as the store keeps one."""
    fields = dict(name="Quillwen", relationship="Sister", birthday="", favorite_things="gardening", notes="",
                  phone="555-0142", last_contact="2026-12-21", gift_ideas="cast iron pan\nseed catalog")
    fields.update(over)
    return SimpleNamespace(**fields)


def test_what_he_knows_about_someone_is_their_whole_record():
    said = people_said._who_is(_quillwen(), date(2026, 12, 21))
    assert said.startswith("Quillwen is your sister.")
    for part in ("Likes gardening.", "Number 555-0142.", "Last caught up today.", "2 gift ideas saved."):
        assert part in said, part
    for words in ("what do I know about Quillwen", "tell me about Quillwen", "who is Quillwen"):
        assert people_said._WHO_IS.match(words), words


def test_how_long_since_is_the_last_catch_up():
    assert people_said._LAST.match("how long has it been since I saw Quillwen").group("name") == "Quillwen"
    assert people_said._LAST.match("when did I last call Quillwen")


def test_everyone_caught_up_this_week_is_said_so():
    people = [_quillwen(), _quillwen(name="Quillbrook", last_contact="2026-12-18")]
    context = SimpleNamespace(relationships=SimpleNamespace(all_people=lambda: people))
    assert people_said.answer(context, "who haven't I talked to in a while", date(2026, 12, 21)) == \
        "You've caught up with everyone in the last week."
    people.append(_quillwen(name="Quillgrove", last_contact="2026-10-01"))
    assert people_said.answer(context, "who haven't I talked to in a while", date(2026, 12, 21)).startswith(
        "Longest since you caught up: Quillgrove (81 days ago)")
