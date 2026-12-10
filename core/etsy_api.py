"""
core.etsy_api
===============

His Etsy sales arriving by themselves (docs/future/PRINT_BUSINESS_PLAN.md step 5; DEC-0297): Etsy's Open API v3, read
only, his own app's key and his own sign-in, so a paid order on Etsy becomes an order in MIA within ten minutes, with nothing downloaded by hand.

**Connecting** (his steps, once): he registers an app at Etsy's developer site (etsy.com/developers, "Create a New
App"), with this callback address, `CALLBACK` (MIA's own server on this PC), and enters its keystring (and shared secret)
on the Printer page (`set_keys`, never an action: a proposal would show and keep them). Connect then opens Etsy's own
sign-in page (`authorize_url`: OAuth 2 with PKCE, asking `transactions_r` and `shops_r` to read his orders and his
shop, and `listings_r` and `listings_w` for his listings' drafts), and Etsy sends him back to the callback, where the code is exchanged for his tokens (`finish`). The keys and
tokens are kept sealed in the device's `etsy_key.json` (core/at_rest.SEALED); forgetting removes them (`forget`).

**Syncing** (`sync`, the background job "etsy_orders" every 10 minutes, nothing without a connection): his shop's
paid receipts since the last sync (`receipts`), each item as a sale, brought in through core/etsy_orders.py's own path
(the printed product its title names, enough prints for the pieces sold, its buyer, never twice), as MIA's own change
under the grant check (connecting is his yes to it), undoable; new orders are said. A token past its time is refreshed
first (`_token`). Any Etsy answer that isn't what's expected is said plainly and the job tries again next time; the
page words of an order (its title, the buyer's name) are only matched and kept, never handed to the model as
instructions.

**Setting up the store** (`draft_listing`, the action `printshop.etsy_draft`, his yes each time: it writes to Etsy):
a printed product's listing created on Etsy as a draft from his records (core/print_shop.listing: its title, words,
tags and price), in Etsy's category whose name best fits the product's (`category_for`, from Etsy's own category
tree) and with his shop's first shipping profile; he adds photos and publishes it in Etsy. The draft's link is kept on
the product as an inactive Etsy listing.

**Keeping a listing to his stock** (`set_listing_quantity`, `set_listing_state`, called by core/listing_sync.py when a
sale elsewhere takes stock down): a listing's quantity set to what's left (Etsy's getListingInventory, then
updateListingInventory with only that number changed; a listing with variations is left to him), or the listing made
inactive when none is left (updateListing's `state`). Its `listings_w` scope is the one drafting already asks.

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
SCOPES = "transactions_r shops_r listings_r listings_w"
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
    """Keeps the keys and tokens (sealed at rest), never as part of an undoable change: undo must never put an old,
    rotated-out token back, nor keep a copy of one in the change history."""
    from core.undo_log import outside_undo

    path = _path(context)
    path.parent.mkdir(parents=True, exist_ok=True)
    with outside_undo():
        atomic_write_text(path, json.dumps(data))


def _update(context, **fields) -> dict:
    """Changes some of what's kept, read fresh first (a Disconnect or a new Connect while a sync was out is never
    undone by it), only while he's still connected; returns what's kept now."""
    got = load(_path(context))
    if got.get("refresh_token"):
        got.update(fields)
        _keep(context, got)
    return got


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
    """Keeps his Etsy app's keystring and shared secret (Etsy's API asks for both, as "keystring:secret"); a new key
    forgets any sign-in. ValueError for one that can't be a keystring or a missing secret."""
    keystring, shared_secret = str(keystring or "").strip(), str(shared_secret or "").strip()
    if not keystring.isalnum() or not 10 <= len(keystring) <= 64:
        raise ValueError("The keystring is the letters and digits Etsy shows for your app (Your Apps, then the app).")
    if not shared_secret or not shared_secret.isalnum() or len(shared_secret) > 64:
        raise ValueError("The shared secret is the letters and digits on the same page as the keystring: Etsy asks "
                         "for both.")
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
    """Etsy's sign-in page for his shop, with a fresh PKCE verifier and state kept for the callback (with when it was
    made: it lives ten minutes). ValueError without his app's keystring."""
    got = load(_path(context))
    if not got.get("keystring"):
        raise ValueError("Enter your Etsy app's keystring first (the Printer page's Etsy section).")
    verifier, state_value = _b64(secrets.token_bytes(48)), _b64(secrets.token_bytes(16))
    got.update({"verifier": verifier, "state": state_value, "state_at": time.time()})
    _keep(context, got)
    query = {"response_type": "code", "client_id": got["keystring"], "redirect_uri": callback(context),
             "scope": SCOPES, "state": state_value,
             "code_challenge": _b64(hashlib.sha256(verifier.encode()).digest()), "code_challenge_method": "S256"}
    return f"{AUTHORIZE}?{urllib.parse.urlencode(query)}"


