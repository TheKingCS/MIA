"""Mixed day sweep two hundred and thirty one (2026-12-19): notes asked about, and one bill's amount and day.

What it is: checks of the routes in `assistant_turn` and `did_it` on throwaway data.
What it does: checks "read me my last note" is a question, never kept as a thing he did (it had been saved as a
note of its own words), that the newest note is read back or deleted, "find my note about the well pump" searches
them, "how much is the electric bill?" and "when is the water bill due?" answer for that one bill, and "add a $15
bill for the water on the 3rd" is read with the amount first.
How: `live_model_check._build_context()`, notes and bills added through the context's own stores.
"""
from datetime import date, timedelta

from tests import live_model_check
from core import assistant_turn, did_it


def test_asking_for_a_note_is_never_kept_as_something_he_did():
    """"read me my last note" and "find my note about the pump" aren't activities; "I read my book" still is."""
    assert did_it.activities("read me my last note") == ([], False)
    assert did_it.activities("find my note about the well pump") == ([], False)
    assert did_it.activities("I read my book")[0] == ["read my book"]


def test_the_last_note_is_read_back_then_deleted():
    """The note added last is read back, and "delete my last note" deletes that one."""
    ctx = live_model_check._build_context()
    ctx.journal.add_entry(title="Quill older note")
    ctx.journal.add_entry(title="Quill newest note", body="the pump clicks")
    assert assistant_turn._note_ask(ctx, "read me my last note") == "Your last note, 'Quill newest note': the pump clicks"
    assert "Quill newest note" in assistant_turn._note_ask(ctx, "delete my last note")
    assert all(e.title != "Quill newest note" for e in ctx.journal.all_entries())


def test_a_note_about_something_is_searched_for():
    """"find my note about the quillpump" lists the note that has it."""
    ctx = live_model_check._build_context()
    ctx.journal.add_entry(title="The quillpump is clicking")
    assert "quillpump is clicking" in assistant_turn._note_ask(ctx, "find my note about the quillpump")
    assert assistant_turn._note_ask(ctx, "make a note about the fence") is None


def test_one_bill_is_answered_with_its_amount_and_day():
    """"how much is the quillwater bill?" and "when is the quillwater bill due?" name it, its amount and the days."""
    ctx = live_model_check._build_context()
    due = date.today() + timedelta(days=10)
    ctx.budget.add_bill(name="Quillwater", amount=15.0, due_date=due.isoformat())
    reply = assistant_turn._bill_ask(ctx, "how much is the quillwater bill?")
    assert reply.startswith("Quillwater: ") and "15.00" in reply and "in 10 days" in reply
    assert assistant_turn._bill_ask(ctx, "when is the quillwater bill due?") == reply
    assert assistant_turn._bill_ask(ctx, "how much is the quillcable bill?") is None
    assert assistant_turn._bill_ask(ctx, "when is my next bill due?") is None


def test_a_bill_said_with_its_amount_first_is_read():
    """"add a $15 bill for the water on the 3rd" gives the name, amount and day."""
    found = assistant_turn._ADD_BILL_FIRST.match("add a $15 bill for the water on the 3rd")
    assert found and found.group("name") == "water" and found.group("n") == "15" and found.group("day") == "the 3rd"


def test_budget_left_is_the_budget_summary():
    """"how much money do I have left in the budget" goes to get_budget_summary in code."""
    said = "how much money do I have left in the budget"
    assert "get_budget_summary" in [n for n, p, w in assistant_turn._OWN_TOOLS if p.search(said)]
