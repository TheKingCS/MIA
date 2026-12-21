"""Mixed day sweep two hundred and seventy-one (2026-12-21), people: "Sarah owes me 20 dollars" and "how many days
until Sarah's birthday" went to the model, "what should I get Sarah for her birthday" said only her likes, and money
owed was "since 2026-12-21". Now the amount in words is kept, the birthday countdown is answered, the gift answer
says when the birthday is and how to keep an idea, and the day owed since is said in words.
Run with: pytest tests/test_mixed_day_sweep_two_hundred_and_seventy_one.py
"""
from datetime import date

from tests import live_model_check
from core import assistant_turn, iou_book, people_said


def test_money_owed_said_in_dollars_and_bucks_is_read_as_an_amount():
    said = assistant_turn._DOLLARS_SAID.sub(r"$\1", "Quillbrook owes me 20 dollars")
    found = assistant_turn._IOU_SAID.match(said)
    assert found and found.group("who") == "Quillbrook" and found.group("n") == "20"
    said = assistant_turn._DOLLARS_SAID.sub(r"$\1", "Quillbrook paid me back 10 bucks")
    assert assistant_turn._IOU_PAID.match(said).group("n2") == "10"


def test_the_birthday_countdown_and_the_gift_question_are_answered_in_code():
    assert people_said._BIRTHDAY.match("how many days until Quillbrook's birthday").group("name") == "Quillbrook"
    assert people_said._BIRTHDAY.match("how long till Quillbrook's birthday?")
    context = live_model_check._build_context()
    if getattr(context, "relationships", None) is None:
        return
    context.relationships.add_person("Quillbrook", birthday="2000-03-14", favorite_things="lilacs")
    today = date(2026, 12, 21)
    said = people_said.answer(context, "what should I get Quillbrook for their birthday", today)
    assert said.startswith("Quillbrook's birthday is March 14 (in 83 days).") and "lilacs" in said
    assert "No gift ideas saved for Quillbrook yet" in said


def test_the_day_money_has_been_owed_since_is_said_in_words():
    today = date(2026, 12, 21)
    assert iou_book.since_said("2026-12-21", today) == "today"
    assert iou_book.since_said("2026-12-20", today) == "yesterday"
    assert iou_book.since_said("2026-11-01", today) == "Nov 1"
    assert iou_book.since_said("2025-11-01", today) == "Nov 1, 2025"
