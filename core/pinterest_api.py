"""
core.pinterest_api
====================

His goods pinned to his Pinterest business account with his own Pinterest developer app (API v5), modelled on
core/etsy_api.py: his app, his sign-in, his boards.

**Connecting** (his steps, once): he makes an app at Pinterest's developer site (developers.pinterest.com, My apps,
Connect app) with this redirect address, `CALLBACK` (MIA's own server on this PC), and enters its app id and app
secret on the page (`set_keys`, never an action: a proposal would show and keep them). Connect opens Pinterest's own
sign-in page (`authorize_url`: OAuth 2 with a state only MIA's Connect made, asking `SCOPES`: boards:read and
boards:write for his boards, pins:read and pins:write for his Pins, and user_accounts:read, which Pinterest asks for
reading his account and a Pin's analytics), and Pinterest sends him back to the callback, where the code is exchanged
for his tokens (`finish`, the app id and secret as HTTP Basic). The keys and tokens are kept sealed
(core/at_rest.seal) in the device's `pinterest_key.json`, never in an undoable change; a token past its time is
refreshed first (`_token`); forgetting removes them (`forget`).

**Trial and Standard access.** A new Pinterest app starts on Trial access: what it makes is a sandbox only he can
see (Pinterest's sandbox, `SANDBOX`, with the sandbox token from his app's page) until Pinterest grants Standard
access, which it does after reviewing a short demo video he records of the app at work (MIA posting a Pin from his
own records). MIA says which access the app has when it can tell (`access`): "standard" after a Pin is made on the
real API; "trial" when Pinterest refuses a write there saying the app is on trial or must use the sandbox, after
which writes go to the sandbox when he has entered its token (`set_keys(sandbox_token=...)`) and otherwise say what
to do; "unknown" before either.

**What it does** (each a small call through `_fetcher`, which a test replaces):
- `boards` (every page of them) and `create_board`;
- `create_image_pin`: title (100 characters at most), description (800), link to the product's listing, board, alt
  text (500), the image sent as base64 from his file;
- `create_video_pin`: the video registered (`POST /media`), uploaded to the address Pinterest gives with its form
  fields (`_upload`), its processing polled (`GET /media/{id}`) until it succeeded, then the Pin made with a cover
  image (base64 from his file, else a frame a second in);
- `pin_analytics`: a Pin's impressions, saves and outbound clicks over a window, for judging posts later.

`publish(context, post)` is what a publish queue calls: {media_paths, text, link, board (a board's name or id;
made when no board has that name), title, alt_text} in, {ok, remote_id, url, error} out; an image or a video by the
first file's type. Nothing is posted by MIA on her own here: whoever calls `publish` holds the person's yes.

Never tested against Pinterest itself from this repo: the calls follow Pinterest's published v5 API
(`/v5/oauth/token`, `/v5/boards`, `/v5/pins`, `/v5/media`, `/v5/pins/{id}/analytics`, `/v5/user_account`), and the
tests stand in for Pinterest. Whether Pinterest accepts a plain-http localhost redirect address for his app is his
app page's to say.
"""

from __future__ import annotations

import base64
import json
import mimetypes
import secrets
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid
from datetime import date, timedelta
from pathlib import Path
from typing import Callable, Optional

from core.at_rest import open_text, seal
from core.atomic_write import atomic_write_text
from core.logger import get_logger

log = get_logger(__name__)

API_VERSION = "v5"
API = f"https://api.pinterest.com/{API_VERSION}"
SANDBOX = f"https://api-sandbox.pinterest.com/{API_VERSION}"
AUTHORIZE = "https://www.pinterest.com/oauth/"
SCOPES = "boards:read,boards:write,pins:read,pins:write,user_accounts:read"
CALLBACK = "http://localhost:8765/api/business/pinterest/callback"  # the default port's: what to register at Pinterest
TITLE_MAX, DESCRIPTION_MAX, ALT_MAX = 100, 800, 500
MEDIA_POLLS, MEDIA_WAIT = 30, 4.0  # a video's processing checked this many times, this many seconds apart
VIDEO_TYPES = (".mp4", ".mov", ".m4v")
IMAGE_TYPES = (".jpg", ".jpeg", ".png", ".gif", ".webp")
TRIAL_WORDS = ("trial", "sandbox")


