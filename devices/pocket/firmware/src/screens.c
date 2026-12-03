/*
 * MIA Pocket: the two screens (app.h). Top: a status bar (clock, link, Wi-Fi, battery), MIA's companion (an orb
 * that breathes, its colour the link's state) and the module's own view. Bottom: the module's controls above a tab
 * bar of the five modules. Phase 1 shows each module's shape with no data: what it will hold, and that MIA isn't
 * linked yet. Nothing here is MIA's data until Phase 2 brings it from the PC.
 */
#include "app.h"
#include "theme.h"

#include <math.h>
#include <stdio.h>
#include <time.h>

const char *MODULE_NAMES[MOD_COUNT] = {"Home", "Chat", "Missions", "Homestead", "Tools"};

#define TAB_H 36
#define TAB_Y (SCREEN_H - TAB_H)

static const char *link_words(LinkState link)
{
    switch (link) {
    case LINK_ONLINE:
        return "MIA linked";
    case LINK_OFFLINE:
        return "MIA unreachable";
    default:
        return "Not paired";
    }
}

static void status_bar(const App *app)
{
    char clock[32];
    time_t now = time(NULL);
    struct tm *t = localtime(&now);
    strftime(clock, sizeof clock, "%a %b %d  %H:%M", t);
    theme_round(0, 0, TOP_W, 20, 0, COL_BG_DEEP);
    theme_text(8, 3, 0.5f, COL_TEXT, clock);

    char right[48];
    snprintf(right, sizeof right, "%s  %s  %s%d/5", link_words(app->link), app->wifi ? "Wi-Fi" : "no Wi-Fi",
             app->charging ? "+" : "", app->battery_level);
    theme_text(TOP_W - 170, 3, 0.5f, app->link == LINK_ONLINE ? COL_ACCENT : COL_TEXT_DIM, right);
}

static void companion(const App *app, float cx, float cy)
{
    /* The orb breathes: a slow sine on its glow. Cyan when linked, dim when not. */
    float breath = 0.5f + 0.5f * sinf(app->frame / 40.0f);
    u32 core = app->link == LINK_ONLINE ? COL_ACCENT : COL_TEXT_DIM;
    C2D_DrawCircleSolid(cx, cy, 0, 30 + 6 * breath, COL_ACCENT_SOFT);
    C2D_DrawCircleSolid(cx, cy, 0, 22, COL_BG_DEEP);
    C2D_DrawCircleSolid(cx, cy, 0, 18, core);
    C2D_DrawCircleSolid(cx - 6, cy - 6, 0, 5, C2D_Color32(0xFF, 0xFF, 0xFF, 0x90));
}

/* What each module will show, said plainly until it's linked (Phase 2 onward fills these from MIA). */
static const char *MODULE_LINES[MOD_COUNT][3] = {
    {"Your day from MIA: the briefing,", "what's due, notifications, weather.", "Pair with MIA to see it."},
    {"Talk to MIA: your words go to MIA", "on the PC, her answer comes back here.", "Pair with MIA to start."},
    {"Your missions and habits,", "like a quest journal, with progress.", "Pair with MIA to load them."},
    {"The greenhouse, sensors and", "homestead projects, read only.", "Pair with MIA to load them."},
    {"Approved devices: lights, music,", "the PC. Changes ask for your yes.", "Pair with MIA to use them."},
};

void screens_top(const App *app)
{
    status_bar(app); /* main.c clears each screen before it's drawn */
    companion(app, 52, 80);
    theme_text(100, 52, 0.9f, COL_TEXT, MODULE_NAMES[app->module]);
    theme_text(100, 84, 0.5f, COL_TEXT_DIM, APP_NAME " " APP_VERSION "  -  " DEVICE_ID);

    theme_panel(12, 130, TOP_W - 24, 98);
    for (int i = 0; i < 3; i++)
        theme_text(24, 140 + i * 28, 0.6f, i == 2 ? COL_WARN : COL_TEXT, MODULE_LINES[app->module][i]);
}

void screens_bottom(const App *app)
{
    /* The module's controls (Phase 3); for now, how to move around. */
    theme_panel(10, 10, BOTTOM_W - 20, TAB_Y - 20);
    theme_text_centred(BOTTOM_W / 2, 30, 0.6f, COL_TEXT, "Tap a module below, or use L and R.");
    theme_text_centred(BOTTOM_W / 2, 60, 0.5f, COL_TEXT_DIM, "START closes MIA Pocket.");
    theme_text_centred(BOTTOM_W / 2, 120, 0.5f, COL_TEXT_DIM, "Phase 1: the app's shape, no MIA data yet.");

    /* The tab bar. */
    float w = (float)BOTTOM_W / MOD_COUNT;
    theme_round(0, TAB_Y, BOTTOM_W, TAB_H, 0, COL_BG_DEEP);
    for (int i = 0; i < MOD_COUNT; i++) {
        bool on = i == (int)app->module;
        if (on)
            theme_round(i * w + 3, TAB_Y + 4, w - 6, TAB_H - 8, 8, COL_ACCENT_SOFT);
        theme_text_centred(i * w + w / 2, TAB_Y + 11, 0.45f, on ? COL_TEXT : COL_TEXT_DIM, MODULE_NAMES[i]);
    }
}

void app_input(App *app, u32 down, const touchPosition *touch)
{
    if (down & KEY_R)
        app->module = (app->module + 1) % MOD_COUNT;
    if (down & KEY_L)
        app->module = (app->module + MOD_COUNT - 1) % MOD_COUNT;
    if ((down & KEY_TOUCH) && touch->py >= TAB_Y) {
        int i = touch->px * MOD_COUNT / BOTTOM_W;
        if (i >= 0 && i < MOD_COUNT)
            app->module = (Module)i;
    }
}

void app_poll_system(App *app)
{
    u8 level = 0, charging = 0;
    if (R_SUCCEEDED(PTMU_GetBatteryLevel(&level)))
        app->battery_level = level;
    if (R_SUCCEEDED(PTMU_GetBatteryChargeState(&charging)))
        app->charging = charging != 0;
    u32 wifi = 0;
    app->wifi = R_SUCCEEDED(ACU_GetWifiStatus(&wifi)) && wifi != 0;
}
