"""Post results (core/post_results.py): each published post's numbers read from its platform at most once a day and
kept over time (Meta and Pinterest stood in for, no network), TikTok, Marketplace, Etsy and Reddit said to have none
(and Reddit's comments never read), the product's sales in the week after against the week before, and the patterns
from his own numbers only once there are enough posts, each saying how many it's from."""

from datetime import date, datetime, timedelta
from types import SimpleNamespace

import pytest

from core import meta_api, post_results as pr, publish_queue as pq

NOW = datetime(2026, 12, 9, 10, 0)


class Ledger:
    """A workshop ledger stood in for: its revenue entries."""

    def __init__(self, entries):
        """Keeps the entries."""
        self.entries = entries

    def all_revenue(self):
        """Every revenue entry."""
        return list(self.entries)


def sale(day: date, what: str = "Wand", amount: float = 20.0):
    """One sale of one piece on a day."""
    return SimpleNamespace(entry_id=f"e{day}{what}", amount=amount, description=f"Sold {what}", date=day.isoformat(),
                           product_id="", job_id="", quantity_sold=1, notes="")


def make_context(tmp_path, sales=()):
    """A household context in the test's folder, with a ledger of these sales."""
    return SimpleNamespace(home_dir=tmp_path, business=None, products=None, device_dir=tmp_path / "device",
                           config=None, ledger=Ledger(list(sales)))


def publish(context, at: datetime, platform: str = "facebook", name: str = "Wand", remote: str = "",
            files=("photo.jpg",)):
    """A post that went out on one platform at `at`: published by MIA with an id, or a package he marked posted."""
    q = pq.queue_for(context)
    post = q.add({platform: list(files)}, {platform: "words"}, product_name=name, now=at)
    q.approve(post.post_id, now=at)
    if platform in pq.AUTO:
        q.record(post.post_id, platform, result={"id": remote or f"{platform}-{post.post_id}"}, now=at)
    else:
        q.mark_posted(post.post_id, platform, now=at)
    return post


@pytest.fixture
def numbers(monkeypatch):
    """meta_api.insights stood in for: every call kept, each answered with Meta's own names."""
    calls = []

    def insights(context, platform, post_id):
        """One read, recorded."""
        calls.append((platform, post_id))
        if platform == "facebook":
            return {"post_impressions_unique": 120, "post_reactions_by_type_total": {"like": 5, "love": 2},
                    "post_clicks": 4}
        return {"reach": 300, "likes": 20, "saved": 6, "comments": 3}

    monkeypatch.setattr(meta_api, "insights", insights)
    return calls


def test_each_platforms_own_names_become_the_same_few():
    assert pr.normal("facebook", {"post_impressions_unique": 10, "post_reactions_by_type_total": {"like": 3, "wow": 1},
                                  "post_clicks": 2}) == {"reach": 10, "likes": 4, "clicks": 2}
    assert pr.normal("instagram", {"reach": 50, "saved": 4, "unknown": 9}) == {"reach": 50, "saves": 4}
    assert pr.normal("pinterest", {"impressions": 80, "outbound_clicks": 3, "start": "x"}) == {"impressions": 80,
                                                                                               "clicks": 3}
    assert pr.reach_of({"impressions": 80}) == 80
    assert pr.reach_of({"likes": 1}) is None


def test_a_post_kind_comes_from_its_files():
    assert pr.kind_of(["a.jpg"]) == "photo"
    assert pr.kind_of(["a.jpg", "b.jpg"]) == "carousel"
    assert pr.kind_of(["clip.MP4"]) == "reel"