def callback(context) -> str:
    """The address Pinterest sends him back to: MIA's own server on this PC (its port from the config)."""
    config = getattr(context, "config", None)
    port = config.get("server.port", 8765) if config is not None else 8765
    return f"http://localhost:{port}/api/business/pinterest/callback"


def _path(context) -> Path:
    """The keys and tokens: the device's `pinterest_key.json` (sealed)."""
    from core.printer import _device

    return _device(context) / "pinterest_key.json"


def load(path: Path) -> dict:
    """What's kept ({} for nothing, or a file that won't open: open_text sets a sealed one aside)."""
    try:
        got = json.loads(open_text(path)) if Path(path).exists() else {}
    except Exception:  # noqa: BLE001 - keys that can't be read are no keys
        log.exception("Couldn't read the Pinterest keys")
        return {}
    return got if isinstance(got, dict) else {}


def _keep(context, data: dict) -> None:
    """Keeps the keys and tokens sealed, never as part of an undoable change (undo must never put back an old,
    rotated-out token, nor keep a copy of one in the change history)."""
    from core.undo_log import outside_undo

    path = _path(context)
    path.parent.mkdir(parents=True, exist_ok=True)
    with outside_undo():
        atomic_write_text(path, seal(json.dumps(data)))


def _update(context, **fields) -> dict:
    """Changes some of what's kept, read fresh first, only while he's still connected; returns what's kept now."""
    got = load(_path(context))
    if got.get("refresh_token"):
        got.update(fields)
        _keep(context, got)
    return got


def connected(context) -> bool:
    """Whether he's signed MIA in to his Pinterest account."""
    return bool(load(_path(context)).get("refresh_token"))


def access(context) -> str:
    """Which access his app has, as far as MIA can tell: "standard", "trial" or "unknown" (see the module's
    opening)."""
    return str(load(_path(context)).get("access") or "unknown")


def state(context) -> dict:
    """For the page: whether keys are kept, whether it's connected, the account's name, the app's access and what it
    means, and what was last said; never a key or token."""
    got = load(_path(context))
    kind = str(got.get("access") or "unknown")
    meaning = {"trial": "Trial access: Pins go to Pinterest's sandbox, seen only by you, until Pinterest grants "
                        "Standard access after your demo video.",
               "standard": "Standard access: Pins are public on your account.",
               "unknown": "Not known yet: new apps start on Trial access (sandbox Pins only you see) until Pinterest "
                          "grants Standard access after a demo video."}[kind if kind in ("trial", "standard")
                                                                         else "unknown"]
    return {"has_keys": bool(got.get("app_id")), "connected": bool(got.get("refresh_token")),
            "account": got.get("account", ""), "access": kind, "access_said": meaning,
            "has_sandbox_token": bool(got.get("sandbox_token")), "said": got.get("said", ""),
            "callback": callback(context)}


def set_keys(context, app_id: str, app_secret: str, sandbox_token: str = "") -> str:
    """Keeps his Pinterest app's id and secret (and, on Trial access, the sandbox token from his app's page); new keys
    forget any sign-in. ValueError for an id that isn't digits or a missing secret."""
    app_id, app_secret = str(app_id or "").strip(), str(app_secret or "").strip()
    sandbox_token = str(sandbox_token or "").strip()
    if not app_id.isdigit() or not 4 <= len(app_id) <= 32:
        raise ValueError("The app id is the number Pinterest shows for your app (My apps, then the app).")
    if not app_secret or len(app_secret) > 128 or any(c.isspace() for c in app_secret):
        raise ValueError("The app secret is on the same page as the app id (press Show).")
    if sandbox_token and (len(sandbox_token) > 512 or any(c.isspace() for c in sandbox_token)):
        raise ValueError("The sandbox token is one long string from your app's page, with no spaces.")
    kept = {"app_id": app_id, "app_secret": app_secret}
    if sandbox_token:
        kept["sandbox_token"] = sandbox_token
    _keep(context, kept)
    return "Kept your Pinterest app's keys. Press Connect To Pinterest to sign MIA in to your account."


def forget(context) -> str:
    """Lets Pinterest go: the keys and tokens, the file's older copy with them."""
    from core.atomic_write import prev_path

    path = _path(context)
    _keep(context, {})
    try:
        prev_path(path).unlink(missing_ok=True)
    except OSError:
        log.exception("Couldn't remove the Pinterest keys' older copy")
    return "MIA is signed out of Pinterest, and your app's keys are forgotten."


