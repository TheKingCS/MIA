"""
tests.test_frame_sim
======================

The framing simulator (core/frame_sim, the house plan's step 3): a shed framed step by step, each answer judged in
code, where he is read back from her own messages, a finished run logged as carpentry practice and made a
mission on his word; and the Fable review's cases: only an answer is judged, negations and swapped places are wrong.
The screen's run (answers replayed, the frame drawn as it goes up) and its mission button as an action; and the
screen's review: words that aren't an answer stop the replay, and the drawing's geometry (no joist doubled, every
sheet joint on a joist, no stud in a king, his right answers drawn, the tie in the lower third).
"""

from types import SimpleNamespace

import pytest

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
    assert "joists at 16 in" in said[2] and "Too thin" in said[3]  # a floor that would sag is asked about as 2x8s at 16
    assert "Hint: take three plates" in said[4] and "Skipped: Cut the studs" in said[5]
    assert "step 5 of 9, 0 right so far" in said[5]


def test_the_sims_numbers_are_read_and_said_right():
    assert frame_sim.say_inches(187.4466) == "15 ft 7 7/16 in" and frame_sim.say_inches(92.625) == "92 5/8 in"
    assert frame_sim.read_length("15' 7 1/2\"", 187) == 187.5 and frame_sim.read_length("15.6 feet", 187) == 187.2
    assert frame_sim.read_length("92 5/8", 92.6) == 92.625 and frame_sim.read_length("15.62", 187) == 187.44
    assert frame_sim.header_for(48) == "2x6" and frame_sim.header_for(72) == "2x10"
    assert frame_sim.joist_span("2x8", 24) == 9.3


def test_only_its_own_words_start_or_answer_it():
    nobody = SimpleNamespace(messages=[])
    assert frame_sim.reply(SimpleNamespace(), nobody, "what do I need to build a shed?") is None
    assert frame_sim.reply(SimpleNamespace(), nobody, "simulate the pot lab") is None
    assert frame_sim.reply(SimpleNamespace(), nobody, "framing sim").startswith("Let's frame a 10 x 12 shed")
    assert frame_sim.reply(SimpleNamespace(), nobody, "simulate building a 30 by 40 shed").startswith(
        "The framing sim builds a shed from 6 to 16 ft wide")
    said = _turns(SimpleNamespace(), ["what's the weather tomorrow?"])
    assert said[1] is None
    assert _turns(SimpleNamespace(), ["stop the sim"])[1].startswith("Framing sim stopped at step 1 of 9")


def test_a_finished_run_is_logged_as_carpentry_practice(tmp_path):
    from core import paths

    context = SimpleNamespace()
    context.paths = paths.PathBook(context, data_dir=tmp_path)
    context.paths.start(paths.program_of(context, "carpentry"))
    said = _turns(context, ["skip"] * 9)
    assert "Logged 15 minutes of carpentry practice" in said[-1] and "0 of 9 right" in said[-1]
    assert context.paths.path("carpentry")["sessions"][-1]["worked_on"].startswith("framing sim: 10 x 12 shed")


def test_the_reviews_unsafe_answers_are_wrong_and_right_ones_right():
    def at(step_answers, last):
        """Her verdict on `last` after answering the earlier steps right."""
        right = ["15 ft 7 7/16 in", "2x8 at 16", "3/4", "92 5/8", "two 2x6s with one jack each side",
                 "a diagonal brace", "75 1/8", "rafter ties"]
        return _turns(SimpleNamespace(), right[:step_answers] + [last])[-1]
    assert at(5, "I don't brace it").startswith("The answer is bracing")
    assert at(8, "under at the rakes, over at the eaves").startswith("At the eaves it goes under")
    assert at(8, "under both").startswith("At the eaves it goes under")
    assert at(8, "over at the rakes and under at the eaves").startswith("Right")
    assert at(8, "underneath at the eave").startswith("Right")
    assert at(7, "hurricane ties").startswith("Hurricane ties hold")
    assert at(7, "rafter ties, not collar ties").startswith("Right")
    assert at(7, "a structural ridge beam with posts").startswith("Right")
    assert at(4, "a single 2x6 with one jack each side").startswith("A header over a door")
    assert "nothing holding it up" in at(4, "two 2x6s and no jacks")
    assert at(4, "two 2x6s, two jacks each side").startswith("Right")
    assert at(1, "2x8 at 48").startswith("48 in isn't a joist spacing")
    assert "at 24 in carries" in at(1, "two by ten at twenty four")
    assert "at 24 in carries" in at(1, "12 foot 2x8 at 24")
    assert at(3, "92 and 5/8").startswith("Right")
    assert at(0, "15 feet, 7 and a half").startswith("Right") and at(0, "15-7 1/2").startswith("Right")
    assert at(6, "71 1/4 times 1.054 is 75.1").startswith("Right")
    assert at(2, "three quarter inch plywood").startswith("Good") and at(2, "1-1/8").startswith("Good")
    assert at(2, "2 3/4").startswith("2 3/4 in is thicker")


