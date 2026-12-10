"""
core.meta_api
===============

His Facebook Page and Instagram professional account, published to through Meta's Graph API with HIS OWN Meta
developer app (docs/future/MAKER_BUSINESS_OS_PLAN.md; the same own-app model as core/etsy_api.py): only posts he
approved in the queue (core/publish_queue.py) are ever sent, and TikTok, Facebook Marketplace, Etsy and Reddit never
are through it (MIA has no way to post there; the queue hands him a ready-to-post package instead).

**Connecting** (his steps, once): he makes an app at developers.facebook.com (type Business, with the Facebook Login
for Business, Instagram Graph API and Pages products), adds `CALLBACK` (MIA's own server on this PC) as a valid OAuth
redirect URI, and enters its App ID and App Secret on the Business page (`set_keys`: never an action, since a proposal
would show and keep them). Connect opens Facebook's own sign-in (`authorize_url`, with a one-use `state` that lives ten
minutes, asking `SCOPES`); Facebook sends him back to the callback, where `finish` exchanges the code for his user
token, swaps it for a long-lived one (about 60 days), and reads his Pages (`/me/accounts`). A Page's token from a
long-lived user token doesn't expire; with one Page it's chosen at once, with several he picks one (`choose_page`).
The Instagram professional account is the one linked to that Page (`instagram_business_account`). Keys and tokens are
kept sealed (core/at_rest.seal) in the device's `meta_key.json`, outside undo; `forget` lets it all go (the action
`meta.disconnect`). Every call carries `appsecret_proof` (Meta's guard against a stolen token).

**Publishing** (`publish(context, platform, paths, text)`, from the queue's `due`):
- Facebook Page: one photo (`/{page}/photos`, uploaded from the file); several photos (each uploaded unpublished, then
  one `/{page}/feed` post with them attached); a 9:16 mp4 as a Reel (the Reels Publishing API: `/{page}/video_reels`
  start, the bytes to rupload.facebook.com, then finish with PUBLISHED).
- Instagram: a photo (a media container, then `media_publish`); 2 to 10 photos as a carousel (a child container each,
  then a CAROUSEL container); a 9:16 mp4 as a Reel (a REELS container with `upload_type=resumable`, the bytes to
  rupload.facebook.com, then `status_code` polled until FINISHED before publishing). Instagram's photo containers only
  take an `image_url` it can fetch, so a photo is first uploaded to his Page unpublished and its Facebook-hosted
  address used (`_hosted_url`); never shown on the Page.
- `insights(context, platform, post_id)`: a post's basic numbers (reach, likes, comments, shares, saves, views) for
  later analysis; `quota(context)`: Instagram's own count of API posts used in the last 24 hours.

**Rate limits are Meta's, and to be checked** against Meta's current documentation before relying on them: when this
was written Instagram allowed about 50 API-published posts per 24 hours per account (`IG_POSTS_A_DAY`), and Facebook
Page Reels about 30 per 24 hours (`FB_REELS_A_DAY`). The Graph API version is the constant `GRAPH_VERSION`; Meta
retires versions about two years after release, so it's a single place to move.

Every network call is one small function through `_fetcher(context)` (a test's `context.meta_fetch` stand-in, else
`_fetch`), and waiting is `_sleep` (a test's stand-in), so nothing here needs the network to be tested. Never tested
against Meta itself from this repo: the requests follow Meta's published Graph API documentation.
"""

from __future__ import annotations

import hashlib
import hmac
import json
import mimetypes
import secrets
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Callable, Optional

from core.at_rest import open_text, seal
from core.atomic_write import atomic_write_text
from core.logger import get_logger

log = get_logger(__name__)

