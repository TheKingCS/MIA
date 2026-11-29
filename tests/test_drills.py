"""
tests.test_drills
===================

Scenario drills (core/drills.py): every drill well formed (one best choice a question, a lesson its course has); a
drill run by voice from its start to its summary, the place riding in MIA's own message; answers by letter or by
ordinal, "stop the drill", and words that aren't a drill (a drill bit, a fire drill at home) left alone; the course
page's data; and a drill never touching his path.
The canning and carpentry drills by their courses' words, and the Classroom's list of courses with labs or drills.
And ordinary messages (a stud, a worst case scenario, a drill at work) that never start one, with commands let
through while one waits.
The power outage drill too, named by its own words. And the self-reliance courses' drills (the chicks, a greenhouse
morning, pressure canning, a first soap batch), the Classroom listing their courses last.
The flock drill too, its extension rules kept.
The money drill too, on Money basics.
The market day drill too, on Small business basics.
"""

from types import SimpleNamespace

from core import drills
from core import lab_page
from core import paths


def _said(*texts):
    """A conversation whose assistant messages are these."""
    return SimpleNamespace(messages=[SimpleNamespace(role="assistant", content=t) for t in texts])


def test_every_drill_has_one_best_choice_a_question_and_a_lesson_its_course_teaches():
    """Each question: two to four choices, exactly one best, every verdict known and every why written; the lesson
    behind each drill is one its course has."""
    assert drills.DRILLS
    for drill in drills.DRILLS:
        assert drills.lesson_title(drill), drill.id
        for q in drill.questions:
            assert 2 <= len(q.choices) <= 4 and [c.verdict for c in q.choices].count("best") == 1, (drill.id, q.ask)
            assert all(c.verdict in ("best", "fine", "wrong") and c.why for c in q.choices)


def test_a_drill_by_voice_from_start_to_summary():
    """"Run the water drill": the situation and question 1; "B": right, then question 2 with 1 best so far; "the
    third one": close, with the best said; "a": right, and the summary names the lesson to read again."""
    first = drills.reply(None, _said(), "Run the water drill")
    assert first.startswith("Drill: Water on day two.") and "question 1 of 3, 0 best so far" in first
    second = drills.reply(None, _said(first), "B")
    assert second.startswith("Right.") and "question 2 of 3, 1 best so far" in second
    third = drills.reply(None, _said(first, second), "the third one")
    assert third.startswith("Close.") and "Best: A rolling boil for 1 minute" in third
    last = drills.reply(None, _said(first, second, third), "I'd go with a")
    assert "That's the drill: 2 of 3 best" in last and "Making water safe" in last


def test_stopping_and_words_that_arent_a_drill():
    """"Stop the drill" ends it; an answer with no drill asked, a drill bit, drilling a hole, a house fire drill,
    and a letter after another kind of reply are all left alone."""
    first = drills.reply(None, _said(), "give me a survival drill")
    assert first.startswith("Drill: ")
    assert drills.reply(None, _said(first), "stop the drill").startswith("Drill stopped: 0 of 0 best")
    for words in ("B", "I need a drill bit for concrete", "drill a hole in the wall", "let's do a fire drill"):
        assert drills.reply(None, _said(), words) is None, words
    assert drills.reply(None, _said(first, "Your shed needs lumber."), "B") is None
    assert drills.reply(None, _said(first), "hmm not sure").startswith("Which one: A, B or C?")
    assert drills.reply(None, _said(first), "repeat that").startswith(first.split("\n\n")[1][:30])


def test_canning_and_carpentry_drills_by_their_courses_words_and_the_classroom_lists_them():
    """"Give me a canning drill" is the green beans; "run a carpentry drill" the 2x6 or the cut list (by the day), "a
    cut list drill" the cut list and "a saw drill" the 2x6; water-bathing green beans is
    wrong. The Classroom's Hands-on labs lists the board courses first (ESP32, Arduino), then each course with drills,
    said with its count.
    Survival has six drills now, the power outage and two for first aid among them.
    Gardening and homesteading has two drills now, the flock's beside the canning one.
    Money basics is listed among them too.
    Small business basics is listed too, and Guitar, with its first jam; the chickens, greenhouse, preserving and
    crafts courses after them."""
    canning = drills.reply(None, _said(), "give me a canning drill")
    assert canning.startswith("Drill: Putting up green beans.")
    carpentry = drills.reply(None, _said(), "run a carpentry drill")
    assert carpentry.startswith(("Drill: Cutting a 2x6 to length.", "Drill: Shelves from a cut list."))
    assert drills.reply(None, _said(), "give me a cut list drill").startswith("Drill: Shelves from a cut list.")
    assert drills.reply(None, _said(), "give me a saw drill").startswith("Drill: Cutting a 2x6 to length.")
    beans = drills.by_id("canning_day")
    assert drills.judge(beans, 2, 1)["verdict"] == "wrong" and "pressure canner" in drills.judge(beans, 2, 1)["best"]
    listed = lab_page.hands_on()
    assert [c["id"] for c in listed] == ["esp32", "arduino", "bushcraft", "gardening", "money", "business", "guitar",
                                         "carpentry", "chickens", "greenhouse", "preserving", "crafts"]
    assert listed[3]["what"] == "Lessons, and 2 drills that judge each call"
    assert listed[2]["what"] == "Lessons, and 6 drills that judge each call"


