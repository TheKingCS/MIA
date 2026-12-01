"""
tests.test_post_queue
=======================

Posts drafted (core/post_queue.py; BUSINESS_DESK plan step 7): a build he finished in the last month is a post
waiting for him, a recipe counted once however many times it's built, in words from his records only; he marks one
posted or skips it, and nothing is posted by MIA; by voice too.
"""

from __future__ import annotations

from datetime import date
from types import SimpleNamespace as E

import pytest

from core import post_queue

TODAY = date(2026, 11, 30)


@pytest.fixture
def shop(tmp_path):
    """A bench he built, three runs of a birdhouse recipe, and a shelf finished two months ago."""
    jobs = [E(job_id="j1", name="Garden bench", description="Cedar, seats two.", recipe_id="", finished_at="2026-11-20"),
            E(job_id="j2", name="Birdhouse build", description="", recipe_id="r1", finished_at="2026-11-10"),
            E(job_id="j3", name="Birdhouse build", description="", recipe_id="r1", finished_at="2026-11-25"),
            E(job_id="j4", name="Shelf", description="", recipe_id="", finished_at="2026-09-01"),
            E(job_id="j5", name="Table", description="", recipe_id="", finished_at="")]
    recipe = E(recipe_id="r1", name="Birdhouse", description="A wren house with a cleanout door.",
               dimensions="6 x 6 x 9 in", print_file="")
    return E(jobs=E(all_jobs=lambda: jobs), craft_recipes=E(all_recipes=lambda: [recipe]),
             business=E(data_dir=tmp_path))


def test_each_build_and_each_recipe_once_from_the_last_month_newest_first(shop):
    posts = post_queue.queue(shop, TODAY)
    assert [(p["source"], p["finished"]) for p in posts] == [("build:j1", "2026-11-20"), ("recipe:r1", "2026-11-10")]
    assert posts[1]["text"] == ("Just finished: Birdhouse.\nA wren house with a cleanout door.\nSize: 6 x 6 x 9 in.\n"
                                "Made by hand in my shop. Message me if you'd like one.")
    assert posts[0]["text"].startswith("Just finished: Garden bench.\nCedar, seats two.")


def test_marked_posted_or_skipped_leaves_the_queue_and_one_not_there_is_refused(shop):
    assert post_queue.mark(shop, "build:j1", "posted", TODAY) == "Marked the post about Garden bench as posted."
    assert post_queue.mark(shop, "recipe:r1", "skipped", TODAY) == "Skipped the post about Birdhouse."
    assert post_queue.queue(shop, TODAY) == []
    with pytest.raises(ValueError, match="isn't waiting"):
        post_queue.mark(shop, "build:j4", "posted", TODAY)


def test_by_voice_the_queue_is_read_and_one_skipped_by_name(shop, monkeypatch):
    from core import assistant_business_voice_actions as voice

    monkeypatch.setattr(post_queue, "queue", lambda context, today=None: [
        {"source": "build:j1", "name": "Garden bench", "finished": "2026-11-20", "text": "Just finished: Garden bench."}])
    assert post_queue.say(shop).startswith("1 post ready to share")
    ran = []
    monkeypatch.setattr(voice, "_run", lambda context, kind, params: ran.append((kind, params)) or "done")
    assert voice._posts_ready(shop, {"skip": "the shelf"}) == "No post about the shelf is waiting."
    voice._posts_ready(shop, {"skip": "the bench post"})
    assert ran == [("post.skip", {"source": "build:j1"})]