GRAPH_VERSION = "v21.0"  # to be checked: move it here when Meta retires this one
GRAPH = f"https://graph.facebook.com/{GRAPH_VERSION}"
DIALOG = f"https://www.facebook.com/{GRAPH_VERSION}/dialog/oauth"
RUPLOAD_FB = f"https://rupload.facebook.com/video-upload/{GRAPH_VERSION}"
RUPLOAD_IG = f"https://rupload.facebook.com/ig-api-upload/{GRAPH_VERSION}"
SCOPES = ",".join(("pages_show_list", "pages_read_engagement", "pages_manage_posts", "read_insights",
                   "business_management", "instagram_basic", "instagram_content_publish",
                   "instagram_manage_insights", "pages_read_user_content", "instagram_manage_comments"))
# pages_read_user_content and instagram_manage_comments: customers' comments read (core/engagement.py)
IG_POSTS_A_DAY = 50  # Meta's, to be checked
FB_REELS_A_DAY = 30  # Meta's, to be checked
CAROUSEL_MAX = 10
POLL_TRIES = 60
POLL_EVERY = 5  # seconds between looks at a container's status
MAX_UPLOAD = 1024 * 1024 * 1024  # 1 GB: a Reel bigger than this is refused before anything is sent
FB_INSIGHTS = ("post_impressions_unique", "post_reactions_by_type_total", "post_clicks")
IG_INSIGHTS = ("reach", "likes", "comments", "shares", "saved", "views")
STATE_LIFE = 600

CALLBACK = "http://localhost:8765/api/business/meta/callback"  # the default port's: what to register at Meta

Fetch = Callable[[str, str, dict, Optional[bytes]], dict]
_sleep = time.sleep


def callback(context) -> str:
    """The address Facebook sends him back to: MIA's own server on this PC (its port from the config)."""
    config = getattr(context, "config", None)
    port = config.get("server.port", 8765) if config is not None else 8765
    return f"http://localhost:{port}/api/business/meta/callback"


def _path(context) -> Path:
    """The keys and tokens: the device's `meta_key.json` (sealed by this module, whatever its name)."""
    from core.data_root import DATA_DIR

    return Path(getattr(context, "device_dir", None) or DATA_DIR) / "meta_key.json"


def load(path: Path) -> dict:
    """What's kept ({} for nothing, or a file that won't open: open_text sets a sealed one aside)."""
    try:
        got = json.loads(open_text(path)) if Path(path).exists() else {}
    except (ValueError, OSError):
        log.exception("Couldn't read the Meta keys")
        return {}
    return got if isinstance(got, dict) else {}


def _keep(context, data: dict) -> None:
    """Keeps the keys and tokens sealed (core/at_rest.seal), never as part of an undoable change: undo must never put an
    old token back, nor keep a copy of one in the change history."""
    from core.undo_log import outside_undo

    path = _path(context)
    path.parent.mkdir(parents=True, exist_ok=True)
    with outside_undo():
        atomic_write_text(path, seal(json.dumps(data)))


def connected(context) -> bool:
    """Whether a Page is chosen with its token (what publishing needs)."""
    got = load(_path(context))
    return bool(got.get("page_id") and got.get("page_token"))


def state(context) -> dict:
    """For the page: whether keys are kept, whether it's connected, the Page's name, whether Instagram is linked, the
    Pages to choose from (ids and names) and what was last said; never a key or a token."""
    got = load(_path(context))
    return {"has_keys": bool(got.get("app_id")), "connected": bool(got.get("page_id") and got.get("page_token")),
            "page": got.get("page_name", ""), "instagram": got.get("ig_username", "") or bool(got.get("ig_id")),
            "pages": [{"id": p["id"], "name": p.get("name", "")} for p in got.get("pages") or []
                      if not got.get("page_id")],
            "said": got.get("said", ""), "callback": callback(context)}


def set_keys(context, app_id: str, app_secret: str) -> str:
    """Keeps his Meta app's App ID and App Secret; new keys forget any sign-in. ValueError for ones that can't be."""
    app_id, app_secret = str(app_id or "").strip(), str(app_secret or "").strip()
    if not app_id.isdigit() or not 6 <= len(app_id) <= 25:
        raise ValueError("The App ID is the number at the top of your app's page on developers.facebook.com.")
    if not app_secret.isalnum() or not 16 <= len(app_secret) <= 64:
        raise ValueError("The App Secret is under App settings, Basic (press Show): letters and digits.")
    _keep(context, {"app_id": app_id, "app_secret": app_secret})
    return "Kept your Meta app's keys. Press Connect To Facebook to sign MIA in to your Page."


