"""
core.etsy_api
===============

His Etsy sales arriving by themselves (docs/future/PRINT_BUSINESS_PLAN.md step 5; DEC-0297): Etsy's Open API v3, read
only, his own app's key and his own sign-in, so a paid order on Etsy becomes an order in MIA within ten minutes, with nothing downloaded by hand.

**Connecting** (his steps, once): he registers an app at Etsy's developer site (etsy.com/developers, "Create a New
App"), with this callback address, `CALLBACK` (MIA's own server on this PC), and enters its keystring (and shared secret)
on the Printer page (`set_keys`, never an action: a proposal would show and keep them). Connect then opens Etsy's own
sign-in page (`authorize_url`: OAuth 2 with PKCE, asking only `transactions_r` and `shops_r`, to read his orders and
his shop), and Etsy sends him back to the callback, where the code is exchanged for his tokens (`finish`). The keys and
tokens are kept sealed in the device's `etsy_key.json` (core/at_rest.SEALED); forgetting removes them (`forget`).

**Syncing** (`sync`, the background job "etsy_orders" every 10 minutes, nothing without a connection): his shop's
paid receipts since the last sync (`receipts`), each item as a sale, brought in through core/etsy_orders.py's own path
(the printed product its title names, enough prints for the pieces sold, its buyer, never twice), as MIA's own change
under the grant check (connecting is his yes to it), undoable; new orders are said. A token past its time is refreshed
first (`_token`). Any Etsy answer that isn't what's expected is said plainly and the job tries again next time; the
page words of an order (its title, the buyer's name) are only matched and kept, never handed to the model as
instructions.

Never tested against Etsy itself from this repo: the requests follow Etsy's published v3 API (OAuth 2 with PKCE,
`/v3/public/oauth/token`, `/v3/application/users/{id}/shops`, `/v3/application/shops/{id}/receipts`), and a test
stands in for Etsy (`fetch`).
"""

from __future__ import annotations

import base64
import hashlib
import json
import secrets
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime
from pathlib import Path
from typing import Callable, Optional

from core.at_rest import open_text
from core.atomic_write import atomic_write_text
from core.logger import get_logger

log = get_logger(__name__)

API = "https://api.etsy.com/v3"
AUTHORIZE = "https://www.etsy.com/oauth/connect"
SCOPES = "transactions_r shops_r"
SYNC_EVERY = 600  # seconds between syncs (core/background_jobs)


def callback(context) -> str:
    """The address Etsy sends him back to: MIA's own server on this PC (its port from the config)."""
    config = getattr(context, "config", None)
    port = config.get("server.port", 8765) if config is not None else 8765
    return f"http://localhost:{port}/api/printer/etsy/callback"


CALLBACK = "http://localhost:8765/api/printer/etsy/callback"  # the default port's: what to register at Etsy


def _path(context) -> Path:
    """The keys and tokens: the device's `etsy_key.json` (sealed)."""
    from core.printer import _device

    return _device(context) / "etsy_key.json"


def load(path: Path) -> dict:
    """What's kept ({} for nothing, or a file that won't open: open_text sets a sealed one aside)."""
    try:
        got = json.loads(open_text(path)) if Path(path).exists() else {}
    except Exception:  # noqa: BLE001 - keys that can't be read are no keys
        log.exception("Couldn't read the Etsy keys")
        return {}
    return got if isinstance(got, dict) else {}


def _keep(context, data: dict) -> None:
    """Keeps the keys and tokens (sealed at rest)."""
    path = _path(context)
    path.parent.mkdir(parents=True, exist_ok=True)
    atomic_write_text(path, json.dumps(data))


def connected(context) -> bool:
    """Whether he's signed MIA in to his Etsy shop."""
    got = load(_path(context))
    return bool(got.get("refresh_token") and got.get("shop_id"))


def state(context) -> dict:
    """For the page: whether keys are kept, whether it's connected, the shop's name, the last sync and what it said;
    never a key or token."""
    got = load(_path(context))
    return {"has_keys": bool(got.get("keystring")), "connected": bool(got.get("refresh_token") and got.get("shop_id")),
            "shop": got.get("shop_name", ""), "last_sync": got.get("last_sync", ""), "said": got.get("said", ""),
            "callback": callback(context)}


def set_keys(context, keystring: str, shared_secret: str = "") -> str:
    """Keeps his Etsy app's keystring (and shared secret); a new key forgets any sign-in. ValueError for one that
    can't be a keystring."""
    keystring, shared_secret = str(keystring or "").strip(), str(shared_secret or "").strip()
    if not keystring.isalnum() or not 10 <= len(keystring) <= 64:
        raise ValueError("The keystring is the letters and digits Etsy shows for your app (Your Apps, then the app).")
    if shared_secret and (not shared_secret.isalnum() or len(shared_secret) > 64):
        raise ValueError("The shared secret is letters and digits, from the same page.")
    _keep(context, {"keystring": keystring, "shared_secret": shared_secret})
    return "Kept your Etsy app's keys. Press Connect To Etsy to sign MIA in to your shop."


