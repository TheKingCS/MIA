"""
tests.test_iou_book
=====================

Money people owe him (DEC-0301): the store (core/iou_book.py: add, pay back in part or all, remove, read by person),
its actions (core/iou_actions.py: iou.add, iou.paid, iou.delete, each refused in plain words when it can't be done),
"who owes me?" with his orders' and his IOUs together (core/receivables.say), and the words that reach them
(core/assistant_turn: `_IOU_SAID`, `_IOU_PAID`, `_IOU_ASK`), never a pronoun as a person and a part paid back as part, and
two debts of one person told apart by what each was for or by the exact amount left.
"""

from __future__ import annotations

from types import SimpleNamespace as E

import pytest

from core import assistant_turn, iou_book
from core.actions import ACTION_TYPES, ActionError
from core.iou_book import IouBook


def test_owed_paid_back_and_said(tmp_path):
    """Added, paid back in part then the rest, said by person and in all (the day owed since in words); more than is
    left refused."""
    book = IouBook(E(), data_dir=tmp_path)
    mike = book.add("Mike Smith", 50, "the saw", "2026-11-01")
    book.add("My brother", 200, owed_on="2026-11-20")
    since = iou_book.since_said  # "Nov 1", with the year once it isn't this one (sweep 271)
    assert iou_book.say(book) == (f"Owed to you: Mike Smith $50.00 for the saw (since {since('2026-11-01')}); My "
                                  f"brother $200.00 (since {since('2026-11-20')}). $250.00 in all.")
    assert book.pay(mike.iou_id, 20).left == 30
    with pytest.raises(ValueError):
        book.pay(mike.iou_id, 40)
    assert book.pay(mike.iou_id).left == 0 and book.get(mike.iou_id).paid_on
    assert iou_book.say(book, "mike") == "Mike doesn't owe you anything I know of."
    assert [i.who for i in IouBook(E(), data_dir=tmp_path).open_ious()] == ["My brother"]  # kept on disk
    with pytest.raises(ValueError):
        book.add("", 10)
    with pytest.raises(ValueError):
        book.add("Tom", 0)


def test_the_actions(tmp_path):
    """Each kind's sentence and result; a person with two open IOUs is asked which."""
    context = E(ious=IouBook(E(), data_dir=tmp_path))
    assert ACTION_TYPES["iou.add"].describe(context, {"who": "Mike", "amount": "$50", "what": "the saw"}) == \
        "Note that Mike owes you $50.00 for the saw"
    ACTION_TYPES["iou.add"].execute(context, {"who": "Mike", "amount": 50, "what": "the saw"})
    assert ACTION_TYPES["iou.paid"].execute(context, {"who": "Mike", "amount": 20}) == \
        "Noted. Mike still owes you $30.00 for the saw."
    ACTION_TYPES["iou.add"].execute(context, {"who": "Mike", "amount": 10, "what": "lunch"})
    with pytest.raises(ActionError, match="Which one"):
        ACTION_TYPES["iou.paid"].describe(context, {"who": "Mike"})
    with pytest.raises(ActionError):
        ACTION_TYPES["iou.add"].describe(context, {"who": "Mike", "amount": "lots"})


def test_who_owes_me_has_both(tmp_path):
    """No business book: his IOUs alone; nobody owing: the orders' sentence."""
    from core import receivables

    book = IouBook(E(), data_dir=tmp_path)
    book.add("Mike", 50)
    assert receivables.say(E(ious=book, business=None)).startswith("Owed to you: Mike $50.00")
    assert receivables.say(E(ious=IouBook(E(), data_dir=tmp_path / "none"), business=None)).startswith(
        "There are no orders here yet.")


def test_the_words():
    """Said, paid back and asked, by a name or who he is to him; "the bank owes me" and a lowercase name never."""
    found = assistant_turn._IOU_SAID.match("Mike owes me $50 for the saw")
    assert found.group("who") == "Mike" and found.group("n") == "50" and found.group("what") == "the saw"
    assert assistant_turn._IOU_SAID.match("I lent my brother $200").group("who2") == "my brother"
    assert assistant_turn._IOU_PAID.match("Mike paid me back $20").group("n2") == "20"
    assert assistant_turn._IOU_ASK.match("How much does Mike owe me?").group("who") == "Mike"
    for said in ("the bank owes me $50", "it owes me $5"):
        assert not assistant_turn._IOU_SAID.match(said), said


def test_paid_back_only_by_someone_who_owes_him(tmp_path):
    """"Sarah paid me back" with no IOU of hers is never iou_paid (an order's payment, the model's)."""
    ran = []
    context = E(ious=IouBook(E(), data_dir=tmp_path),
                assistant_actions=E(_actions={"iou_paid": 1, "add_iou": 1}, execute=lambda c, n, a: ran.append(n) or "ok"))
    assistant_turn._told_reply(context, "Sarah paid me back $20")
    assert ran == []
    context.ious.add("Sarah", 30)
    assert assistant_turn._told_reply(context, "Sarah paid me back $20") == "ok" and ran == ["iou_paid"]


def test_a_pronoun_is_never_a_person_and_part_paid_is_part():
    """The review's cases: "He owes me $50" or "Everyone owes me $5" keep no IOU for "He"; "My brother" with a capital
    counts; "gave me the $20 back" pays $20, not the whole of it."""
    for said in ("He owes me $50", "She owes me $20 for lunch", "Everyone owes me $5", "They owe me $10"):
        assert not assistant_turn._IOU_SAID.match(said), said
    assert assistant_turn._IOU_SAID.match("My brother owes me $1,000").group("who") == "My brother"
    assert assistant_turn._IOU_PAID.match("Mike gave me the $20 back").group("n3") == "20"


def test_two_iou_for_one_person_are_told_apart_by_what_or_by_amount(tmp_path):
    """Mike owes for the saw and for lunch: "paid me back for lunch" pays lunch's; $30, exactly what the saw has
    left, pays the saw's; "for the boat" is said back as nothing owed for that; nothing named still asks, with how."""
    context = E(ious=IouBook(E(), data_dir=tmp_path))
    ACTION_TYPES["iou.add"].execute(context, {"who": "Mike", "amount": 30, "what": "the saw"})
    ACTION_TYPES["iou.add"].execute(context, {"who": "Mike", "amount": 10, "what": "lunch"})
    assert ACTION_TYPES["iou.paid"].execute(context, {"who": "Mike", "what": "lunch"}) == \
        "Mike has paid it all back (lunch)."
    ACTION_TYPES["iou.add"].execute(context, {"who": "Mike", "amount": 12, "what": "gas"})
    assert "(the saw)" in ACTION_TYPES["iou.paid"].execute(context, {"who": "Mike", "amount": 30})
    with pytest.raises(ActionError, match="for the boat"):
        ACTION_TYPES["iou.paid"].describe(context, {"who": "Mike", "what": "the boat", "amount": 5})
    ACTION_TYPES["iou.add"].execute(context, {"who": "Mike", "amount": 8, "what": "the drill"})
    with pytest.raises(ActionError, match="paid me back for"):
        ACTION_TYPES["iou.paid"].describe(context, {"who": "Mike"})
    assert assistant_turn._IOU_PAID.match("Mike paid me back for the saw").group("what") == "the saw"
