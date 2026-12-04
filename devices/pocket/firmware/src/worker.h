/*
 * MIA Pocket: the link's own thread (worker.c). Every call to MIA (pairing, the status polls, a chat message) can wait
 * seconds on the network, so it runs here, never in the frame loop: the screens and MIA's companion keep moving. The
 * frame loop asks for things (worker_request) and draws from a copy of the link taken each frame (worker_snapshot).
 */
#ifndef MIA_POCKET_WORKER_H
#define MIA_POCKET_WORKER_H

#include <stdbool.h>
#include <stddef.h>

#include "link.h"

typedef enum {
    REQ_NONE = 0,
    REQ_SET_HOST, /* text: MIA's address */
    REQ_PAIR,
    REQ_SEND,     /* text: his message */
    REQ_FORGET,
    REQ_CHECK,    /* read the status now */
    REQ_MISSIONS, /* read the quest journal */
    REQ_HOMESTEAD /* read the greenhouse */
} Request;

/* Starts the thread (it reads the link from the SD card first); whether it started. */
bool worker_start(void);
/* Stops it and waits for the call in flight to finish (each is bounded: a minute at most for a message). */
void worker_stop(void);
/* Asks for one thing; false while another is still waiting or running (one at a time, as a person presses). */
bool worker_request(Request what, const char *text);
/* Tells the thread whether Wi-Fi is up (it polls only then). */
void worker_set_wifi(bool up);
/* Copies the link for drawing, whether a request is running, and its text (his message while MIA answers). */
void worker_snapshot(Link *out, bool *busy, char *pending, size_t pending_size);

#endif
