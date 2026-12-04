/*
 * MIA Pocket: what it remembers on the SD card (store.c): the PC's address on the home network and the device key
 * MIA gave it when it was paired. One small text file, sdmc:/3ds/mia-pocket/link.txt; erased when MIA says the
 * device was reported lost, or when it's unpaired.
 */
#ifndef MIA_POCKET_STORE_H
#define MIA_POCKET_STORE_H

#include <stdbool.h>

#define STORE_HOST_MAX 64
#define STORE_KEY_MAX 96

typedef struct {
    char host[STORE_HOST_MAX]; /* "192.168.1.182:8766" */
    char key[STORE_KEY_MAX];   /* the device key, "" until paired */
} Store;

/* Reads the file into s (empty fields when there's none); whether a file was read. */
bool store_load(Store *s);
/* Writes s to the file; whether it was written. */
bool store_save(const Store *s);
/* Forgets the key (the address stays). */
void store_forget_key(Store *s);

#endif
