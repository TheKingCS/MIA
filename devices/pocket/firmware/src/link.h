/*
 * MIA Pocket: the link to MIA on the PC (link.c, DEC-0299): pairing by a code a person approves, the home screen's
 * status polled while linked, and chat. Each call is short and bounded (net.c); the app draws "waiting" states
 * between them.
 */
#ifndef MIA_POCKET_LINK_H
#define MIA_POCKET_LINK_H

#include <3ds.h>
#include <stdbool.h>

#include "store.h"

#define LINK_MSGS 12
#define LINK_TEXT 640

typedef enum {
    LINK_NO_ADDRESS = 0, /* MIA's address not set yet */
    LINK_NOT_PAIRED,     /* an address, no key: press to pair */
    LINK_PAIRING,        /* showing the code, waiting for his yes */
    LINK_OFFLINE,        /* paired, MIA not reachable just now */
    LINK_ONLINE          /* paired and reachable */
} LinkState;

typedef struct {
    char role; /* 'u' (him) or 'm' (MIA) */
    char text[LINK_TEXT];
} LinkMessage;

#define LINK_MISSIONS 8
#define LINK_OBJECTIVES 4
#define LINK_READINGS 10
#define LINK_ALERTS 3

typedef struct {
    char name[64];
    int done, total, percent;
    bool ready;
    char objectives[LINK_OBJECTIVES][84];
    bool objective_done[LINK_OBJECTIVES];
    int objective_count;
} LinkMission;

typedef struct {
    Store store;
    LinkState state;
    char pair_request[40];
    char pair_code[8];
    u64 pair_started, last_poll;
    char name[40];
    char today[320];
    char notes[3][220]; /* "title: body" */
    int note_count;
    LinkMessage msgs[LINK_MSGS];
    int msg_count;
    char error[120]; /* the last problem, said plainly ("" when none) */
    /* Missions (GET /missions): the quest journal, as last read. */
    bool missions_read;
    LinkMission missions[LINK_MISSIONS];
    int mission_count;
    /* Homestead (GET /homestead): the greenhouse node, read only, as last read. */
    bool homestead_read, homestead_available;
    char homestead_line[320], homestead_as_of[24];
    char readings[LINK_READINGS][112];
    int reading_count;
    char alerts[LINK_ALERTS][144];
    int alert_count;
} Link;

/* Reads the SD card's address and key and sets the starting state. */
void link_init(Link *l);
/* Sets MIA's address ("192.168.1.182:8766", the port added when left out) and saves it. */
void link_set_host(Link *l, const char *host);
/* Asks MIA to pair; on success shows the code (LINK_PAIRING). */
void link_start_pairing(Link *l);
/* Called every frame while Wi-Fi is up: polls the pairing every 3 s, the status every 15 s (a minute when offline). */
void link_tick(Link *l, u64 now_ms);
/* Sends a message and adds his words and MIA's answer to the chat (blocks up to a minute). */
void link_send(Link *l, const char *text);
/* Reads the quest journal (blocks a few seconds). */
void link_read_missions(Link *l);
/* Reads the greenhouse node's latest state (blocks a few seconds). */
void link_read_homestead(Link *l);
/* Forgets the key (unpair). */
void link_forget(Link *l);

#endif