def test_numbers_are_read_once_a_day_while_the_post_is_young(tmp_path, numbers):
    context = make_context(tmp_path)
    publish(context, NOW - timedelta(days=2), "facebook", remote="fb1")
    publish(context, NOW - timedelta(days=3), "instagram", remote="ig1")
    publish(context, NOW - timedelta(days=40), "facebook", remote="old")
    publish(context, NOW - timedelta(days=1), "tiktok")
    got = pr.refresh(context, NOW)
    assert got == {"read": 2, "failed": []}
    assert sorted(numbers) == [("facebook", "fb1"), ("instagram", "ig1")]
    assert pr.refresh(context, NOW + timedelta(hours=3))["read"] == 0
    assert pr.refresh(context, NOW + timedelta(days=1))["read"] == 2
    store = pr.store_for(context)
    post_id = next(o.post_id for o in pr.went_out(context) if o.remote_id == "fb1")
    assert len(store.snapshots(post_id, "facebook")) == 2
    assert store.latest(post_id, "facebook") == {"reach": 120, "likes": 7, "clicks": 4}


def test_a_failed_read_is_kept_with_why_and_tried_the_next_day(tmp_path, monkeypatch):
    context = make_context(tmp_path)
    post = publish(context, NOW - timedelta(days=1), "facebook", remote="fb1")

    def refuse(context, platform, post_id):
        """Meta says no."""
        raise ValueError("Meta said no (permission missing).")

    monkeypatch.setattr(meta_api, "insights", refuse)
    got = pr.refresh(context, NOW)
    assert got["read"] == 0 and "permission missing" in got["failed"][0]
    assert pr.store_for(context).tried(post.post_id, "facebook")["error"].startswith("Meta said no")
    assert pr.due(context, NOW) == []
    assert len(pr.due(context, NOW + timedelta(days=1))) == 1
    assert "couldn't be read" in pr.say(context, "how are my posts doing?", NOW.date())


def test_pinterest_is_skipped_when_its_module_is_absent(tmp_path, monkeypatch):
    context = make_context(tmp_path)
    monkeypatch.setattr(pr, "_pinterest", lambda: None)
    with pytest.raises(ValueError, match="Pinterest"):
        pr.read_numbers(context, "pinterest", "pin1", NOW.date())
    with pytest.raises(ValueError, match="no numbers"):
        pr.read_numbers(context, "tiktok", "x", NOW.date())


def test_reddit_gives_mia_no_numbers_and_never_has_its_comments_read(tmp_path):
    from core import engagement

    with pytest.raises(ValueError, match="no numbers"):
        pr.read_numbers(make_context(tmp_path), "reddit", "x", NOW.date())
    assert "reddit" in pr.NO_NUMBERS and pr.NAMES["reddit"] == "Reddit"
    assert "Reddit" in engagement.NOT_READ["reddit"]


def test_pinterest_numbers_come_from_its_pin_analytics_when_there(tmp_path, monkeypatch):
    context = make_context(tmp_path)
    fake = SimpleNamespace(pin_analytics=lambda context, pin, days, today: {"impressions": 90, "saves": 4,
                                                                            "outbound_clicks": 2, "start": "s"})
    monkeypatch.setattr(pr, "_pinterest", lambda: fake)
    assert pr.read_numbers(context, "pinterest", "pin1", NOW.date()) == {"impressions": 90, "saves": 4, "clicks": 2}


def test_sales_after_a_post_are_set_against_the_same_span_before():
    day = date(2026, 11, 20)
    sales = [{"item": "Wand", "date": day - timedelta(days=3), "pieces": 1.0, "amount": 20.0},
             {"item": "Wand", "date": day, "pieces": 2.0, "amount": 40.0},
             {"item": "wand", "date": day + timedelta(days=6), "pieces": 1.0, "amount": 20.0},
             {"item": "Wand", "date": day + timedelta(days=7), "pieces": 5.0, "amount": 99.0},
             {"item": "Bowl", "date": day + timedelta(days=1), "pieces": 1.0, "amount": 30.0}]
    got = pr.sales_around(sales, "Wand", day, today=date(2026, 12, 1))
    assert got == {"before": 1.0, "after": 3.0, "before_money": 20.0, "after_money": 60.0, "complete": True}
    assert pr.sales_around(sales, "Wand", day, today=day + timedelta(days=2))["complete"] is False
    assert pr.sales_around(sales, "", day) is None


