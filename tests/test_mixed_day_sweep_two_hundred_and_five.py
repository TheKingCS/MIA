"""A two-hundred-and-fifth mixed day (2026-12-19): practice and learning.

What it is: sweep 205 found "I want to quit learning Spanish" answered with "That sounds like a lot. Do you want me
to just listen..." (core/support_choice read "want to quit" as strain), when he's dropping a course.
What it does: checks quitting a course, lessons, practice or a habit is never strain, while "I want to quit" alone
or quitting his job still is. How: core/support_choice's `_HEAVY` pattern.
"""

from core import support_choice


def test_quitting_a_course_or_a_habit_is_not_strain():
    for words in ("I want to quit learning Spanish", "I want to quit the guitar course", "I want to quit smoking",
                  "I want to quit practicing piano", "I want to quit my welding class"):
        assert not support_choice._HEAVY.search(words), words


def test_wanting_to_quit_alone_or_the_job_still_is():
    for words in ("I want to quit", "I want to quit my job", "honestly I want to quit everything"):
        assert support_choice._HEAVY.search(words), words