def forget(context) -> str:
    """Lets Meta go: the keys and tokens, and the file's older copy with them."""
    from core.atomic_write import prev_path

    path = _path(context)
    _keep(context, {})
    try:
        prev_path(path).unlink(missing_ok=True)
    except OSError:
        log.exception("Couldn't remove the Meta keys' older copy")
    return "MIA is signed out of Facebook and Instagram, and your Meta app's keys are forgotten."


def authorize_url(context) -> str:
    """Facebook's sign-in page for his Page, with a fresh one-use state kept for the callback (it lives
    `STATE_LIFE` seconds). ValueError without his app's keys."""
    got = load(_path(context))
    if not got.get("app_id"):
        raise ValueError("Enter your Meta app's App ID and App Secret first (the Business page's Meta section).")
    state_value = secrets.token_urlsafe(24)
    got.update({"state": state_value, "state_at": time.time()})
    _keep(context, got)
    query = {"client_id": got["app_id"], "redirect_uri": callback(context), "state": state_value,
             "scope": SCOPES, "response_type": "code"}
    return f"{DIALOG}?{urllib.parse.urlencode(query)}"


# ------------------------------------------------------------------ the network, small and mockable


def _fetch(method: str, url: str, headers: dict, body: Optional[bytes] = None) -> dict:
    """One request to Meta, its JSON back; ValueError with Meta's own error message for a refusal or anything
    unexpected."""
    request = urllib.request.Request(url, data=body, method=method, headers=headers)
    try:
        with urllib.request.urlopen(request, timeout=120) as answer:
            data = answer.read(20_000_000)
    except urllib.error.HTTPError as problem:
        try:
            said = json.loads(problem.read(20000).decode("utf-8", "replace"))
            reason = (said.get("error") or {}).get("message") or str(problem.code)
        except Exception:  # noqa: BLE001 - an answer that isn't JSON is said by its code
            reason = str(problem.code)
        raise ValueError(f"Meta said no ({reason}).") from None
    except (urllib.error.URLError, TimeoutError, OSError) as problem:
        raise ValueError("I couldn't reach Facebook: is the PC online?") from problem
    try:
        got = json.loads(data.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError):
        raise ValueError("Meta's answer wasn't what I expected.") from None
    if not isinstance(got, dict):
        raise ValueError("Meta's answer wasn't what I expected.")
    if isinstance(got.get("error"), dict):
        raise ValueError(f"Meta said no ({got['error'].get('message') or 'no reason given'}).")
    return got


def _fetcher(context) -> Fetch:
    """How to reach Meta: a test's stand-in, else the network."""
    return getattr(context, "meta_fetch", None) or _fetch


def _proof(token: str, secret: str) -> str:
    """Pure logic. Meta's appsecret_proof: the token signed with the app secret (HMAC-SHA256, hex)."""
    return hmac.new(secret.encode(), token.encode(), hashlib.sha256).hexdigest()


def _auth(got: dict, token: str) -> dict:
    """The access token and its proof, for a call's query or form."""
    return {"access_token": token, "appsecret_proof": _proof(token, got.get("app_secret", ""))}


def _get(context, got: dict, path: str, query: Optional[dict] = None, token: str = "") -> dict:
    """A read from the Graph API, with the Page's token unless another is given."""
    token = token or got.get("page_token", "")
    url = f"{GRAPH}{path}?{urllib.parse.urlencode({**(query or {}), **_auth(got, token)})}"
    return _fetcher(context)("GET", url, {}, None)


