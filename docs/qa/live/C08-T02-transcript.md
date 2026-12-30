# C08-T02 transcript

The local model answers offline (15 pts, automatic scoring).

- Run: 20261230-075919-76e199 on 2026-12-30 07:59:19, cases.json version 1
- Model: qwen2.5:14b at http://127.0.0.1:50139 (num_ctx 16384); stub model (plumbing check, not a benchmark result)
- Status: **failed**: 1 of 5 cases passed (needs 5 of 5) [stub model: plumbing check, not a benchmark result]
- Threshold: 5 of 5 cases
- Pass rule: The run is offline as far as Python can make it: every proxy variable points at a local port nothing listens on (loopback exempt), and sockets and name lookups to anything but this computer are refused (tools/qa_live/driver.py OfflineGuard). Required for the test: the model's address is this computer (localhost, 127.x or ::1), and before MIA starts a fetch of an outside address and a direct socket to one both fail. Each case passes when the model itself was asked on that turn and answered (route starts with 'model', at least one model round answered) and the reply holds the expected answer. Outside connections MIA attempts during the run are listed in the results (refused, not counted against it).

## Requirements

- PASS model_url_loopback: model address http://127.0.0.1:50139
- PASS outside_fetch_failed: {"urllib_outside": "failed: URLError: <urlopen error [Errno 111] Connection refused>", "socket_outside": "failed: OSError: [Errno 101] QA offline guard: connect to ('192.0.2.1', 80) refused (network is unreachable)", "refused_before_mia": 1}

## off-01 (FAIL)

### Turn 1

**Said:** In one sentence, what gas do plants take in from the air to make their food?

**MIA:**

> This is the QA stub model speaking; it has no real answer.

- route: `model`, HTTP 200, 0.5 s, 1 model round(s)
- tools run: none
- PASS answered: answered
- PASS model_turn: route 'model', 1 model round(s)
- FAIL carbon dioxide: carbon dioxide: none found

## off-02 (FAIL)

### Turn 1

**Said:** Give me one reason bees matter to a vegetable garden.

**MIA:**

> This is the QA stub model speaking; it has no real answer.

- route: `model`, HTTP 200, 0.09 s, 1 model round(s)
- tools run: none
- PASS answered: answered
- PASS model_turn: route 'model', 1 model round(s)
- FAIL pollination: pollination: none found

## off-03 (FAIL)

### Turn 1

**Said:** What does a torque wrench do, in a sentence?

**MIA:**

> This is the QA stub model speaking; it has no real answer.

- route: `model`, HTTP 200, 0.1 s, 1 model round(s)
- tools run: none
- PASS answered: answered
- PASS model_turn: route 'model', 1 model round(s)
- FAIL tightens to a set amount: tightens to a set amount: none found

## off-04 (PASS)

### Turn 1

**Said:** Which direction is opposite to north on a compass?

**MIA:**

> South is opposite north on a compass.

- route: `model`, HTTP 200, 0.11 s, 1 model round(s)
- tools run: none
- PASS answered: answered
- PASS model_turn: route 'model', 1 model round(s)
- PASS south: south: found '\\bsouth\\b'

## off-05 (FAIL)

### Turn 1

**Said:** Why do people put mulch around tomato plants? One sentence.

**MIA:**

> This is the QA stub model speaking; it has no real answer.

- route: `model`, HTTP 200, 0.09 s, 1 model round(s)
- tools run: none
- PASS answered: answered
- PASS model_turn: route 'model', 1 model round(s)
- FAIL moisture or weeds: moisture or weeds: none found
