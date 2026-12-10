"""Meta publishing (core/meta_api.py) with Meta stood in for: his own app's keys kept sealed, Facebook Login's state
checked once, the Page and its Instagram account found, photos, carousels and Reels published by Meta's published
flows, insights read, and TikTok, Marketplace, Etsy or Reddit never published."""

import json
import urllib.parse
from types import SimpleNamespace

import pytest

from core import at_rest, meta_api

APP_ID, SECRET = "1234567890", "abcdef0123456789abcdef0123456789"


class FakeMeta:
    """A stand-in for Meta: answers by the first matching (method, piece of the URL) route, and keeps every call."""

    def __init__(self, routes):
        """`routes`: [(method, url piece, answer or a list of answers used in turn)]."""
        self.routes = [[m, piece, list(a) if isinstance(a, list) else [a]] for m, piece, a in routes]
        self.calls = []

    def __call__(self, method, url, headers, body=None):
        """One request: recorded, and the matching route's next answer given back."""
        self.calls.append((method, url, headers, body))
        for m, piece, answers in self.routes:
            if m == method and piece in url:
                return answers.pop(0) if len(answers) > 1 else answers[0]
        raise AssertionError(f"unexpected call {method} {url}")

    def urls(self, method=None):
        """Every URL called (by method)."""
        return [u for m, u, _, _ in self.calls if method in (None, m)]


def context(tmp_path, fake=None):
    """A context whose device folder is the test's, with Meta stood in for."""
    return SimpleNamespace(device_dir=tmp_path, config=None, meta_fetch=fake)


def connected(tmp_path, fake, ig=True):
    """A context already signed in to one Page (with Instagram when `ig`)."""
    ctx = context(tmp_path, fake)
    meta_api._keep(ctx, {"app_id": APP_ID, "app_secret": SECRET, "page_id": "55", "page_name": "Shop",
                         "page_token": "PAGETOKEN", "ig_id": "77" if ig else ""})
    return ctx


@pytest.fixture(autouse=True)
def no_waiting(monkeypatch):
    """Polling never sleeps in a test."""
    monkeypatch.setattr(meta_api, "_sleep", lambda s: None)


def test_keys_are_checked_and_kept_sealed_never_shown(tmp_path):
    ctx = context(tmp_path)
    with pytest.raises(ValueError):
        meta_api.set_keys(ctx, "abc", SECRET)
    with pytest.raises(ValueError):
        meta_api.set_keys(ctx, APP_ID, "short")
    meta_api.set_keys(ctx, APP_ID, SECRET)
    raw = (tmp_path / "meta_key.json").read_text(encoding="utf-8")
    assert raw.startswith(at_rest.PREFIX) and SECRET not in raw
    shown = json.dumps(meta_api.state(ctx))
    assert SECRET not in shown and meta_api.state(ctx)["has_keys"] and not meta_api.connected(ctx)


def test_the_sign_in_link_carries_his_app_the_callback_and_a_state(tmp_path):
    ctx = context(tmp_path)
    with pytest.raises(ValueError):
        meta_api.authorize_url(ctx)
    meta_api.set_keys(ctx, APP_ID, SECRET)
    url = meta_api.authorize_url(ctx)
    query = urllib.parse.parse_qs(urllib.parse.urlparse(url).query)
    assert url.startswith(meta_api.DIALOG) and query["client_id"] == [APP_ID]
    assert query["redirect_uri"] == [meta_api.CALLBACK] and "instagram_content_publish" in query["scope"][0]
    assert len(query["state"][0]) > 20


def sign_in_fake(pages):
    """Meta answering a sign-in: a short token, a long one, then these Pages, and an Instagram username."""
    return FakeMeta([("GET", "fb_exchange_token", {"access_token": "LONG", "expires_in": 5184000}),
                     ("GET", "/oauth/access_token", {"access_token": "SHORT"}),
                     ("GET", "/me/accounts", {"data": pages}),
                     ("GET", "/77?", {"username": "shopgram"})])