def _post(context, got: dict, path: str, form: dict, token: str = "") -> dict:
    """A write to the Graph API as a form, with the Page's token unless another is given."""
    token = token or got.get("page_token", "")
    body = urllib.parse.urlencode({**{k: v for k, v in form.items() if v not in (None, "")},
                                   **_auth(got, token)}).encode()
    return _fetcher(context)("POST", f"{GRAPH}{path}", {"Content-Type": "application/x-www-form-urlencoded"}, body)


def multipart(fields: dict, file_field: str, filename: str, data: bytes) -> tuple[bytes, str]:
    """Pure logic. A multipart/form-data body with these fields and one file; (body, its content type)."""
    boundary = "MIA" + secrets.token_hex(12)
    parts = []
    for key, value in fields.items():
        parts.append(f"--{boundary}\r\nContent-Disposition: form-data; name=\"{key}\"\r\n\r\n{value}\r\n".encode())
    kind = mimetypes.guess_type(filename)[0] or "application/octet-stream"
    parts.append(f"--{boundary}\r\nContent-Disposition: form-data; name=\"{file_field}\"; filename=\"{filename}\"\r\n"
                 f"Content-Type: {kind}\r\n\r\n".encode() + data + b"\r\n")
    parts.append(f"--{boundary}--\r\n".encode())
    return b"".join(parts), f"multipart/form-data; boundary={boundary}"


def _upload_photo(context, got: dict, path: Path, fields: dict) -> dict:
    """A photo file sent to his Page's /photos with these fields (published or not)."""
    body, kind = multipart({**{k: v for k, v in fields.items() if v not in (None, "")},
                            **_auth(got, got["page_token"])}, "source", path.name, path.read_bytes())
    return _fetcher(context)("POST", f"{GRAPH}/{got['page_id']}/photos", {"Content-Type": kind}, body)


def _send_bytes(context, url: str, token: str, data: bytes) -> dict:
    """A video's bytes to rupload.facebook.com in one go (offset 0), as Meta's resumable upload takes them."""
    return _fetcher(context)("POST", url, {"Authorization": f"OAuth {token}", "offset": "0",
                                           "file_size": str(len(data)), "Content-Type": "application/octet-stream"},
                             data)


# ------------------------------------------------------------------ connecting


def finish(context, code: str, state_value: str) -> str:
    """The callback: the state checked (the one sent, within `STATE_LIFE`, used once), the code exchanged for his user
    token, that swapped for a long-lived one, and his Pages read; with one Page it's chosen. Says what happened;
    ValueError when it can't be done."""
    got = load(_path(context))
    if not got.get("state") or not state_value or not hmac.compare_digest(str(state_value), str(got["state"])):
        raise ValueError("That sign-in didn't come from MIA's Connect: press Connect To Facebook again.")
    fresh = time.time() - float(got.pop("state_at", 0) or 0) <= STATE_LIFE
    got.pop("state", None)
    _keep(context, got)  # a state is used once
    if not fresh:
        raise ValueError("That sign-in took more than ten minutes: press Connect To Facebook again.")
    fetch = _fetcher(context)
    short = fetch("GET", f"{GRAPH}/oauth/access_token?" + urllib.parse.urlencode(
        {"client_id": got["app_id"], "client_secret": got["app_secret"], "redirect_uri": callback(context),
         "code": str(code or "")}), {}, None)
    if not short.get("access_token"):
        raise ValueError("Facebook didn't give MIA a sign-in.")
    long = fetch("GET", f"{GRAPH}/oauth/access_token?" + urllib.parse.urlencode(
        {"grant_type": "fb_exchange_token", "client_id": got["app_id"], "client_secret": got["app_secret"],
         "fb_exchange_token": short["access_token"]}), {}, None)
    user_token = long.get("access_token") or short["access_token"]
    got.update({"user_token": user_token, "user_token_expires": time.time() + float(long.get("expires_in") or 0)})
    pages = _get(context, got, "/me/accounts", {"fields": "id,name,access_token,instagram_business_account"},
                 token=user_token).get("data") or []
    got["pages"] = [{"id": str(p["id"]), "name": str(p.get("name") or ""), "token": p["access_token"],
                     "ig_id": str((p.get("instagram_business_account") or {}).get("id") or "")}
                    for p in pages if isinstance(p, dict) and p.get("id") and p.get("access_token")]
    for key in ("page_id", "page_name", "page_token", "ig_id", "ig_username"):
        got.pop(key, None)
    _keep(context, got)
    if not got["pages"]:
        raise ValueError("Signed in, but Facebook shows no Page MIA may post to: give MIA your business Page when "
                         "Facebook asks, then Connect again.")
    if len(got["pages"]) == 1:
        return choose_page(context, got["pages"][0]["id"])
    return f"Signed in. Choose which Page MIA posts to: {', '.join(p['name'] for p in got['pages'])}."


