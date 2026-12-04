/*
 * MIA Pocket: HTTP over the 3DS's sockets (net.h). The socket service needs a page-aligned buffer of its own (soc:U).
 * A request connects without blocking (so a PC that's off answers "unreachable" in a few seconds, not a minute), sends
 * the request whole, then reads until the server closes, each wait bounded by poll(). The status comes from the first
 * line; the body is everything after the blank line.
 */
#include "net.h"

#include <3ds.h>
#include <arpa/inet.h>
#include <errno.h>
#include <fcntl.h>
#include <malloc.h>
#include <netinet/in.h>
#include <poll.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/socket.h>
#include <unistd.h>

#define SOC_ALIGN 0x1000
#define SOC_BUFFERSIZE 0x100000
#define CONNECT_SECONDS 4

static u32 *g_soc_buffer;

bool net_init(void)
{
    g_soc_buffer = (u32 *)memalign(SOC_ALIGN, SOC_BUFFERSIZE);
    if (!g_soc_buffer)
        return false;
    if (R_FAILED(socInit(g_soc_buffer, SOC_BUFFERSIZE))) {
        free(g_soc_buffer);
        g_soc_buffer = NULL;
        return false;
    }
    return true;
}

void net_exit(void)
{
    if (g_soc_buffer) {
        socExit();
        free(g_soc_buffer);
        g_soc_buffer = NULL;
    }
}

/* "192.168.1.182:8766" into an address; false when it doesn't read. */
static bool parse_host(const char *host, struct sockaddr_in *addr)
{
    char ip[48];
    const char *colon = strrchr(host, ':');
    size_t n = colon ? (size_t)(colon - host) : strlen(host);
    if (n == 0 || n >= sizeof ip)
        return false;
    memcpy(ip, host, n);
    ip[n] = 0;
    int port = colon ? atoi(colon + 1) : 8766;
    if (port <= 0 || port > 65535)
        return false;
    memset(addr, 0, sizeof *addr);
    addr->sin_family = AF_INET;
    addr->sin_port = htons((u16)port);
    return inet_pton(AF_INET, ip, &addr->sin_addr) == 1;
}

static bool wait_for(int sock, short events, int seconds)
{
    struct pollfd p = {.fd = sock, .events = events};
    return poll(&p, 1, seconds * 1000) > 0 && (p.revents & events);
}

int net_request(const char *host, const char *method, const char *path, const char *key, const char *body,
                char *out, size_t out_size, int wait_seconds)
{
    struct sockaddr_in addr;
    if (out_size)
        out[0] = 0;
    if (!parse_host(host, &addr))
        return -1;
    int sock = socket(AF_INET, SOCK_STREAM, 0);
    if (sock < 0)
        return 0;
    fcntl(sock, F_SETFL, fcntl(sock, F_GETFL, 0) | O_NONBLOCK);
    if (connect(sock, (struct sockaddr *)&addr, sizeof addr) < 0 && errno != EINPROGRESS) {
        close(sock);
        return 0;
    }
    if (!wait_for(sock, POLLOUT, CONNECT_SECONDS)) {
        close(sock);
        return 0;
    }

    char head[512];
    size_t body_len = body ? strlen(body) : 0;
    int n = snprintf(head, sizeof head,
                     "%s %s HTTP/1.1\r\nHost: %s\r\nUser-Agent: MIA-Pocket/0.1\r\nConnection: close\r\n"
                     "Accept: application/json\r\n%s%s%s%s%zu\r\n\r\n",
                     method, path, host, key && key[0] ? "Authorization: Bearer " : "", key && key[0] ? key : "",
                     key && key[0] ? "\r\n" : "", body ? "Content-Type: application/json\r\nContent-Length: "
                                                       : "Content-Length: ", body_len);
    if (n <= 0 || (size_t)n >= sizeof head) {
        close(sock);
        return -1;
    }
    const char *parts[2] = {head, body};
    size_t lens[2] = {(size_t)n, body_len};
    for (int i = 0; i < 2; i++) {
        size_t sent = 0;
        while (sent < lens[i]) {
            if (!wait_for(sock, POLLOUT, wait_seconds)) {
                close(sock);
                return 0;
            }
            ssize_t k = send(sock, parts[i] + sent, lens[i] - sent, 0);
            if (k <= 0) {
                close(sock);
                return 0;
            }
            sent += (size_t)k;
        }
    }

    /* Read the whole answer: headers and body. A buffer the size of the caller's plus room for the headers. */
    size_t cap = out_size + 2048, got = 0;
    char *raw = malloc(cap);
    if (!raw) {
        close(sock);
        return 0;
    }
    while (got < cap - 1 && wait_for(sock, POLLIN, wait_seconds)) {
        ssize_t k = recv(sock, raw + got, cap - 1 - got, 0);
        if (k <= 0)
            break;
        got += (size_t)k;
    }
    close(sock);
    raw[got] = 0;

    int status = 0;
    if (sscanf(raw, "HTTP/1.%*d %d", &status) != 1)
        status = 0;
    char *start = strstr(raw, "\r\n\r\n");
    if (start && out_size) {
        start += 4;
        strncpy(out, start, out_size - 1);
        out[out_size - 1] = 0;
    }
    free(raw);
    return status;
}
