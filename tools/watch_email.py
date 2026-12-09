"""
tools.watch_email
===================

See what MIA would find in your inbox (DEC-0133), without changing anything. Reads your recent mail read-only and
prints the facts `core.email_extract` pulls out — purchases, services, bills, warranties — so you can judge the
extraction before any of it becomes a record. It writes nothing and stores nothing.

Set up once (Gmail): turn on 2-Step Verification, then create an App Password (Google Account → Security → App
passwords). Then:

    set MIA_EMAIL_USER=you@gmail.com
    set MIA_EMAIL_APP_PASSWORD=the 16-char app password
    python -m tools.watch_email              # last 30 days
    python -m tools.watch_email --days 90

The app password is read from the environment here (a first look); the real flow seals it at rest (DEC-0126) via the
Connect Apps page. Nothing is printed but the facts and counts — never the password.
"""

from __future__ import annotations

import os
import sys
from typing import Optional

from core.email_extract import extract


def main(argv: Optional[list] = None) -> int:
    """Fetch recent mail and print the facts found. 1 when credentials are missing or the inbox can't be reached."""
    import imaplib

    args = argv if argv is not None else sys.argv[1:]
    days = 30
    if "--days" in args:
        try:
            days = int(args[args.index("--days") + 1])
        except (ValueError, IndexError):
            print("--days needs a number, e.g. --days 90")
            return 1

    user = os.environ.get("MIA_EMAIL_USER", "")
    password = os.environ.get("MIA_EMAIL_APP_PASSWORD", "")
    if not user or not password:
        print("Set MIA_EMAIL_USER and MIA_EMAIL_APP_PASSWORD first (a Gmail App Password — see this file's header).")
        return 1

    from core.email_inbox import fetch_recent

    try:
        messages = fetch_recent(user, password, since_days=days)
    except imaplib.IMAP4.error as problem:
        print(f"Couldn't read the inbox ({type(problem).__name__}). Check the address and app password.")
        return 1

    facts = [f for m in messages for f in extract(m)]
    by_kind: dict[str, list] = {}
    for f in facts:
        by_kind.setdefault(f.kind, []).append(f)

    print(f"Read {len(messages)} messages from the last {days} days (read-only). Found {len(facts)} facts:\n")
    for kind in ("purchase", "service", "bill", "warranty", "delivery"):
        rows = by_kind.get(kind, [])
        if rows:
            print(f"  {kind.upper()} ({len(rows)}):")
            for f in rows:
                print(f"    - {f.title}  [{f.confidence}]")
            print()
    if not facts:
        print("  Nothing MIA recognised. (She reads order confirmations, receipts, bills and warranty notices.)")
    print("Nothing was saved — this is a preview. On the real flow each of these becomes a proposal you approve.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