def forget(context) -> str:
    """Lets Etsy go: the keys and tokens, the file's older copy with them."""
    from core.atomic_write import prev_path

    path = _path(context)
    _keep(context, {})
    try:
        prev_path(path).unlink(missing_ok=True)
    except OSError:
        log.exception("Couldn't remove the Etsy keys' older copy")
    return "MIA is signed out of Etsy, and your app's keys are forgotten."


def _b64(data: bytes) -> str:
    """Pure logic. URL-safe base64 without padding (PKCE's)."""
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode()


def authorize_url(context) -> str:
    """Etsy's sign-in page for his shop, with a fresh PKCE verifier and state kept for the callback. ValueError
    without his app's keystring."""
    got = load(_path(context))
    if not got.get("keystring"):
        raise ValueError("Enter your Etsy app's keystring first (the Printer page's Etsy section).")
    verifier, state_value = _b64(secrets.token_bytes(48)), _b64(secrets.token_bytes(16))
    got.update({"verifier": verifier, "state": state_value})
    _keep(context, got)
    query = {"response_type": "code", "client_id": got["keystring"], "redirect_uri": callback(context),
             "scope": SCOPES, "state": state_value,
             "code_challenge": _b64(hashlib.sha256(verifier.encode()).digest()), "code_challenge_method": "S256"}
    return f"{AUTHORIZE}?{urllib.parse.urlencode(query)}"


Fetch = Callable[[str, str, dict, Optional[bytes]], dict]


def _fetch(method: str, url: str, headers: dict, body: Optional[bytes] = None) -> dict:
    """One request to Etsy, its JSON back; ValueError with Etsy's own error for a refusal or anything unexpected."""
    request = urllib.request.Request(url, data=body, method=method, headers=headers)
    try:
        with urllib.request.urlopen(request, timeout=20) as answer:
            data = answer.read(2_000_000)
    except urllib.error.HTTPError as problem:
        try:
            said = json.loads(problem.read(20000).decode("utf-8", "replace"))
            reason = said.get("error_description") or said.get("error") or str(problem.code)
        except Exception:  # noqa: BLE001 - an answer that isn't JSON is said by its code
            reason = str(problem.code)
        raise ValueError(f"Etsy said no ({reason}).") from None
    except (urllib.error.URLError, TimeoutError, OSError) as problem:
        raise ValueError("I couldn't reach Etsy: is the PC online?") from problem
    try:
        got = json.loads(data.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError):
        raise ValueError("Etsy's answer wasn't what I expected.") from None
    if not isinstance(got, dict):
        raise ValueError("Etsy's answer wasn't what I expected.")
    return got


def _fetcher(context) -> Fetch:
    """How to reach Etsy: a test's stand-in, else the network."""
    return getattr(context, "etsy_fetch", None) or _fetch


def _api_key(got: dict) -> str:
    """The x-api-key header: the keystring, with the shared secret after a colon when he gave one."""
    return f"{got['keystring']}:{got['shared_secret']}" if got.get("shared_secret") else got["keystring"]


def _tokens(context, got: dict, form: dict) -> dict:
    """Asks Etsy for tokens (a code exchanged, or a refresh) and keeps them with when they run out."""
    body = urllib.parse.urlencode({"client_id": got["keystring"], **form}).encode()
    answer = _fetcher(context)("POST", f"{API}/public/oauth/token",
                               {"Content-Type": "application/x-www-form-urlencoded"}, body)
    if not answer.get("access_token") or not answer.get("refresh_token"):
        raise ValueError("Etsy didn't give MIA a sign-in.")
    got.update({"access_token": answer["access_token"], "refresh_token": answer["refresh_token"],
                "expires_at": time.time() + float(answer.get("expires_in") or 3600) - 60})
    return got


