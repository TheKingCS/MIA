/*
 * MIA Pocket: the look (the Aquatic glass theme of MIA's web front end, web/tokens.css, drawn for 400x240 and
 * 320x240). Colours are the theme's tokens as RGBA8; panels are flat translucent rounds, no blur.
 */
#ifndef MIA_POCKET_THEME_H
#define MIA_POCKET_THEME_H

#include <citro2d.h>

#define TOP_W 400
#define BOTTOM_W 320
#define SCREEN_H 240

/* The theme's colours (deep water, glass, the cyan accent, text). */
#define COL_BG          C2D_Color32(0x06, 0x12, 0x1C, 0xFF)
#define COL_BG_DEEP     C2D_Color32(0x03, 0x0A, 0x11, 0xFF)
#define COL_GLASS       C2D_Color32(0x2A, 0x6F, 0x8A, 0x40)
#define COL_GLASS_EDGE  C2D_Color32(0x7F, 0xE3, 0xF5, 0x55)
#define COL_ACCENT      C2D_Color32(0x3C, 0xD6, 0xE8, 0xFF)
#define COL_ACCENT_SOFT C2D_Color32(0x3C, 0xD6, 0xE8, 0x50)
#define COL_TEXT        C2D_Color32(0xE6, 0xF4, 0xF8, 0xFF)
#define COL_TEXT_DIM    C2D_Color32(0x8F, 0xB3, 0xC0, 0xFF)
#define COL_WARN        C2D_Color32(0xF2, 0xC1, 0x4E, 0xFF)

/* A glass panel: a translucent rounded rectangle with a light edge. */
void theme_panel(float x, float y, float w, float h);
/* A filled rounded rectangle in one colour (corner radius r). */
void theme_round(float x, float y, float w, float h, float r, u32 colour);
/* Text in the system font at (x, y), scale s, in colour c. */
void theme_text(float x, float y, float s, u32 c, const char *text);
/* Text wrapped at words to `width` pixels. */
void theme_text_wrapped(float x, float y, float s, u32 c, float width, const char *text);
/* Text centred on x. */
void theme_text_centred(float x, float y, float s, u32 c, const char *text);
/* Loads the system font and the text buffer; frees them. */
void theme_init(void);
void theme_exit(void);
/* Clears the text buffer once a frame, before any text is drawn. */
void theme_frame(void);

#endif
