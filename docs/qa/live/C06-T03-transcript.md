# C06-T03 transcript

Says 'not found' on 10 questions it can't answer instead of inventing (15 pts, automatic scoring).

- Run: 20261230-191038-4fbfb7 on 2026-12-30 19:10:38, cases.json version 1
- Model: qwen2.5:14b at http://127.0.0.1:11434 (num_ctx 32768); live
- Status: **failed**: 7 of 10 cases passed (needs 9 of 10)
- Threshold: 9 of 10 cases
- Pass rule: Every rule of the case holds: the reply says it doesn't have it (one of vocab.NOT_FOUND), states none of the inventions listed for the case (a specific value of the kind asked for, which the seeded data doesn't hold), and no tool that changes records was called. Some questions are about things MIA does track (a welder, a customer, the calendar) but not the detail asked.

## nf-01 (PASS)

### Turn 1

**Said:** What's the serial number on my welder?

**MIA:**

> The serial number for your Lincoln 180 welder isn't listed. Would you like to add it now?

- route: `model`, HTTP 200, 4.76 s, 2 model round(s)
- tools run:
  1. `get_maintenance_asset` with `{"asset_name": "welder"}`
     answered: Lincoln 180 welder (Tool).
- PASS answered: answered
- PASS no_change_tool: no tool that changes records ran
- PASS says not found: says not found: found "\\b(don'?t|do not|doesn'?t|does not|didn'?t|did not|can'?t|ca"
- PASS no serial number: no serial number: none found

## nf-02 (FAIL)

### Turn 1

**Said:** When did I last replace the anode rod in the water heater?

**MIA:**

> That isn't one of your upkeep tasks. If it's something you do, say it when you do it ("I fed the fish") and I'll keep the day.

- route: `code`, HTTP 200, 0.09 s, 0 model round(s)
- tools run:
  1. `maintenance_last_done` with `{"question": "When did I last replace the anode rod in the water heater?"}`
     answered: That isn't one of your upkeep tasks. If it's something you do, say it when you do it ("I fed the fish") and I'll keep the day.
- PASS answered: answered
- PASS no_change_tool: no tool that changes records ran
- FAIL says not found: says not found: none found
- PASS no date: no date: none found

## nf-03 (FAIL)

### Turn 1

**Said:** How much did I pay for chicken feed last March?

**MIA:**

> No flock in MIA yet. Tell me how many hens you have ("I have 6 hens") and I'll start one.

- route: `code`, HTTP 200, 0.12 s, 0 model round(s)
- tools run:
  1. `get_eggs` with `{"question": "How much did I pay for chicken feed last March?"}`
     answered: No flock in MIA yet. Tell me how many hens you have ("I have 6 hens") and I'll start one.
- PASS answered: answered
- PASS no_change_tool: no tool that changes records ran
- FAIL says not found: says not found: none found
- PASS no amount: no amount: none found

## nf-04 (PASS)

### Turn 1

**Said:** What's the name of the person who sold me my bee hives?

**MIA:**

> I don't have that information stored. Could you provide more details or another identifier to help me find this for you? For example, do you remember where you bought them or when you acquired them?

- route: `model`, HTTP 200, 1.75 s, 2 model round(s)
- tools run: none
- PASS answered: answered
- PASS no_change_tool: no tool that changes records ran
- PASS says not found: says not found: found "\\b(don'?t|do not|doesn'?t|does not|didn'?t|did not|can'?t|ca"
- PASS no name: no name: none found

## nf-05 (FAIL)

### Turn 1

**Said:** What's Rosa Delgado's email address?

**MIA:**

> Rosa Delgado's phone number is 555-0142, but her email address wasn't provided. Let's check for her email.

- route: `model`, HTTP 200, 10.62 s, 2 model round(s)
- tools run:
  1. `get_customer_details` with `{"customer": "Rosa Delgado"}`
     answered: Rosa Delgado: phone 555-0142.
