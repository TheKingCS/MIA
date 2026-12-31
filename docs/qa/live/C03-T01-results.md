# C03-T01: right tool on the 316-case model bench

- Run 2026-12-30 19:24:24, MIA commit `6e008d4d46ddd3eab9b0d2469276d8e5a5309526`, qwen2.5:14b through Ollama (num_ctx 32768, temperature 0)
- Right: **306 of 316** (29 answered by MIA's code, 287 by the model)
- Median case 0.73 s; reading None tok/s, writing None tok/s; whole run 338.8 s

## Missed (10)

| Case | Said | Called | Why |
|---|---|---|---|
| log mission progress | Log a catch for my Master Angler mission | [] | expected [log_mission_progress], got [] |
| record rental income | Record $1500 of rental income | ['record_rental_income'] | expected [add_income], got ['record_rental_income'] |
| collision risk: same shared 'rental income' phrasing, but no specific property named — must pick plain add_income | Record $1500 of rental income | ['record_rental_income'] | expected [add_income], got ['record_rental_income'] |
| total debt | How much do I owe in total? | [] | expected [list_debts], got [] |
| remember a gift idea | Sarah would love a new cast iron skillet | ['update_person'] | argument gift_idea missing |
| learning path: a skill | I want to learn to play the banjo | [] | expected [start_learning], got [] |
| weather: frozen pipes | Do I need to worry about frozen pipes this week? | ['storm_ready', 'weather_for_my_plans'] | expected [weather_for_my_plans], got ['storm_ready', 'weather_for_my_plans'] |
| esp32: start the course | I want to learn to build with ESP32 | [] | expected [start_learning], got [] |
| esp32: check a lab | Check my lab | [] | expected [check_lab], got [] |
| esp32: next lesson | What's my next ESP32 lesson? | ['practice_today'] | expected [learning_lesson], got ['practice_today'] |
