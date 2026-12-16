# MIA on an Echo

2026-12-16. Zac: "We need to prepare to get MIA on the Amazon echo or dot device I have", then, on the Alexa skill
offered first: "No we are going to wipe Amazon's software." Decision: DEC-0316 (the skill, DEC-0315, is withdrawn).

## The goal

Amazon's software off the Echo entirely. The Echo becomes a small MIA speaker for the house: its microphones hear
"MIA" or a button press, it sends what was said to MIA's server on the PC, and it plays her answer in her own voice.
Nothing goes to Amazon.

MIA's side already exists: `/api/voice/turn` takes a recording and gives back her answer as text and as audio, with a
linked device's key (the phone and the glasses use it). The Echo needs a small program that listens, records, sends
and plays.

## Which Echo it is decides everything

Only some Echos have a public unlock. Look at the model on the bottom of the Echo, or in the Alexa app: Devices, the
Echo, then About. From what's published (not yet checked on a real unit):

| Echo | Codename | Unlock |
|---|---|---|
| Echo Dot, 2nd gen (2016) | biscuit | The first one unlocked; the most proven |
| Echo, 2nd gen (2017) | radar | Unlocked (amonet-radar) |
| Echo Dot, 3rd gen (2018) | donut | Unlocked, on some firmware versions only |
| Echo Dot, 4th gen (2020) | brownie | Work in progress |
| Echo Dot, 5th gen (2022) | cannoli | Reported unlocked; sources disagree on how far |
| Echo Show 5, 1st and 2nd gen | | Unlocked, with Linux images published |
| Echo Show, 1st gen (2017) | | No unlock (an Intel chip; NEXT_SESSION, 2026-11-08) |

The unlock depends on the firmware version, and older firmware unlocks more reliably. So **keep the Echo off Wi-Fi
until it's unlocked**, so Amazon can't update it first.

Projects that do this, to read before choosing:
- firebreak (github.com/bboe/firebreak): roots a Dot 2nd gen, an Echo 2nd gen or a Dot 3rd gen over USB, or puts it
  back to stock.
- TECHO5 (github.com/HuskerMinion/techo5-dot and techo5): replaces Fire OS with a small Alpine Linux, with the
  microphones, Bluetooth, updates and SSH working, as a voice satellite.
- echo-dot-assist (github.com/Gamer92000/echo-dot-assist): keeps Amazon's microphone processing and wake word but
  replaces Alexa with a small program, as a satellite.

## Tonight

1. **Find the model**, and don't connect it to Wi-Fi.
2. **Pick the route** for that model from the projects above, and read its steps through together before starting.
   Some need the Echo opened, or a USB cable soldered or clipped to test points.
3. **Back up first** where the route allows it, so it can go back to stock if something goes wrong.
4. **Unlock it and put Linux on it**, following the project's own steps.
5. **Then MIA's part** (I'll write it once we know what the Echo runs): a small program that listens for a wake word
   or the action button, records until you stop talking, sends it to MIA on the PC with a device key, and plays her
   answer. Its lights show listening, thinking and speaking, like her orb.

## What it can do once it's MIA's

- Talk to her anywhere in the house, in her own voice, with the same answers and approval cards as the phone.
- No "Alexa, ask MIA": its own wake word.
- Later, speak up by itself (a reminder, a timer, the coop door), since the program can listen for MIA's own
  notifications, which a skill could never do.

## The risks

- An unlock can fail and leave the Echo dead (bricked). Zac has said that's acceptable.
- Some routes need the case opened and fine soldering.
- The PC has to be on for her to answer, as with the phone.
