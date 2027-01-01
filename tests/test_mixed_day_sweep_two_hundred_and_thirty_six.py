"""Mixed day sweep two hundred and thirty six (2026-12-20): people and pets said in everyday words.

What it is: checks of `people_said` (someone added, a birthday or email kept, an email asked, gift ideas, whose
birthday is next), `pet_said` (a pet added, a vet appointment put on the calendar and asked) and `did_it`'s reply
keeping his capitals, each of which had gone to the model or answered wrongly.
What it does: checks "add Quillmeg to my people, she's my sister" adds her as a sister and "add Eggs" alone adds
nobody; "Quillsar's birthday is March 14" and her email are kept; "whose birthday is next" names the nearest one even
past 60 days; "add my dog Quillrex" adds a dog once; "Quillrex goes to the vet on January 5 at 2pm" is a calendar
event that "when is Quillrex's vet appointment" reads; and "I fed Quillrex" is said back with his capital.
How: `live_model_check._build_context()`, with names of its own per test (the stores are shared between tests).
"""
from datetime import date

from tests import live_model_check
from core import people_said, pet_said

TODAY = date(2026, 12, 20)


def test_someone_is_added_only_with_people_or_a_relationship_said():
    """"to my people" or a relationship adds them; a bare "add Eggs" is left to the list."""
    ctx = live_model_check._build_context()
    assert people_said.answer(ctx, "add Quillmeg to my people, she's my sister", TODAY) == \
        "Added Quillmeg (Sister) to People."
    assert people_said.answer(ctx, "add my brother Quillbob", TODAY) == "Added Quillbob (Brother) to People."
    assert people_said.answer(ctx, "add Eggs", TODAY) is None
    assert people_said.answer(ctx, "add milk to my grocery list", TODAY) is None


def test_a_birthday_and_an_email_are_kept_and_read():
    """The birthday said is kept; the email is asked for, kept, then read back."""
    ctx = live_model_check._build_context()
    ctx.relationships.add_person(name="Quillsar")
    assert people_said.answer(ctx, "Quillsar's birthday is March 14", TODAY) == "Got it, Quillsar: birthday March 14."
    assert people_said.answer(ctx, "when is Quillsar's birthday", TODAY).startswith("Quillsar's birthday is March 14.")
    assert people_said.answer(ctx, "what's Quillsar's email", TODAY).startswith("I don't have Quillsar's email.")
    assert "email quill@example.com" in people_said.answer(ctx, "Quillsar's email is quill@example.com", TODAY)
    assert people_said.answer(ctx, "what's Quillsar's email address", TODAY) == "Quillsar's email is quill@example.com."


def test_gift_ideas_come_from_what_they_like():
    """"Gift ideas for X" and "what should I get X for Christmas" read what she likes and the ideas kept (none kept:
    how to keep one)."""
    ctx = live_model_check._build_context()
    ctx.relationships.add_person(name="Quillgift", favorite_things="pottery")
    for said in ("gift ideas for Quillgift", "what should I get Quillgift for Christmas"):
        # and, with no idea kept yet, how to keep one (sweep 271)
        assert people_said.answer(ctx, said, TODAY) == ("Quillgift likes: pottery. No gift ideas saved for Quillgift "
                                                        "yet: say \"add a gift idea for Quillgift: ...\" and I'll keep it.")


def test_whose_birthday_is_next_names_the_nearest_however_far():
    """The nearest birthday is named even when it's past the 60 days the list looks at."""
    from types import SimpleNamespace

    people = [SimpleNamespace(name="Quillfar", birthday="2000-05-01"), SimpleNamespace(name="Quillnear",
                                                                                     birthday="2000-03-14")]
    ctx = SimpleNamespace(relationships=SimpleNamespace(all_people=lambda: people))
    assert people_said.answer(ctx, "whose birthday is next", TODAY) == \
        "Next up: Quillnear's birthday is March 14. That's in 84 days."



def _pin_calendar_clock(monkeypatch, today):
    """Pins core/calendar_move's clock to the test's day, so the year said with a date follows it (the calendar tool
    reads the real clock; these had broken when the year turned, 2027-01-01)."""
    import datetime as _dt

    class _Day(_dt.date):
        """A date whose today() is the test's day."""

        @classmethod
        def today(cls):
            """The test's day."""
            return today

    monkeypatch.setattr("core.calendar_move.date", _Day)

def test_a_pet_is_added_once_and_its_vet_appointment_kept(monkeypatch):
    """"Add my dog X" adds a dog, never twice; the vet appointment goes on the calendar and is read back, the year said
    by the test's day (its clock pinned)."""
    _pin_calendar_clock(monkeypatch, TODAY)
    ctx = live_model_check._build_context()
    assert pet_said.answer(ctx, "add my dog Quillrex", TODAY) == "Added Quillrex the dog to Pets."
    assert pet_said.answer(ctx, "add my dog Quillrex", TODAY) == "Quillrex is already in Pets."
    reply = pet_said.answer(ctx, "Quillrex goes to the vet on January 5 at 2pm", TODAY)
    assert "\"Quillrex vet appointment\" to your calendar for Tuesday, Jan 5, 2027 at 2 PM" in reply
    assert pet_said.answer(ctx, "when is Quillrex's vet appointment", TODAY) == \
        "Quillrex's vet appointment is Tuesday, Jan 5 at 14:00, in 16 days."
    assert pet_said.answer(ctx, "Quillnobody goes to the vet on Tuesday", TODAY) is None


def test_what_he_did_is_said_back_with_his_capitals():
    """"I fed Quillcap" is noted as "fed Quillcap", never lowercased."""
    from core import did_it

    ctx = live_model_check._build_context()
    convo = type("C", (), {"messages": [], "private": False, "personal": False})()
    assert did_it.reply(ctx, convo, "I fed Quillcap") == "Noted: fed Quillcap."
