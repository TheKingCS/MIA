/*
 * MIA Pocket: the application's state, the five modules and the screens that draw them (screens.c). Navigation is
 * the bottom screen's tab bar (touch) or L and R; the top screen is MIA's: the companion, status and the module's
 * view. Until Phase 2 links it to MIA, every module says so honestly rather than show made-up data.
 */
#ifndef MIA_POCKET_APP_H
#define MIA_POCKET_APP_H

#include <3ds.h>
#include <stdbool.h>

#define APP_NAME "MIA Pocket"
#define APP_VERSION "0.1.0"
#define DEVICE_ID "mia-pocket-01"

typedef enum {
    MOD_HOME = 0,
    MOD_CHAT,
    MOD_MISSIONS,
    MOD_HOMESTEAD,
    MOD_TOOLS,
    MOD_COUNT
} Module;

typedef enum {
    LINK_NOT_PAIRED = 0, /* no device key yet (Phase 2: pairing) */
    LINK_OFFLINE,        /* paired, MIA not reachable */
    LINK_ONLINE          /* paired and reachable */
} LinkState;

typedef struct {
    Module module;
    LinkState link;
    u32 frame;          /* frames since start, for the companion's animation */
    u8 battery_level;   /* 0..5 from PTMU, 0 when unknown */
    bool charging;
    bool wifi;          /* the system says Wi-Fi is up */
} App;

/* The modules' names, as the tab bar says them. */
extern const char *MODULE_NAMES[MOD_COUNT];

/* Reads the battery and Wi-Fi state into the app (cheap: once a second is plenty). */
void app_poll_system(App *app);
/* Handles one frame's input: L/R and touch on the tab bar. */
void app_input(App *app, u32 down, const touchPosition *touch);

/* Draws the upper screen (MIA's: status, companion, the module's view) and the lower one (controls). */
void screens_top(const App *app);
void screens_bottom(const App *app);

#endif
