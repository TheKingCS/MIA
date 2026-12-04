/*
 * MIA Pocket: drawing helpers for the theme (theme.h): glass panels, rounded rectangles, and text in the system
 * font. A rounded rectangle is two rectangles and four circles: citro2d draws those fast and with alpha.
 */
#include "theme.h"

#include <string.h>

static C2D_TextBuf g_text_buf;
static C2D_Font g_font;

void theme_init(void)
{
    g_text_buf = C2D_TextBufNew(8192);
    g_font = C2D_FontLoadSystem(CFG_REGION_USA);
}

void theme_exit(void)
{
    if (g_font)
        C2D_FontFree(g_font);
    C2D_TextBufDelete(g_text_buf);
}

void theme_frame(void)
{
    C2D_TextBufClear(g_text_buf);
}

void theme_round(float x, float y, float w, float h, float r, u32 colour)
{
    if (r * 2 > h)
        r = h / 2;
    if (r * 2 > w)
        r = w / 2;
    C2D_DrawRectSolid(x + r, y, 0, w - 2 * r, h, colour);
    C2D_DrawRectSolid(x, y + r, 0, r, h - 2 * r, colour);
    C2D_DrawRectSolid(x + w - r, y + r, 0, r, h - 2 * r, colour);
    C2D_DrawCircleSolid(x + r, y + r, 0, r, colour);
    C2D_DrawCircleSolid(x + w - r, y + r, 0, r, colour);
    C2D_DrawCircleSolid(x + r, y + h - r, 0, r, colour);
    C2D_DrawCircleSolid(x + w - r, y + h - r, 0, r, colour);
}

void theme_panel(float x, float y, float w, float h)
{
    theme_round(x - 1, y - 1, w + 2, h + 2, 9, COL_GLASS_EDGE);
    theme_round(x, y, w, h, 8, COL_BG_DEEP);
    theme_round(x, y, w, h, 8, COL_GLASS);
}

static void draw(float x, float y, float s, u32 c, const char *text, u32 flags)
{
    C2D_Text t;
    C2D_TextFontParse(&t, g_font, g_text_buf, text);
    C2D_TextOptimize(&t);
    C2D_DrawText(&t, C2D_WithColor | flags, x, y, 0, s, s, c);
}

void theme_text(float x, float y, float s, u32 c, const char *text)
{
    draw(x, y, s, c, text, 0);
}

void theme_text_wrapped(float x, float y, float s, u32 c, float width, const char *text)
{
    C2D_Text t;
    C2D_TextFontParse(&t, g_font, g_text_buf, text);
    C2D_TextOptimize(&t);
    C2D_DrawText(&t, C2D_WithColor | C2D_WordWrap, x, y, 0, s, s, c, width);
}

void theme_text_centred(float x, float y, float s, u32 c, const char *text)
{
    draw(x, y, s, c, text, C2D_AlignCenter);
}
