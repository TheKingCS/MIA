/*
 * MIA Pocket: plain HTTP/1.1 to MIA's Pocket listener on the home network (net.c, DEC-0299): one request, one
 * answer, "Connection: close", over the 3DS's own sockets (soc:U). No TLS yet (Phase 5: a pinned certificate).
 */
#ifndef MIA_POCKET_NET_H
#define MIA_POCKET_NET_H

#include <stdbool.h>
#include <stddef.h>

/* Starts and stops the socket service; whether it started. */
bool net_init(void);
void net_exit(void);

/* Sends `method` `path` to `host` ("192.168.1.182:8766") with an optional bearer `key` and JSON `body` (NULL for
 * none), and reads the answer's body into `out` (up to `out_size` - 1 bytes, NUL-ended). Returns the HTTP status (200,
 * 401, 404, 410...), or 0 when MIA couldn't be reached (no network, wrong address, the PC off), -1 on a bad address.
 * Gives up connecting after a few seconds and reading after `wait_seconds`. */
int net_request(const char *host, const char *method, const char *path, const char *key, const char *body,
                char *out, size_t out_size, int wait_seconds);

#endif