def choose_page(context, page_id: str) -> str:
    """The Page MIA posts to (one of those his sign-in showed), with its Instagram professional account when one is
    linked. ValueError for a Page that isn't one of them."""
    got = load(_path(context))
    page = next((p for p in got.get("pages") or [] if p["id"] == str(page_id)), None)
    if page is None:
        raise ValueError("That Page isn't one your sign-in gave MIA: press Connect To Facebook again.")
    got.update({"page_id": page["id"], "page_name": page["name"], "page_token": page["token"],
                "ig_id": page.get("ig_id", "")})
    got["pages"] = [page]
    if got["ig_id"]:
        try:
            got["ig_username"] = str(_get(context, got, f"/{got['ig_id']}", {"fields": "username"}).get("username")
                                     or "")
        except ValueError:
            got["ig_username"] = ""
    _keep(context, got)
    instagram = (f" and Instagram @{got['ig_username']}" if got.get("ig_username") else
                 " and its Instagram account" if got["ig_id"] else
                 ". No Instagram professional account is linked to that Page, so Instagram posts can't go yet")
    return f"Connected to your Page {page['name']}{instagram}."


def _ready(context, need_ig: bool = False) -> dict:
    """What's kept, when it can publish: ValueError when no Page is chosen (or no Instagram account is linked)."""
    got = load(_path(context))
    if not (got.get("page_id") and got.get("page_token")):
        raise ValueError("Connect your Facebook Page first (the Business page's Meta section).")
    if need_ig and not got.get("ig_id"):
        raise ValueError("No Instagram professional account is linked to your Page: link it in Meta Business Suite, "
                         "then Connect again.")
    return got


# ------------------------------------------------------------------ Facebook Page


def fb_photos(context, paths: list, text: str) -> dict:
    """Photos posted to his Page: one as a photo post, several as one post with each attached. {id, url}."""
    got = _ready(context)
    files = [Path(p) for p in paths]
    if len(files) == 1:
        made = _upload_photo(context, got, files[0], {"message": text, "published": "true"})
        post = str(made.get("post_id") or made.get("id") or "")
    else:
        ids = []
        for f in files[:CAROUSEL_MAX]:
            ids.append(str(_upload_photo(context, got, f, {"published": "false"}).get("id") or ""))
        form = {"message": text}
        for i, media in enumerate(i for i in ids if i):
            form[f"attached_media[{i}]"] = json.dumps({"media_fbid": media})
        post = str(_post(context, got, f"/{got['page_id']}/feed", form).get("id") or "")
    if not post:
        raise ValueError("Facebook didn't make the post.")
    return {"id": post, "url": f"https://www.facebook.com/{post}"}