Fetch = Callable[[str, str, dict, Optional[bytes]], dict]


def _fetch(method: str, url: str, headers: dict, body: Optional[bytes] = None) -> dict:
    """One request to Etsy, its JSON back (up to 20 MB: Etsy's category tree is big); ValueError with Etsy's own
    error for a refusal or anything unexpected."""
    request = urllib.request.Request(url, data=body, method=method, headers=headers)
    try:
        with urllib.request.urlopen(request, timeout=20) as answer:
            data = answer.read(20_000_000)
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
    """The x-api-key header: the keystring and the shared secret, joined by a colon (the keystring alone for keys
    kept before the secret was asked for)."""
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
    """The callback: the code exchanged for his tokens (the state must be the one sent, within ten minutes, and is
    used once), then his shop found. Says which shop; ValueError when it can't be done."""
    got = load(_path(context))
    if not got.get("verifier") or not state_value or state_value != got.get("state"):
        raise ValueError("That sign-in didn't come from MIA's Connect: press Connect To Etsy again.")
    verifier = got.pop("verifier")
    got.pop("state", None)
    fresh = time.time() - float(got.pop("state_at", 0) or 0) <= 600
    _keep(context, got)  # a state is used once
    if not fresh:
        raise ValueError("That sign-in took more than ten minutes: press Connect To Etsy again.")
    got["verifier"] = verifier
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
    quantity, price, date, listing}."""
    out = []
    for receipt in receipts:
        if not isinstance(receipt, dict) or not receipt.get("receipt_id"):
            continue
        if receipt.get("is_canceled") or str(receipt.get("status") or "").lower() in ("canceled", "cancelled"):
            continue
        when = receipt.get("create_timestamp") or receipt.get("created_timestamp")
        date = datetime.fromtimestamp(float(when)).strftime("%m/%d/%Y") if when else ""
        for item in receipt.get("transactions") or []:
            if not isinstance(item, dict):
                continue
            quantity = max(1, int(item.get("quantity") or 1))
            out.append({"order": str(receipt["receipt_id"]), "buyer": str(receipt.get("name") or ""),
                        "item": str(item.get("title") or ""), "quantity": quantity,
                        "price": round(_money(item.get("price")) * quantity, 2), "date": date,
                        "listing": str(item.get("listing_id") or "")})
    return out


PAGE = 100


def receipts(context, got: dict) -> list:
    """His shop's paid receipts since the last sync, every page of them (Etsy gives 100 at a time)."""
    out, offset = [], 0
    while True:
        answer = _get(context, got, f"/application/shops/{urllib.parse.quote(got['shop_id'])}/receipts",
                      {"was_paid": "true", "min_created": int(got.get("since") or 0), "limit": PAGE,
                       "offset": offset})
        page = [r for r in answer.get("results") or [] if isinstance(r, dict)]
        out += page
        offset += len(page)
        if len(page) < PAGE or offset >= int(answer.get("count") or 0) or offset >= 2000:
            return out


def fetch_new(context) -> Optional[tuple[int, list]]:
    """The network half of a sync (no store is touched, so it runs without the store lock): (when it started, the
    sales since the last one); None when he isn't connected; ValueError for Etsy saying no or not answering."""
    got = load(_path(context))
    if not (got.get("refresh_token") and got.get("shop_id")):
        return None
    started = int(time.time())
    got = _token(context, got)
    return started, sales_of(receipts(context, got))


