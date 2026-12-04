/*
 * MIA Pocket: the link's memory on the SD card (store.h). A text file of two lines, "host=..." and "key=...", in
 * sdmc:/3ds/mia-pocket/. Written whole each time; a missing or unreadable file is an unpaired device.
 */
#include "store.h"

#include <stdio.h>
#include <string.h>
#include <sys/stat.h>

#ifdef MIA_HOST_BUILD
#define STORE_ROOT "simstore" /* the host build (firmware/host): a folder where it runs */
#else
#define STORE_ROOT "sdmc:" /* the SD card */
#endif
#define DIR_PATH STORE_ROOT "/3ds/mia-pocket"
#define FILE_PATH DIR_PATH "/link.txt"

static void take(char *dst, size_t n, const char *line, const char *prefix)
{
    size_t p = strlen(prefix);
    if (strncmp(line, prefix, p) != 0)
        return;
    strncpy(dst, line + p, n - 1);
    dst[n - 1] = 0;
    dst[strcspn(dst, "\r\n")] = 0;
}

bool store_load(Store *s)
{
    memset(s, 0, sizeof *s);
    FILE *f = fopen(FILE_PATH, "r");
    if (!f)
        return false;
    char line[160];
    while (fgets(line, sizeof line, f)) {
        take(s->host, sizeof s->host, line, "host=");
        take(s->key, sizeof s->key, line, "key=");
    }
    fclose(f);
    return true;
}

bool store_save(const Store *s)
{
    mkdir(STORE_ROOT, 0777);
    mkdir(STORE_ROOT "/3ds", 0777);
    mkdir(DIR_PATH, 0777);
    FILE *f = fopen(FILE_PATH, "w");
    if (!f)
        return false;
    fprintf(f, "host=%s\nkey=%s\n", s->host, s->key);
    fclose(f);
    return true;
}

void store_forget_key(Store *s)
{
    s->key[0] = 0;
    store_save(s);
}
