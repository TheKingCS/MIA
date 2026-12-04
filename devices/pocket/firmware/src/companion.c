/*
 * MIA Pocket: MIA's companion, the robot cat from Zac's concept (devices/pocket/docs/design/concept.png, DEC-0303):
 * a rounded helmet head with pointed ears, a dark visor with glowing cyan "happy" eyes and a small smile, a little
 * body with a glowing chest light. Drawn from shapes with citro2d (no image asset), so it scales and recolours: it
 * bobs and breathes, blinks every few seconds, and its glow dims when MIA isn't linked.
 */
#include "companion.h"
#include "theme.h"

#include <math.h>

#define BODY       C2D_Color32(0x1E, 0x33, 0x45, 0xFF)
#define BODY_SHADE C2D_Color32(0x15, 0x25, 0x33, 0xFF)
#define VISOR      C2D_Color32(0x05, 0x0D, 0x16, 0xFF)
#define EYE_ON     C2D_Color32(0x4D, 0xF0, 0xFF, 0xFF)
#define EYE_OFF    C2D_Color32(0x7A, 0x9C, 0xA8, 0xFF)

/* An ellipse centred on (cx, cy), w wide and h tall. */
static void oval(float cx, float cy, float w, float h, u32 colour)
{
    C2D_DrawEllipseSolid(cx - w / 2, cy - h / 2, 0, w, h, colour);
}

/* A "happy" eye: a glowing oval with its lower part covered by the visor, leaving an upward arc. Closed (a blink):
 * a thin line. */
static void eye(float cx, float cy, float s, u32 glow, bool closed)
{
    if (closed) {
        C2D_DrawRectSolid(cx - 6 * s, cy - 1 * s, 0, 12 * s, 2 * s, glow);
        return;
    }
    oval(cx, cy, 13 * s, 12 * s, glow);
    oval(cx, cy + 4 * s, 13 * s, 10 * s, VISOR);
}

void companion_draw(float cx, float cy, float s, u32 frame, bool linked)
{
    float bob = 2.0f * s * sinf(frame / 30.0f);
    float breath = 0.5f + 0.5f * sinf(frame / 45.0f);
    bool blink = (frame % 240) < 7;
    u32 glow = linked ? EYE_ON : EYE_OFF;
    cy += bob;

    /* the halo behind it */
    if (linked)
        C2D_DrawCircleSolid(cx, cy, 0, (40 + 4 * breath) * s, COL_ACCENT_SOFT);

    /* the body and its chest light */
    oval(cx, cy + 34 * s, 40 * s, 30 * s, BODY_SHADE);
    oval(cx, cy + 32 * s, 36 * s, 26 * s, BODY);
    C2D_DrawCircleSolid(cx, cy + 32 * s, 0, (4 + 1.5f * breath) * s, glow);

    /* the ears: dark outside, cyan inside */
    C2D_DrawTriangle(cx - 30 * s, cy - 8 * s, BODY, cx - 26 * s, cy - 40 * s, BODY, cx - 6 * s, cy - 22 * s, BODY, 0);
    C2D_DrawTriangle(cx + 30 * s, cy - 8 * s, BODY, cx + 26 * s, cy - 40 * s, BODY, cx + 6 * s, cy - 22 * s, BODY, 0);
    C2D_DrawTriangle(cx - 24 * s, cy - 14 * s, glow, cx - 23 * s, cy - 32 * s, glow, cx - 12 * s, cy - 22 * s, glow, 0);
    C2D_DrawTriangle(cx + 24 * s, cy - 14 * s, glow, cx + 23 * s, cy - 32 * s, glow, cx + 12 * s, cy - 22 * s, glow, 0);

    /* the head: a cyan rim, the helmet, the visor */
    oval(cx, cy, 70 * s, 56 * s, linked ? COL_ACCENT_SOFT : BODY_SHADE);
    oval(cx, cy, 66 * s, 52 * s, BODY);
    oval(cx, cy + 3 * s, 52 * s, 36 * s, VISOR);

    /* the face */
    eye(cx - 11 * s, cy + 1 * s, s, glow, blink);
    eye(cx + 11 * s, cy + 1 * s, s, glow, blink);
    oval(cx, cy + 12 * s, 8 * s, 5 * s, glow);  /* the smile: an arc, its top covered */
    oval(cx, cy + 10.5f * s, 8 * s, 4 * s, VISOR);
}
