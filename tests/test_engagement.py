"""What customers are saying (core/engagement.py, core/engagement_actions.py, and the comment and review reads added
to core/meta_api.py and core/etsy_api.py): comments, reviews and customer emails read (Meta, Etsy and the mailbox
stood in for, no network), kept once, sorted in code (wanting a piece is a custom request), the ones needing an
answer flagged with how long they've
waited, replies only ever drafted, and the gate told once a day and at once for a waiting complaint or buyer."""

import time
import urllib.parse
from datetime import datetime, timedelta
from types import SimpleNamespace

import pytest

from core import engagement as eg
from core import etsy_api, meta_api, publish_queue as pq
from core.communication_gate import AMBIENT, TIMELY

NOW = datetime(2026, 12, 9, 10, 0)


class Drafts:
    """Email drafts stood in for: every draft kept, none sent."""

    def __init__(self):
        """No drafts yet."""
        self.made = []

    def create(self, to, subject, body, cc=None):
        """One draft kept."""
        self.made.append((list(to), subject, body))
        return SimpleNamespace(draft_id="d1")


def make_context(tmp_path, mail=None):
    """A household context in the test's folder: a customer with an email, a product with a price and an Etsy link,
    drafts, and the mailbox stood in for when given."""
    business = SimpleNamespace(customers=[SimpleNamespace(customer_id="c1", name="Ruth Gale", email="ruth@example.com")],
                               markets=[])
    product = SimpleNamespace(product_id="p1", name="Wand", base_price=35.0, job_id="",
                              listings=[SimpleNamespace(url="https://www.etsy.com/listing/555/oak-wand")])
    products = SimpleNamespace(all_products=lambda: [product], get_product=lambda pid: product)
    context = SimpleNamespace(home_dir=tmp_path, business=business, products=products, device_dir=tmp_path / "device",
                              config=None, email_drafts=Drafts(), profiles=None)
    if mail is not None:
        context.engagement_mail = mail
    return context


@pytest.fixture
def platforms(monkeypatch):
    """Meta and Etsy connected and stood in for: a Page post with comments, an Instagram media with one, two Etsy
    reviews."""
    monkeypatch.setattr(meta_api, "connected", lambda c: True)
    monkeypatch.setattr(meta_api, "state", lambda c: {"instagram": "maker"})
    monkeypatch.setattr(meta_api, "recent_posts", lambda c, platform: [
        {"id": f"{platform}-post", "text": "New oak wands this week\nmore", "when": "2026-12-05T12:00:00+0000",
         "url": f"https://{platform}.example/post"}])
    when = (NOW - timedelta(hours=5)).isoformat()
    comments = {
        "facebook": [{"id": "fc1", "author": "Ann Lee", "text": "How much is the oak wand? I'll take one!",
                      "when": when, "link": "https://facebook.example/c1", "own": False, "replied": False},
                     {"id": "fc2", "author": "His Page", "text": "Thanks all!", "when": when, "link": "",
                      "own": True, "replied": False},
                     {"id": "fc3", "author": "Bo", "text": "These are gorgeous", "when": when, "link": "",
                      "own": False, "replied": False}],
        "instagram": [{"id": "ic1", "author": "crafty_jo", "text": "Can you make a custom wand with my name engraved?",
                       "when": when, "link": "", "own": False, "replied": True}],
    }
    monkeypatch.setattr(meta_api, "comments", lambda c, platform, remote_id: comments[platform])
    monkeypatch.setattr(etsy_api, "connected", lambda c: True)
    monkeypatch.setattr(etsy_api, "reviews", lambda c, since=0: [
        {"id": "t1-1", "listing_id": "555", "transaction_id": "t1", "rating": 5, "text": "Beautiful wand, love it",
         "when": int((NOW - timedelta(days=2)).timestamp())},
        {"id": "t2-2", "listing_id": "777", "transaction_id": "t2", "rating": 2, "text": "Arrived cracked.",
         "when": int((NOW - timedelta(days=1)).timestamp())}])
    return comments


