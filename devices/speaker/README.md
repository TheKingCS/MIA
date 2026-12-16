# MIA's speaker program

What runs on the Echo once Amazon's software is gone (DEC-0316), or on any small Linux board with a microphone and a
speaker. It pairs with MIA's computer like MIA Pocket (a code approved on the PC or the phone; a key that reaches only
`/api/pocket/v1`), then sends what's said to `/api/pocket/v1/voice` and plays her answer.

Steps: `docs/ECHO_PLAN.md`. Tests: `tests/test_mia_speaker.py` and `tests/test_pocket_api.py`.
