---
id: K-0560
kind: lesson
title: Sweep 167: a wrong answer from code is worse than the model's
status: confirmed
by: claude
created: 2026-12-09T15:30:19+00:00
concerns: core/assistant_life_actions.py, core/calendar_move.py, core/assistant_turn.py
from: commit:0ac00cb, dec:DEC-0306
---
The weekday sweep's worst find wasn't a miss but a wrong route: 'when did I last go for a run?' reached maintenance_last_done, which fell back to 'that isn't one of your upkeep tasks'. Runs are kept as a workout session's note ('ran 3 miles', log_workout's _CARDIO), so last_activity reads the notes; the upkeep tool asks it before did_it. Two near-wrongs were found by checking what a new route would do, not just that it routes: exercise_total would have read 'workouts' as an exercise name ('No workouts logged'), and calendar_move.listing answered 'next dentist appointment' with the next of anything. The sweep number 166 was already taken by sweep 165's follow-up (tests/test_hundred_sixty_sixth_sweep.py): check the test file name is free before writing.
