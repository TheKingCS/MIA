"""
core.email_inbox
==================

The read-only transport for DEC-0133: fetch the owner's recent messages over IMAP so `core.email_extract` can pull
facts from them. Read-only in the strict sense — the mailbox is opened with `readonly=True` and only FETCH is ever
issued, never STORE, COPY or EXPUNGE, so MIA can read the inbox but can never change, move or delete a message.

Gmail (and most providers) allow IMAP with an **app password**, so this needs no Google Cloud project — the owner
generates an app password once and MIA connects with it. The password is a secret: it lives sealed at rest (DEC-0126)
and is never logged. `message_to_dict` is pure (no network), so the parsing is tested without a live server.

Only `text/plain` is read; HTML parts are skipped (the facts live in the plain text, and parsing HTML would pull in
tracking and markup). Nothing here is stored — the caller keeps only the facts the owner approves.
"""

from __future__ import annotations

import email
import imaplib
from email.header import decode_header, make_header
from email.message import Message
from typing import Optional

from core.logger import get_logger

log = get_logger(__name__)

GMAIL_IMAP = "imap.gmail.com"


def _header(msg: Message, name: str) -> str:
    """One header, decoded to text (handles =?utf-8?...?= encoded headers)."""
    raw = msg.get(name, "")
    try:
        return str(make_header(decode_header(raw)))
    except (ValueError, LookupError):
        return raw or ""


def _plain_body(msg: Message) -> str:
    """The message's text/plain content (the first such part), decoded; '' when there's only HTML."""
    if msg.is_multipart():
        for part in msg.walk():
            if part.get_content_type() == "text/plain" and "attachment" not in str(part.get("Content-Disposition", "")):
                return _decode(part)
        return ""
    return _decode(msg) if msg.get_content_type() == "text/plain" else ""


def _decode(part: Message) -> str:
    """A part's payload as text, best-effort over its charset."""
    payload = part.get_payload(decode=True)
    if payload is None:
        return ""
    charset = part.get_content_charset() or "utf-8"
    try:
        return payload.decode(charset, errors="replace")
    except (LookupError, ValueError):
        return payload.decode("utf-8", errors="replace")


def message_to_dict(raw_bytes: bytes, uid: str) -> dict:
    """Pure: parse raw RFC822 bytes into the {from, subject, date, body, id} shape email_extract expects."""
    msg = email.message_from_bytes(raw_bytes)
    return {
        "from": _header(msg, "From"),
        "subject": _header(msg, "Subject"),
        "date": _header(msg, "Date"),
        "body": _plain_body(msg),
        "id": uid,
    }


def fetch_recent(user: str, app_password: str, host: str = GMAIL_IMAP, since_days: int = 30,
                 limit: int = 100, mailbox: str = "INBOX") -> list[dict]:
    """The owner's recent messages as dicts, newest first. Read-only: the mailbox is opened readonly and only FETCH is
    used. Raises imaplib.IMAP4.error on a login or protocol problem (the caller decides what to tell the person — never
    log the password)."""
    from datetime import datetime, timedelta

    since = (datetime.now() - timedelta(days=since_days)).strftime("%d-%b-%Y")
    out: list[dict] = []
    client = imaplib.IMAP4_SSL(host)
    try:
        client.login(user, app_password)
        client.select(mailbox, readonly=True)  # readonly: MIA can never change a flag, move or delete
        typ, data = client.uid("search", None, f'(SINCE {since})')
        if typ != "OK":
            return out
        uids = (data[0] or b"").split()[-limit:]
        for uid in reversed(uids):
            typ, fetched = client.uid("fetch", uid, "(RFC822)")
            if typ == "OK" and fetched and isinstance(fetched[0], tuple):
                out.append(message_to_dict(fetched[0][1], uid.decode("ascii", "replace")))
    finally:
        try:
            client.logout()
        except Exception:  # noqa: BLE001 - logout failing must never mask the real work
            log.info("IMAP logout failed (ignored)")
    return out
