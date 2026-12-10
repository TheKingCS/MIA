"""The approval queue (core/publish_queue.py) and its actions (core/studio_actions.py): drafts wait for his yes;
approved Page and Instagram posts go out through Meta when their time comes (Meta stood in for); TikTok, Marketplace,
Etsy and Reddit are never published, only packaged for him (Reddit's with a note on community rules); failures are
kept and retried on a new yes; the gate is told what's waiting."""

import sys
from datetime import datetime
from pathlib import Path
from types import SimpleNamespace

import pytest
from PIL import Image

from core import meta_api, publish_queue as pq

NOW = datetime(2026, 12, 9, 10, 0)


def make_context(tmp_path):
    """A household context whose folder is the test's (no business book, no products)."""
    return SimpleNamespace(home_dir=tmp_path, business=None, products=None, device_dir=tmp_path / "device",
                           config=None)


def media(tmp_path):
    """A photo and a clip to post, as files."""
    photo, clip = tmp_path / "square.jpg", tmp_path / "vertical.mp4"
    Image.new("RGB", (40, 40), (120, 90, 60)).save(photo)
    clip.write_bytes(b"mp4")
    return {"facebook": [str(photo)], "instagram": [str(clip)], "tiktok": [str(clip)]}


@pytest.fixture
def sent(monkeypatch):
    """meta_api.publish stood in for: every call kept, each answered with an id and a link."""
    calls = []

    def publish(context, platform, paths, text):
        """One publish, recorded."""
        calls.append((platform, list(paths), text))
        return {"id": f"{platform}-1", "url": f"https://example.test/{platform}"}

    monkeypatch.setattr(meta_api, "publish", publish)
    monkeypatch.setattr(meta_api, "note", lambda context, said: None)
    return calls


def add(ctx, tmp_path, when="2026-12-09T18:00"):
    """A draft about a walnut board for the Page, Instagram and TikTok."""
    texts = {"facebook": "FB words", "instagram": "IG words", "tiktok": "TT words"}
    return pq.queue_for(ctx).add(media(tmp_path), texts, product_name="Walnut Board", link="https://shop.test/1",
                                 when=when, now=NOW)


def test_an_approved_post_goes_out_only_when_its_time_comes(tmp_path, sent):
    ctx = make_context(tmp_path)
    post = add(ctx, tmp_path)
    assert pq.due(ctx, NOW) == [] and sent == []  # a draft never goes out
    approved, packages = pq.queue_for(ctx).approve(post.post_id, now=NOW)
    assert approved.status == "scheduled" and len(packages) == 1
    assert pq.due(ctx, NOW) == [] and sent == []  # not yet its time
    said = pq.due(ctx, datetime(2026, 12, 9, 18, 1))
    assert {c[0] for c in sent} == {"facebook", "instagram"} and len(said) == 2
    after = pq.queue_for(ctx).get(post.post_id)
    assert after.platforms["facebook"]["status"] == "published" and after.platforms["instagram"]["url"]
    assert after.platforms["tiktok"]["status"] == "sent_to_you" and after.status == "scheduled"
    assert pq.due(ctx, datetime(2026, 12, 9, 19, 0)) == [] and len(sent) == 2  # never twice


def test_tiktok_is_never_published_but_packaged_for_him(tmp_path, sent):
    ctx = make_context(tmp_path)
    post = add(ctx, tmp_path, when="2026-12-09T09:00")
    _, packages = pq.queue_for(ctx).approve(post.post_id, now=NOW)
    folder = Path(packages[0])
    assert folder.name == "tiktok" and (folder / "post.txt").read_text(encoding="utf-8").startswith("TT words")
    assert "https://shop.test/1" in (folder / "post.txt").read_text(encoding="utf-8")
    assert any(f.name.endswith("vertical.mp4") for f in folder.iterdir())
    pq.due(ctx, NOW)
    assert "tiktok" not in {c[0] for c in sent}
    with pytest.raises(ValueError):
        pq.queue_for(ctx).mark_posted(post.post_id, "facebook")
    done = pq.queue_for(ctx).mark_posted(post.post_id, "tiktok", "https://tiktok.test/v/1")
    assert done.status == "published" and done.platforms["tiktok"]["status"] == "posted"