def authorize_url(context) -> str:
    """Pinterest's sign-in page for his account, with a fresh state kept for the callback (with when it was made: it
    lives ten minutes). ValueError without his app's keys."""
    got = load(_path(context))
    if not got.get("app_id"):
        raise ValueError("Enter your Pinterest app's id and secret first.")
    state_value = base64.urlsafe_b64encode(secrets.token_bytes(16)).rstrip(b"=").decode()
    got.update({"state": state_value, "state_at": time.time()})
    _keep(context, got)
    query = {"client_id": got["app_id"], "redirect_uri": callback(context), "response_type": "code",
             "scope": SCOPES, "state": state_value}
    return f"{AUTHORIZE}?{urllib.parse.urlencode(query)}"


# ------------------------------------------------------------------ reaching Pinterest


Fetch = Callable[[str, str, dict, Optional[bytes]], dict]


class PinterestError(ValueError):
    """Pinterest said no or didn't answer: its own message, and its HTTP status when it gave one."""

    def __init__(self, message: str, status: int = 0) -> None:
        """The message to say, and the status (0 when there wasn't one)."""
        super().__init__(message)
        self.status = status


def _fetch(method: str, url: str, headers: dict, body: Optional[bytes] = None) -> dict:
    """One request to Pinterest, its JSON back ({} for an empty answer); PinterestError with Pinterest's own message
    for a refusal or anything unexpected."""
    request = urllib.request.Request(url, data=body, method=method, headers=headers)
    try:
        with urllib.request.urlopen(request, timeout=60) as answer:
            data = answer.read(5_000_000)
    except urllib.error.HTTPError as problem:
        try:
            said = json.loads(problem.read(20000).decode("utf-8", "replace"))
            reason = said.get("message") or said.get("error_description") or said.get("error") or str(problem.code)
        except Exception:  # noqa: BLE001 - an answer that isn't JSON is said by its code
            reason = str(problem.code)
        raise PinterestError(f"Pinterest said no ({reason}).", problem.code) from None
    except (urllib.error.URLError, TimeoutError, OSError) as problem:
        raise PinterestError("I couldn't reach Pinterest: is the PC online?") from problem
    if not data.strip():
        return {}
    try:
        got = json.loads(data.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError):
        raise PinterestError("Pinterest's answer wasn't what I expected.") from None
    if not isinstance(got, dict):
        raise PinterestError("Pinterest's answer wasn't what I expected.")
    return got


def _fetcher(context) -> Fetch:
    """How to reach Pinterest: a test's stand-in, else the network."""
    return getattr(context, "pinterest_fetch", None) or _fetch


def _basic(got: dict) -> str:
    """The token request's HTTP Basic header: the app id and secret."""
    return "Basic " + base64.b64encode(f"{got['app_id']}:{got['app_secret']}".encode()).decode()


def _tokens(context, got: dict, form: dict) -> dict:
    """Asks Pinterest for tokens (a code exchanged, or a refresh) and keeps when they run out; a refresh that brings
    no new refresh token keeps the old one."""
    answer = _fetcher(context)("POST", f"{API}/oauth/token",
                               {"Authorization": _basic(got), "Content-Type": "application/x-www-form-urlencoded"},
                               urllib.parse.urlencode(form).encode())
    if not answer.get("access_token"):
        raise PinterestError("Pinterest didn't give MIA a sign-in.")
    got.update({"access_token": answer["access_token"],
                "refresh_token": answer.get("refresh_token") or got.get("refresh_token", ""),
                "expires_at": time.time() + float(answer.get("expires_in") or 3600) - 60})
    if not got["refresh_token"]:
        raise PinterestError("Pinterest didn't give MIA a sign-in that lasts.")
    return got


def finish(context, code: str, state_value: str) -> str:
    """The callback: the code exchanged for his tokens (the state must be the one sent, within ten minutes, and is
    used once), then his account's name read. ValueError when it can't be done."""
    got = load(_path(context))
    if not got.get("state") or not state_value or state_value != got.get("state"):
        raise ValueError("That sign-in didn't come from MIA's Connect: press Connect To Pinterest again.")
    got.pop("state", None)
    fresh = time.time() - float(got.pop("state_at", 0) or 0) <= 600
    _keep(context, got)  # a state is used once
    if not fresh:
        raise ValueError("That sign-in took more than ten minutes: press Connect To Pinterest again.")
    got = _tokens(context, got, {"grant_type": "authorization_code", "code": str(code or ""),
                                 "redirect_uri": callback(context)})
    try:
        account = _call(context, got, "GET", "/user_account")
        got["account"] = str(account.get("username") or account.get("business_name") or "")
        got["account_type"] = str(account.get("account_type") or "")
    except PinterestError:
        got["account"] = ""
    _keep(context, got)
    business = "" if got.get("account_type", "BUSINESS") == "BUSINESS" else \
        " It isn't a business account: Pinterest's analytics need one (switch it in Pinterest's settings)."
    return f"Connected to Pinterest{' as ' + got['account'] if got['account'] else ''}.{business}"


