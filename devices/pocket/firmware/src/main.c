/*
 * MIA Pocket: the entry point. Starts the services it needs (graphics, battery, Wi-Fi status, sockets), reads the
 * link from the SD card on its own thread (worker.c: every call to MIA runs there), runs one loop a frame (input, a
 * copy of the link, then both screens drawn with citro2d) and closes cleanly on START.
 */
#include "app.h"
#include "net.h"
#include "worker.h"
#include "theme.h"

int main(void)
{
    gfxInitDefault();
    C3D_Init(C3D_DEFAULT_CMDBUF_SIZE);
    C2D_Init(C2D_DEFAULT_MAX_OBJECTS);
    C2D_Prepare();
    ptmuInit();
    acInit();
    theme_init();

    C3D_RenderTarget *top = C2D_CreateScreenTarget(GFX_TOP, GFX_LEFT);
    C3D_RenderTarget *bottom = C2D_CreateScreenTarget(GFX_BOTTOM, GFX_LEFT);

    static App app; /* the link holds the chat: kept off the stack */
    app.module = MOD_HOME;
    app.net = net_init() && worker_start();
    app_poll_system(&app);

    while (aptMainLoop()) {
        hidScanInput();
        u32 down = hidKeysDown();
        if (down & KEY_START)
            break;
        touchPosition touch;
        hidTouchRead(&touch);
        app_input(&app, down, &touch);
        if (app.frame % 60 == 0)
            app_poll_system(&app);
        if (app.net) {
            worker_set_wifi(app.wifi);
            worker_snapshot(&app.link, &app.busy, app.pending, sizeof app.pending);
        }

        C3D_FrameBegin(C3D_FRAME_SYNCDRAW);
        theme_frame();
        C2D_TargetClear(top, COL_BG);
        C2D_SceneBegin(top);
        screens_top(&app);
        C2D_TargetClear(bottom, COL_BG);
        C2D_SceneBegin(bottom);
        screens_bottom(&app);
        C3D_FrameEnd(0);
        app.frame++;
    }

    theme_exit();
    worker_stop();
    net_exit();
    acExit();
    ptmuExit();
    C2D_Fini();
    C3D_Fini();
    gfxExit();
    return 0;
}