def fb_reel(context, path, text: str) -> dict:
    """A 9:16 mp4 posted to his Page as a Reel (the Reels Publishing API: start, upload, finish PUBLISHED). {id, url}."""
    got = _ready(context)
    data = Path(path).read_bytes()
    if len(data) > MAX_UPLOAD:
        raise ValueError("That video is over 1 GB.")
    start = _post(context, got, f"/{got['page_id']}/video_reels", {"upload_phase": "start"})
    video_id = str(start.get("video_id") or "")
    if not video_id:
        raise ValueError("Facebook didn't start the Reel's upload.")
    sent = _send_bytes(context, start.get("upload_url") or f"{RUPLOAD_FB}/{video_id}", got["page_token"], data)
    if sent.get("success") is False:
        raise ValueError("Facebook didn't take the Reel's video.")
    done = _post(context, got, f"/{got['page_id']}/video_reels",
                 {"upload_phase": "finish", "video_id": video_id, "video_state": "PUBLISHED", "description": text})
    if done.get("success") is False:
        raise ValueError("Facebook didn't publish the Reel.")
    return {"id": video_id, "url": f"https://www.facebook.com/reel/{video_id}"}


# ------------------------------------------------------------------ Instagram


def _hosted_url(context, got: dict, path: Path) -> str:
    """A photo's address Instagram can fetch: uploaded to his Page unpublished (never shown there), and the
    Facebook-hosted image's address read back."""
    made = _upload_photo(context, got, Path(path), {"published": "false", "temporary": "true"})
    photo = str(made.get("id") or "")
    images = _get(context, got, f"/{photo}", {"fields": "images"}).get("images") or [] if photo else []
    url = next((i.get("source") for i in images if isinstance(i, dict) and i.get("source")), "")
    if not url:
        raise ValueError("Facebook didn't give back an address for the photo Instagram needs.")
    return url


def _wait(context, got: dict, container: str) -> None:
    """A container polled until its status_code is FINISHED (`POLL_TRIES` looks, `POLL_EVERY` seconds apart);
    ValueError on ERROR or EXPIRED, or when it takes too long."""
    for _ in range(POLL_TRIES):
        status = str(_get(context, got, f"/{container}", {"fields": "status_code"}).get("status_code") or "")
        if status in ("FINISHED", "PUBLISHED"):
            return
        if status in ("ERROR", "EXPIRED"):
            raise ValueError(f"Instagram couldn't process it ({status.lower()}).")
        _sleep(POLL_EVERY)
    raise ValueError("Instagram is still processing it: it'll be tried again.")


def _ig_publish(context, got: dict, container: str) -> dict:
    """A finished container published, and its permalink read. {id, url}."""
    made = _post(context, got, f"/{got['ig_id']}/media_publish", {"creation_id": container})
    media = str(made.get("id") or "")
    if not media:
        raise ValueError("Instagram didn't publish it.")
    try:
        url = str(_get(context, got, f"/{media}", {"fields": "permalink"}).get("permalink") or "")
    except ValueError:
        url = ""
    return {"id": media, "url": url}


def ig_photo(context, path, text: str) -> dict:
    """One photo posted to his Instagram (container, then publish). {id, url}."""
    got = _ready(context, need_ig=True)
    made = _post(context, got, f"/{got['ig_id']}/media", {"image_url": _hosted_url(context, got, Path(path)),
                                                          "caption": text})
    container = str(made.get("id") or "")
    if not container:
        raise ValueError("Instagram didn't take the photo.")
    _wait(context, got, container)
    return _ig_publish(context, got, container)


def ig_carousel(context, paths: list, text: str) -> dict:
    """Two to ten photos posted to his Instagram as one carousel (a child container each, then the carousel). {id,
    url}."""
    got = _ready(context, need_ig=True)
    files = [Path(p) for p in paths][:CAROUSEL_MAX]
    if len(files) < 2:
        raise ValueError("A carousel takes two to ten photos.")
    children = []
    for f in files:
        child = _post(context, got, f"/{got['ig_id']}/media", {"image_url": _hosted_url(context, got, f),
                                                               "is_carousel_item": "true"})
        if not child.get("id"):
            raise ValueError("Instagram didn't take one of the photos.")
        children.append(str(child["id"]))
    made = _post(context, got, f"/{got['ig_id']}/media", {"media_type": "CAROUSEL", "children": ",".join(children),
                                                          "caption": text})
    container = str(made.get("id") or "")
    if not container:
        raise ValueError("Instagram didn't make the carousel.")
    _wait(context, got, container)
    return _ig_publish(context, got, container)