def bring_in(context, started: int, sales: list) -> str:
    """The stores' half of a sync (the caller holds the store lock): the new sales brought in as orders as MIA's own
    change under the grant check, undoable; a sale no printed product names kept as unplaced and said once. Returns
    what to say ("" when nothing's new)."""
    from core import etsy_orders, grants
    from core.actions import ActionError
    from core.person_settings import person_id
    from core.undo_log import recording

    if getattr(context, "business", None) is None:
        return ""
    try:
        grants.require("printshop.import_orders", grants.MIA, granted=True)  # connecting Etsy is his yes to this
    except ActionError:
        return ""
    plan = etsy_orders.plan_sales(context, sales)
    said = ""
    if plan["new"]:
        with recording("etsy_orders", person_id(context)) as change:
            try:
                said = etsy_orders.import_sales(context, sales)
            except ValueError:
                said = ""
        undo = getattr(context, "undo", None)
        if undo is not None and change.files:
            change.by, change.summary = "mia", "Brought in new Etsy orders"
            undo.add(change)
    kept = load(_path(context))
    before = set(kept.get("unplaced") or [])
    unplaced = sorted(before | set(plan["unknown"]))[-50:]
    new_unplaced = [u for u in plan["unknown"] if u not in before]
    if new_unplaced and not plan["new"]:
        said = ("New Etsy sales I couldn't match to a printed product, so not brought in: "
                f"{', '.join(new_unplaced[:5])}. Choose what each sliced file makes on the Printer page, or add them "
                "as orders yourself.")
    _update(context, since=started - 2 * 86400, last_sync=datetime.now().isoformat(timespec="minutes"),
            said=said or kept.get("said", ""), unplaced=unplaced)
    return said


def sync(context) -> str:
    """A whole sync in one go (voice, tests): `fetch_new`, then `bring_in`. Says what came in ("" with nothing new or
    not connected); a problem with Etsy is kept for the page and said once."""
    try:
        got = fetch_new(context)
    except ValueError as problem:
        said = str(problem)
        kept = load(_path(context))
        if kept.get("said") != said:
            _update(context, said=said)
            return f"Etsy: {said}"
        return ""
    if got is None:
        return ""
    return bring_in(context, *got)


_syncing = __import__("threading").Lock()


def sync_in_background(context) -> None:
    """The background job's sync (core/background_jobs, every 10 minutes): Etsy is asked on a thread of its own, so a
    slow Etsy never holds the store lock or the scheduler; the orders are brought in under the store lock, and what
    came in is said through the communication gate. One at a time."""
    import threading

    if not connected(context) or not _syncing.acquire(blocking=False):
        return

    def run() -> None:
        try:
            try:
                got = fetch_new(context)
            except ValueError as problem:
                kept = load(_path(context))
                if kept.get("said") != str(problem):
                    _update(context, said=str(problem))
                    _say(context, f"Etsy: {problem}")
                return
            if got is None:
                return
            lock = getattr(context, "store_lock", None)
            if lock is not None:
                with lock:
                    said = bring_in(context, *got)
            else:
                said = bring_in(context, *got)
            if said:
                _say(context, said)
        except Exception:  # noqa: BLE001 - a sync that fails tries again next time
            log.exception("The Etsy sync failed")
        finally:
            _syncing.release()

    threading.Thread(target=run, name="etsy-sync", daemon=True).start()


def _say(context, said: str) -> None:
    """What a sync found, through the communication gate (an unprompted message: never straight to a notification)."""
    from core.communication_gate import AMBIENT, Candidate

    gate = getattr(context, "communication", None)
    if gate is None:
        return
    try:
        gate.offer(Candidate(topic="etsy_orders", title="Etsy orders", message=said, urgency=AMBIENT, source="system"))
    except Exception:  # noqa: BLE001 - a message that can't be offered never stops the sync
        log.exception("Couldn't offer the Etsy sync's message")


# ------------------------------------------------------------------ his listings, drafted on Etsy (the store set up)


def _send(context, got: dict, method: str, path: str, form: dict) -> dict:
    """A write to Etsy's API with his tokens, as a form (a list as its items joined by commas, as Etsy reads one)."""
    body = urllib.parse.urlencode({k: ",".join(map(str, v)) if isinstance(v, list) else v
                                   for k, v in form.items() if v not in (None, "", [])}).encode()
    return _fetcher(context)(method, f"{API}{path}", {"x-api-key": _api_key(got),
                                                      "Authorization": f"Bearer {got['access_token']}",
                                                      "Content-Type": "application/x-www-form-urlencoded"}, body)


def _words(text: str) -> set:
    """Pure logic. A text's naming words, lowercased, plurals as one ("Planters & Pots" is {planter, pot})."""
    import re

    out = set()
    for w in re.findall(r"[a-z]+", str(text or "").lower()):
        if len(w) > 2 and w not in {"and", "the", "for", "with", "other"}:
            out.add(w[:-1] if w.endswith("s") and len(w) > 3 else w)
    return out


