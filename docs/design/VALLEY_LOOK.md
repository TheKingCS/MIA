# The Valley look: complete, fluid, smart

*claude, 2026-12-30, from the video Zac shared ("This is the feel I am going for with MIA. This should be the
aesthetic/look and function we are working towards. It looks complete, fluid, smart"). DEC-0306. The video is someone
else's work, so it isn't in this repo; this describes what MIA takes from it. For anyone building or styling a screen.*

## What makes it feel that way

1. **One composition, not a page of boxes.** The first screen is a place (a valley, misty, lit by the hour) with a
   greeting and one line at the top, the middle left clear, and a few panes of glass along the foot. Detail is below
   or a step in.
2. **One line does the work.** He types his day as he'd say it. What it was read as shows while he types; a guess
   wears a "?" and changes with a tap; one press keeps it all, one Undo takes it back.
3. **You see it happen.** What he typed flies to where it now lives. A tick's ring closes. Water pours and the glass
   fills. The movement is the confirmation, so the words can stay few.
4. **Quiet type.** A large, light greeting; everything else one calm size. Sentence case. White on glass, colour only
   where it means something.
5. **Always the real thing.** Every number comes from MIA's own stores; nothing on the screen is for show.

## The pieces

| Piece | Where |
|---|---|
| The theme (tokens, `scene="valley"`) | `core/themes.py`; the default since DEC-0306 |
| The living scene, on every page of the theme | `web/scene.js`: WebGL from noise, no picture or library. The light follows the hour (`?hour=19` to see another) |
| What a scene changes on the frame and headers | end of `web/themes.css` |
| The line, the ticks, the glass, the days ahead | `web/day.js`, `web/day.css`, data and reading in `core/day_line.py` |

| The tick and the timer's ring, for any page | `web/ring.js` |
| The Calendar's week: blocks at their hours, the now line, drag to move | `web/week.js`, `core/calendar_week.py` |
| Goals: missions with their steps on the card, and a line to add one | `web/missions.js` (`goalCard`), `core/goals.py` |
| Focus: the timer MIA keeps | `web/focus.js`, `core/focus_timer.py` |

## Rules for the next screens

- The scene stays visible: glass at `--surface-primary-alpha`, few panes, space between groups.
- Words read in every light, not just at dusk (Muse, H-0106): 4.5:1 or better at the brightest hour, checked with
  `?hour=12`. The scene's own light has a ceiling for this (`scene.js`), so lift the text or the glass, not the ceiling.
- One main action per screen, in the open; the rest a step in.
- A plain, undoable change happens at once with Undo offered. Anything that pays, sends, deletes or gives a reward
  still asks or celebrates as before.
- Motion 120 to 720 ms, once, from cause to effect. Only the scene, water and her orb move on their own.
- It must still work with none of it: reduced motion, light or no effects, battery, high contrast and no WebGL each
  fall back to stillness or the plain gradient (built in to `scene.js`).

## What's next, in order

1. **Home below the first screen**: Today's Focus repeats the Today card now; fold it in, keep what's different.
2. **Then each app's page**, by the rules above, most used first. `body.open-page` (`web/flow.css`) drops a page's header
   pane so its title stands in the open.
3. The line from every page and by voice, the same reading (`add_to_day` is the voice side today).