def _token(context, got: dict) -> dict:
    """His tokens, refreshed first when they've run out; PinterestError when he isn't connected."""
    if not got.get("refresh_token"):
        raise PinterestError("Connect your Pinterest account first.")
    if float(got.get("expires_at") or 0) > time.time() and got.get("access_token"):
        return got
    got = _tokens(context, got, {"grant_type": "refresh_token", "refresh_token": got["refresh_token"]})
    _keep(context, got)
    return got


def _base(got: dict) -> tuple[str, str]:
    """Where writes go and with which token: the sandbox with its token once the app is known to be on Trial access
    and he entered one, else the real API with his sign-in."""
    if got.get("access") == "trial" and got.get("sandbox_token"):
        return SANDBOX, got["sandbox_token"]
    return API, got["access_token"]


def _call(context, got: dict, method: str, path: str, body: Optional[dict] = None, query: Optional[dict] = None,
          write: bool = False) -> dict:
    """One call to Pinterest's API with his token, JSON in and out, where `_base` says (the sandbox's boards and Pins
    are its own, so on Trial access with a sandbox token every call but his account's goes there). A write the real
    API refuses for Trial access marks the app as on trial and is tried on the sandbox when he has its token; a write
    the real API accepts marks it Standard."""
    base, token = _base(got) if path != "/user_account" else (API, got["access_token"])
    url = f"{base}{path}" + (f"?{urllib.parse.urlencode(query)}" if query else "")
    data = json.dumps(body).encode() if body is not None else None
    headers = {"Authorization": f"Bearer {token}", "Accept": "application/json"}
    if data is not None:
        headers["Content-Type"] = "application/json"
    try:
        answer = _fetcher(context)(method, url, headers, data)
    except PinterestError as problem:
        if write and base == API and problem.status in (401, 403) and \
                any(w in str(problem).lower() for w in TRIAL_WORDS):
            got["access"] = "trial"
            _update(context, access="trial")
            if got.get("sandbox_token"):
                return _call(context, got, method, path, body, query, write=True)
            raise PinterestError("Your Pinterest app is on Trial access, so Pinterest only lets it post to its "
                                 "sandbox: enter the sandbox token from your app's page, or record the demo video "
                                 "and ask Pinterest for Standard access.", problem.status) from None
        raise
    if write and base == API and got.get("access") != "standard":
        got["access"] = "standard"
        _update(context, access="standard")
    return answer


# ------------------------------------------------------------------ boards


def boards(context) -> list[dict]:
    """His boards, every page of them: [{id, name, privacy}]."""
    got = _token(context, load(_path(context)))
    out, bookmark = [], ""
    for _ in range(20):
        query = {"page_size": 100, **({"bookmark": bookmark} if bookmark else {})}
        answer = _call(context, got, "GET", "/boards", query=query)
        out += [{"id": str(b.get("id")), "name": str(b.get("name") or ""), "privacy": str(b.get("privacy") or "")}
                for b in answer.get("items") or [] if isinstance(b, dict) and b.get("id")]
        bookmark = answer.get("bookmark") or ""
        if not bookmark:
            break
    return out


def create_board(context, name: str, description: str = "", privacy: str = "PUBLIC") -> dict:
    """Makes a board: {id, name}. ValueError without a name."""
    name = " ".join(str(name or "").split())[:50]
    if not name:
        raise ValueError("What should the board be called?")
    got = _token(context, load(_path(context)))
    made = _call(context, got, "POST", "/boards", {"name": name, "description": str(description or "")[:500],
                                                   "privacy": privacy if privacy in ("PUBLIC", "SECRET") else "PUBLIC"},
                 write=True)
    if not made.get("id"):
        raise PinterestError("Pinterest didn't make the board.")
    return {"id": str(made["id"]), "name": str(made.get("name") or name)}