def test_other_requests_mid_run_go_on_and_the_run_waits():
    for words in ("remind me to call mom at 5", "set a timer for 10 minutes", "I spent 15 dollars on lunch",
                  "add 2x8 lumber to my shopping list", "what does a 2x8 cost", "play some music", "thanks"):
        assert _turns(SimpleNamespace(), [words])[1] is None, words
    said = _turns(SimpleNamespace(), ["what's the weather tomorrow?", "15 ft 7 7/16 in"])
    assert said[1] is None and said[2].startswith("Right")
    assert _turns(SimpleNamespace(), ["I'm under the weather"], first="framing sim")[1] is None
    restarted = _turns(SimpleNamespace(), ["simulate building an 8 by 10 shed"])[1]
    assert restarted.startswith("Let's frame an 8 x 10 shed")
    nobody = SimpleNamespace(messages=[])
    for words in ("I want to practice building a shed someday", "I practice guitar in the building",
                  "sim city building game", "dry run the building backup", "did I finish the framing sim?"):
        assert frame_sim.reply(SimpleNamespace(), nobody, words) is None, words
    assert frame_sim.reply(SimpleNamespace(), nobody, "can you simulate building a house").startswith(
        "The framing sim builds sheds and decks for now")


class _Missions:
    """A stand-in missions store: what make_mission calls, kept in a list."""

    def __init__(self):
        """No missions yet."""
        self.kept = []

    def all_missions(self):
        """The missions made."""
        return list(self.kept)

    def add_mission(self, name, **fields):
        """A new mission with no objectives."""
        mission = SimpleNamespace(mission_id=str(len(self.kept)), name=name, status="active", objectives=[], **fields)
        self.kept.append(mission)
        return mission

    def add_objective(self, mission_id, description, metric_type, target):
        """An objective on a mission."""
        self.kept[int(mission_id)].objectives.append(SimpleNamespace(description=description))


def test_a_finished_run_becomes_a_mission_on_his_word():
    context = SimpleNamespace()
    context.missions = _Missions()
    said = _turns(context, ["skip"] * 9 + ["make it a mission"])
    assert "Say \"make it a mission\"" in said[-2]
    assert said[-1] == "Made the mission \"Build the 10 x 12 shed\" with 9 steps, one for each step of the build, in Missions."
    mission = context.missions.all_missions()[0]
    assert len(mission.objectives) == 9 and "15 ft 7 7/16 in" in mission.objectives[0].description
    assert "2x8 joists" in mission.objectives[1].description
    assert frame_sim.reply(context, SimpleNamespace(messages=[SimpleNamespace(role="assistant", content=said[-2])]),
                           "make it a mission").startswith("\"Build the 10 x 12 shed\" is already")