def test_reddit_is_never_published_but_packaged_with_a_rules_note(tmp_path, sent):
    ctx = make_context(tmp_path)
    photo = tmp_path / "square.jpg"
    Image.new("RGB", (40, 40), (120, 90, 60)).save(photo)
    post = pq.queue_for(ctx).add({"reddit": [str(photo)]}, {"reddit": "Walnut Board\n\nThe story."},
                                 product_name="Walnut Board", when="2026-12-09T09:00", now=NOW)
    approved, packages = pq.queue_for(ctx).approve(post.post_id, now=NOW)
    assert approved.platforms["reddit"]["status"] == "sent_to_you" and len(packages) == 1
    folder = Path(packages[0])
    assert folder.name == "reddit" and (folder / "post.txt").read_text(encoding="utf-8").startswith("Walnut Board")
    assert "rules" in (folder / "note.txt").read_text(encoding="utf-8")
    assert any(f.name.endswith("square.jpg") for f in folder.iterdir())
    pq.due(ctx, NOW)
    assert sent == []
    done = pq.queue_for(ctx).mark_posted(post.post_id, "reddit", "https://reddit.test/r/x/1")
    assert done.status == "published" and done.platforms["reddit"]["status"] == "posted"
    assert done.platforms["reddit"]["url"] == "https://reddit.test/r/x/1"


def test_a_failure_is_kept_and_retried_after_a_new_yes(tmp_path, monkeypatch):
    ctx = make_context(tmp_path)
    post = add(ctx, tmp_path, when="2026-12-09T09:00")
    monkeypatch.setattr(meta_api, "note", lambda context, said: None)

    def refuse(context, platform, paths, text):
        """Meta saying no."""
        raise ValueError("Meta said no (token expired).")

    monkeypatch.setattr(meta_api, "publish", refuse)
    pq.queue_for(ctx).approve(post.post_id, now=NOW)
    said = pq.due(ctx, NOW)
    assert all("token expired" in s for s in said)
    failed = pq.queue_for(ctx).get(post.post_id)
    assert failed.status == "failed" and failed.platforms["facebook"]["error"]
    assert pq.due(ctx, NOW) == []  # not retried without his yes
    monkeypatch.setattr(meta_api, "publish", lambda c, p, paths, t: {"id": "x", "url": ""})
    pq.queue_for(ctx).approve(post.post_id, now=NOW)
    assert len(pq.due(ctx, NOW)) == 2 and pq.queue_for(ctx).get(post.post_id).platforms["instagram"]["status"] == \
        "published"


def test_meta_daily_limits_hold_a_post_for_the_next_run(tmp_path, sent, monkeypatch):
    ctx = make_context(tmp_path)
    monkeypatch.setattr(meta_api, "IG_POSTS_A_DAY", 0)
    post = add(ctx, tmp_path, when="2026-12-09T09:00")
    pq.queue_for(ctx).approve(post.post_id, now=NOW)
    said = pq.due(ctx, NOW)
    assert any("daily limit" in s for s in said) and {c[0] for c in sent} == {"facebook"}
    assert pq.queue_for(ctx).get(post.post_id).platforms["instagram"]["status"] == "pending"


def test_words_change_and_a_post_can_be_skipped(tmp_path, sent):
    ctx = make_context(tmp_path)
    q = pq.queue_for(ctx)
    post = add(ctx, tmp_path)
    assert q.change_text(post.post_id, "instagram", "My own words").texts["instagram"] == "My own words"
    with pytest.raises(ValueError):
        q.change_text(post.post_id, "etsy", "x")
    with pytest.raises(ValueError):
        q.change_text(post.post_id, "instagram", "  ")
    skipped = q.skip(post.post_id)
    assert skipped.status == "skipped" and all(s["status"] == "skipped" for s in skipped.platforms.values())
    with pytest.raises(ValueError):
        q.approve(post.post_id, now=NOW)
    assert pq.due(ctx, datetime(2027, 1, 1)) == [] and sent == []


