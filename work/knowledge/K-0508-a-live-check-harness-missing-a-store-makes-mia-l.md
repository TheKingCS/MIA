---
id: K-0508
kind: lesson
title: A live-check harness missing a store makes MIA look worse than she is: give it what the app has
status: confirmed
by: claude
created: 2026-12-01T16:11:11+00:00
concerns: core/weight_said.py, core/quick_commands.py, tests/live_model_check.py, core/food_table.py
from: dec:DEC-0020, commit:cdbe36b3
---
On 2026-12-01 the seventeenth live sweep found "I weighed 212 this morning" answered by the model with an invented drop from his usual weight, and "how's my weight going?" with no information. MIA already logs weigh-ins in code (core/quick_commands.py, fitness.weigh_in); the live harness (tests/live_model_check._build_context) simply had no context.fitness or context.actions, so the quick command returned None and the model guessed. Added both (in memory, the fitness file in the temp folder) and checked that nothing outside the temp folder was written. Building on the existing fitness store (DEC-0020) rather than a new area: core/weight_said.py sets a goal weight and calorie or protein targets through the screen's own fitness.plan action (undoable), says calories from his target or a rough rule stated as rough (14 to 16 a pound to hold, 500 a day less for a pound a week, never under 1,500), and reads the trend from weight_trend. The same sweep found "my goal weight is 190" logged as a weigh-in of 190 by quick_commands' WEIGHT regex; a _GOAL check now keeps wished-for weights out. The USDA food table (core/food_table.py) is for recipe ingredients (raw rice, French toast for toast), so spoken meals were not given estimated calories from it.
