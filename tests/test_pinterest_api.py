"""
tests.test_pinterest_api
==========================

His Pinterest account connected with his own app (core/pinterest_api.py): the app's keys kept sealed and checked,
Pinterest's sign-in asked with a state only MIA's Connect made and used once, the code exchanged with the app's
Basic credentials, a token refreshed when it runs out, boards listed and made, an image Pin and a video Pin
(registered, uploaded, polled, then made with its cover), a Pin's analytics read, the app's Trial or Standard access
told when Pinterest shows it, and `publish` answering a queue {ok, remote_id, url, error}. A stand-in answers for
Pinterest: nothing reaches the network.
"""

from __future__ import annotations

import base64
import json
import time
import urllib.parse
from datetime import date

import pytest

from core import pinterest_api as pin
from tests.engine_world import build_world


class _Pinterest:
    """A stand-in for Pinterest's API v5: tokens, his account, boards, Pins, media and analytics."""

    def __init__(self) -> None:
        """Two boards; Standard access unless `trial` is set."""
        self.calls, self.trial, self.media_status = [], False, ["registered", "processing", "succeeded"]
        self.boards = [{"id": "11", "name": "Woodwork", "privacy": "PUBLIC"}]
        self.pins = []

    def __call__(self, method, url, headers, body):
        """One request: its answer, or Pinterest's refusal."""
        self.calls.append((method, url, headers, body))
        path = urllib.parse.urlparse(url).path
        sandbox = url.startswith(pin.SANDBOX)
        if path.endswith("/oauth/token"):
            assert headers["Authorization"] == "Basic " + base64.b64encode(b"1234567:shh-secret").decode()
            form = dict(urllib.parse.parse_qsl(body.decode()))
            if form["grant_type"] == "authorization_code":
                assert form["code"] == "the-code" and form["redirect_uri"].endswith("/api/business/pinterest/callback")
                return {"access_token": "tokA", "refresh_token": "refresh1", "expires_in": 2592000}
            return {"access_token": "tokB", "expires_in": 2592000}
        if path.endswith("/user_account"):
            return {"username": "maker_shop", "account_type": "BUSINESS"}
        if method == "GET" and path.endswith("/boards"):
            query = dict(urllib.parse.parse_qsl(urllib.parse.urlparse(url).query))
            if "bookmark" not in query:
                return {"items": self.boards[:1], "bookmark": "b2"}
            return {"items": self.boards[1:], "bookmark": None}
        if method == "POST" and path.endswith("/boards"):
            made = json.loads(body)
            self.boards.append({"id": "12", "name": made["name"], "privacy": made["privacy"]})
            return {"id": "12", "name": made["name"]}
        if method == "POST" and path.endswith("/pins"):
            if self.trial and not sandbox:
                raise pin.PinterestError("Pinterest said no (Apps with Trial access may only create Pins in the "
                                         "sandbox).", 403)
            self.pins.append((json.loads(body), headers, sandbox))
            return {"id": "9001"}
        if method == "POST" and path.endswith("/media"):
            return {"media_id": "m55", "upload_url": "https://upload.example/video",
                    "upload_parameters": {"key": "abc", "policy": "p"}}
        if method == "GET" and "/media/" in path:
            return {"media_id": "m55", "status": self.media_status.pop(0)}
        if path.endswith("/pins/9001/analytics"):
            query = dict(urllib.parse.parse_qsl(urllib.parse.urlparse(url).query))
            assert query["metric_types"] == "IMPRESSION,SAVE,OUTBOUND_CLICK"
            return {"all": {"summary_metrics": {"IMPRESSION": 340, "SAVE": 12, "OUTBOUND_CLICK": 7}}}
        raise AssertionError(url)


@pytest.fixture
def world(tmp_path, monkeypatch):
    """The engine's world with the stand-in Pinterest and an upload stand-in."""
    w = build_world(tmp_path, monkeypatch)
    w.pinterest = w.pinterest_fetch = _Pinterest()
    w.uploaded = []
    w.pinterest_upload = lambda url, fields, path: w.uploaded.append((url, dict(fields), path.name))
    return w


def _connect(world) -> str:
    """Keys entered, Connect pressed, and Pinterest's redirect answered."""
    pin.set_keys(world, "1234567", "shh-secret")
    url = pin.authorize_url(world)
    state = dict(urllib.parse.parse_qsl(urllib.parse.urlparse(url).query))["state"]
    return pin.finish(world, "the-code", state)


def test_keys_are_checked_kept_sealed_and_never_shown(world):
    with pytest.raises(ValueError, match="app id"):
        pin.set_keys(world, "abc", "secret")
    with pytest.raises(ValueError, match="secret"):
        pin.set_keys(world, "1234567", "")
    pin.set_keys(world, "1234567", "shh-secret")
    shown = pin.state(world)
    assert shown["has_keys"] and not shown["connected"] and "shh-secret" not in json.dumps(shown)
    assert shown["access"] == "unknown" and "Trial access" in shown["access_said"]


def test_connecting_asks_pinterest_with_a_state_used_once(world):
    pin.set_keys(world, "1234567", "shh-secret")
    url = pin.authorize_url(world)
    assert url.startswith(pin.AUTHORIZE)
    query = dict(urllib.parse.parse_qsl(urllib.parse.urlparse(url).query))
    assert query["scope"] == "boards:read,boards:write,pins:read,pins:write,user_accounts:read"
    assert query["client_id"] == "1234567" and query["response_type"] == "code"
    with pytest.raises(ValueError, match="didn't come from MIA"):
        pin.finish(world, "the-code", "forged")
    url = pin.authorize_url(world)
    state = dict(urllib.parse.parse_qsl(urllib.parse.urlparse(url).query))["state"]
    assert pin.finish(world, "the-code", state) == "Connected to Pinterest as maker_shop."
    assert pin.connected(world) and pin.state(world)["account"] == "maker_shop"
    with pytest.raises(ValueError):
        pin.finish(world, "the-code", state)  # used once


