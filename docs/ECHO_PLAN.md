# MIA on an Echo

2026-12-16. Zac: "We need to prepare to get MIA on the Amazon echo or dot device I have." Decision: DEC-0315 (waiting
on Zac's OK tonight, because it changes the earlier "an Alexa skill is out").

## How it works

A private Alexa skill on Zac's own Amazon account. It is never published, so no one else can use it.

- "Alexa, ask MIA what's on today" (or "Alexa, open MIA", then talk back and forth while the Echo's light is on).
- Alexa turns the words into text and sends them to MIA's server on the PC, through a Tailscale Funnel address that
  answers only `/alexa`.
- MIA checks that the request is Amazon's and for his skill (`core/alexa_skill.py`), runs a normal turn as his
  profile, and sends back the answer for the Echo to say.
- Alexa waits about 8 seconds. An answer MIA can't finish in 6.5 seconds gets "That one's taking me a little longer.
  I'll send the answer to your phone", and the answer arrives on the phone when it's ready. A very long answer is cut
  at a sentence, and the whole of it goes to the phone.
- Anything that needs an approval card (sending, paying, changing something big) still waits on the phone or PC,
  as it does now.

Any Echo works this way, including the first-generation Echo Show that couldn't be converted (NEXT_SESSION,
2026-11-08): skills run on every Alexa device.

## What it costs

- **What you say to the Echo goes through Amazon.** Amazon hears and keeps the words (you can delete recordings in
  the Alexa app: Settings, Alexa Privacy). MIA's answers go back through Amazon too. Everything else of MIA's stays
  on the PC. This is why the skill was ruled out before (DEVICE_FABRIC_PROPOSAL, "local-first").
- **"Ask MIA" every time.** Alexa only lets "Alexa" be the wake word, and a skill is reached by its name.
- **The PC has to be on**, with MIA running and the funnel up.
- **The Echo can't start talking by itself.** A skill can't speak unasked, so reminders and alarms still come on
  the phone and PC.

## Tonight's steps

1. **Update MIA on the PC** and check that phone access is on in MIA's Settings (it is if the phone already works).
   The funnel's requests arrive the way the phone's do, so MIA refuses them while phone access is off.
2. **Open the funnel**, only for `/alexa`. In a terminal on the PC:

       tailscale funnel --bg --set-path /alexa http://127.0.0.1:8765/alexa

   The first time, Tailscale may print a link to allow Funnel for your tailnet: open it and allow it. Then
   `tailscale funnel status` shows the address, like `https://your-pc.your-tailnet.ts.net/alexa`.
3. **Make the skill.** At developer.amazon.com, sign in with the same Amazon account as the Echo. Open Alexa Skills
   Kit, then Create Skill:
   - Name: MIA. Experience: Other. Model: Custom. Hosting: "Provision your own". Template: start from scratch.
   - Interaction Model, JSON Editor: paste all of `deploy/alexa/interaction_model.json`, then Save and Build. If
     the console refuses the one-word invocation name "mia", use two words, like "my mia", and say "Alexa, ask my
     MIA..." instead.
   - Endpoint: HTTPS. Default region: the funnel address from step 2. Certificate: "My development endpoint has a
     certificate from a trusted certificate authority". Save.
4. **Tell MIA the skill's id.** Copy the skill id (it starts `amzn1.ask.skill.`) from the console's skill list, and
   run in MIA's folder:

       .venv\Scripts\python -m tools.echo_setup amzn1.ask.skill.xxxx

   With more than one person on the PC, add `--person Zac`. Then restart MIA.
5. **Test it.** In the console's Test tab, set testing to "Development" and type "ask mia what's on today". Then say
   it to the Echo.

`--off` turns it off again (`python -m tools.echo_setup --off`), and `tailscale funnel --set-path /alexa off` closes
the address.

## If it goes wrong

- **The console says the endpoint is unreachable:** the funnel isn't up, or MIA isn't running. Check that
  `tailscale funnel status` shows `/alexa`, and that `http://127.0.0.1:8765/alexa` exists on the PC (a GET there
  answers "Method Not Allowed", which is right).
- **"There was a problem with the requested skill's response":** MIA refused the request. Her log says why ("Echo
  request refused: ..."). Usually the skill id wasn't set (step 4) or MIA wasn't restarted.
- **The words come through cut short or wrong:** Alexa's catch-all hears worst on very short phrases. Try saying a
  little more.

## Plan B

Pair the Echo as a Bluetooth speaker for the PC ("Alexa, pair Bluetooth", then pair it from Windows). MIA then
speaks through it in her own voice, with nothing going to Amazon, but you talk to the PC's microphone, not the Echo's.