def board_id(context, board: str, make: bool = True) -> str:
    """A board's id from its id or its name (any case); made when no board has that name and `make` is set.
    ValueError without a board."""
    board = str(board or "").strip()
    if not board:
        raise ValueError("Which board should it go on?")
    mine = boards(context)
    for b in mine:
        if b["id"] == board or b["name"].lower() == board.lower():
            return b["id"]
    if not make:
        raise ValueError(f"You have no board called {board}.")
    return create_board(context, board)["id"]


# ------------------------------------------------------------------ Pins


def _b64_file(path) -> tuple[str, str]:
    """A file's content type and its bytes as base64; ValueError for a file that isn't there."""
    path = Path(path)
    if not path.is_file():
        raise ValueError(f"{path.name} isn't there any more.")
    kind = mimetypes.guess_type(path.name)[0] or "image/jpeg"
    return kind, base64.b64encode(path.read_bytes()).decode()


def _pin_fields(title: str, description: str, link: str, alt_text: str) -> dict:
    """The words of a Pin, trimmed to Pinterest's limits; the link only when it's a web address."""
    from core.good_news import web_link

    fields = {"title": " ".join(str(title or "").split())[:TITLE_MAX],
              "description": str(description or "").strip()[:DESCRIPTION_MAX],
              "alt_text": " ".join(str(alt_text or "").split())[:ALT_MAX]}
    if web_link(link):
        fields["link"] = web_link(link)
    return {k: v for k, v in fields.items() if v}


def _made(answer: dict) -> dict:
    """A made Pin's {id, url}; PinterestError when Pinterest didn't make one."""
    if not answer.get("id"):
        raise PinterestError("Pinterest didn't make the Pin.")
    pin = str(answer["id"])
    return {"id": pin, "url": f"https://www.pinterest.com/pin/{pin}/"}


def create_image_pin(context, board: str, image_path, title: str = "", description: str = "", link: str = "",
                     alt_text: str = "") -> dict:
    """An image Pin on a board (its id), the image sent from his file: {id, url}."""
    got = _token(context, load(_path(context)))
    kind, data = _b64_file(image_path)
    body = {"board_id": str(board), **_pin_fields(title, description, link, alt_text),
            "media_source": {"source_type": "image_base64", "content_type": kind, "data": data}}
    return _made(_call(context, got, "POST", "/pins", body, write=True))


def _upload(url: str, fields: dict, path: Path) -> None:
    """Sends a video to the upload address Pinterest gave, as a form with its fields first and the file last
    (multipart/form-data); PinterestError when it isn't taken."""
    boundary = uuid.uuid4().hex
    parts = []
    for name, value in (fields or {}).items():
        parts.append(f"--{boundary}\r\nContent-Disposition: form-data; name=\"{name}\"\r\n\r\n{value}\r\n".encode())
    kind = mimetypes.guess_type(path.name)[0] or "video/mp4"
    parts.append(f"--{boundary}\r\nContent-Disposition: form-data; name=\"file\"; filename=\"{path.name}\"\r\n"
                 f"Content-Type: {kind}\r\n\r\n".encode() + path.read_bytes() + b"\r\n")
    parts.append(f"--{boundary}--\r\n".encode())
    request = urllib.request.Request(url, data=b"".join(parts), method="POST",
                                     headers={"Content-Type": f"multipart/form-data; boundary={boundary}"})
    try:
        with urllib.request.urlopen(request, timeout=600) as answer:
            if answer.status >= 300:
                raise PinterestError(f"Pinterest didn't take the video ({answer.status}).", answer.status)
    except urllib.error.HTTPError as problem:
        raise PinterestError(f"Pinterest didn't take the video ({problem.code}).", problem.code) from None
    except (urllib.error.URLError, TimeoutError, OSError) as problem:
        raise PinterestError("I couldn't send the video to Pinterest: is the PC online?") from problem


def _uploader(context) -> Callable:
    """How a video is sent: a test's stand-in, else `_upload`."""
    return getattr(context, "pinterest_upload", None) or _upload