def test_finishing_the_sign_in_finds_his_page_and_instagram(tmp_path):
    fake = sign_in_fake([{"id": "55", "name": "My Shop", "access_token": "PAGETOKEN",
                          "instagram_business_account": {"id": "77"}}])
    ctx = context(tmp_path, fake)
    meta_api.set_keys(ctx, APP_ID, SECRET)
    state_value = urllib.parse.parse_qs(urllib.parse.urlparse(meta_api.authorize_url(ctx)).query)["state"][0]
    with pytest.raises(ValueError):
        meta_api.finish(ctx, "code", "not-the-state")
    state_value = urllib.parse.parse_qs(urllib.parse.urlparse(meta_api.authorize_url(ctx)).query)["state"][0]
    said = meta_api.finish(ctx, "code", state_value)
    assert "My Shop" in said and "@shopgram" in said and meta_api.connected(ctx)
    shown = meta_api.state(ctx)
    assert shown["page"] == "My Shop" and shown["instagram"] == "shopgram" and "PAGETOKEN" not in json.dumps(shown)
    with pytest.raises(ValueError):
        meta_api.finish(ctx, "code", state_value)  # a state is used once
    assert "LONG" in fake.urls()[2]  # the Pages were read with the long-lived token


def test_with_several_pages_he_chooses_one(tmp_path):
    fake = sign_in_fake([{"id": "55", "name": "Shop", "access_token": "T1"},
                         {"id": "66", "name": "Other", "access_token": "T2"}])
    ctx = context(tmp_path, fake)
    meta_api.set_keys(ctx, APP_ID, SECRET)
    state_value = urllib.parse.parse_qs(urllib.parse.urlparse(meta_api.authorize_url(ctx)).query)["state"][0]
    assert "Choose" in meta_api.finish(ctx, "c", state_value) and not meta_api.connected(ctx)
    assert {p["name"] for p in meta_api.state(ctx)["pages"]} == {"Shop", "Other"}
    with pytest.raises(ValueError):
        meta_api.choose_page(ctx, "99")
    assert "Other" in meta_api.choose_page(ctx, "66") and meta_api.connected(ctx)


def test_an_instagram_reel_is_uploaded_polled_and_published(tmp_path):
    video = tmp_path / "vertical.mp4"
    video.write_bytes(b"fake mp4 bytes")
    fake = FakeMeta([("POST", "/77/media_publish", {"id": "MEDIA1"}),
                     ("POST", "/77/media", {"id": "C1", "uri": "https://rupload.facebook.com/ig-api-upload/x/C1"}),
                     ("POST", "rupload.facebook.com", {"success": True}),
                     ("GET", "/C1?", [{"status_code": "IN_PROGRESS"}, {"status_code": "FINISHED"}]),
                     ("GET", "/MEDIA1?", {"permalink": "https://instagram.com/reel/abc"})])
    got = meta_api.publish(connected(tmp_path, fake), "instagram", [str(video)], "Words")
    assert got == {"id": "MEDIA1", "url": "https://instagram.com/reel/abc"}
    method, url, headers, body = next(c for c in fake.calls if "rupload" in c[1])
    assert headers["Authorization"] == "OAuth PAGETOKEN" and headers["file_size"] == str(len(body))
    container = urllib.parse.parse_qs(fake.calls[0][3].decode())
    assert container["media_type"] == ["REELS"] and container["upload_type"] == ["resumable"]
    assert container["appsecret_proof"] == [meta_api._proof("PAGETOKEN", SECRET)]
    assert len([u for u in fake.urls("GET") if "/C1?" in u]) == 2


def test_an_instagram_container_that_errors_is_said(tmp_path):
    video = tmp_path / "v.mp4"
    video.write_bytes(b"x")
    fake = FakeMeta([("POST", "/77/media", {"id": "C1"}), ("POST", "rupload", {"success": True}),
                     ("GET", "/C1?", {"status_code": "ERROR"})])
    with pytest.raises(ValueError, match="couldn't process"):
        meta_api.publish(connected(tmp_path, fake), "instagram", [str(video)], "w")