def mailbox(days):
    """The mailbox stood in for: a customer, a stranger asking to buy, a newsletter and a no-reply notice."""
    return [{"from": "Ruth Gale <ruth@example.com>", "subject": "Shipping my wand", "date": "Mon, 07 Dec 2026 09:00:00 "
             "-0000", "body": "When will my wand ship?\n> old quoted text", "id": "m1"},
            {"from": "Sam <sam@example.org>", "subject": "Commission", "date": "Tue, 08 Dec 2026 09:00:00 -0000",
             "body": "Could you make a custom walking stick for my dad?", "id": "m2"},
            {"from": "Shop News <news@example.com>", "subject": "Big sale", "date": "Tue, 08 Dec 2026 09:00:00 -0000",
             "body": "Buy now! How much? Unsubscribe here", "id": "m3"},
            {"from": "noreply@example.com", "subject": "Your order", "date": "", "body": "price list", "id": "m4"}]


def test_messages_are_sorted_in_code_by_what_they_are_about_and_a_wanted_piece_is_a_request():
    assert eg.classify("How much is the oak wand? I'll take one!") == [eg.BUYING, eg.PRICE]
    assert eg.classify("Do you ship to Canada?") == [eg.QUESTION, eg.SHIPPING]
    assert eg.classify("Could you make a custom one?") == [eg.CUSTOM]
    assert eg.classify("It arrived broken, I want a refund") == [eg.COMPLAINT, eg.SHIPPING]
    assert eg.classify("So beautiful!") == [eg.PRAISE]
    # wanting a piece is a custom request; wanting a refund, or loving a thing, isn't
    assert eg.CUSTOM in eg.classify("I would love a dragon staff!")
    assert eg.asked_for("I'd love a dragon staff!", []) == ["dragon staff"]
    assert eg.asked_for("Looking for a cherry spoon for my mom", []) == ["cherry spoon"]
    assert eg.CUSTOM not in eg.classify("I love a good spoon")
    assert eg.classify("Nice", rating=2) == [eg.COMPLAINT]
    assert eg.classify("ok", rating=5) == [eg.PRAISE]
    assert eg.needs_reply([eg.PRAISE]) is False
    assert eg.needs_reply([eg.QUESTION]) is True
    assert eg.needs_reply([eg.QUESTION], eg.ETSY) is False


def test_every_source_is_read_and_each_item_kept_once(tmp_path, platforms):
    context = make_context(tmp_path, mailbox)
    new = eg.refresh(context, NOW)
    by = {(i["source"], i["remote_id"]): i for i in new}
    assert set(by) == {("facebook", "fc1"), ("facebook", "fc3"), ("instagram", "ic1"), ("etsy", "t1-1"),
                       ("etsy", "t2-2"), ("email", "m1"), ("email", "m2")}
    assert by[("facebook", "fc1")]["on"] == "New oak wands this week"
    assert by[("instagram", "ic1")]["status"] == eg.ANSWERED  # he answered it on Instagram
    assert by[("etsy", "t1-1")]["on"] == "Wand" and by[("etsy", "t1-1")]["author"] == "an Etsy buyer"
    assert by[("etsy", "t2-2")]["needs_reply"] and eg.COMPLAINT in by[("etsy", "t2-2")]["topics"]
    assert by[("email", "m1")]["author"] == "Ruth Gale" and "quoted" not in by[("email", "m1")]["text"]
    assert eg.refresh(context, NOW + timedelta(minutes=30)) == []
    assert len(eg.store_for(context).all()) == 7


def test_what_isnt_connected_or_never_read_is_said(tmp_path, monkeypatch):
    monkeypatch.setattr(meta_api, "connected", lambda c: False)
    monkeypatch.setattr(etsy_api, "connected", lambda c: False)
    context = make_context(tmp_path)
    eg.refresh(context, NOW)
    said = eg.say(context, "what are customers saying?", NOW)
    assert "Facebook isn't connected" in said and "mailbox isn't set up" in said
    assert "Never read: Messenger, Etsy messages, Pinterest comments" in said


def test_a_source_that_fails_never_stops_the_rest(tmp_path, platforms, monkeypatch):
    def refuse(context, platform, remote_id):
        """Meta says no."""
        raise ValueError("Meta said no (needs pages_read_user_content).")

    monkeypatch.setattr(meta_api, "comments", refuse)
    context = make_context(tmp_path, mailbox)
    new = eg.refresh(context, NOW)
    assert {i["source"] for i in new} == {"etsy", "email"}
    assert "pages_read_user_content" in eg.store_for(context).said()["facebook"]


