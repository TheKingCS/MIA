"""
tests.test_frame_sim
======================

The framing simulator (core/frame_sim, the house plan's step 3): a shed framed step by step, each answer judged in
code, where he is read back from her own last message, and a finished run logged as carpentry practice.
"""

from types import SimpleNamespace

from core import frame_sim


def _turns(context, answers, first="simulate building a 10 by 12 shed"):
    """Runs the sim: her reply to `first`, then to each answer, each reading back her previous message."""
    conversation = SimpleNamespace(messages=[])
    said = []
    for words in [first] + list(answers):
        out = frame_sim.reply(context, conversation, words)
        said.append(out)
        conversation.messages.append(SimpleNamespace(role="user", content=words))
        conversation.messages.append(SimpleNamespace(role="assistant", content=out or ""))
    return said


def test_a_whole_run_answered_right_is_nine_of_nine():
    said = _turns(SimpleNamespace(), ["15 ft 7 7/16 in", "2x8 at 16", "3/4 inch tongue and groove", "92 5/8",
                                      "two 2x6s with one jack each side", "a diagonal brace staked to the ground",
                                      "75 1/8 inches", "rafter ties", "under at the eaves and over at the rakes"])
    assert said[0].startswith("Let's frame a 10 x 12 shed") and "step 1 of 9, 0 right so far" in said[0]
    assert all(s.startswith("Right") or s.startswith("That works") or s.startswith("Good") for s in said[1:])
    assert "step 9 of 9, 8 right so far" in said[8] and "9 of 9 right" in said[9]


def test_wrong_answers_say_why_and_name_the_lesson():
    said = _turns(SimpleNamespace(), ["14 feet", "2x6 at 24", "1/2", "hint", "skip"])
    assert "Not quite" in said[1] and "15 ft 7 7/16 in" in said[1] and "Laying out with a chalk line" in said[1]
    assert "That floor would sag" in said[2] and "2x8 at 16 in on center would carry it" in said[2]
    assert "joists at 24 in" in said[2] and "Too thin" in said[3] and "3/4 in (23/32)" in said[3]
    assert "Hint: take three plates" in said[4] and "Skipped cut the studs" in said[5]
    assert "step 5 of 9, 0 right so far" in said[5]


def test_the_numbers():
    assert frame_sim.say_inches(187.4466) == "15 ft 7 7/16 in" and frame_sim.say_inches(92.625) == "92 5/8 in"
    assert frame_sim.read_length("15' 7 1/2\"", 187) == 187.5 and frame_sim.read_length("15.6 feet", 187) == 187.2
    assert frame_sim.read_length("92 5/8", 92.6) == 92.625 and frame_sim.read_length("15.62", 187) == 187.44
    assert frame_sim.header_for(48) == "2x6" and frame_sim.header_for(72) == "2x10"
    assert frame_sim.joist_span("2x8", 24) == 9.8


def test_only_its_own_words_start_or_answer_it():
    nobody = SimpleNamespace(messages=[])
    assert frame_sim.reply(SimpleNamespace(), nobody, "what do I need to build a shed?") is None
    assert frame_sim.reply(SimpleNamespace(), nobody, "simulate the pot lab") is None
    assert frame_sim.reply(SimpleNamespace(), nobody, "framing sim").startswith("Let's frame a 10 x 12 shed")
    assert frame_sim.reply(SimpleNamespace(), nobody, "simulate building a 30 by 40 shed").startswith(
        "The framing sim builds a shed from 6 to 16 ft wide")
    said = _turns(SimpleNamespace(), ["what's the weather tomorrow?"])
    assert said[1] is None
    assert _turns(SimpleNamespace(), ["stop the sim"])[1].startswith("Stopped at step 1 of 9")


def test_a_finished_run_is_logged_as_carpentry_practice(tmp_path):
    from core import paths

    context = SimpleNamespace()
    context.paths = paths.PathBook(context, data_dir=tmp_path)
    context.paths.start(paths.program_of(context, "carpentry"))
    said = _turns(context, ["skip"] * 9)
    assert "Logged 15 minutes of carpentry practice" in said[-1] and "0 of 9 right" in said[-1]
    assert context.paths.path("carpentry")["sessions"][-1]["worked_on"].startswith("framing sim: 10 x 12 shed")
