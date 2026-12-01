---
id: K-0504
kind: implementation
title: The Bambu P1P on his network: a kept-open link, confirmed commands
status: confirmed
by: claude
created: 2026-12-01T02:07:49+00:00
concerns: core/bambu.py, core/printer.py, core/print_queue.py
from: task:print-business-2026-11-30
---
core/bambu.py speaks the P1P's local protocol with the standard library only (paho-mqtt couldn't be installed): MQTT 3.1.1 over TLS on 8883 (user bblp, the access code), implicit FTPS on 990 for the .3mf (data connection resuming the TLS session, closed without unwrap), and the camera on 6000 (80-byte hello, 16-byte frame header). The first design opened a session per status read under the store lock; the Fable review showed that blocks the scheduler for 6 s when the printer's off, overloads a P1P's few connections, and reports commands done that newer firmware refuses without Developer Mode. So each printer has one Link thread holding the session, all socket I/O on that thread (an outbox), the merged report read from memory, and Link.send waits for the reply with its sequence id or the state moving. A report without gcode_state is 'connecting', never idle. Certificates are pinned per port on first success. A command published then closed at once can be lost to a reset; the link avoids that by staying open. Watcher: compare against the last live state, say 'lost' only after 3 quiet looks, count a print via the printqueue.printed action under grants and undo recording.