def create_video_pin(context, board: str, video_path, cover_path=None, title: str = "", description: str = "",
                     link: str = "", alt_text: str = "", sleep: Callable[[float], None] = time.sleep) -> dict:
    """A video Pin on a board: the video registered, uploaded, its processing polled until it succeeded (at most
    MEDIA_POLLS checks), then the Pin made with its cover image from his file (else the frame a second in). {id,
    url}; PinterestError when the processing fails or takes too long."""
    video_path = Path(video_path)
    if not video_path.is_file():
        raise ValueError(f"{video_path.name} isn't there any more.")
    got = _token(context, load(_path(context)))
    media = _call(context, got, "POST", "/media", {"media_type": "video"}, write=True)
    media_id = str(media.get("media_id") or "")
    if not media_id or not media.get("upload_url"):
        raise PinterestError("Pinterest didn't give an address to send the video to.")
    _uploader(context)(media["upload_url"], media.get("upload_parameters") or {}, video_path)
    for n in range(MEDIA_POLLS):
        status = str(_call(context, got, "GET", f"/media/{urllib.parse.quote(media_id)}", write=True)
                     .get("status") or "").lower()
        if status == "succeeded":
            break
        if status == "failed":
            raise PinterestError("Pinterest couldn't process the video.")
        sleep(MEDIA_WAIT)
    else:
        raise PinterestError("Pinterest is still processing the video: try again in a few minutes.")
    source = {"source_type": "video_id", "media_id": media_id}
    if cover_path:
        kind, data = _b64_file(cover_path)
        source.update({"cover_image_content_type": kind, "cover_image_data": data})
    else:
        source["cover_image_key_frame_time"] = 1
    body = {"board_id": str(board), **_pin_fields(title, description, link, alt_text), "media_source": source}
    return _made(_call(context, got, "POST", "/pins", body, write=True))


def pin_analytics(context, pin_id: str, days: int = 30, today: Optional[date] = None) -> dict:
    """A Pin's impressions, saves and outbound clicks over the last `days` (Pinterest keeps 90): {impressions, saves,
    outbound_clicks, start, end}; 0 for a number Pinterest didn't give."""
    today = today or date.today()
    days = max(1, min(90, int(days or 30)))
    got = _token(context, load(_path(context)))
    start = (today - timedelta(days=days)).isoformat()
    answer = _call(context, got, "GET", f"/pins/{urllib.parse.quote(str(pin_id))}/analytics",
                   query={"start_date": start, "end_date": today.isoformat(),
                          "metric_types": "IMPRESSION,SAVE,OUTBOUND_CLICK"})
    total = answer.get("all") if isinstance(answer.get("all"), dict) else answer
    sums = total.get("summary_metrics") if isinstance(total.get("summary_metrics"), dict) else {}
    if not sums:  # by day only: add them up
        for day in total.get("daily_metrics") or []:
            for k, v in (day.get("metrics") or {}).items():
                sums[k] = sums.get(k, 0) + (v or 0)
    return {"impressions": int(sums.get("IMPRESSION") or 0), "saves": int(sums.get("SAVE") or 0),
            "outbound_clicks": int(sums.get("OUTBOUND_CLICK") or 0), "start": start, "end": today.isoformat()}


# ------------------------------------------------------------------ what a publish queue calls


def publish(context, post: dict) -> dict:
    """Posts one Pin from a queued post: {media_paths: [files], text, link, board (its name or id; made when no
    board has that name), title, alt_text}. The first file says what it is: a video (with the second file as its
    cover, when it's an image) or an image. Returns {ok, remote_id, url, error}; never raises."""
    post = post or {}
    try:
        paths = [Path(p) for p in post.get("media_paths") or [] if str(p).strip()]
        if not paths:
            raise ValueError("A Pin needs a picture or a video.")
        if not connected(context):
            raise ValueError("Connect your Pinterest account first.")
        text = str(post.get("text") or "").strip()
        title = str(post.get("title") or "").strip() or text.split("\n", 1)[0][:TITLE_MAX]
        alt = str(post.get("alt_text") or "").strip() or title
        board = board_id(context, str(post.get("board") or ""))
        first = paths[0]
        if first.suffix.lower() in VIDEO_TYPES:
            cover = next((p for p in paths[1:] if p.suffix.lower() in IMAGE_TYPES), None)
            made = create_video_pin(context, board, first, cover, title, text, str(post.get("link") or ""), alt)
        elif first.suffix.lower() in IMAGE_TYPES:
            made = create_image_pin(context, board, first, title, text, str(post.get("link") or ""), alt)
        else:
            raise ValueError(f"{first.name} isn't a picture or a video Pinterest takes.")
        return {"ok": True, "remote_id": made["id"], "url": made["url"], "error": ""}
    except (ValueError, OSError) as problem:
        return {"ok": False, "remote_id": "", "url": "", "error": str(problem)}