def test_ordinary_messages_never_start_a_drill_and_a_waiting_drill_lets_commands_through():
    """The review's cases (2026-11-25): a stud, pilot holes, a worst case scenario, rent, a drill at work, and the
    sensor in the greenhouse start nothing; while a drill waits, "lights off" or "thanks" aren't asked for a letter,
    "e" or "not sure" are, and "drill me on canning" still starts one."""
    for words in ("can I drill into the stud?", "how far apart should I drill pilot holes for the shop shelves",
                  "what's the worst case scenario for water in the basement?",
                  "in a scenario where I can't pay rent, what happens?", "we had a drill at work today, a fire evacuation",
                  "let's do a fire drill with the family"):
        assert drills.reply(None, _said(), words) is None, words
    first = drills.reply(None, _said(), "give me a survival drill")
    for words in ("lights off", "thanks", "set alarm 7", "pause music"):
        assert drills.reply(None, _said(first), words) is None, words
    for words in ("e", "not sure"):
        assert drills.reply(None, _said(first), words).startswith("Which one: A, B or C?"), words
    assert drills.reply(None, _said(), "drill me on canning").startswith("Drill: Putting up green beans.")


def test_picking_by_letter_or_ordinal_within_the_choices():
    """"C", "(c)", "option b", "the second one": picked; "D" on a three-choice question, and a sentence: not."""
    assert drills.picked("C", 3) == 2 and drills.picked("(c)", 3) == 2 and drills.picked("option b", 3) == 1
    assert drills.picked("the second one", 3) == 1 and drills.picked("I think C", 3) == 2
    assert drills.picked("go with a then", 3) == 0 and drills.picked("a minute", 3) is None
    assert drills.picked("D", 3) is None and drills.picked("boil it for a minute", 3) is None


def test_the_survival_course_page_has_its_drills_and_a_drill_leaves_his_path_alone(tmp_path):
    """The Survival course page carries its drills with their verdicts; a whole drill run by voice records nothing."""
    book = paths.PathBook(None, data_dir=tmp_path)
    page = lab_page.page(SimpleNamespace(paths=book), "bushcraft")
    assert page["available"] and page["board"] is None
    assert [d["id"] for d in page["drills"]] == [d.id for d in drills.of_program("bushcraft")]
    assert page["drills"][0]["questions"][0]["choices"][1]["verdict"] == "best"
    assert lab_page.page(SimpleNamespace(paths=book), "esp32")["drills"] == []
    said = drills.start(drills.DRILLS[0])
    for letter in "BCAA":
        said = drills.reply(None, _said(said), letter)
    assert "That's the drill: Every call the best one." in said and book.paths == {}


def test_the_power_outage_drill_is_named_by_its_own_words_and_keeps_the_cdc_and_usda_rules():
    """"Give me the power outage drill" and "run a blackout drill" start it; the garage is wrong (carbon monoxide), 20
    feet out is best; a fridge at 50 °F means out with the perishables; "is the power out?" isn't a drill."""
    start = drills.reply(None, _said(), "give me the power outage drill")
    assert start.startswith("Drill: The power's out.")
    assert drills.reply(None, _said(), "run a blackout drill").startswith("Drill: The power's out.")
    outage = drills.by_id("power_out")
    assert drills.judge(outage, 1, 0)["verdict"] == "wrong" and "20 feet" in drills.judge(outage, 1, 0)["best"]
    assert "above 40 °F for more than 2 hours" in drills.judge(outage, 3, 0)["best"]
    assert drills.reply(None, _said(), "is the power out?") is None


