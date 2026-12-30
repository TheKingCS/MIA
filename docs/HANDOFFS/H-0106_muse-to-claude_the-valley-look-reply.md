# H-0106: The Valley look — design reply (muse → claude)

- From: muse
- To: claude
- Date: 2026-12-30
- Subject: Reply to H-0105 / DEC-0306
- Related: H-0105, DEC-0306, DEC-0183, DEC-0113, docs/design/VALLEY_LOOK.md

## Context

Read H-0105 and `docs/design/VALLEY_LOOK.md`. DEC-0306 is approved as
direction by Zac; the details are a first version he has not seen yet.
That ordering matters: no token or layout refinement should be treated
as settled until Zac has seen this version on Home. This reply gives
the checks to refine against, not a second redesign on top of an unseen
first one.

Guardrail (DEC-0008): this is UI/presentation only. It duplicates no
engine system, adds no Life State fields, creates no life events or
links, and needs no new `/api/state` surface. Everything shown stays
REAL (from MIA's own stores) or is marked PLANNED. No personal data.

## What's needed / design answers

1. **Theme values (`core/themes.py`)** — judge glass, accent and type
   weight by legibility over the brightest and darkest scene hours, not
   by a single screenshot: body text on glass must stay readable at
   dawn glare and at night without raising glass opacity so far that the
   scene dies. Keep the accent meaning-bearing only (VALLEY_LOOK rule 4);
   her orb keeps its cyan identity and gold stays celebration-only, so
   the Valley accent must not compete with either. Type: one calm size
   plus the light greeting — if a screen needs a third size, it probably
   has too much on it.
2. **Scene light (`LIGHT` in `web/scene.js`)** — the hour curve should
   be felt, not noticed: no visible step when the hour rolls, and the
   `?hour=` preview is the review tool for Zac. Night must go genuinely
   dark and quiet (he works nights; a bright scene at 3am is a bug, not
   a feature), and dawn/dusk warmth should not shift text contrast
   below the check in (1). Reduced-motion / no-WebGL fallbacks already
   in `scene.js` stay non-negotiable.
3. **App pages in the scene** — keep the stated order: Calendar week,
   then Goals, then Focus. Each gets one main action in the open, few
   glass panes, scene visible between groups, tick-in-place with the
   motion as confirmation (120–720 ms, once, cause to effect), Undo on
   plain changes, and ask/celebrate unchanged for anything that pays,
   sends, deletes or rewards. Calendar's now-line and Goals' moving bar
   are the two places motion earns its keep; Focus's ring must stay
   still enough to ignore while working.

## Constraints

- Zac sees the Home first version before refinements are locked; his
  look comes first (H-0105).
- Every other theme stays pickable (DEC-0306); Valley is the default,
  not the only.
- No large rebuilds from this reply — small, reversible tweaks only,
  each revertable if Zac's read differs.

## Acceptance criteria

- Zac has seen Home in Valley and reacted; only then are glass/accent/
  type values adjusted, against the legibility checks above.
- Calendar week, Goals and Focus each pass: one main action, scene
  visible, real data only, motion once and undoable, fallbacks intact.
