"""
core.alexa_skill
==================

MIA on an Amazon Echo (2026-12-16), through a private Alexa skill on Zac's own Amazon account: "Alexa, ask MIA ..."
sends what he said to MIA's server, which answers in words for the Echo to speak. Setup and the reasons are in
docs/mia_os/ECHO_PLAN.md; the skill's words are deploy/alexa/interaction_model.json.

This module is the skill's logic; server/app.py's `/alexa` route runs the turn.

- **Only Amazon, only his skill** (`check`): every request is refused unless it is signed by Amazon
  (`verify_signature`: the certificate from Amazon's own address (`cert_url_ok`), naming echo-api.amazon.com,
  chaining to a trusted root, signing the exact body), is no more than 150 seconds old (`fresh`), and names his
  skill's id (`alexa.skill_id` in the config). A skill id not set turns the whole thing off.
- **What was said** (`read`): the request's kind and words: open ("Alexa, open MIA"), a question (the `AskIntent`'s
  `words`), help, stop, or the session ending.
- **Her answer as speech** (`speech`): plain text for the Echo to say, without the screen's markdown, and short enough
  for it, the session kept open for a next question.

Alexa waits about 8 seconds for an answer, so the route gives the turn `BUDGET` seconds and then says `STILL_WORKING`,
sending her answer to his phone as a notification when it's ready.
"""

from __future__ import annotations

import base64
import re
import time
import urllib.request
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Callable, Optional
from urllib.parse import urlparse
import posixpath

BUDGET = 6.5  # seconds a turn may take before the Echo is told she's still working (Alexa waits about 8)
FRESH_SECONDS = 150  # Amazon's own limit on a request's age
SAY_LIMIT = 6000  # characters: Alexa says at most 8000; a longer answer is cut at a sentence and sent to the phone

WELCOME = "Hi, it's MIA. What do you need?"
HELP = "Ask me anything you'd ask me on your phone, like what's on today, or how to fix a running toilet."
GOODBYE = "Okay."
NOT_HEARD = "I didn't catch that. Say it again?"
STILL_WORKING = "That one's taking me a little longer. I'll send the answer to your phone."
CUT_SHORT = " The rest is on your phone."
AGAIN = "Anything else?"


class Refused(Exception):
    """A request that isn't Amazon's, isn't fresh, or isn't for his skill: answered with nothing."""


@dataclass
class Asked:
    """What one request asks: its `kind` ("open", "ask", "help", "stop", "ended", "fallback"), the words said (for
    "ask"), the Alexa session it's in and the Amazon user it came from."""

    kind: str
    words: str = ""
    session: str = ""
    user: str = ""


def cert_url_ok(url: str) -> bool:
    """Pure logic. Whether a SignatureCertChainUrl is Amazon's own, as Amazon says to check: https, the host
    s3.amazonaws.com, port 443 if one is given, and a path under /echo.api/ once dots are resolved."""
    try:
        parts = urlparse(url or "")
        port = parts.port
    except ValueError:
        return False
    path = posixpath.normpath(parts.path or "/")
    return (parts.scheme.lower() == "https" and (parts.hostname or "").lower() == "s3.amazonaws.com"
            and port in (None, 443) and path.startswith("/echo.api/"))


def _roots():
    """The trusted root certificates: certifi's list (which comes with the server's requirements)."""
    import certifi
    from cryptography import x509

    return x509.load_pem_x509_certificates(open(certifi.where(), "rb").read())


def _fetch(url: str) -> bytes:
    """The certificate chain at Amazon's address."""
    with urllib.request.urlopen(url, timeout=5) as reply:  # noqa: S310 - only an address cert_url_ok has passed
        return reply.read(64 * 1024)


_CHAINS: dict = {}  # the chains fetched, by address: Amazon serves one chain for a long time


def verify_signature(body: bytes, cert_url: str, signature: str, fetch: Callable[[str], bytes] = _fetch,
                     roots=None, now: Optional[datetime] = None) -> None:
    """Raises `Refused` unless `body` is signed by Amazon: the chain at `cert_url` (Amazon's own address) is in date,
    names echo-api.amazon.com, chains to a trusted root (`roots`, or certifi's), and its key's SHA-256 signature
    (`signature`, the Signature-256 header, base64) is of exactly these bytes."""
    from cryptography import x509
    from cryptography.exceptions import InvalidSignature
    from cryptography.hazmat.primitives import hashes
    from cryptography.hazmat.primitives.asymmetric import padding
    from cryptography.x509.verification import PolicyBuilder, Store, VerificationError

    if not cert_url_ok(cert_url):
        raise Refused("certificate address isn't Amazon's")
    if not signature:
        raise Refused("no signature")
    pem = _CHAINS.get(cert_url)
    if pem is None:
        pem = fetch(cert_url)
    try:
        chain = x509.load_pem_x509_certificates(pem)
    except ValueError as error:
        raise Refused("certificate unreadable") from error
    leaf, between = chain[0], chain[1:]
    builder = PolicyBuilder().store(Store(list(roots) if roots is not None else _roots()))
    builder = builder.time(now or datetime.now(timezone.utc))
    try:
        builder.build_server_verifier(x509.DNSName("echo-api.amazon.com")).verify(leaf, between)
    except VerificationError as error:
        raise Refused("certificate isn't Amazon's") from error
    _CHAINS[cert_url] = pem
    try:
        leaf.public_key().verify(base64.b64decode(signature), body, padding.PKCS1v15(), hashes.SHA256())
    except (InvalidSignature, ValueError) as error:
        raise Refused("signature doesn't match") from error