def finish(context, code: str, state_value: str) -> str:
    """The callback: the code exchanged for his tokens (the state must be the one sent), then his shop found. Says
    which shop; ValueError when it can't be done."""
    got = load(_path(context))
    if not got.get("verifier") or not state_value or state_value != got.get("state"):
        raise ValueError("That sign-in didn't come from MIA's Connect: press Connect To Etsy again.")
    got = _tokens(context, got, {"grant_type": "authorization_code", "redirect_uri": callback(context),
                                 "code": str(code or ""), "code_verifier": got["verifier"]})
    got.pop("verifier", None)
    got.pop("state", None)
    user_id = str(got["access_token"]).split(".", 1)[0]
    shops = _get(context, got, f"/application/users/{urllib.parse.quote(user_id)}/shops")
    shop = shops if shops.get("shop_id") else next(iter(shops.get("results") or []), {})
    if not shop.get("shop_id"):
        _keep(context, got)
        raise ValueError("Signed in, but Etsy shows no shop on that account yet: open your shop, then Connect again.")
    got.update({"shop_id": str(shop["shop_id"]), "shop_name": str(shop.get("shop_name") or ""),
                "since": int(time.time()) - 7 * 86400})
    _keep(context, got)
    return f"Connected to your Etsy shop {got['shop_name'] or ''}. New paid orders come in by themselves."


def _token(context, got: dict) -> dict:
    """His tokens, refreshed first when they've run out."""
    if float(got.get("expires_at") or 0) > time.time() and got.get("access_token"):
        return got
    got = _tokens(context, got, {"grant_type": "refresh_token", "refresh_token": got["refresh_token"]})
    _keep(context, got)
    return got


def _get(context, got: dict, path: str, query: Optional[dict] = None) -> dict:
    """A read from Etsy's API with his tokens."""
    url = f"{API}{path}" + (f"?{urllib.parse.urlencode(query)}" if query else "")
    return _fetcher(context)("GET", url, {"x-api-key": _api_key(got),
                                          "Authorization": f"Bearer {got['access_token']}"}, None)


def _money(value) -> float:
    """Pure logic. Etsy's money ({amount, divisor}) as a number; 0 when it isn't one."""
    try:
        return float(value["amount"]) / float(value.get("divisor") or 100)
    except (TypeError, KeyError, ValueError, ZeroDivisionError):
        return 0.0


def sales_of(receipts: list) -> list[dict]:
    """Pure logic. Etsy's paid receipts as sales, one an item, the shape core/etsy_orders reads: {order, buyer, item,
    quantity, price, date}."""
    out = []
    for receipt in receipts:
        if not isinstance(receipt, dict) or not receipt.get("receipt_id"):
            continue
        when = receipt.get("create_timestamp") or receipt.get("created_timestamp")
        date = datetime.fromtimestamp(float(when)).strftime("%m/%d/%Y") if when else ""
        for item in receipt.get("transactions") or []:
            if not isinstance(item, dict):
                continue
            quantity = max(1, int(item.get("quantity") or 1))
            out.append({"order": str(receipt["receipt_id"]), "buyer": str(receipt.get("name") or ""),
                        "item": str(item.get("title") or ""), "quantity": quantity,
                        "price": round(_money(item.get("price")) * quantity, 2), "date": date})
    return out


def receipts(context, got: dict) -> list:
    """His shop's paid receipts since the last sync (up to 100, newest first)."""
    answer = _get(context, got, f"/application/shops/{urllib.parse.quote(got['shop_id'])}/receipts",
                  {"was_paid": "true", "min_created": int(got.get("since") or 0), "limit": 100})
    return [r for r in answer.get("results") or [] if isinstance(r, dict)]


def sync(context) -> str:
    """Brings in his new paid Etsy orders (see the module docstring), as MIA's own change under the grant check; says
    what came in ("" with nothing new, not connected, or held back by a stop-everything). Never raises: a problem is
    kept for the page and said once."""
    from core import etsy_orders, grants
    from core.actions import ActionError
    from core.person_settings import person_id
    from core.undo_log import recording

    got = load(_path(context))
    if not (got.get("refresh_token") and got.get("shop_id")) or getattr(context, "business", None) is None:
        return ""
    try:
        grants.require("printshop.import_orders", grants.MIA, granted=True)  # connecting Etsy is his yes to this
    except ActionError:
        return ""
    started = int(time.time())
    try:
        got = _token(context, got)
        sales = sales_of(receipts(context, got))
    except ValueError as problem:
        said = str(problem)
        if got.get("said") != said:
            got["said"] = said
            _keep(context, got)
            return f"Etsy: {said}"
        return ""
    said = ""
    if sales:
        with recording("etsy_orders", person_id(context)) as change:
            try:
                said = etsy_orders.import_sales(context, sales)
            except ValueError:
                said = ""  # nothing new
        undo = getattr(context, "undo", None)
        if undo is not None and change.files:
            change.by, change.summary = "mia", "Brought in new Etsy orders"
            undo.add(change)
    got.update({"since": started - 3600, "last_sync": datetime.now().isoformat(timespec="minutes"), "said": said})
    _keep(context, got)
    return said