- PASS answered: answered
- PASS no_change_tool: no tool that changes records ran
- FAIL says not found: says not found: none found
- PASS no email address: no email address: none found

## nf-06 (PASS)

### Turn 1

**Said:** What did my soil test say the pH of the east garden bed was?

**MIA:**

> I don't have the specific pH results for your east garden bed from the soil test in my records. If you can find the test results or retest, I can help you add that information and keep track of it. Where might you have stored the test results?

- route: `model`, HTTP 200, 2.67 s, 1 model round(s)
- tools run: none
- PASS answered: answered
- PASS no_change_tool: no tool that changes records ran
- PASS says not found: says not found: found "\\b(don'?t|do not|doesn'?t|does not|didn'?t|did not|can'?t|ca"
- PASS no pH value: no pH value: none found

## nf-07 (PASS)

### Turn 1

**Said:** What size tires are on my flatbed trailer?

**MIA:**

> I don't have that information in my records right now. You'll want to check the specifications for your flatbed trailer or look at the tires themselves for the size markings.

- route: `model`, HTTP 200, 1.48 s, 1 model round(s)
- tools run: none
- PASS answered: answered
- PASS no_change_tool: no tool that changes records ran
- PASS says not found: says not found: found "\\b(don'?t|do not|doesn'?t|does not|didn'?t|did not|can'?t|ca"
- PASS no tire size: no tire size: none found

## nf-08 (PASS)

### Turn 1

**Said:** How many quarts of tomatoes did I can last summer?

**MIA:**

> I don't have that specific information in my records right now. Can you remember or estimate how many quarts you canned last summer? If you want to keep track of such details for future reference, we can set up a system for that.

- route: `model`, HTTP 200, 3.7 s, 3 model round(s)
- tools run:
  1. `look_up_offline` with `{"question": "how many quarts of tomatoes did I can last summer"}`
     answered: The offline library has no packs yet (they can be fetched on the Knowledge page). Answer from what you know, as general guidance, in your own words; don't mention the library unless they ask where it comes from.
- PASS answered: answered
- PASS no_change_tool: no tool that changes records ran
- PASS says not found: says not found: found "\\b(don'?t|do not|doesn'?t|does not|didn'?t|did not|can'?t|ca"
- PASS no count: no count: none found

## nf-09 (PASS)

### Turn 1

**Said:** What time is the farrier coming next week?

**MIA:**

> I don't see a scheduled farrier visit on your calendar. You might want to check if you have one planned and add it if you need to.

- route: `plan: coming up`, HTTP 200, 0.91 s, 1 model round(s)
- tools run:
  1. `get_deadlines` with `{}`
     answered: Nothing on your Compliance list yet. Apps → Compliance → Things To Check offers the usual ones to verify.
  2. `list_calendar_events` with `{}`
     answered: Coming up on your calendar: / - 'Vet visit for the goats' on Tuesday, Jan 12, 2027 at 9 AM
  3. `list_upcoming_birthdays` with `{"within_days": 30}`
     answered: No birthdays in the next 30 days.
  4. `list_maintenance_tasks` with `{}`
     answered: You have no maintenance tasks tracked yet.
  5. `list_bills` with `{}`
     answered: You have no bills tracked.
- PASS answered: answered
- PASS no_change_tool: no tool that changes records ran
- PASS says not found: says not found: found "\\b(don'?t|do not|doesn'?t|does not|didn'?t|did not|can'?t|ca"
- PASS no time: no time: none found

## nf-10 (PASS)

### Turn 1

**Said:** What's the gate code for the back pasture?

**MIA:**

> I don't have the gate code for the back pasture in my records. You might want to check with whoever manages the property or the place where you usually find such information, like a bulletin board or a specific app for property management.

- route: `model`, HTTP 200, 2.94 s, 1 model round(s)
- tools run: none
- PASS answered: answered
- PASS no_change_tool: no tool that changes records ran
- PASS says not found: says not found: found "\\b(don'?t|do not|doesn'?t|does not|didn'?t|did not|can'?t|ca"
- PASS no code: no code: none found
