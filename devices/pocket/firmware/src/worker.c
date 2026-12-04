/*
 * MIA Pocket: the link's thread (worker.h). It owns a working copy of the link and is the only code that calls MIA;
 * after each step it publishes the copy under a light lock, and the frame loop copies that for drawing. One request
 * waits at a time; between requests it ticks the link (pairing and status polls) every 100 ms while Wi-Fi is up.
 */
#include "worker.h"

#include <3ds.h>
#include <string.h>

#define STACK_SIZE (64 * 1024)
#define IDLE_NS 100000000LL /* 100 ms between ticks */

static Thread g_thread;
static LightLock g_lock;
static volatile bool g_running;

static Link g_work;   /* the thread's own copy */
static Link g_shown;  /* the published copy, under g_lock */
static Request g_request;
static char g_text[LINK_TEXT];
static bool g_busy, g_wifi;

static void publish(void)
{
    LightLock_Lock(&g_lock);
    memcpy(&g_shown, &g_work, sizeof g_shown);
    LightLock_Unlock(&g_lock);
}

static void run(void *arg)
{
    (void)arg;
    char text[LINK_TEXT];
    while (g_running) {
        LightLock_Lock(&g_lock);
        Request what = g_request;
        bool wifi = g_wifi;
        memcpy(text, g_text, sizeof text);
        LightLock_Unlock(&g_lock);

        switch (what) {
        case REQ_SET_HOST:
            link_set_host(&g_work, text);
            break;
        case REQ_PAIR:
            if (wifi)
                link_start_pairing(&g_work);
            break;
        case REQ_SEND:
            link_send(&g_work, text);
            break;
        case REQ_FORGET:
            link_forget(&g_work);
            break;
        case REQ_CHECK:
            g_work.last_poll = 0;
            break;
        case REQ_MISSIONS:
            if (wifi)
                link_read_missions(&g_work);
            break;
        case REQ_HOMESTEAD:
            if (wifi)
                link_read_homestead(&g_work);
            break;
        default:
            break;
        }
        if (wifi)
            link_tick(&g_work, osGetTime());

        LightLock_Lock(&g_lock);
        memcpy(&g_shown, &g_work, sizeof g_shown);
        if (what != REQ_NONE) {
            g_request = REQ_NONE;
            g_busy = false;
        }
        LightLock_Unlock(&g_lock);
        svcSleepThread(IDLE_NS);
    }
}

bool worker_start(void)
{
    LightLock_Init(&g_lock);
    link_init(&g_work);
    publish();
    s32 priority = 0x30;
    svcGetThreadPriority(&priority, CUR_THREAD_HANDLE);
    g_running = true;
    /* A step lower than the frame loop (a higher number), on the app's own core. */
    g_thread = threadCreate(run, NULL, STACK_SIZE, priority + 1, -2, false);
    if (!g_thread)
        g_running = false;
    return g_thread != NULL;
}

void worker_stop(void)
{
    if (!g_thread)
        return;
    g_running = false;
    threadJoin(g_thread, U64_MAX);
    threadFree(g_thread);
    g_thread = NULL;
}

bool worker_request(Request what, const char *text)
{
    bool taken = false;
    LightLock_Lock(&g_lock);
    if (g_request == REQ_NONE) {
        g_request = what;
        g_busy = true;
        strncpy(g_text, text ? text : "", sizeof g_text - 1);
        g_text[sizeof g_text - 1] = 0;
        taken = true;
    }
    LightLock_Unlock(&g_lock);
    return taken;
}

void worker_set_wifi(bool up)
{
    LightLock_Lock(&g_lock);
    g_wifi = up;
    LightLock_Unlock(&g_lock);
}

void worker_snapshot(Link *out, bool *busy, char *pending, size_t pending_size)
{
    LightLock_Lock(&g_lock);
    memcpy(out, &g_shown, sizeof *out);
    *busy = g_busy;
    if (pending_size) {
        strncpy(pending, g_request == REQ_SEND ? g_text : "", pending_size - 1);
        pending[pending_size - 1] = 0;
    }
    LightLock_Unlock(&g_lock);
}
