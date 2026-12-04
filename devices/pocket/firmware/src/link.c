/*
 * MIA Pocket: the link to MIA (link.h), on MIA's /api/pocket/v1 contract (devices/pocket/docs/api-contract.md):
 * POST /pair then GET /pair/{id} until approved (the key kept on the SD card), GET /status every POLL_STATUS_MS while
 * linked (every POLL_OFFLINE_MS while MIA can't be reached), POST /messages for chat. A 401 means the key was unlinked (pair again); a 410 means the device was reported
 * lost: the key is erased at once, as the phone does.
 */
#include "link.h"

#include "json.h"
#include "net.h"

#include <stdio.h>
#include <string.h>

#define POLL_PAIR_MS 3000
#define POLL_STATUS_MS 15000
#define POLL_OFFLINE_MS 60000 /* a PC that's off costs a few seconds' wait: tried less often */
#define BODY_MAX 16384

static char g_body[BODY_MAX];

static void say_error(Link *l, const char *words)
{
    snprintf(l->error, sizeof l->error, "%s", words);
}

static void add_message(Link *l, char role, const char *text)
{
    if (l->msg_count == LINK_MSGS) {
        memmove(&l->msgs[0], &l->msgs[1], sizeof(LinkMessage) * (LINK_MSGS - 1));
        l->msg_count--;
    }
    l->msgs[l->msg_count].role = role;
    snprintf(l->msgs[l->msg_count].text, LINK_TEXT, "%s", text);
    l->msg_count++;
}

/* A key refused (401: unlinked) or a device reported lost (410: erase): either way the key goes. */
static bool key_refused(Link *l, int status)
{
    if (status != 401 && status != 410)
        return false;
    store_forget_key(&l->store);
    l->state = LINK_NOT_PAIRED;
    l->msg_count = 0;
    say_error(l, status == 410 ? "MIA says this device was reported lost: its link is erased."
                               : "MIA doesn't know this device any more: pair it again.");
    return true;
}

void link_init(Link *l)
{
    memset(l, 0, sizeof *l);
    store_load(&l->store);
    l->state = !l->store.host[0] ? LINK_NO_ADDRESS : !l->store.key[0] ? LINK_NOT_PAIRED : LINK_OFFLINE;
}

void link_set_host(Link *l, const char *host)
{
    snprintf(l->store.host, sizeof l->store.host, "%s%s", host, strchr(host, ':') ? "" : ":8766");
    store_save(&l->store);
    l->error[0] = 0;
    if (l->state == LINK_NO_ADDRESS)
        l->state = LINK_NOT_PAIRED;
}

void link_start_pairing(Link *l)
{
    int status = net_request(l->store.host, "POST", "/api/pocket/v1/pair", NULL,
                             "{\"device_id\":\"mia-pocket-01\",\"name\":\"MIA Pocket\"}", g_body, sizeof g_body, 8);
    if (status != 200) {
        say_error(l, status == 0 ? "Couldn't reach MIA at that address. Is MIA Pocket switched on in her Settings?"
                     : status == 429 ? "Too many devices are waiting to pair: try again in a few minutes."
                                     : "MIA didn't take the pairing request.");
        return;
    }
    if (!json_string(g_body, "request", l->pair_request, sizeof l->pair_request) ||
        !json_string(g_body, "code", l->pair_code, sizeof l->pair_code)) {
        say_error(l, "MIA's answer didn't read.");
        return;
    }
    l->state = LINK_PAIRING;
    l->pair_started = l->last_poll = osGetTime();
    l->error[0] = 0;
}

static void poll_pairing(Link *l, u64 now)
{
    char path[96], state[16];
    snprintf(path, sizeof path, "/api/pocket/v1/pair/%s", l->pair_request);
    int status = net_request(l->store.host, "GET", path, NULL, NULL, g_body, sizeof g_body, 5);
    if (status != 200 || !json_string(g_body, "state", state, sizeof state))
        return; /* try again at the next poll */
    if (strcmp(state, "approved") == 0 && json_string(g_body, "key", l->store.key, sizeof l->store.key)) {
        store_save(&l->store);
        l->state = LINK_OFFLINE;
        l->last_poll = 0; /* read the status at once */
        l->error[0] = 0;
    } else if (strcmp(state, "waiting") != 0) {
        l->state = LINK_NOT_PAIRED;
        say_error(l, strcmp(state, "declined") == 0 ? "The pairing was declined." : "The code ran out: pair again.");
    }
    (void)now;
}

static void poll_status(Link *l)
{
    int status = net_request(l->store.host, "GET", "/api/pocket/v1/status", l->store.key, NULL, g_body,
                             sizeof g_body, 8);
    if (key_refused(l, status))
        return;
    if (status != 200) {
        l->state = LINK_OFFLINE;
        return;
    }
    l->state = LINK_ONLINE;
    json_string(g_body, "name", l->name, sizeof l->name);
    json_string(g_body, "today", l->today, sizeof l->today);
    const char *cursor = NULL;
    char one[400];
    l->note_count = 0;
    while (l->note_count < 3 && json_next_object(g_body, "notifications", &cursor, one, sizeof one)) {
        char title[64], body[150];
        if (json_string(one, "title", title, sizeof title) && json_string(one, "body", body, sizeof body))
            snprintf(l->notes[l->note_count++], sizeof l->notes[0], "%s: %s", title, body);
    }
}

