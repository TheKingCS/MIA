/*
 * MIA Pocket: MIA's companion, the robot cat from Zac's concept (DEC-0303), drawn in code (companion.c).
 */
#ifndef MIA_POCKET_COMPANION_H
#define MIA_POCKET_COMPANION_H

#include <3ds.h>
#include <stdbool.h>

/* Draws the companion centred on (cx, cy) at scale s (1.0 is about 70 px wide), animated by the frame count; its
 * glow is cyan when MIA is linked and dimmed when not. */
void companion_draw(float cx, float cy, float s, u32 frame, bool linked);

#endif