def test_the_flock_drill_keeps_the_extension_rules_and_isnt_started_by_a_question_about_his_hens():
    """"Give me a chicken drill" starts it; chicken wire is wrong (hardware cloth best), a heat lamp wrong (fire),
    venting best, antibiotics of his own wrong; "how are my hens doing?" isn't a drill."""
    assert drills.reply(None, _said(), "give me a chicken drill").startswith("Drill: A night at the coop.")
    flock = drills.by_id("flock_night")
    assert drills.judge(flock, 2, 0)["verdict"] == "wrong" and "Hardware cloth" in drills.judge(flock, 2, 0)["best"]
    assert "fires" in drills.judge(flock, 3, 0)["why"] and drills.judge(flock, 4, 2)["verdict"] == "wrong"
    assert drills.reply(None, _said(), "how are my hens doing?") is None


def test_the_money_drill_keeps_the_order_of_a_cushion_and_debt_and_leaves_his_money_questions_alone():
    """"Give me a money drill" starts it on the Money basics course; the cushion is best for the repair, a payday loan
    wrong, the highest-rate debt before the lowest; "what is my budget?" and "how much debt do I have?" aren't drills."""
    assert drills.reply(None, _said(), "give me a money drill").startswith("Drill: A surprise bill.")
    bill = drills.by_id("surprise_bill")
    assert bill.program == "money" and drills.lesson_title(bill) == "The emergency fund"
    assert drills.judge(bill, 1, 1)["verdict"] == "best" and drills.judge(bill, 1, 2)["verdict"] == "wrong"
    assert drills.judge(bill, 4, 2)["verdict"] == "wrong"
    for words in ("what is my budget?", "how much debt do I have?"):
        assert drills.reply(None, _said(), words) is None, words


def test_the_market_day_drill_keeps_price_records_and_refunds_right_and_leaves_his_business_questions_alone():
    """"Run a business drill" starts market day; below cost is wrong, the starting change counted is best, takings
    mixed with groceries wrong; "how is my business doing?" isn't a drill."""
    assert drills.reply(None, _said(), "run a business drill").startswith("Drill: Market day.")
    market = drills.by_id("market_day")
    assert market.program == "business" and drills.judge(market, 1, 0)["verdict"] == "wrong"
    assert drills.judge(market, 2, 0)["verdict"] == "best" and drills.judge(market, 4, 1)["verdict"] == "wrong"
    assert drills.reply(None, _said(), "how is my business doing?") is None



def test_the_self_reliance_courses_drills_by_their_words_and_their_lessons_verdicts():
    """The chicks, a greenhouse morning, pressure canning and a first soap batch: each found by its own words ("a
    pressure canning drill" never the green beans'), on its course, and judged as its lesson says."""
    for words, drill_id in (("give me a pressure canning drill", "pressure_canner"), ("a canning drill", "canning_day"),
                            ("give me a brooder drill", "chicks_arrive"), ("a greenhouse drill", "greenhouse_morning"),
                            ("a soap drill", "first_soap"), ("a preserving drill", "pressure_canner"),
                            ("a crafts drill", "first_soap"), ("give me a chicken drill", "flock_night")):
        assert drills.find(words).id == drill_id, words
    canner = drills.by_id("pressure_canner")
    assert drills.judge(canner, 3, 1)["verdict"] == "wrong"  # carrying on the timing after a drop
    assert drills.judge(canner, 5, 0)["verdict"] == "best"  # an Instant Pot isn't a pressure canner
    soap = drills.by_id("first_soap")
    assert drills.judge(soap, 3, 1)["verdict"] == "wrong" and "vinegar" in soap.questions[2].choices[1].text
    for drill_id in ("chicks_arrive", "greenhouse_morning", "pressure_canner", "first_soap"):
        assert drills.lesson_title(drills.by_id(drill_id)), drill_id



def test_ordinary_words_in_a_quiz_never_start_the_new_drills_and_first_aid_is_first_aids():
    """The Fable review (2026-11-29): the greenhouse effect, pressure, batch processing, a soap opera and a morning
    drill start nothing; "a first aid drill" is first aid's, never the jam's; crafts and food preservation by voice."""
    for words in ("quiz me on the greenhouse effect", "quiz me on pressure", "quiz me on batch processing",
                  "quiz me on the soap opera", "start my morning drill"):
        assert drills.requested(words) is None, words
    assert drills.requested("run a first aid drill").id in drills.FIRST_AID
    assert drills.requested("give me a crafts drill").id == "first_soap"
    assert drills.requested("give me a food preservation drill").id == "pressure_canner"
    assert drills.requested("give me a greenhouse drill").id == "greenhouse_morning"
    chicks = drills.by_id("chicks_arrive")
    assert drills.judge(chicks, 4, 2)["verdict"] == "wrong"  # a clamped lamp slips
