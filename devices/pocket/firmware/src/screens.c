/*
 * MIA Pocket: the two screens (app.h). Top: a status bar (clock, link, Wi-Fi, battery), MIA's companion (the robot
 * cat from Zac's concept, companion.c; its glow the link's state) and the module's own view. Bottom: the module's
 * buttons above a tab bar of the five modules. Home shows what MIA sent (link.c's last status) and the pairing steps;
 * Chat shows the conversation and opens the keyboard (each press a request to the link's thread, worker.c, so the
 * screens never wait on the network); the other three say they come in Phase 3. Nothing is invented:
 * what isn't from MIA says so.
 */
#include "app.h"
#include "companion.h"
#include "theme.h"
#include "worker.h"

#include <stdio.h>
#include <string.h>
#include <time.h>

const char *MODULE_NAMES[MOD_COUNT] = {"Home", "Chat", "Missions", "Homestead", "Tools"};

#define TAB_H 36
#define TAB_Y (SCREEN_H - TAB_H)
/* The bottom screen's two buttons (a module may use one or both). */
#define BTN_X 20
#define BTN_W (BOTTOM_W - 40)
#define BTN_H 46
#define BTN1_Y 40
#define BTN2_Y 100

static const char *link_words(LinkState link)
{
    switch (link) {
    case LINK_ONLINE:
        return "MIA linked";
    case LINK_OFFLINE:
        return "MIA unreachable";
    case LINK_PAIRING:
        return "Pairing";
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
    snprintf(right, sizeof right, "%s  %s  %s%d/5", link_words(app->link.state), app->wifi ? "Wi-Fi" : "no Wi-Fi",
             app->charging ? "+" : "", app->battery_level);
    theme_text(TOP_W - 170, 3, 0.5f, app->link.state == LINK_ONLINE ? COL_ACCENT : COL_TEXT_DIM, right);
}

/* Tools comes later (Phase 3's last part: only approved devices, each change a card for his yes). */
static const char *TOOLS_LINES[2] = {"Approved devices: lights, music, the PC.", "Changes ask for your yes. Coming later."};

static bool linked(const Link *l)
{
    return l->state == LINK_ONLINE || l->state == LINK_OFFLINE;
}

/* A tab's line when its data isn't there: why, plainly. */
static const char *not_there(const App *app, bool read)
{
    if (!linked(&app->link))
        return "Pair with MIA on Home first.";
    if (app->busy)
        return "Asking MIA...";
    if (app->link.error[0])
        return app->link.error;
    return read ? "" : "Press A to read it from MIA.";
}

static void top_missions(const App *app)
{
    const Link *l = &app->link;
    char sub[48];
    snprintf(sub, sizeof sub, "%d active", l->mission_count);
    theme_text(100, 52, 0.9f, COL_TEXT, "Missions");
    theme_text(100, 84, 0.5f, COL_TEXT_DIM, l->missions_read ? sub : "Your quest journal");
    theme_panel(12, 116, TOP_W - 24, 114);
    const char *why = not_there(app, l->missions_read);
    if (why[0] && (app->busy || !l->missions_read)) {
        theme_text_wrapped(24, 126, 0.6f, COL_TEXT_DIM, TOP_W - 48, why);
        return;
    }
    if (l->mission_count == 0) {
        theme_text_wrapped(24, 126, 0.6f, COL_TEXT, TOP_W - 48, "No active missions. Tell MIA \"add fix the gate\".");
        return;
    }
    const LinkMission *m = &l->missions[app->pick < l->mission_count ? app->pick : 0];
    char head[96];
    snprintf(head, sizeof head, "%.60s  %d/%d", m->name, m->done, m->total);
    theme_text(24, 122, 0.55f, m->ready ? COL_WARN : COL_TEXT, head);
    theme_round(24, 142, TOP_W - 48, 6, 3, COL_GLASS);
    theme_round(24, 142, (TOP_W - 48) * (m->percent > 100 ? 100 : m->percent) / 100.0f, 6, 3, COL_ACCENT);
    for (int i = 0; i < m->objective_count; i++) {
        char line[96];
        snprintf(line, sizeof line, "%s %.80s", m->objective_done[i] ? "[x]" : "[ ]", m->objectives[i]);
        theme_text(24, 154 + i * 18, 0.45f, m->objective_done[i] ? COL_TEXT_DIM : COL_TEXT, line);
    }
    if (m->ready)
        theme_text(24, 210, 0.45f, COL_WARN, "Ready to claim: tell MIA \"complete it\".");
}

static void top_homestead(const App *app)
{
    const Link *l = &app->link;
    char sub[48];
    snprintf(sub, sizeof sub, "As of %.16s", l->homestead_as_of);
    theme_text(100, 52, 0.9f, COL_TEXT, "Homestead");
    theme_text(100, 84, 0.5f, COL_TEXT_DIM, l->homestead_read && l->homestead_as_of[0] ? sub : "The greenhouse, read only");
    theme_panel(12, 116, TOP_W - 24, 114);
    const char *why = not_there(app, l->homestead_read);
    if (why[0] && (app->busy || !l->homestead_read)) {
        theme_text_wrapped(24, 126, 0.6f, COL_TEXT_DIM, TOP_W - 48, why);
        return;
    }
    theme_text_wrapped(24, 124, 0.5f, l->alert_count ? COL_WARN : COL_TEXT, TOP_W - 48, l->homestead_line);
}

/* What to do next on Home, in a line (the bottom screen has the button for it). */
static const char *home_next(const Link *l)
{
    switch (l->state) {
    case LINK_NO_ADDRESS:
        return "Set MIA's address: the PC's, on your home Wi-Fi.";
    case LINK_NOT_PAIRED:
        return "Pair with MIA: she'll show you a code to approve.";
    case LINK_PAIRING:
        return "Approve the code on MIA: \"pair the device <code>\".";
    case LINK_OFFLINE:
        return "MIA isn't reachable. Is the PC on, and MIA Pocket switched on in her Settings?";
    default:
        return "";
    }
}

static void top_home(const App *app)
{
    const Link *l = &app->link;
    char hello[64];
    snprintf(hello, sizeof hello, "Hi%s%s", l->name[0] ? ", " : "", l->name);
    theme_text(100, 52, 0.9f, COL_TEXT, l->state == LINK_ONLINE ? hello : "Home");
    theme_text(100, 84, 0.5f, COL_TEXT_DIM, APP_NAME " " APP_VERSION "  -  " DEVICE_ID);
    theme_panel(12, 116, TOP_W - 24, 114);
    if (app->busy && l->state != LINK_PAIRING) {
        theme_text_wrapped(24, 126, 0.6f, COL_TEXT, TOP_W - 48, "Asking MIA...");
        return;
    }
    if (l->state == LINK_PAIRING) {
        theme_text(24, 124, 0.55f, COL_TEXT, "Your code (it lasts 5 minutes):");
        theme_text_centred(TOP_W / 2, 146, 1.4f, COL_ACCENT, l->pair_code);
        theme_text(24, 196, 0.5f, COL_TEXT_DIM, "On the PC or phone, tell MIA: \"pair the device\" and the code.");
        return;
    }
    if (l->state != LINK_ONLINE) {
        theme_text_wrapped(24, 126, 0.6f, l->error[0] ? COL_WARN : COL_TEXT, TOP_W - 48,
                           l->error[0] ? l->error : home_next(l));
        if (l->error[0])
            theme_text_wrapped(24, 180, 0.5f, COL_TEXT_DIM, TOP_W - 48, home_next(l));
        return;
    }
    theme_text_wrapped(24, 122, 0.5f, COL_TEXT, TOP_W - 48, l->today[0] ? l->today : "Nothing from MIA for today.");
    for (int i = 0; i < l->note_count && i < 2; i++)
        theme_text_wrapped(24, 182 + i * 22, 0.42f, COL_ACCENT, TOP_W - 48, l->notes[i]);
}

static void top_chat(const App *app)
{
    const Link *l = &app->link;
    theme_text(100, 52, 0.9f, COL_TEXT, "Chat");
    theme_text(100, 84, 0.5f, COL_TEXT_DIM, l->state == LINK_ONLINE ? "MIA answers here, in short."
                                                                    : "Pair with MIA on Home first.");
    theme_panel(12, 116, TOP_W - 24, 114);
    /* The newest exchange: his last words and her answer to them. */
    int mia = -1, his = -1;
    for (int i = l->msg_count - 1; i >= 0 && (mia < 0 || his < 0); i--) {
        if (l->msgs[i].role == 'm' && mia < 0 && his < 0)
            mia = i;
        else if (l->msgs[i].role == 'u' && his < 0)
            his = i;
    }
    if (app->busy && app->pending[0]) { /* his message is with MIA: show it now, her answer when it comes */
        char you[96];
        snprintf(you, sizeof you, "You: %.80s%s", app->pending, strlen(app->pending) > 80 ? "..." : "");
        theme_text(24, 122, 0.45f, COL_TEXT_DIM, you);
        theme_text(24, 142, 0.5f, COL_ACCENT, "MIA is thinking...");
        return;
    }
    if (his < 0) {
        theme_text_wrapped(24, 126, 0.6f, COL_TEXT_DIM, TOP_W - 48, "Tap Talk to MIA below to write to her.");
        return;
    }
    char you[96];
    snprintf(you, sizeof you, "You: %.80s%s", l->msgs[his].text, strlen(l->msgs[his].text) > 80 ? "..." : "");
    theme_text(24, 122, 0.45f, COL_TEXT_DIM, you);
    theme_text_wrapped(24, 142, 0.5f, COL_TEXT, TOP_W - 48, mia >= 0 ? l->msgs[mia].text : "...");
}

void screens_top(const App *app)
{
    status_bar(app); /* main.c clears each screen before it's drawn */
    companion_draw(52, 78, 0.85f, app->frame, app->link.state == LINK_ONLINE); /* it keeps moving while MIA works */
    if (app->module == MOD_HOME) {
        top_home(app);
    } else if (app->module == MOD_CHAT) {
        top_chat(app);
    } else if (app->module == MOD_MISSIONS) {
        top_missions(app);
    } else if (app->module == MOD_HOMESTEAD) {
        top_homestead(app);
    } else {
        theme_text(100, 52, 0.9f, COL_TEXT, MODULE_NAMES[app->module]);
        theme_panel(12, 130, TOP_W - 24, 98);
        for (int i = 0; i < 2; i++)
            theme_text(24, 146 + i * 30, 0.6f, COL_TEXT, TOOLS_LINES[i]);
    }
}

static void button(float y, const char *words, bool on)
{
    theme_round(BTN_X, y, BTN_W, BTN_H, 12, on ? COL_ACCENT_SOFT : COL_GLASS);
    theme_text_centred(BOTTOM_W / 2, y + 14, 0.6f, on ? COL_TEXT : COL_TEXT_DIM, words);
}

/* The module's two buttons' words ("" for none). */
static void buttons_of(const App *app, const char **first, const char **second)
{
    const Link *l = &app->link;
    *first = *second = "";
    if (app->module == MOD_HOME) {
        if (l->state == LINK_NO_ADDRESS) {
            *first = "Set MIA's address";
        } else if (l->state == LINK_NOT_PAIRED) {
            *first = "Pair with MIA";
            *second = "Change the address";
        } else if (l->state == LINK_PAIRING) {
            *second = "Change the address";
        } else {
            *first = "Check MIA now";
        }
    } else if (app->module == MOD_CHAT && (l->state == LINK_ONLINE || l->state == LINK_OFFLINE)) {
        *first = "Talk to MIA (A)";
    } else if ((app->module == MOD_MISSIONS || app->module == MOD_HOMESTEAD) && linked(l)) {
        *first = "Read it again (A)"; /* A only: the bottom screen holds the list (bottom_list) */
    } else if (app->module == MOD_TOOLS && linked(l)) {
        *second = "Unpair this device";
    }
}

/* Missions: the journal's names, the picked one lit (D-pad or touch); Homestead: the readings and open alerts. */
static void bottom_list(const App *app)
{
    const Link *l = &app->link;
    if (app->module == MOD_MISSIONS) {
        for (int i = 0; i < l->mission_count && i < 5; i++) {
            const LinkMission *m = &l->missions[i];
            char row[80];
            snprintf(row, sizeof row, "%.48s  %d%%", m->name, m->percent);
            if (i == app->pick)
                theme_round(16, 16 + i * 30, BOTTOM_W - 32, 26, 8, COL_ACCENT_SOFT);
            theme_text(24, 20 + i * 30, 0.5f, m->ready ? COL_WARN : COL_TEXT, row);
        }
        return;
    }
    int y = 18;
    for (int i = 0; i < l->alert_count && y < 160; i++, y += 18)
        theme_text(20, y, 0.42f, COL_WARN, l->alerts[i]);
    for (int i = 0; i < l->reading_count && y < 160; i++, y += 16)
        theme_text(20, y, 0.42f, COL_TEXT, l->readings[i]);
    if (l->homestead_read && !l->homestead_available)
        theme_text(20, y, 0.45f, COL_TEXT_DIM, "No readings from the greenhouse node yet.");
}

void screens_bottom(const App *app)
{
    const char *first, *second;
    buttons_of(app, &first, &second);
    theme_panel(10, 10, BOTTOM_W - 20, TAB_Y - 20);
    if ((app->module == MOD_MISSIONS && app->link.missions_read) ||
        (app->module == MOD_HOMESTEAD && app->link.homestead_read)) {
        bottom_list(app);
        theme_text_centred(BOTTOM_W / 2, 164, 0.45f, COL_TEXT_DIM, "A reads it again. Up and down pick a mission.");
        first = second = ""; /* drawn as a list, not buttons */
        goto tabs;
    }
    if (first[0])
        button(BTN1_Y, first, true);
    if (second[0])
        button(BTN2_Y, second, false);
    if (!first[0] && !second[0])
        theme_text_centred(BOTTOM_W / 2, 60, 0.55f, COL_TEXT_DIM, "Tap a module below, or use L and R.");
    theme_text_centred(BOTTOM_W / 2, 164, 0.45f, COL_TEXT_DIM,
                       app->wifi ? "START closes MIA Pocket." : "Wi-Fi is off: MIA can't be reached.");

tabs:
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

/* The system keyboard; whether he confirmed (out holds his words). `address` gives the number pad with . and :. */
static bool ask(const char *hint, const char *initial, bool address, char *out, size_t out_size)
{
    SwkbdState kb;
    swkbdInit(&kb, address ? SWKBD_TYPE_NUMPAD : SWKBD_TYPE_NORMAL, 2, (int)out_size - 1);
    swkbdSetHintText(&kb, hint);
    if (initial && initial[0])
        swkbdSetInitialText(&kb, initial);
    if (address)
        swkbdSetNumpadKeys(&kb, L'.', L':');
    swkbdSetValidation(&kb, SWKBD_NOTEMPTY_NOTBLANK, 0, 0);
    out[0] = 0;
    return swkbdInputText(&kb, out, out_size) == SWKBD_BUTTON_CONFIRM && out[0];
}

static void press(App *app, int which)
{
    const char *first, *second;
    buttons_of(app, &first, &second);
    const char *words = which == 1 ? first : second;
    if (!words[0] || app->busy || !app->net) /* one request at a time; none without the link's thread */
        return;
    const Link *l = &app->link;
    char typed[LINK_TEXT];
    if (strstr(words, "address")) {
        if (ask("MIA's address, like 192.168.1.20:8766", l->store.host, true, typed, STORE_HOST_MAX))
            worker_request(REQ_SET_HOST, typed);
    } else if (strcmp(words, "Pair with MIA") == 0) {
        if (app->wifi)
            worker_request(REQ_PAIR, NULL);
    } else if (strcmp(words, "Check MIA now") == 0) {
        worker_request(REQ_CHECK, NULL);
    } else if (strstr(words, "Talk to MIA")) {
        if (ask("Say something to MIA", NULL, false, typed, 500))
            worker_request(REQ_SEND, typed);
    } else if (strcmp(words, "Unpair this device") == 0) {
        worker_request(REQ_FORGET, NULL);
    } else if (strstr(words, "Read it again")) {
        worker_request(app->module == MOD_MISSIONS ? REQ_MISSIONS : REQ_HOMESTEAD, NULL);
    }
}

void app_input(App *app, u32 down, const touchPosition *touch)
{
    Module was = app->module;
    if (down & KEY_R)
        app->module = (app->module + 1) % MOD_COUNT;
    if (down & KEY_L)
        app->module = (app->module + MOD_COUNT - 1) % MOD_COUNT;
    if (down & KEY_A)
        press(app, 1);
    int count = app->link.mission_count < 5 ? app->link.mission_count : 5;
    if (app->module == MOD_MISSIONS && count) {
        if (down & KEY_DOWN)
            app->pick = (app->pick + 1) % count;
        if (down & KEY_UP)
            app->pick = (app->pick + count - 1) % count;
    }
    if (down & KEY_TOUCH) {
        if (touch->py >= TAB_Y) {
            int i = touch->px * MOD_COUNT / BOTTOM_W;
            if (i >= 0 && i < MOD_COUNT)
                app->module = (Module)i;
        } else if (app->module == MOD_MISSIONS && app->link.missions_read) {
            int i = (touch->py - 16) / 30;
            if (touch->py >= 16 && i < count)
                app->pick = i;
        } else if (touch->px >= BTN_X && touch->px < BTN_X + BTN_W) {
            if (touch->py >= BTN1_Y && touch->py < BTN1_Y + BTN_H)
                press(app, 1);
            else if (touch->py >= BTN2_Y && touch->py < BTN2_Y + BTN_H)
                press(app, 2);
        }
    }
    /* Opening Missions or Homestead reads it from MIA once a visit. */
    if (app->module != was)
        app->asked = false;
    if (!app->asked && app->net && !app->busy && app->link.state == LINK_ONLINE &&
        (app->module == MOD_MISSIONS || app->module == MOD_HOMESTEAD)) {
        app->asked = worker_request(app->module == MOD_MISSIONS ? REQ_MISSIONS : REQ_HOMESTEAD, NULL);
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
