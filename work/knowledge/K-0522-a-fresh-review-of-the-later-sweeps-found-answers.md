---
id: K-0522
kind: lesson
title: A fresh review of the later sweeps found answers that were wrong in ways that matter
status: confirmed
by: claude
created: 2026-12-02T01:44:46+00:00
concerns: core/soap_said.py, core/butchering.py, core/garden_facts.py, core/power_picture.py
from: commit:f13d32bf, file:core/soap_said.py, file:tests/test_review_of_the_later_sweeps.py
---
A fresh reviewer read commits 4f23b809..f13d32bf and found 17 problems the tests missed. The serious ones: soap lye rounded to a tenth of a pound (0.262 lb said as 0.3 is 14% too much lye, a caustic bar), so every weight now carries its grams; a soap recipe with an oil the calculator doesn't know (shea butter) got the lye for the rest of it, so it now refuses; 'does' read as deer; 'potato salad' and 'zucchini' went to root-cellar storage times; a 120 volt outlet was taken as the battery bank's voltage; the savings rate counted money moved between his own accounts as income; 'how much should I feed my kids' reached the chicken feed lesson. Each now has a test in tests/test_review_of_the_later_sweeps.py. Lesson: a number that people act on with chemicals, food safety or money needs its unit kept exact and a refusal when part of the input isn't understood.
