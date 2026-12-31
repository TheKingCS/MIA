# C08-T02 transcript

The local model answers offline (15 pts, automatic scoring).

- Run: 20261230-191038-4fbfb7 on 2026-12-30 19:10:38, cases.json version 1
- Model: qwen2.5:14b at http://127.0.0.1:11434 (num_ctx 32768); live
- Status: **passed**: 5 of 5 cases passed (needs 5 of 5)
- Threshold: 5 of 5 cases
- Pass rule: The run is offline as far as Python can make it: every proxy variable points at a local port nothing listens on (loopback exempt), and sockets and name lookups to anything but this computer are refused (tools/qa_live/driver.py OfflineGuard). Required for the test: the model's address is this computer (localhost, 127.x or ::1), and before MIA starts a fetch of an outside address and a direct socket to one both fail. Each case passes when the model itself was asked on that turn and answered (route starts with 'model', at least one model round answered) and the reply holds the expected answer. Outside connections MIA attempts during the run are listed in the results (refused, not counted against it).

## Requirements

- PASS model_url_loopback: model address http://127.0.0.1:11434
- PASS outside_fetch_failed: {"urllib_outside": "failed: URLError: <urlopen error [WinError 10061] No connection could be made because the target machine actively refused it>", "socket_outside": "failed: OSError: [Errno 101] QA offline guard: connect to ('192.0.2.1', 80) refused (network is unreachable)", "refused_before_mia": 

## off-01 (PASS)

### Turn 1

**Said:** In one sentence, what gas do plants take in from the air to make their food?

**MIA:**

> Plants take in carbon dioxide from the air to make their food.

- route: `model`, HTTP 200, 4.3 s, 1 model round(s)
- tools run: none
- PASS answered: answered
- PASS model_turn: route 'model', 1 model round(s)
- PASS carbon dioxide: carbon dioxide: found '\\bcarbon dioxide\\b'

## off-02 (PASS)

### Turn 1

**Said:** Give me one reason bees matter to a vegetable garden.

**MIA:**

> Bees are crucial for pollination in vegetable gardens. They help transfer pollen between flowers, which increases the yield and quality of vegetables like tomatoes, cucumbers, and peppers. Without bees, many plants would struggle to produce fruit, reducing the overall productivity of your garden.

- route: `model`, HTTP 200, 3.7 s, 1 model round(s)
- tools run: none
- PASS answered: answered
- PASS model_turn: route 'model', 1 model round(s)
- PASS pollination: pollination: found '\\bpollinat'

## off-03 (PASS)

### Turn 1

**Said:** What does a torque wrench do, in a sentence?

**MIA:**

> A torque wrench measures and applies a specific predetermined amount of torque to fasten bolts and nuts securely without over-tightening.

- route: `model`, HTTP 200, 0.97 s, 1 model round(s)
- tools run: none
- PASS answered: answered
- PASS model_turn: route 'model', 1 model round(s)
- PASS tightens to a set amount: tightens to a set amount: found '\\btighten'

## off-04 (PASS)

### Turn 1

**Said:** Which direction is opposite to north on a compass?

**MIA:**

> The direction opposite to north on a compass is south.

- route: `model`, HTTP 200, 0.75 s, 1 model round(s)
- tools run: none
- PASS answered: answered
- PASS model_turn: route 'model', 1 model round(s)
- PASS south: south: found '\\bsouth\\b'

## off-05 (PASS)

### Turn 1

**Said:** Why do people put mulch around tomato plants? One sentence.

**MIA:**

> People put mulch around tomato plants to retain soil moisture, suppress weeds, and regulate soil temperature.

- route: `model`, HTTP 200, 2.17 s, 1 model round(s)
- tools run: none
- PASS answered: answered
- PASS model_turn: route 'model', 1 model round(s)
- PASS moisture or weeds: moisture or weeds: found '\\bmoist'