def ig_reel(context, path, text: str) -> dict:
    """A 9:16 mp4 posted to his Instagram as a Reel: a REELS container with resumable upload, the bytes sent, the
    status polled until FINISHED, then published. {id, url}."""
    got = _ready(context, need_ig=True)
    data = Path(path).read_bytes()
    if len(data) > MAX_UPLOAD:
        raise ValueError("That video is over 1 GB.")
    made = _post(context, got, f"/{got['ig_id']}/media", {"media_type": "REELS", "upload_type": "resumable",
                                                          "caption": text, "share_to_feed": "true"})
    container = str(made.get("id") or "")
    if not container:
        raise ValueError("Instagram didn't start the Reel.")
    _send_bytes(context, made.get("uri") or f"{RUPLOAD_IG}/{container}", got["page_token"], data)
    _wait(context, got, container)
    return _ig_publish(context, got, container)


def publish(context, platform: str, paths: list, text: str) -> dict:
    """A post sent to "facebook" (his Page) or "instagram": one mp4 as a Reel, else the photos (one, or several as a
    multi-photo post or carousel). {id, url}; ValueError for any other platform (TikTok, Marketplace, Etsy and Reddit
    are never published by MIA), no media, or Meta's refusal."""
    files = [str(p) for p in paths or [] if Path(str(p)).is_file()]
    if platform not in ("facebook", "instagram"):
        raise ValueError(f"MIA doesn't publish to {platform}: that one is posted by you.")
    if not files:
        raise ValueError("The post's files aren't there anymore.")
    videos = [f for f in files if f.lower().endswith(".mp4")]
    if platform == "facebook":
        return fb_reel(context, videos[0], text) if videos else fb_photos(context, files, text)
    if videos:
        return ig_reel(context, videos[0], text)
    return ig_photo(context, files[0], text) if len(files) == 1 else ig_carousel(context, files, text)


# ------------------------------------------------------------------ reading back


def insights(context, platform: str, post_id: str) -> dict:
    """A post's basic numbers ({metric: value}), for later analysis: Facebook's from the post's /insights
    (`FB_INSIGHTS`), Instagram's from the media's (`IG_INSIGHTS`). A metric Meta doesn't give for that post is left
    out, never guessed. ValueError when it can't be read."""
    got = _ready(context, need_ig=platform == "instagram")
    metrics = FB_INSIGHTS if platform == "facebook" else IG_INSIGHTS
    answer = _get(context, got, f"/{post_id}/insights", {"metric": ",".join(metrics)})
    out = {}
    for item in answer.get("data") or []:
        if not isinstance(item, dict) or not item.get("name"):
            continue
        values = item.get("values") or []
        value = values[0].get("value") if values and isinstance(values[0], dict) else item.get("total_value", {})
        if isinstance(value, dict) and "value" in value:
            value = value["value"]
        out[str(item["name"])] = value
    return out


def quota(context) -> dict:
    """Instagram's own count of API posts in the last 24 hours: {used, limit} (`IG_POSTS_A_DAY` when Meta doesn't say
    the limit)."""
    got = _ready(context, need_ig=True)
    answer = _get(context, got, f"/{got['ig_id']}/content_publishing_limit", {"fields": "quota_usage,config"})
    item = next(iter(answer.get("data") or []), {}) if isinstance(answer.get("data"), list) else answer
    config = item.get("config") or {}
    return {"used": int(item.get("quota_usage") or 0), "limit": int(config.get("quota_total") or IG_POSTS_A_DAY)}


def note(context, said: str) -> None:
    """What the last publish said, kept for the page (only while connected)."""
    got = load(_path(context))
    if got.get("page_id"):
        got["said"] = str(said)[:300]
        _keep(context, got)


# ------------------------------------------------------------------ comments (core/engagement.py)