void link_tick(Link *l, u64 now_ms)
{
    if (l->state == LINK_PAIRING && now_ms - l->last_poll >= POLL_PAIR_MS) {
        l->last_poll = now_ms;
        poll_pairing(l, now_ms);
        if (l->state == LINK_PAIRING && now_ms - l->pair_started > 300000) {
            l->state = LINK_NOT_PAIRED;
            say_error(l, "The code ran out: pair again.");
        }
    } else if ((l->state == LINK_ONLINE || l->state == LINK_OFFLINE) &&
               (l->last_poll == 0 ||
                now_ms - l->last_poll >= (l->state == LINK_ONLINE ? POLL_STATUS_MS : POLL_OFFLINE_MS))) {
        l->last_poll = now_ms;
        poll_status(l);
    }
}

void link_send(Link *l, const char *text)
{
    char body[700], escaped[600];
    size_t n = 0;
    for (const char *p = text; *p && n < sizeof escaped - 2; p++) {
        if (*p == '"' || *p == '\\')
            escaped[n++] = '\\';
        escaped[n++] = ((unsigned char)*p < 0x20) ? ' ' : *p; /* no raw control characters in JSON */
    }
    escaped[n] = 0;
    snprintf(body, sizeof body, "{\"text\":\"%s\"}", escaped);
    add_message(l, 'u', text);
    int status = net_request(l->store.host, "POST", "/api/pocket/v1/messages", l->store.key, body, g_body,
                             sizeof g_body, 60);
    if (key_refused(l, status))
        return;
    char reply[LINK_TEXT];
    if (status == 200 && json_string(g_body, "text", reply, sizeof reply)) {
        add_message(l, 'm', reply);
        l->state = LINK_ONLINE;
    } else {
        add_message(l, 'm', status == 0 ? "(MIA isn't reachable just now.)" : "(MIA couldn't answer that.)");
        if (status == 0)
            l->state = LINK_OFFLINE;
    }
}

void link_read_missions(Link *l)
{
    int status = net_request(l->store.host, "GET", "/api/pocket/v1/missions", l->store.key, NULL, g_body,
                             sizeof g_body, 10);
    if (key_refused(l, status))
        return;
    if (status != 200) {
        say_error(l, status == 0 ? "MIA isn't reachable just now." : "MIA couldn't read the missions.");
        return;
    }
    static char one[2048], objective[256];
    const char *cursor = NULL;
    l->mission_count = 0;
    while (l->mission_count < LINK_MISSIONS && json_next_object(g_body, "active", &cursor, one, sizeof one)) {
        LinkMission *m = &l->missions[l->mission_count];
        memset(m, 0, sizeof *m);
        long n = 0;
        json_string(one, "name", m->name, sizeof m->name);
        m->done = json_number(one, "done", &n) ? (int)n : 0;
        m->total = json_number(one, "total", &n) ? (int)n : 0;
        m->percent = json_number(one, "percent", &n) ? (int)n : 0;
        m->ready = json_true(one, "ready");
        const char *inner = NULL;
        while (m->objective_count < LINK_OBJECTIVES &&
               json_next_object(one, "objectives", &inner, objective, sizeof objective)) {
            json_string(objective, "text", m->objectives[m->objective_count], sizeof m->objectives[0]);
            m->objective_done[m->objective_count] = json_true(objective, "done");
            m->objective_count++;
        }
        l->mission_count++;
    }
    l->missions_read = true;
    l->error[0] = 0;
}

void link_read_homestead(Link *l)
{
    int status = net_request(l->store.host, "GET", "/api/pocket/v1/homestead", l->store.key, NULL, g_body,
                             sizeof g_body, 10);
    if (key_refused(l, status))
        return;
    if (status != 200) {
        say_error(l, status == 0 ? "MIA isn't reachable just now." : "MIA couldn't read the greenhouse.");
        return;
    }
    l->homestead_available = json_true(g_body, "available");
    json_string(g_body, "line", l->homestead_line, sizeof l->homestead_line);
    json_string(g_body, "as_of", l->homestead_as_of, sizeof l->homestead_as_of);
    static char one[512];
    const char *cursor = NULL;
    l->reading_count = 0;
    while (l->reading_count < LINK_READINGS && json_next_object(g_body, "readings", &cursor, one, sizeof one)) {
        char cell[32], type[32], unit[12], value[16];
        if (!json_string(one, "cell", cell, sizeof cell) || !json_string(one, "type", type, sizeof type) ||
            !json_number_text(one, "value", value, sizeof value))
            continue;
        if (!json_string(one, "unit", unit, sizeof unit))
            unit[0] = 0;
        snprintf(l->readings[l->reading_count++], sizeof l->readings[0], "%s %s: %s%s%s%s", cell, type, value,
                 unit[0] ? " " : "", unit, json_true(one, "stale") ? " (stale)" : "");
    }
    cursor = NULL;
    l->alert_count = 0;
    while (l->alert_count < LINK_ALERTS && json_next_object(g_body, "alerts", &cursor, one, sizeof one)) {
        char severity[16], message[124];
        if (json_string(one, "severity", severity, sizeof severity) &&
            json_string(one, "message", message, sizeof message))
            snprintf(l->alerts[l->alert_count++], sizeof l->alerts[0], "%s: %s", severity, message);
    }
    l->homestead_read = true;
    l->error[0] = 0;
}

void link_forget(Link *l)
{
    store_forget_key(&l->store);
    l->state = LINK_NOT_PAIRED;
    l->msg_count = 0;
}