def test_a_token_past_its_time_is_refreshed_and_the_refresh_token_kept(world):
    _connect(world)
    pin._update(world, expires_at=time.time() - 5)
    assert [b["name"] for b in pin.boards(world)] == ["Woodwork"]
    kept = pin.load(pin._path(world))
    assert kept["access_token"] == "tokB" and kept["refresh_token"] == "refresh1"


def test_boards_are_listed_every_page_and_one_is_made_by_name(world):
    _connect(world)
    world.pinterest.boards.append({"id": "13", "name": "Fantasy goods", "privacy": "PUBLIC"})
    assert [b["id"] for b in pin.boards(world)] == ["11", "13"]
    assert pin.board_id(world, "fantasy GOODS") == "13"
    assert pin.board_id(world, "Holiday gifts") == "12"
    assert world.pinterest.boards[-1]["name"] == "Holiday gifts"


def test_an_image_pin_carries_its_words_link_alt_text_and_image(world, tmp_path):
    _connect(world)
    image = tmp_path / "wand.jpg"
    image.write_bytes(b"\xff\xd8 picture")
    made = pin.create_image_pin(world, "11", image, "Oak wand " * 20, "Hand-carved.", "https://shop.example/wand",
                                "A carved oak wand")
    assert made == {"id": "9001", "url": "https://www.pinterest.com/pin/9001/"}
    body, headers, sandbox = world.pinterest.pins[0]
    assert len(body["title"]) <= pin.TITLE_MAX and body["link"] == "https://shop.example/wand"
    assert body["alt_text"] == "A carved oak wand" and body["board_id"] == "11"
    assert body["media_source"] == {"source_type": "image_base64", "content_type": "image/jpeg",
                                    "data": base64.b64encode(b"\xff\xd8 picture").decode()}
    assert headers["Authorization"] == "Bearer tokA" and not sandbox
    assert pin.access(world) == "standard"


def test_a_video_pin_is_registered_uploaded_polled_and_made_with_its_cover(world, tmp_path):
    _connect(world)
    video, cover = tmp_path / "turning.mp4", tmp_path / "cover.png"
    video.write_bytes(b"video")
    cover.write_bytes(b"png")
    waits = []
    made = pin.create_video_pin(world, "11", video, cover, "Turning a bowl", sleep=waits.append)
    assert made["id"] == "9001" and len(waits) == 2
    assert world.uploaded == [("https://upload.example/video", {"key": "abc", "policy": "p"}, "turning.mp4")]
    source = world.pinterest.pins[0][0]["media_source"]
    assert source["source_type"] == "video_id" and source["media_id"] == "m55"
    assert source["cover_image_content_type"] == "image/png" and source["cover_image_data"]
    world.pinterest.media_status = ["failed"]
    with pytest.raises(pin.PinterestError, match="couldn't process"):
        pin.create_video_pin(world, "11", video, sleep=waits.append)


def test_trial_access_is_told_and_writes_go_to_the_sandbox_with_its_token(world, tmp_path):
    _connect(world)
    world.pinterest.trial = True
    image = tmp_path / "wand.jpg"
    image.write_bytes(b"jpg")
    with pytest.raises(pin.PinterestError, match="Trial access"):
        pin.create_image_pin(world, "11", image, "Wand")
    assert pin.access(world) == "trial" and "sandbox" in pin.state(world)["access_said"]
    kept = pin.load(pin._path(world))
    kept["sandbox_token"] = "sandbox-tok"
    pin._keep(world, kept)
    assert pin.create_image_pin(world, "11", image, "Wand")["id"] == "9001"
    body, headers, sandbox = world.pinterest.pins[0]
    assert sandbox and headers["Authorization"] == "Bearer sandbox-tok"


def test_a_pins_analytics_are_its_impressions_saves_and_outbound_clicks(world):
    _connect(world)
    got = pin.pin_analytics(world, "9001", days=30, today=date(2026, 12, 9))
    assert got == {"impressions": 340, "saves": 12, "outbound_clicks": 7, "start": "2026-11-09", "end": "2026-12-09"}


def test_publish_answers_a_queue_with_ok_remote_id_url_and_error(world, tmp_path):
    image = tmp_path / "grimoire.jpg"
    image.write_bytes(b"jpg")
    post = {"media_paths": [str(image)], "text": "Leather grimoire\nHand-bound.", "link": "https://shop.example/g",
            "board": "Woodwork"}
    assert pin.publish(world, post) == {"ok": False, "remote_id": "", "url": "",
                                        "error": "Connect your Pinterest account first."}
    _connect(world)
    assert pin.publish(world, post) == {"ok": True, "remote_id": "9001", "url": "https://www.pinterest.com/pin/9001/",
                                        "error": ""}
    body = world.pinterest.pins[0][0]
    assert body["title"] == "Leather grimoire" and body["alt_text"] == "Leather grimoire"
    assert pin.publish(world, {"media_paths": [], "board": "Woodwork"})["error"] == "A Pin needs a picture or a video."
    odd = tmp_path / "notes.txt"
    odd.write_text("x")
    assert "isn't a picture or a video" in pin.publish(world, {**post, "media_paths": [str(odd)]})["error"]


def test_forgetting_lets_pinterest_go(world):
    _connect(world)
    assert "signed out" in pin.forget(world)
    assert not pin.connected(world) and not pin.state(world)["has_keys"]
