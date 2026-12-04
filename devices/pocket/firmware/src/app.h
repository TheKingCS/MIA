/*
 * MIA Pocket: the application's state, the five modules and the screens that draw them (screens.c). Navigation is
 * the bottom screen's tab bar (touch) or L and R; the top screen is MIA's: the companion, status and the module's
 * view. Home, Chat, Missions and Homestead are linked to MIA (link.c, run on its own thread by worker.c); Tools says
 * plainly that it comes later rather than show made-up data.
 */
#ifndef MIA_POCKET_APP_H
#define MIA_POCKET_APP_H

#include <3ds.h>
#include <stdbool.h>

#include "link.h"

#define APP_NAME "MIA Pocket"
#define APP_VERSION "0.2.0"
#define DEVICE_ID "mia-pocket-01"

typedef enum {
    MOD_HOME = 0,
    MOD_CHAT,
    MOD_MISSIONS,
    MOD_HOMESTEAD,
    MOD_TOOLS,
    MOD_COUNT
} Module;

typedef struct {
    Module module;
    Link link;          /* MIA on the PC as last seen: a copy taken each frame from the link's thread (worker.h) */
    bool busy;          /* a request to MIA is running (pairing asked, a message waiting for her answer) */
    char pending[LINK_TEXT]; /* his message while MIA answers it */
    bool net;           /* the socket service and the link's thread started */
    int pick;           /* the mission picked on the Missions tab (D-pad up and down) */
    bool asked;         /* this tab's data was asked for since he opened it (read once per visit; A reads again) */
    u32 frame;          /* frames since start, for the companion's animation */
    u8 battery_level;   /* 0..5 from PTMU, 0 when unknown */
    bool charging;
    bool wifi;          /* the system says Wi-Fi is up */
} App;

/* The modules' names, as the tab bar says them. */
extern const char *MODULE_NAMES[MOD_COUNT];

/* Reads the battery and Wi-Fi state into the app (cheap: once a second is plenty). */
void app_poll_system(App *app);
/* Handles one frame's input: L/R and touch on the tab bar, and the module's buttons (A or touch), which may open the
 * keyboard or call MIA. Runs between frames, never while one is drawn. */
void app_input(App *app, u32 down, const touchPosition *touch);

/* Draws the upper screen (MIA's: status, companion, the module's view) and the lower one (controls). */
void screens_top(const App *app);
void screens_bottom(const App *app);

#endif
