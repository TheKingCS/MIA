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

/* The three modules Phase 3 fills, said plainly until then. */
static const char *LATER_LINES[MOD_COUNT][2] = {
    {"", ""},
    {"", ""},
    {"Your missions and habits, like a", "quest journal. Coming in Phase 3."},
    {"The greenhouse, sensors and homestead", "projects, read only. Coming in Phase 3."},
    {"Approved devices: lights, music, the PC.", "Changes ask for your yes. Phase 3."},
};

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
    } else {
        theme_text(100, 52, 0.9f, COL_TEXT, MODULE_NAMES[app->module]);
        theme_panel(12, 130, TOP_W - 24, 98);
        for (int i = 0; i < 2; i++)
            theme_text(24, 146 + i * 30, 0.6f, COL_TEXT, LATER_LINES[app->module][i]);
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
    } else if (app->module == MOD_TOOLS && (l->state == LINK_ONLINE || l->state == LINK_OFFLINE)) {
        *second = "Unpair this device";
    }
}

void screens_bottom(const App *app)
{
    const char *first, *second;
    buttons_of(app, &first, &second);
    theme_panel(10, 10, BOTTOM_W - 20, TAB_Y - 20);
    if (first[0])
        button(BTN1_Y, first, true);
    if (second[0])
        button(BTN2_Y, second, false);
    if (!first[0] && !second[0])
        theme_text_centred(BOTTOM_W / 2, 60, 0.55f, COL_TEXT_DIM, "Tap a module below, or use L and R.");
    theme_text_centred(BOTTOM_W / 2, 164, 0.45f, COL_TEXT_DIM,
                       app->wifi ? "START closes MIA Pocket." : "Wi-Fi is off: MIA can't be reached.");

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
    }
}

void app_input(App *app, u32 down, const touchPosition *touch)
{
    if (down & KEY_R)
        app->module = (app->module + 1) % MOD_COUNT;
    if (down & KEY_L)
        app->module = (app->module + MOD_COUNT - 1) % MOD_COUNT;
    if (down & KEY_A)
        press(app, 1);
    if (down & KEY_TOUCH) {
        if (touch->py >= TAB_Y) {
            int i = touch->px * MOD_COUNT / BOTTOM_W;
            if (i >= 0 && i < MOD_COUNT)
                app->module = (Module)i;
        } else if (touch->px >= BTN_X && touch->px < BTN_X + BTN_W) {
            if (touch->py >= BTN1_Y && touch->py < BTN1_Y + BTN_H)
                press(app, 1);
            else if (touch->py >= BTN2_Y && touch->py < BTN2_Y + BTN_H)
                press(app, 2);
        }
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
