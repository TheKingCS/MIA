---
id: K-0721
kind: implementation
title: Email facts (DEC-0133) overlap the Inbox mail reader (DEC-0120)
status: confirmed
by: claude
created: 2026-12-09T13:47:45+00:00
concerns: core/email_extract.py, core/email_inbox.py, core/inbox_mail.py, tools/watch_email.py
from: dec:DEC-0133, dec:DEC-0120
---
core/email_extract.py turns one message into secret-free facts (purchase, service, bill, warranty, delivery) in plain code; core/email_inbox.py fetches read-only over IMAP (select readonly, FETCH only); tools/watch_email previews what it would find and writes nothing. Built 2026-11-08 and only committed 2026-12-09. By then core/inbox_mail.fetch_receipts (DEC-0120) already read the everyday mailbox with a sealed password and filed receipts, invoices and warranties with Undo. So don't wire email_inbox as a second IMAP path: anything new (bill notices updating a Bill) should come in through inbox_mail and the Inbox's filing, reusing email_extract's bill matcher.