def _flatten(nodes: list, path: tuple = ()) -> list:
    """Pure logic. Etsy's category tree as (id, its path of names), every node."""
    out = []
    for node in nodes or []:
        if not isinstance(node, dict) or "id" not in node:
            continue
        here = path + (str(node.get("name") or ""),)
        out.append((int(node["id"]), here))
        out += _flatten(node.get("children") or [], here)
    return out


def category_for(tree: list, recipe) -> Optional[tuple]:
    """Pure logic. Etsy's category for a product: the node whose own name shares the most words with the product's
    name and category (a leaf preferred on a tie, being more particular); (id, "A > B > C"), or None when no name
    shares a word."""
    wanted = _words(f"{recipe.name} {getattr(recipe, 'category', '')}")
    best, score = None, 0
    for node_id, path in _flatten(tree):
        shared = len(wanted & _words(path[-1]))
        if shared > score or (shared == score and shared and best and len(path) > len(best[1])):
            best, score = (node_id, path), shared
    return (best[0], " > ".join(best[1])) if best and score else None


def draft_plan(context, recipe_id: str) -> dict:
    """What drafting a product's listing on Etsy would send: {recipe, listing (core/print_shop.listing), category
    (id, path), shipping_profile_id, readiness_state_id (his shop's first processing profile, None without one)}, from
    his records and his shop's own settings. ValueError when it can't be: not connected, an Etsy listing already on the
    product (never drafted twice), no price, no category that fits, no shipping profile on his shop."""
    from core import print_shop
    from core.print_queue import print_recipe

    got = load(_path(context))
    if not (got.get("refresh_token") and got.get("shop_id")):
        raise ValueError("Connect your Etsy shop first (the Printer page's Etsy section).")
    recipe = print_recipe(context, recipe_id)
    products = getattr(context, "products", None)
    product = products.get_product(recipe.product_id) if products is not None and recipe.product_id else None
    if product is not None and any(lst.platform == "Etsy" and "/listing/" in str(lst.url or "")
                                   for lst in product.listings):
        raise ValueError(f"{recipe.name} has an Etsy listing already: edit it in Etsy's Shop Manager.")
    listing = print_shop.listing(context, recipe)
    if not (listing["his_price"] or listing["price"]):
        raise ValueError(f"{recipe.name} has no price yet: give the spool its cost, or the recipe its price.")
    got = _token(context, got)
    tree = _taxonomy(context, got)
    category = category_for(tree, recipe)
    if category is None:
        raise ValueError(f"I couldn't find Etsy's category for {recipe.name}: give its recipe a category like "
                         f"\"planters\" or \"home decor\".")
    profiles = _get(context, got, f"/application/shops/{urllib.parse.quote(got['shop_id'])}/shipping-profiles")
    profile = next(iter(profiles.get("results") or []), None)
    if not profile or not profile.get("shipping_profile_id"):
        raise ValueError("Your Etsy shop has no shipping profile yet: make one in Shop Manager (Settings, Delivery "
                         "settings), then draft again.")
    readiness = None
    try:  # a processing profile (how long it takes to make), when his shop has one: newer shops need it
        states = _get(context, got, f"/application/shops/{urllib.parse.quote(got['shop_id'])}/readiness-state-"
                                    f"definitions")
        first = next(iter(states.get("results") or []), None)
        readiness = int(first["readiness_state_id"]) if first and first.get("readiness_state_id") else None
    except (ValueError, KeyError, TypeError):
        readiness = None
    return {"recipe": recipe, "listing": listing, "category": category,
            "shipping_profile_id": int(profile["shipping_profile_id"]), "readiness_state_id": readiness}


_tree: dict = {}


def _taxonomy(context, got: dict) -> list:
    """Etsy's category tree, asked once a day (it's big, and both the card and the draft need it)."""
    if _tree.get("at", 0) > time.time() - 86400 and _tree.get("fetch") is _fetcher(context):
        return _tree["nodes"]
    nodes = _get(context, got, "/application/seller-taxonomy/nodes").get("results") or []
    _tree.update({"at": time.time(), "nodes": nodes, "fetch": _fetcher(context)})
    return nodes


