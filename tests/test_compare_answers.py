"""
tests.test_compare_answers
============================

The file for comparing MIA's answers with ChatGPT's (tools/compare_answers.py): questions read without comments, each
answer marked by who wrote it, the brief to paste into ChatGPT first, and an empty place for ChatGPT's answer.
"""

from datetime import date
from types import SimpleNamespace

from tools import compare_answers as c


def test_questions_are_read_without_comments_or_blank_lines(tmp_path):
    f = tmp_path / "q.txt"
    f.write_text("# a comment\ngood morning\n\n> and you?\n", encoding="utf-8")
    assert c.read_questions(f) == ["good morning", "> and you?"]


def test_the_file_has_the_brief_each_answer_marked_and_a_place_for_chatgpt():
    rows = [{"question": "good morning", "answer": "Morning!", "by": "the model", "seconds": 1.2},
            {"question": "how many ounces in a cup?", "answer": "8.", "by": "her code", "seconds": 0.0}]
    text = c.as_markdown(rows, date(2026, 12, 16))
    assert text.startswith("# MIA's answers, 2026-12-16") and c.CHATGPT_BRIEF in text
    assert "1 phrased by the model, 1 worded in her code" in text
    assert "## 1. good morning\n\n**MIA** (the model, 1.2 s):\n\nMorning!\n\n**ChatGPT:**" in text


def test_only_the_calls_that_write_words_count_as_the_models():
    llm = SimpleNamespace(chat_with_tools=lambda *a: "reply", embed=lambda *a: [0.1], is_available=lambda: True)
    counted = c.CountingModel(llm)
    counted.embed("x")
    counted.is_available()
    assert counted.writes == 0
    assert counted.chat_with_tools([], []) == "reply" and counted.writes == 1
