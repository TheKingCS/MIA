/*
 * MIA Pocket: the entry point. Starts the services it needs (graphics, battery, Wi-Fi status), runs one loop a frame
 * (input, then both screens drawn with citro2d) and closes cleanly on START. Phase 1: no networking yet.
 */
#include "app.h"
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

    App app = {.module = MOD_HOME, .link = LINK_NOT_PAIRED};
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
    acExit();
    ptmuExit();
    C2D_Fini();
    C3D_Fini();
    gfxExit();
    return 0;
}