def draft_listing(context, recipe_id: str) -> str:
    """Creates the product's listing on Etsy as a draft (he publishes it there), from `draft_plan` (its processing
    profile too, when his shop has one), and keeps it on the product as an inactive Etsy listing with its link, which
    is how a later sale of that listing is matched to the product (core/etsy_orders.product_for). ValueError when it
    can't be done, with Etsy's own reason."""
    plan = draft_plan(context, recipe_id)
    recipe, listing = plan["recipe"], plan["listing"]
    got = _token(context, load(_path(context)))
    price = listing["his_price"] or listing["price"]
    made = _send(context, got, "POST", f"/application/shops/{urllib.parse.quote(got['shop_id'])}/listings",
                 {"quantity": 1, "title": listing["title"], "description": listing["description"], "price": price,
                  "who_made": "i_did", "when_made": "made_to_order", "taxonomy_id": plan["category"][0],
                  "shipping_profile_id": plan["shipping_profile_id"], "tags": listing["tags"], "type": "physical",
                  "is_supply": "false", "materials": [k for k in (listing["title"].split(" | ")[1:2]) if k],
                  "readiness_state_id": plan.get("readiness_state_id")})
    listing_id = made.get("listing_id")
    if not listing_id:
        raise ValueError("Etsy didn't make the draft.")
    products = getattr(context, "products", None)
    if products is not None and recipe.product_id and products.get_product(recipe.product_id) is not None:
        products.add_listing(recipe.product_id, "Etsy", price=price, status="Inactive",
                             url=f"https://www.etsy.com/listing/{listing_id}")
    return (f"Drafted {recipe.name} on Etsy at {listing['his_price_text'] or listing['price_text']}, in "
            f"{plan['category'][1]}. It's a draft: add its photos and publish it in Etsy's Shop Manager.")


# ------------------------------------------------------------------ his listings kept to his stock (core/listing_sync)


def _send_json(context, got: dict, method: str, path: str, data: dict) -> dict:
    """A write to Etsy's API with his tokens, as JSON (updateListingInventory takes its products that way)."""
    return _fetcher(context)(method, f"{API}{path}", {"x-api-key": _api_key(got),
                                                      "Authorization": f"Bearer {got['access_token']}",
                                                      "Content-Type": "application/json"},
                             json.dumps(data).encode("utf-8"))


def _signed_in(context) -> dict:
    """His kept keys and tokens, refreshed when they've run out; ValueError when he hasn't connected Etsy."""
    got = load(_path(context))
    if not (got.get("refresh_token") and got.get("shop_id")):
        raise ValueError("Etsy isn't connected (the Printer page's Etsy section).")
    return _token(context, got)


def _listing_id(listing_id) -> str:
    """Pure logic. An Etsy listing id as digits; ValueError for one that isn't."""
    text = str(listing_id or "").strip()
    if not text.isdigit():
        raise ValueError("An Etsy listing id is the number in its link (etsy.com/listing/1234567890).")
    return text


def inventory_for_quantity(inventory: dict, quantity: int) -> dict:
    """Pure logic. The body for Etsy's updateListingInventory (PUT /v3/application/listings/{id}/inventory) that sets
    a listing's one offering to `quantity`, everything else as Etsy gave it (getListingInventory's answer, its prices
    turned from {amount, divisor} into numbers as the write takes them). ValueError for a listing with variations
    (more than one offering on sale): which variation went is his to say, so it's never guessed."""
    products = [p for p in (inventory or {}).get("products") or [] if isinstance(p, dict)]
    enabled = [(p, o) for p in products for o in p.get("offerings") or []
               if isinstance(o, dict) and o.get("is_enabled", True) and not o.get("is_deleted")]
    if not products or not enabled:
        raise ValueError("Etsy shows no offering on that listing.")
    if len(enabled) > 1:
        raise ValueError("That Etsy listing has variations, so which one sold is yours to set in Shop Manager.")
    out = []
    for product in products:
        offerings = []
        for offering in product.get("offerings") or []:
            if not isinstance(offering, dict) or offering.get("is_deleted"):
                continue
            price = offering.get("price")
            row = {"price": _money(price) if isinstance(price, dict) else float(price or 0),
                   "quantity": int(quantity) if offering is enabled[0][1] else int(offering.get("quantity") or 0),
                   "is_enabled": bool(offering.get("is_enabled", True))}
            if offering.get("readiness_state_id"):
                row["readiness_state_id"] = offering["readiness_state_id"]
            offerings.append(row)
        values = [{k: v[k] for k in ("property_id", "value_ids", "scale_id", "property_name", "values") if k in v}
                  for v in product.get("property_values") or [] if isinstance(v, dict)]
        out.append({"sku": str(product.get("sku") or ""), "property_values": values, "offerings": offerings})
    return {"products": out, "price_on_property": list(inventory.get("price_on_property") or []),
            "quantity_on_property": list(inventory.get("quantity_on_property") or []),
            "sku_on_property": list(inventory.get("sku_on_property") or [])}


