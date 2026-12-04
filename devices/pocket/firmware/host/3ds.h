/*
 * MIA Pocket, host build: a stand-in for libctru's <3ds.h> with just what the link's files use (net.c, store.c,
 * link.c), so they compile and run on a PC against MIA's real server (link_sim.c). Sockets are the host's own; the
 * clock is the simulation's, moved by the driver so polls happen without waiting.
 */
#ifndef MIA_POCKET_HOST_3DS_H
#define MIA_POCKET_HOST_3DS_H

#include <stdint.h>

typedef uint8_t u8;
typedef uint16_t u16;
typedef uint32_t u32;
typedef uint64_t u64;
typedef int32_t Result;

#define R_FAILED(r) ((Result)(r) < 0)
#define R_SUCCEEDED(r) ((Result)(r) >= 0)

/* The 3DS's socket service needs starting; the host's sockets don't. */
static inline Result socInit(u32 *buffer, u32 size)
{
    (void)buffer;
    (void)size;
    return 0;
}

static inline Result socExit(void)
{
    return 0;
}

/* Milliseconds, the simulation's clock (link_sim.c). */
u64 osGetTime(void);

#endif