def test_a_package_he_marked_posted_counts_with_no_platform_numbers(tmp_path):
    context = make_context(tmp_path, [sale(date(2026, 12, 8))])
    publish(context, NOW - timedelta(days=2), "tiktok")
    out = pr.went_out(context)
    assert len(out) == 1 and out[0].platform == "tiktok" and not out[0].by_mia
    said = pr.say(context, "how are my posts doing?", NOW.date())
    assert "TikTok gives MIA no numbers" in said
    assert "1 sold since" in said


def test_best_time_waits_for_enough_posts_then_says_how_many_its_from(tmp_path, monkeypatch):
    context = make_context(tmp_path)
    reach = {}
    # Wednesdays at 18:00 reach 500, Mondays at 9:00 reach 100
    for i, (day, hour, r) in enumerate([(date(2026, 11, 4), 18, 500), (date(2026, 11, 11), 19, 480),
                                        (date(2026, 11, 2), 9, 100), (date(2026, 11, 9), 10, 120)]):
        publish(context, datetime.combine(day, datetime.min.time()).replace(hour=hour), "instagram", remote=f"ig{i}")
        reach[f"ig{i}"] = r
    monkeypatch.setattr(meta_api, "insights", lambda c, p, post_id: {"reach": reach[post_id]})
    pr.refresh(context, datetime(2026, 11, 20, 8))
    assert pr.best_time(context, "instagram", NOW.date()) is None
    assert "I need 5" in pr.say(context, "when should I post?", NOW.date())
    publish(context, datetime(2026, 11, 18, 18), "instagram", remote="ig9")
    reach["ig9"] = 520
    pr.refresh(context, datetime(2026, 11, 20, 9))
    best = pr.best_time(context, "instagram", NOW.date())
    assert best["weekday"] == 2 and best["weekday_posts"] == 3 and best["posts"] == 5
    assert best["hour"] == 18 and best["hour_posts"] == 3
    said = pr.say(context, "when should I post?", NOW.date())
    assert "Instagram, from 5 posts" in said and "Wednesdays" in said and "18:00 to 21:00" in said


def test_kinds_of_post_are_compared_only_with_enough_of_each():
    def row(kind, r, saves):
        """A post with numbers."""
        return {"kind": kind, "category": "wand", "numbers": {"reach": r, "saves": saves}}

    found = [row("reel", 900, 9), row("reel", 700, 7), row("photo", 100, 1), row("photo", 200, 2)]
    assert pr.by_kind(found, "kind") is None
    found.append(row("carousel", 50, 0))
    got = pr.by_kind(found, "kind")
    assert got["posts"] == 5 and [g["name"] for g in got["groups"]] == ["reel", "photo"]
    assert got["groups"][0] == {"name": "reel", "posts": 2, "reach": 800, "saves": 8.0, "clicks": None}
    assert pr.by_kind(found, "category") is None


def test_which_posts_sell_says_after_never_because(tmp_path):
    days = [date(2026, 10, 1), date(2026, 10, 15), date(2026, 11, 1), date(2026, 11, 10), date(2026, 11, 20)]
    sales = [sale(d + timedelta(days=1)) for d in days] + [sale(date(2026, 10, 2), "Bowl")]
    context = make_context(tmp_path, sales)
    for d in days:
        publish(context, datetime.combine(d, datetime.min.time()).replace(hour=12), "tiktok")
    said = pr.say(context, "which posts sell?", NOW.date())
    assert "From 5 posts with a full week after" in said
    assert "Wand: 5 of 5 posts followed by more sales" in said
    assert "not proof the posts caused it" in said


def test_nothing_out_yet_is_said_plainly(tmp_path):
    assert "No posts have gone out yet" in pr.say(make_context(tmp_path), "how are my posts doing?", NOW.date())


def test_the_background_run_reads_on_a_thread_of_its_own(tmp_path, numbers):
    context = make_context(tmp_path)
    publish(context, datetime.now() - timedelta(days=1), "facebook", remote="fb1")
    assert pr.refresh_in_background(context) is True
    assert pr._reading.acquire(timeout=10)
    pr._reading.release()
    assert numbers == [("facebook", "fb1")]