def test_several_photos_go_to_instagram_as_a_carousel(tmp_path):
    photos = []
    for i in range(3):
        p = tmp_path / f"p{i}.jpg"
        p.write_bytes(b"jpg")
        photos.append(str(p))
    fake = FakeMeta([("POST", "/55/photos", {"id": "PH"}),
                     ("GET", "/PH?", {"images": [{"source": "https://scontent.example/ph.jpg"}]}),
                     ("POST", "/77/media_publish", {"id": "M9"}),
                     ("POST", "/77/media", [{"id": "K1"}, {"id": "K2"}, {"id": "K3"}, {"id": "CAR"}]),
                     ("GET", "/CAR?", {"status_code": "FINISHED"}),
                     ("GET", "/M9?", {"permalink": "https://instagram.com/p/x"})])
    got = meta_api.publish(connected(tmp_path, fake), "instagram", photos, "Carousel words")
    assert got["id"] == "M9"
    carousel = [urllib.parse.parse_qs(c[3].decode()) for c in fake.calls if c[1].endswith("/77/media")][-1]
    assert carousel["media_type"] == ["CAROUSEL"] and carousel["children"] == ["K1,K2,K3"]
    unpublished = [c for c in fake.calls if c[1].endswith("/55/photos")]
    assert len(unpublished) == 3 and all(b'name="published"\r\n\r\nfalse' in c[3] for c in unpublished)


def test_a_page_photo_and_a_page_reel_are_published(tmp_path):
    photo, video = tmp_path / "a.jpg", tmp_path / "r.mp4"
    photo.write_bytes(b"jpg")
    video.write_bytes(b"mp4")
    fake = FakeMeta([("POST", "/55/photos", {"id": "1", "post_id": "55_1"}),
                     ("POST", "/55/video_reels", [{"video_id": "V1", "upload_url": "https://rupload.facebook.com/v/V1"},
                                                  {"success": True}]),
                     ("POST", "rupload", {"success": True})])
    ctx = connected(tmp_path, fake)
    assert meta_api.publish(ctx, "facebook", [str(photo)], "Hi")["url"] == "https://www.facebook.com/55_1"
    assert b'name="message"\r\n\r\nHi' in fake.calls[0][3]
    reel = meta_api.publish(ctx, "facebook", [str(video)], "Reel words")
    assert reel["id"] == "V1"
    finish = urllib.parse.parse_qs(fake.calls[-1][3].decode())
    assert finish["upload_phase"] == ["finish"] and finish["video_state"] == ["PUBLISHED"]


def test_tiktok_marketplace_etsy_and_reddit_are_never_published(tmp_path):
    photo = tmp_path / "a.jpg"
    photo.write_bytes(b"jpg")
    fake = FakeMeta([])
    for platform in ("tiktok", "marketplace", "etsy", "reddit"):
        with pytest.raises(ValueError, match="posted by you"):
            meta_api.publish(connected(tmp_path, fake), platform, [str(photo)], "x")
    assert fake.calls == []


def test_publishing_without_a_connection_or_instagram_is_said(tmp_path):
    photo = tmp_path / "a.jpg"
    photo.write_bytes(b"jpg")
    with pytest.raises(ValueError, match="Connect"):
        meta_api.publish(context(tmp_path, FakeMeta([])), "facebook", [str(photo)], "x")
    with pytest.raises(ValueError, match="Instagram"):
        meta_api.publish(connected(tmp_path, FakeMeta([]), ig=False), "instagram", [str(photo)], "x")


def test_insights_and_quota_are_read_without_guessing(tmp_path):
    fake = FakeMeta([("GET", "/M1/insights", {"data": [{"name": "reach", "values": [{"value": 120}]},
                                                       {"name": "likes", "total_value": {"value": 9}}]}),
                     ("GET", "content_publishing_limit", {"data": [{"quota_usage": 4, "config": {"quota_total": 50}}]})])
    ctx = connected(tmp_path, fake)
    assert meta_api.insights(ctx, "instagram", "M1") == {"reach": 120, "likes": 9}
    assert meta_api.quota(ctx) == {"used": 4, "limit": 50}


def test_disconnecting_forgets_the_keys_and_tokens(tmp_path):
    ctx = connected(tmp_path, FakeMeta([]))
    meta_api.forget(ctx)
    assert meta_api.load(tmp_path / "meta_key.json") == {} and not meta_api.connected(ctx)