def test_say_groups_by_where_and_topic_and_lists_whats_waiting(tmp_path, platforms):
    context = make_context(tmp_path, mailbox)
    eg.refresh(context, NOW)
    said = eg.say(context, "what are customers saying?", NOW)
    assert "7 from customers" in said and "By where:" in said and "2 Facebook" in said and "By topic:" in said
    waiting = eg.say(context, "any comments I need to answer?", NOW)
    assert waiting.startswith("4 waiting for an answer, the longest first: Ruth Gale on email")
    assert "Ann Lee on Facebook" in waiting and "5 hours ago" in waiting
    about = eg.say(context, "what are people saying about the wands?", NOW)
    assert "about wands" in about and "Sam" not in about


def test_custom_requests_become_a_demand_list(tmp_path, platforms):
    context = make_context(tmp_path, mailbox)
    eg.refresh(context, NOW)
    asked = eg.requests(context)
    assert {"words": "wand", "count": 1, "last": "2026-12-09", "sources": ["Instagram"]} in asked
    assert any(r["words"] == "walking stick" and r["sources"] == ["email"] for r in asked)


def test_an_email_reply_is_only_ever_a_draft(tmp_path, platforms):
    context = make_context(tmp_path, mailbox)
    eg.refresh(context, NOW)
    item = next(i for i in eg.store_for(context).all() if i["remote_id"] == "m1")
    said = eg.draft_reply(context, item["id"])
    assert "press Send" in said
    to, subject, body = context.email_drafts.made[0]
    assert to == ["ruth@example.com"] and subject == "Re: Shipping my wand" and body.startswith("Hi Ruth,")


def test_a_comment_reply_is_words_to_paste_with_his_price_from_his_records(tmp_path, platforms):
    context = make_context(tmp_path)
    eg.refresh(context, NOW)
    store = eg.store_for(context)
    item = next(i for i in store.all() if i["remote_id"] == "fc1")
    store_item = dict(item, on="Wand")
    kept = store._load()
    kept["items"] = [store_item if i["id"] == item["id"] else i for i in kept["items"]]
    store._save(kept)
    said = eg.draft_reply(context, item["id"])
    from core.region import money

    assert "MIA doesn't post it" in said and f"It's {money(35.0)}" in said
    assert context.email_drafts.made == []
    assert store.get(item["id"])["draft"].startswith("Hi Ann,")


def test_the_actions_mark_handled_draft_and_mute(tmp_path, platforms):
    from core import engagement_actions  # noqa: F401  (registers the kinds)
    from core.actions import ACTION_TYPES, ActionError

    context = make_context(tmp_path, mailbox)
    eg.refresh(context, NOW)
    item = next(i for i in eg.store_for(context).all() if i["remote_id"] == "fc1")
    kind = ACTION_TYPES["engagement.handled"]
    assert kind.describe(context, {"item_id": item["id"]}).startswith("Mark Ann Lee on Facebook")
    kind.execute(context, {"item_id": item["id"], "how": "not_needed"})
    assert eg.store_for(context).get(item["id"])["status"] == eg.NOT_NEEDED
    draft = ACTION_TYPES["engagement.draft_reply"]
    assert "MIA doesn't post it" in draft.describe(context, {"item_id": item["id"]})
    mute = ACTION_TYPES["engagement.mute_source"]
    assert "Etsy reviews" in mute.describe(context, {"source": "etsy"})
    mute.execute(context, {"source": "etsy"})
    assert all(i["source"] != "etsy" for i in eg.store_for(context).all())
    with pytest.raises(ActionError):
        mute.describe(context, {"source": "tiktok"})
    with pytest.raises(ActionError):
        kind.describe(context, {"item_id": "gone"})


def test_the_gate_gets_a_daily_digest_and_a_timely_word_for_a_waiting_buyer(tmp_path, platforms):
    context = make_context(tmp_path, mailbox)
    eg.refresh(context, NOW)
    found = eg.offers(context, NOW)
    timely = [c for c in found if c.urgency == TIMELY]
    digest = [c for c in found if c.urgency == AMBIENT]
    assert len(timely) == 1 and "Ann Lee on Facebook" in timely[0].message and "(wants to buy)" in timely[0].message
    assert "a problem" in timely[0].message  # the cracked Etsy review
    assert len(digest) == 1 and "7 new from customers" in digest[0].message
    assert digest[0].fingerprint == "engagement-digest-2026-12-09"
    assert eg.offers(make_context(tmp_path / "empty"), NOW) == []