def test_the_gate_is_told_what_waits_for_him(tmp_path):
    ctx = make_context(tmp_path)
    assert pq.offer(ctx, NOW) == []
    post = add(ctx, tmp_path)
    found = pq.offer(ctx, NOW)
    assert len(found) == 1 and found[0].topic == "publish_drafts" and "1 post waiting" in found[0].message
    assert "Walnut Board" in found[0].message
    pq.queue_for(ctx).approve(post.post_id, now=NOW)
    later = pq.offer(ctx, NOW)
    assert "ready for you to post yourself (TikTok)" in later[0].message
    assert "TikTok" in pq.say(ctx)


def test_a_suggested_time_is_this_evening_or_tomorrows():
    assert pq.suggested(datetime(2026, 12, 9, 10, 0)) == "2026-12-09T18:00"
    assert pq.suggested(datetime(2026, 12, 9, 19, 0)) == "2026-12-10T18:00"


def test_a_draft_is_made_from_a_photo_and_his_record(tmp_path, monkeypatch):
    monkeypatch.setitem(sys.modules, "rembg", None)
    ctx = make_context(tmp_path)
    photo = tmp_path / "board.jpg"
    Image.new("RGB", (300, 200), (200, 170, 140)).save(photo)
    post, made = pq.draft(ctx, [str(photo)], {"name": "Walnut Board", "wood": "walnut"}, ["facebook", "etsy"],
                          now=NOW)
    assert post.status == "draft" and set(post.platforms) == {"facebook", "etsy"}
    assert post.media["facebook"][0].endswith("square.jpg") and "Made from walnut." in post.texts["facebook"]
    assert "real background kept" in post.edits


@pytest.fixture
def actions():
    """The studio's action kinds registered for one test, then taken off again (core/actions.py wires them for real)."""
    from core.actions import ACTION_TYPES

    before = dict(ACTION_TYPES)
    import core.studio_actions as studio

    studio.register()
    yield ACTION_TYPES
    ACTION_TYPES.clear()
    ACTION_TYPES.update(before)


def test_the_approve_action_says_where_it_goes_and_what_he_posts(tmp_path, sent, actions):
    ctx = make_context(tmp_path)
    post = add(ctx, tmp_path)
    sentence = actions["publish.approve"].describe(ctx, {"post_id": post.post_id})
    assert "Facebook Page and Instagram at 2026-12-09 18:00" in sentence and "post on TikTok" in sentence
    said = actions["publish.approve"].execute(ctx, {"post_id": post.post_id})
    assert "Ready for you to post" in said and sent == []
    from core.actions import ActionError

    with pytest.raises(ActionError):
        actions["publish.skip"].describe(ctx, {"post_id": "nope"})
    assert "Skipped" in actions["publish.skip"].execute(ctx, {"post_id": post.post_id})


def test_the_photo_and_draft_actions_run_from_files(tmp_path, monkeypatch, actions):
    monkeypatch.setitem(sys.modules, "rembg", None)
    ctx = make_context(tmp_path)
    photo = tmp_path / "bowl.jpg"
    Image.new("RGB", (200, 200), (180, 160, 140)).save(photo)
    assert "bowl.jpg" in actions["photo.studio"].describe(ctx, {"path": str(photo)})
    assert "Preview:" in actions["photo.studio"].execute(ctx, {"path": str(photo)})
    params = {"paths": str(photo), "name": "Maple Bowl", "platforms": "instagram, tiktok"}
    assert "Maple Bowl" in actions["publish.draft"].describe(ctx, params)
    assert "waits for your yes" in actions["publish.draft"].execute(ctx, params)
    assert pq.queue_for(ctx).waiting()[0].product_name == "Maple Bowl"
    assert {"meta.disconnect", "publish.posted", "publish.time", "publish.change_text"} <= set(actions)


def test_reddit_is_made_only_when_he_names_it():
    from core import studio_actions

    assert "reddit" not in studio_actions._platforms("")
    assert studio_actions._platforms("reddit, facebook") == ["reddit", "facebook"]