def test_the_screen_replays_his_answers_and_draws_the_frame_as_it_goes_up():
    first = frame_sim.run(10, 12, [])
    assert first["next"]["n"] == 1 and not first["drawing"]["plan"]["parts"] and not first["drawing"]["end"]["parts"]
    three = frame_sim.run(12, 10, ["15 ft 7 7/16", "2x6 at 24", "3/4"])
    assert three["shed"]["title"] == "10 x 12 shed" and [s["ok"] for s in three["steps"]] == [True, False, True]
    assert three["steps"][1]["lesson"] == "Lumber: nominal sizes and the crown"
    assert three["next"]["title"] == "Cut the studs"
    roles = {p["role"] for p in three["drawing"]["plan"]["parts"]}
    assert {"outline", "diagonal", "joist", "rim", "sheet"} <= roles and "2x8 joists at 16 in" in \
        three["drawing"]["plan"]["label"]  # a floor that would sag is drawn as the one that wouldn't
    stopped = frame_sim.run(10, 12, ["15 ft 7 7/16", "remind me to call mom"])
    assert len(stopped["steps"]) == 1 and stopped["unread"].startswith("\"remind me to call mom\" isn't an answer")
    for words in ("remind me to buy 2x8s", "set a timer for 15 minutes"):
        assert frame_sim.run(10, 12, ["15 ft 7 7/16", words])["unread"], words
    whole = frame_sim.run(10, 12, ["skip"] * 9)
    assert whole["done"] and whole["next"] is None
    assert {"rafter", "tie", "roof"} <= {p["role"] for p in whole["drawing"]["end"]["parts"]}
    assert {"header", "brace", "king", "jack", "cripple"} <= {p["role"] for p in whole["drawing"]["side"]["parts"]}


def _parts(view, role):
    """A view's parts of one role."""
    return [p for p in view["parts"] if p["role"] == role]


def test_the_screen_review_cases_the_drawing_shows_the_frame_right():
    for width, length, joists in ((10, 12, "2x8 at 16"), (6.5, 9.75, "2x6 at 12"), (13, 13, "2x10 at 19.2"),
                                  (9.5, 12.125, "2x8 at 16"), (16, 24, "2x12 at 16")):
        found = frame_sim.run(width, length, ["skip", joists, "skip", "skip", "skip"])
        plan, side = found["drawing"]["plan"], found["drawing"]["side"]
        xs = sorted(p["x"] for p in _parts(plan, "joist"))
        assert all(b - a >= 1.5 for a, b in zip(xs, xs[1:])), (width, length)  # no joist doubled up
        centers = {round(x + 0.75, 2) for x in xs}
        for sheet in _parts(plan, "sheet"):
            for edge in (sheet["x"], round(sheet["x"] + sheet["w"], 2)):
                assert edge in (0, plan["w"]) or edge in centers, (width, length, edge)  # every joint on a joist
        kings = _parts(side, "king")
        for stud in _parts(side, "stud"):
            for king in kings:
                assert stud["x"] + stud["w"] <= king["x"] or stud["x"] >= king["x"] + king["w"], (width, length)
        studs = sorted(p["x"] for p in _parts(side, "stud"))
        assert all(b - a >= 1.5 for a, b in zip(studs, studs[1:]))
    said = ["skip", "2x8 at 16", "skip", "skip", "two 2x12s with two jacks each side", "skip", "skip",
            "a structural ridge beam with posts"]
    drawn = frame_sim.run(10, 12, said)["drawing"]
    assert "two 2x12s over 2 jacks a side" in drawn["side"]["label"] and len(_parts(drawn["side"], "jack")) == 4
    assert _parts(drawn["end"], "post") and not _parts(drawn["end"], "tie")
    tie = _parts(frame_sim.run(10, 12, ["skip"] * 8)["drawing"]["end"], "tie")[0]
    assert tie["y1"] < frame_sim.STUD_WALL_IN + 60 * frame_sim.PITCH / 12 / 3  # in the lower third of the rise
    with pytest.raises(ValueError):
        frame_sim.shed_for(10, float("nan"))
    assert frame_sim.shed_for(6, 13.1235).title == "6 x 13 shed"


def test_the_screens_mission_button_is_an_action():
    from core import actions

    context = SimpleNamespace(missions=_Missions())
    kind = actions.ACTION_TYPES["framing.mission"]
    assert kind.describe(context, {"width": 12, "length": 10}).startswith("Make the mission \"Build the 10 x 12 shed\"")
    assert kind.execute(context, {"width": 10, "length": 12}).startswith("Made the mission")
    with pytest.raises(actions.ActionError):
        kind.describe(context, {"width": 40, "length": 12})


def test_the_screens_mission_is_refused_when_its_already_there():
    from core import actions

    context = SimpleNamespace(missions=_Missions())
    kind = actions.ACTION_TYPES["framing.mission"]
    kind.execute(context, {"width": 10, "length": 12})
    with pytest.raises(actions.ActionError):
        kind.describe(context, {"width": 10, "length": 12})
