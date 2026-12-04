/*
 * MIA Pocket: the small JSON reader (json.h). It finds `"key":` and reads the value after it; inside a list it walks
 * objects by counting braces outside strings. Good for MIA's own Pocket answers, which it was written against.
 */
#include "json.h"

#include <stdio.h>
#include <stdlib.h>
#include <string.h>

/* Where the value of "key" starts in json (after the colon and spaces), or NULL. */
static const char *value_of(const char *json, const char *key)
{
    char pattern[64];
    snprintf(pattern, sizeof pattern, "\"%s\"", key);
    const char *p = json;
    while ((p = strstr(p, pattern)) != NULL) {
        p += strlen(pattern);
        while (*p == ' ')
            p++;
        if (*p == ':') {
            p++;
            while (*p == ' ')
                p++;
            return p;
        }
    }
    return NULL;
}

bool json_string(const char *json, const char *key, char *out, size_t out_size)
{
    const char *p = value_of(json, key);
    if (!p || *p != '"' || out_size == 0)
        return false;
    p++;
    size_t n = 0;
    while (*p && *p != '"' && n < out_size - 1) {
        char c = *p++;
        if (c == '\\' && *p) {
            char e = *p++;
            c = e == 'n' ? '\n' : e == 't' ? ' ' : e == 'u' ? '?' : e;
            if (e == 'u')
                p += (strlen(p) >= 4) ? 4 : strlen(p);
        }
        out[n++] = c;
    }
    out[n] = 0;
    return true;
}

bool json_number(const char *json, const char *key, long *out)
{
    const char *p = value_of(json, key);
    if (!p || !((*p >= '0' && *p <= '9') || *p == '-'))
        return false;
    *out = strtol(p, NULL, 10);
    return true;
}

bool json_true(const char *json, const char *key)
{
    const char *p = value_of(json, key);
    return p && strncmp(p, "true", 4) == 0;
}

bool json_number_text(const char *json, const char *key, char *out, size_t out_size)
{
    const char *p = value_of(json, key);
    if (!p || out_size == 0 || !((*p >= '0' && *p <= '9') || *p == '-'))
        return false;
    size_t n = 0;
    while (n < out_size - 1 && ((*p >= '0' && *p <= '9') || *p == '-' || *p == '.' || *p == 'e' || *p == 'E' ||
                                *p == '+'))
        out[n++] = *p++;
    out[n] = 0;
    return true;
}

bool json_next_object(const char *json, const char *key, const char **cursor, char *out, size_t out_size)
{
    const char *p = *cursor;
    if (!p) {
        p = value_of(json, key);
        if (!p || *p != '[')
            return false;
        p++;
    }
    while (*p && *p != '{' && *p != ']')
        p++;
    if (*p != '{')
        return false;
    const char *start = p;
    int depth = 0;
    bool in_string = false;
    for (; *p; p++) {
        if (in_string) {
            if (*p == '\\' && p[1])
                p++;
            else if (*p == '"')
                in_string = false;
        } else if (*p == '"') {
            in_string = true;
        } else if (*p == '{') {
            depth++;
        } else if (*p == '}' && --depth == 0) {
            size_t n = (size_t)(p - start + 1);
            if (n >= out_size)
                n = out_size - 1;
            memcpy(out, start, n);
            out[n] = 0;
            *cursor = p + 1;
            return true;
        }
    }
    return false;
}