def fresh(request: dict, now: Optional[float] = None) -> bool:
    """Pure logic. Whether the request's timestamp is within `FRESH_SECONDS` of now (either way)."""
    stamp = str((request.get("request") or {}).get("timestamp") or "")
    try:
        sent = datetime.fromisoformat(stamp.replace("Z", "+00:00")).timestamp()
    except ValueError:
        return False
    return abs((time.time() if now is None else now) - sent) <= FRESH_SECONDS


def skill_of(request: dict) -> str:
    """Pure logic. The skill id a request names (the session's, else the context's)."""
    session = (request.get("session") or {}).get("application") or {}
    system = ((request.get("context") or {}).get("System") or {}).get("application") or {}
    return str(session.get("applicationId") or system.get("applicationId") or "")


def check(request: dict, skill_id: str, now: Optional[float] = None) -> None:
    """Pure logic. Raises `Refused` unless his skill id is set, the request names it and it's fresh (the signature is
    `verify_signature`'s, checked first on the raw bytes)."""
    if not skill_id:
        raise Refused("no skill set up")
    if skill_of(request) != skill_id:
        raise Refused("another skill")
    if not fresh(request, now):
        raise Refused("too old")


_KINDS = {"LaunchRequest": "open", "SessionEndedRequest": "ended"}
_INTENTS = {"AMAZON.HelpIntent": "help", "AMAZON.StopIntent": "stop", "AMAZON.CancelIntent": "stop",
            "AMAZON.NavigateHomeIntent": "stop", "AMAZON.FallbackIntent": "fallback"}


def read(request: dict) -> Asked:
    """Pure logic. What the request asks (`Asked`): an `AskIntent` with words is "ask"; one without is "fallback"."""
    body = request.get("request") or {}
    session = str((request.get("session") or {}).get("sessionId") or "")
    user = str(((request.get("session") or {}).get("user") or {}).get("userId")
               or (((request.get("context") or {}).get("System") or {}).get("user") or {}).get("userId") or "")
    kind = _KINDS.get(str(body.get("type") or ""))
    if kind:
        return Asked(kind, session=session, user=user)
    intent = body.get("intent") or {}
    name = str(intent.get("name") or "")
    if name == "AskIntent":
        words = str(((intent.get("slots") or {}).get("words") or {}).get("value") or "").strip()
        return Asked("ask" if words else "fallback", words, session, user)
    return Asked(_INTENTS.get(name, "fallback"), session=session, user=user)


def plain(text: str) -> str:
    """Pure logic. Her answer as words to say: markdown marks, links' addresses and list bullets out, lines joined."""
    text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", str(text or ""))  # a link says its words
    text = re.sub(r"```.*?```", " ", text, flags=re.S)
    text = re.sub(r"^\s*(?:[-*•]|\d+[.)])\s+", "", text, flags=re.M)  # bullets and numbers at a line's start
    text = re.sub(r"[*_`#>]+", "", text)
    text = re.sub(r"\s*\n+\s*", " ", text)
    return re.sub(r"\s{2,}", " ", text).strip()


def fit(text: str) -> tuple[str, bool]:
    """Pure logic. The words cut to `SAY_LIMIT` at a sentence's end, and whether they were cut."""
    if len(text) <= SAY_LIMIT:
        return text, False
    head = text[:SAY_LIMIT]
    end = max(head.rfind(". "), head.rfind("? "), head.rfind("! "))
    return (head[:end + 1] if end > 0 else head).strip(), True


def speech(text: str, end: bool = False, reprompt: Optional[str] = AGAIN) -> dict:
    """Pure logic. The response Alexa expects: `text` said, the session kept open for a next question (with
    `reprompt` said if he's quiet) unless `end`."""
    out = {"outputSpeech": {"type": "PlainText", "text": text}, "shouldEndSession": bool(end)}
    if not end and reprompt:
        out["reprompt"] = {"outputSpeech": {"type": "PlainText", "text": reprompt}}
    return {"version": "1.0", "response": out}


def quiet() -> dict:
    """Pure logic. The response to a session ending: nothing said (Alexa allows no speech there)."""
    return {"version": "1.0", "response": {}}


def fixed(asked: Asked) -> Optional[dict]:
    """Pure logic. The response for a request that needs no turn (open, help, stop, ended, fallback), or None for a
    question."""
    if asked.kind == "open":
        return speech(WELCOME)
    if asked.kind == "help":
        return speech(HELP)
    if asked.kind == "stop":
        return speech(GOODBYE, end=True)
    if asked.kind == "ended":
        return quiet()
    if asked.kind == "fallback":
        return speech(NOT_HEARD)
    return None


def answer(reply_text: str) -> tuple[dict, bool]:
    """Pure logic. Her reply as the Echo's response, and whether it was cut (the whole then goes to his phone)."""
    said, cut = fit(plain(reply_text) or GOODBYE)
    return speech(said + (CUT_SHORT if cut else "")), cut
