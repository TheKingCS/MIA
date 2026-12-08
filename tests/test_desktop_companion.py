"""
tests.test_desktop_companion
==============================

MIA OS's desktop companion (D2, gui/desktop_companion.py), its pure parts: only her own pages open, signed in through
the address's fragment, with Talk opened by `?talk=`; nothing without her runtime; and the Talk panel's place at the
right edge above the taskbar; her live stream read for the orb (only presence events, in pieces of any size,
signed in on this computer only) and said in the pages' own words.
"""

from __future__ import annotations

from gui import desktop_companion as c

SESSION = {"url": "http://127.0.0.1:8765", "token": "t0ken"}


def test_her_page_opens_signed_in_and_talk_opens_with_the_words():
    """A page of hers gets her address and the token; Ask adds ?talk= (or &talk= after a query)."""
    assert c.page_url(SESSION, "projects.html") == "http://127.0.0.1:8765/web/projects.html#token=t0ken"
    assert c.page_url(SESSION, "index.html", talk="what's due?") == \
        "http://127.0.0.1:8765/web/index.html?talk=what%27s%20due%3F#token=t0ken"
    assert c.page_url(SESSION, "hub.html?area=garage", talk="") == \
        "http://127.0.0.1:8765/web/hub.html?area=garage&talk=#token=t0ken"


def test_nothing_opens_that_isn_t_hers_or_without_her_runtime():
    """Another site, an absolute path, '..' or a script address never open; nor anything with no session."""
    for bad in ("https://example.com", "/etc/passwd", "../x.html", "javascript:alert(1)", "file:x", "", None):
        assert c.page_url(SESSION, bad) is None, bad
    assert c.page_url(None, "projects.html") is None
    assert c.page_url({"url": "http://example.com", "token": "t"}, "projects.html") is None


def test_the_talk_panel_sits_at_the_right_edge_above_the_taskbar():
    """On a 1920x1080 screen: 440 wide, 12 from the right and top, leaving the taskbar's room."""
    assert c.talk_geometry(0, 0, 1920, 1080) == (1920 - 440 - 12, 12, 440, 1080 - 64 - 24)
    x, y, w, h = c.talk_geometry(100, 0, 300, 400)
    assert w <= 300 - 24 and x + w <= 400


def test_her_live_stream_is_opened_signed_in_on_this_computer_only():
    """The orb's source is her own /api/live with her token; nothing without a session, a token or a local server."""
    assert c.live_url(SESSION) == "http://127.0.0.1:8765/api/live?token=t0ken"
    assert c.live_url({"url": "http://127.0.0.1:8765/", "token": "a b"}) == "http://127.0.0.1:8765/api/live?token=a%20b"
    assert c.live_url(None) is None
    assert c.live_url({"url": "http://127.0.0.1:8765"}) is None
    assert c.live_url({"url": "http://example.com", "token": "t"}) is None


def test_the_live_reader_finds_presence_events_in_pieces_of_any_size():
    """Only presence events come out, each when its blank line arrives, however the bytes are split."""
    stream = (b'event: state\ndata: {"version": 4}\n\n: ping\n\n'
              b'event: presence\ndata: {"state": "thinking", "detail": "Reading your library"}\n\n'
              b'event: presence\r\ndata: {"state": "idle", "detail": ""}\r\n\r\n')
    whole = c.LiveReader().feed(stream)
    assert whole == [("thinking", "Reading your library"), ("idle", "")]
    reader, out = c.LiveReader(), []
    for i in range(len(stream)):
        out += reader.feed(stream[i:i + 1])
    assert out == whole


def test_a_broken_presence_event_is_skipped_not_raised():
    """Data that isn't JSON says nothing; the next good event still comes through."""
    reader = c.LiveReader()
    assert reader.feed(b"event: presence\ndata: {not json\n\n") == []
    assert reader.feed(b'event: presence\ndata: ["a list"]\n\n') == []
    assert reader.feed(b'event: presence\ndata: {"state": "working"}\n\n') == [("working", "")]


def test_the_orb_says_what_she_is_doing_in_the_pages_own_words():
    """The state's label from core/orb_state.LOOK, with what a lookup is for; off says she isn't running."""
    assert c.presence_words("thinking", "Reading your library") == "Thinking · Reading your library"
    assert c.presence_words("idle") == "Here"
    assert c.presence_words("something-new") == "Here"
    assert c.presence_words(c.OFF) == "MIA isn't running"