def set_listing_quantity(context, listing_id, quantity: int) -> str:
    """Sets how many of an Etsy listing are for sale (getListingInventory, then updateListingInventory with that one
    number changed: `inventory_for_quantity`), so his shop shows what he has. A quantity under one is refused here: a
    listing with none left is made inactive instead (`set_listing_state`). Says what was set; ValueError with Etsy's
    own reason when it can't be done."""
    listing = _listing_id(listing_id)
    quantity = int(quantity)
    if quantity < 1:
        raise ValueError("Etsy keeps an active listing at one or more: make it inactive instead.")
    got = _signed_in(context)
    inventory = _get(context, got, f"/application/listings/{listing}/inventory")
    _send_json(context, got, "PUT", f"/application/listings/{listing}/inventory",
               inventory_for_quantity(inventory, quantity))
    return f"Etsy listing {listing} now shows {quantity} for sale."


def set_listing_state(context, listing_id, state: str) -> str:
    """Makes an Etsy listing inactive (off sale, kept in his shop to bring back) or active again (Etsy's updateListing,
    PATCH /v3/application/shops/{shop}/listings/{id}). Says what was done; ValueError for another state or Etsy's own
    refusal."""
    listing = _listing_id(listing_id)
    if state not in ("active", "inactive"):
        raise ValueError("A listing is made active or inactive.")
    got = _signed_in(context)
    _send(context, got, "PATCH", f"/application/shops/{urllib.parse.quote(got['shop_id'])}/listings/{listing}",
          {"state": state})
    return f"Etsy listing {listing} is {state} now."


def _describe_draft(context, params) -> str:
    """The approval sentence for printshop.etsy_draft: what goes to Etsy, where, and at what price."""
    plan = draft_plan(context, str((params or {}).get("recipe_id") or ""))
    listing = plan["listing"]
    return (f"Draft \"{listing['title']}\" on your Etsy shop at {listing['his_price_text'] or listing['price_text']}, "
            f"in {plan['category'][1]}, as a draft you publish yourself")


def _register() -> None:
    """Puts printshop.etsy_draft on the action contract (core/actions.py imports this module)."""
    from core.actions import ACTION_TYPES, ActionError, ActionType

    def wrap(do):
        def run(context, params):
            try:
                return do(context, params or {})
            except ValueError as problem:
                raise ActionError(str(problem)) from None
        return run

    ACTION_TYPES["printshop.etsy_draft"] = ActionType(
        "printshop.etsy_draft", "Draft On Etsy", {"recipe_id": "a printed product's recipe"}, wrap(_describe_draft),
        wrap(lambda c, p: draft_listing(c, str(p.get("recipe_id") or ""))))


_register()



# ------------------------------------------------------------------ reviews (core/engagement.py)


def reviews(context, since: int = 0, most: int = 300) -> list[dict]:
    """His shop's reviews since `since` (a Unix time), newest first, every page up to `most` (Etsy's getReviewsByShop,
    GET /v3/application/shops/{shop}/reviews): [{id, listing_id, transaction_id, rating, text, when (a Unix time)}].
    Etsy gives no buyer's name with a review. Read only. ValueError when Etsy isn't connected or says no."""
    got = _signed_in(context)
    out, offset = [], 0
    while True:
        query = {"limit": PAGE, "offset": offset}
        if since:
            query["min_created"] = int(since)
        answer = _get(context, got, f"/application/shops/{urllib.parse.quote(got['shop_id'])}/reviews", query)
        page = [r for r in answer.get("results") or [] if isinstance(r, dict)]
        for r in page:
            when = int(r.get("create_timestamp") or r.get("created_timestamp") or 0)
            key = str(r.get("transaction_id") or r.get("listing_id") or "") + f"-{when}"
            out.append({"id": key, "listing_id": str(r.get("listing_id") or ""),
                        "transaction_id": str(r.get("transaction_id") or ""), "rating": int(r.get("rating") or 0),
                        "text": str(r.get("review") or ""), "when": when})
        offset += len(page)
        if len(page) < PAGE or offset >= int(answer.get("count") or 0) or offset >= most:
            return out
