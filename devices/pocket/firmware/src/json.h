/*
 * MIA Pocket: reading MIA's small JSON answers (json.c). Not a general parser: MIA's Pocket answers are flat objects
 * and one list of flat objects, so these find a key's value in a span of text, which is all the app needs and keeps
 * the 3DS free of a dependency.
 */
#ifndef MIA_POCKET_JSON_H
#define MIA_POCKET_JSON_H

#include <stdbool.h>
#include <stddef.h>

/* The string value of "key" in `json` (escapes \", \\, \n, \t and \/ read; \u to '?') into out; whether found. */
bool json_string(const char *json, const char *key, char *out, size_t out_size);
/* The number value of "key" in `json`; whether found. */
bool json_number(const char *json, const char *key, long *out);
/* Whether "key" is `true` in `json`; false when it's false or missing. */
bool json_true(const char *json, const char *key);
/* The number value of "key" as written ("6.8", "-2"), copied into out; whether found. For decimals, which
 * json_number would cut. */
bool json_number_text(const char *json, const char *key, char *out, size_t out_size);
/* The next object `{...}` at or after *cursor inside the list "key" (start with *cursor = NULL), copied into out;
 * false when there are no more. */
bool json_next_object(const char *json, const char *key, const char **cursor, char *out, size_t out_size);

#endif