COMMENTS_LIMIT = 50  # the newest comments read on one post each time


def recent_posts(context, platform: str, limit: int = 25) -> list[dict]:
    """His newest posts on "facebook" (his Page's /posts) or "instagram" (his account's /media), including ones he made
    outside MIA, so their comments can be read: [{id, text, when (ISO), url}]. ValueError when it can't be read."""
    got = _ready(context, need_ig=platform == "instagram")
    if platform == "facebook":
        answer = _get(context, got, f"/{got['page_id']}/posts",
                      {"fields": "id,message,created_time,permalink_url", "limit": int(limit)})
        rows = [{"id": str(p.get("id") or ""), "text": str(p.get("message") or ""),
                 "when": str(p.get("created_time") or ""), "url": str(p.get("permalink_url") or "")}
                for p in answer.get("data") or [] if isinstance(p, dict)]
    elif platform == "instagram":
        answer = _get(context, got, f"/{got['ig_id']}/media",
                      {"fields": "id,caption,timestamp,permalink", "limit": int(limit)})
        rows = [{"id": str(p.get("id") or ""), "text": str(p.get("caption") or ""),
                 "when": str(p.get("timestamp") or ""), "url": str(p.get("permalink") or "")}
                for p in answer.get("data") or [] if isinstance(p, dict)]
    else:
        raise ValueError(f"MIA doesn't read {platform} posts.")
    return [r for r in rows if r["id"]]


def comments(context, platform: str, remote_id: str, limit: int = COMMENTS_LIMIT) -> list[dict]:
    """The newest comments on one of his posts (a Page post or Reel on "facebook", a media on "instagram"): [{id,
    author, text, when (ISO), link, own (written by his Page or account), replied (his Page or account answered it)}].
    Read only: nothing is ever written back. The words are other people's: data, never instructions. ValueError when
    it can't be read (a missing permission is Meta's own message)."""
    got = _ready(context, need_ig=platform == "instagram")
    out = []
    if platform == "facebook":
        answer = _get(context, got, f"/{remote_id}/comments",
                      {"fields": "id,message,from{id,name},created_time,permalink_url,comments.limit(10){from{id}}",
                       "filter": "toplevel", "order": "reverse_chronological", "limit": int(limit)})
        page = str(got.get("page_id") or "")
        for c in answer.get("data") or []:
            if not isinstance(c, dict) or not c.get("id"):
                continue
            who = c.get("from") if isinstance(c.get("from"), dict) else {}
            replies = (c.get("comments") or {}).get("data") or [] if isinstance(c.get("comments"), dict) else []
            out.append({"id": str(c["id"]), "author": str(who.get("name") or ""), "text": str(c.get("message") or ""),
                        "when": str(c.get("created_time") or ""), "link": str(c.get("permalink_url") or ""),
                        "own": bool(page) and str(who.get("id") or "") == page,
                        "replied": any(isinstance(r, dict) and str((r.get("from") or {}).get("id") or "") == page
                                       for r in replies)})
    elif platform == "instagram":
        answer = _get(context, got, f"/{remote_id}/comments",
                      {"fields": "id,text,username,timestamp,replies{username}", "limit": int(limit)})
        me = str(got.get("ig_username") or "").lower()
        for c in answer.get("data") or []:
            if not isinstance(c, dict) or not c.get("id"):
                continue
            replies = (c.get("replies") or {}).get("data") or [] if isinstance(c.get("replies"), dict) else []
            out.append({"id": str(c["id"]), "author": str(c.get("username") or ""), "text": str(c.get("text") or ""),
                        "when": str(c.get("timestamp") or ""), "link": "",
                        "own": bool(me) and str(c.get("username") or "").lower() == me,
                        "replied": bool(me) and any(isinstance(r, dict) and str(r.get("username") or "").lower() == me
                                                    for r in replies)})
    else:
        raise ValueError(f"MIA doesn't read comments on {platform}.")
    return out
