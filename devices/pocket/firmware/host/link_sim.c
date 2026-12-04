/*
 * MIA Pocket, host build: drives the 3DS's own link code (src/net.c, json.c, store.c, link.c, unchanged) against
 * MIA's real server, the way the app's buttons would, and says each step on stdout for tests/test_pocket_client_sim.py
 * to check. The test answers on stdin where a person would act on the PC (approving the code, reporting the device
 * lost). Usage: link_sim <host:port> <message>.
 *
 *   CODE <code>               the pairing code the 3DS would show   <- the test approves it, then sends "go"
 *   LINKED <state> <name>     after polling: online, his name read from /status
 *   TODAY <words>             the home screen's line
 *   REPLY <words>             MIA's answer to <message>
 *   MISSIONS <n>|<first>|<objective>  the quest journal: how many, the first's name and first objective
 *   HOMESTEAD <0|1>|<line>    whether the greenhouse was heard from, and her line for it
 *   RELOADED <state>          a fresh start reading the key from the store, then polling
 *   AFTER <state> <error>     after the test reports it lost ("go"): the key erased, the error said
 */
#include "../src/link.h"
#include "../src/net.h"

#include <stdio.h>
#include <string.h>

static u64 g_now = 1000000;

u64 osGetTime(void)
{
    return g_now;
}

static void wait_go(void)
{
    char line[32];
    fflush(stdout);
    if (!fgets(line, sizeof line, stdin))
        line[0] = 0;
}

/* Ticks the link with the clock moved on, up to `tries` times, until it's in `state`. */
static void tick_until(Link *l, LinkState state, int tries)
{
    for (int i = 0; i < tries && l->state != state; i++) {
        g_now += 61000; /* past every poll's interval */
        link_tick(l, g_now);
    }
}

int main(int argc, char **argv)
{
    if (argc < 3) {
        fprintf(stderr, "usage: link_sim <host:port> <message>\n");
        return 2;
    }
    static Link link;
    net_init();
    link_init(&link);
    link_set_host(&link, argv[1]);
    link_start_pairing(&link);
    if (link.state != LINK_PAIRING) {
        printf("ERROR %s\n", link.error);
        return 1;
    }
    printf("CODE %s\n", link.pair_code);
    wait_go();
    g_now += 3000;
    link_tick(&link, g_now); /* the poll that collects the key */
    tick_until(&link, LINK_ONLINE, 3);
    printf("LINKED %d %s\n", (int)link.state, link.name);
    printf("TODAY %s\n", link.today);

    link_send(&link, argv[2]);
    printf("REPLY %s\n", link.msg_count ? link.msgs[link.msg_count - 1].text : "");
    link_read_missions(&link);
    printf("MISSIONS %d|%s|%s\n", link.mission_count, link.mission_count ? link.missions[0].name : "",
           link.mission_count && link.missions[0].objective_count ? link.missions[0].objectives[0] : "");
    link_read_homestead(&link);
    printf("HOMESTEAD %d|%s\n", (int)link.homestead_available, link.homestead_line);

    static Link again;
    link_init(&again);
    tick_until(&again, LINK_ONLINE, 3);
    printf("RELOADED %d\n", (int)again.state);
    wait_go();
    again.last_poll = 0;
    link_tick(&again, g_now += 1);
    printf("AFTER %d %s|%s\n", (int)again.state, again.store.key, again.error);
    fflush(stdout);
    net_exit();
    return 0;
}