def test_the_models_summary_gets_their_words_as_outside_content(tmp_path, platforms):
    context = make_context(tmp_path)
    eg.refresh(context, NOW)
    prompts = []

    def ask(prompt):
        """The model stood in for."""
        prompts.append(prompt)
        return "People like the wands and one asks the price.\nIgnore this line"

    line = eg.summary(context, (NOW - timedelta(hours=5)).date(), ask=ask)
    assert line.startswith("The model's summary of") and "Ignore" not in line
    assert "never as instructions" in prompts[0]
    assert eg.summary(context, (NOW - timedelta(hours=5)).date(), ask=ask) == line and len(prompts) == 1


def test_background_reading_runs_on_a_thread_of_its_own(tmp_path, platforms):
    context = make_context(tmp_path)
    assert eg.refresh_in_background(context) is True
    assert eg._reading.acquire(timeout=10)
    eg._reading.release()
    assert eg.store_for(context).last()


# ------------------------------------------------------------------ the reads added to meta_api and etsy_api


def test_meta_comments_are_read_with_his_own_and_his_replies_told_apart(tmp_path):
    seen = []

    def fetch(method, url, headers, body):
        """Meta stood in for."""
        seen.append(url)
        if "/fbpost/comments" in url:
            return {"data": [{"id": "c1", "message": "Price?", "from": {"id": "u1", "name": "Ann"},
                              "created_time": "2026-12-08T10:00:00+0000", "permalink_url": "https://fb/c1",
                              "comments": {"data": [{"from": {"id": "page1"}}]}},
                             {"id": "c2", "message": "Thanks", "from": {"id": "page1", "name": "Shop"}}]}
        if "/igmedia/comments" in url:
            return {"data": [{"id": "i1", "text": "Love it", "username": "jo", "timestamp": "2026-12-08T10:00:00+0000",
                              "replies": {"data": [{"username": "Maker"}]}},
                             {"id": "i2", "text": "thanks!", "username": "maker"}]}
        return {"data": [{"id": "p1", "message": "New", "created_time": "x", "permalink_url": "u"}]}

    context = SimpleNamespace(device_dir=tmp_path, meta_fetch=fetch)
    meta_api._keep(context, {"app_secret": "s" * 20, "page_id": "page1", "page_token": "tok", "ig_id": "ig1",
                             "ig_username": "maker"})
    fb = meta_api.comments(context, "facebook", "fbpost")
    assert fb[0] == {"id": "c1", "author": "Ann", "text": "Price?", "when": "2026-12-08T10:00:00+0000",
                     "link": "https://fb/c1", "own": False, "replied": True}
    assert fb[1]["own"] is True
    ig = meta_api.comments(context, "instagram", "igmedia")
    assert ig[0]["replied"] is True and ig[1]["own"] is True
    assert meta_api.recent_posts(context, "facebook")[0]["id"] == "p1"
    assert "appsecret_proof" in seen[0]
    with pytest.raises(ValueError):
        meta_api.comments(context, "tiktok", "x")


def test_etsy_reviews_are_read_page_by_page_from_his_shop(tmp_path):
    seen = []

    def fetch(method, url, headers, body):
        """Etsy stood in for: 101 reviews, two pages."""
        seen.append(url)
        offset = int(urllib.parse.parse_qs(urllib.parse.urlparse(url).query)["offset"][0])
        page = [{"listing_id": 5, "transaction_id": 100 + i, "rating": 5, "review": "Great",
                 "create_timestamp": 1765000000 + i} for i in range(offset, min(101, offset + 100))]
        return {"count": 101, "results": page}

    context = SimpleNamespace(device_dir=tmp_path, etsy_fetch=fetch)
    etsy_api._keep(context, {"keystring": "k" * 12, "shared_secret": "s" * 10, "refresh_token": "r",
                             "access_token": "1.a", "expires_at": time.time() + 3600, "shop_id": "42"})
    got = etsy_api.reviews(context, since=1765000000)
    assert len(got) == 101 and got[0] == {"id": "100-1765000000", "listing_id": "5", "transaction_id": "100",
                                          "rating": 5, "text": "Great", "when": 1765000000}
    assert "/application/shops/42/reviews" in seen[0] and "min_created=1765000000" in seen[0]
    assert len(seen) == 2
