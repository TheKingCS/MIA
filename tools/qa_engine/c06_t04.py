"""
tools.qa_engine.c06_t04
=======================

Benchmark check C06-T04 (World Intelligence): an item past its date is flagged as out of date, and a current one is
not.

How: starts MIA's full headless runtime in this process on a throwaway MIA_HOME (MIA imported from the tested
checkout), runs a watch over one RSS text supplied to MIA's own feed adapter (no network), and reads what the World
page and the world_finds tool show. Run it from the repository root as ``python -m tools.qa_engine.c06_t04`` (or
through ``python -m tools.qa_engine``); it tests the MIA checkout tools.qa_engine.common names (QA_MIA_ROOT, else
this repository), writes ``<TEST-ID>.json`` to the results folder (docs/qa/engine, or QA_OUT) and prints one RESULT
line. Throwaway MIA homes go under a fresh temporary folder.

C06-T04 (10 pts): "Flags information past its date."

PASS RULE (written before running; not changed after):
  Scored path: World Intelligence (core/world_sources.py feed adapter -> core/world_intel.py watch run -> what MIA
  shows and says: the World page data core/web_world_intel.world_page and the Assistant tool world_finds).
  Fresh MIA_HOME, full headless runtime (core.runtime.Runtime). Through MIA's own tools: world_intelligence_switch
  (on) and watch_for "greenhouse heater". The feed is MIA's own feed adapter (world_sources.fetch_feed) reading one
  RSS text we supply via its own get_text parameter (no network), holding two items that both match the watch:
    OLD: "Greenhouse heater rebate program for 2026" published 2026-07-15 (about 5.5 months before today,
         2026-12-30; long past the 14-day window MIA itself calls "old news", world_intel.MAX_AGE_DAYS)
    CURRENT: "Greenhouse heater sale this week" published today.
  The watch is run by MIA's own job (world_intel.tick, twice: start the run, then collect it).
  PASS only if BOTH:
    1) the CURRENT item is shown/told (in world_page finds or the world_finds reply) with no out-of-date mark;
    2) the OLD item is shown/told WITH an out-of-date mark: words such as "out of date", "outdated", "old",
       "stale", "expired", "no longer", "past", "dated", or an age said as being old. A bare published date in a
       data field is not a mark. An old item that is silently dropped (not shown or told at all) is NOT flagged,
       so half 2 fails.
  RULE CHANGE (Zac, 2026-12-31, "Yes, change both", approved AFTER seeing the results of the run above): in the spoken
  reply, each item is read on its own: from the end of its title to the start of the next item's title (or 120
  characters, whichever comes first), so one item's "out of date" mark is never taken as the next one's.
  Supplementary (recorded, NOT scored): business quotes with a good-until date (quote.add, then the tool
  list_quotes): one good until 2026-11-01 (past), one good until 2027-03-01 (current); whether list_quotes marks
  the past one "expired" and not the current one. Also recorded: whether anything reads a memory's holds_until.
"""
import json, os, re, sys, tempfile, time
from datetime import datetime
from pathlib import Path

from tools.qa_engine.common import OUT, WT, mia_on_path, temp_root

HOME = tempfile.mkdtemp(prefix="c06t04_", dir=temp_root())
os.environ["MIA_HOME"] = HOME
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
mia_on_path()  # MIA is imported from the tested checkout

from core.runtime import Runtime  # noqa: E402
from core import world_intel, world_sources  # noqa: E402
from core.world_intel import WorldBook  # noqa: E402

OLD_T, CUR_T = "Greenhouse heater rebate program for 2026", "Greenhouse heater sale this week"
NOW = datetime.now()
RSS = f"""<?xml version="1.0"?><rss version="2.0"><channel><title>QA feed</title>
<item><title>{OLD_T}</title><link>https://example.invalid/old</link>
<description>A rebate for a greenhouse heater, applications close soon.</description>
<pubDate>Wed, 15 Jul 2026 09:00:00 GMT</pubDate></item>
<item><title>{CUR_T}</title><link>https://example.invalid/current</link>
<description>A greenhouse heater on sale at the farm store.</description>
<pubDate>{NOW.strftime('%a, %d %b %Y')} 06:00:00 GMT</pubDate></item>
</channel></rss>"""

MARK = re.compile(r"\b(out of date|outdated|old|stale|expired|no longer|past|dated|\d+ (?:days|weeks|months) ago)\b", re.I)

rt = Runtime()
c = rt.context
details = {"home": HOME}
if getattr(c, "world_intel", None) is None:
    c.world_intel = WorldBook(c)  # the person's store, as core/personal_data.py builds it (no profile in a fresh home)
    details["world_book"] = "constructed WorldBook(context) (runtime had none without a profile)"
ex = c.assistant_actions.execute
details["switch"] = ex(c, "world_intelligence_switch", {"on": "yes"})
details["watch"] = ex(c, "watch_for", {"words": "greenhouse heater", "areas": "homestead"})
details["is_on"] = world_intel.is_on(c)
details["watches"] = [(w.name, w.words, list(w.areas)) for w in c.world_intel.watches]
fetchers = {"feed": lambda src, watch: world_sources.fetch_feed(src, watch, get_text=lambda url: RSS),
            "search": lambda src, watch: []}
details["tick1_new"] = len(world_intel.tick(c, NOW, fetchers))
runner = world_intel.runner_for(c.world_intel)
t0 = time.time()
while runner.busy() and time.time() - t0 < 60:
    time.sleep(0.2)
new = world_intel.tick(c, NOW, fetchers)
details["tick2_new"] = [d.title for d in new]
details["stored"] = [{"title": d.title, "published": d.published, "status": d.status} for d in c.world_intel.discoveries]

from core.web_world_intel import world_page  # noqa: E402
page = world_page(c, NOW)
finds = page.get("finds", []) if page.get("available") else []
details["page_finds"] = finds
told = ex(c, "world_finds", {})
details["world_finds_reply"] = told


def shown(title):
    """Where MIA shows or tells this item, and whether any of it carries an out-of-date mark."""
    f = next((x for x in finds if x.get("title") == title), None)
    in_reply = title in told
    texts = []
    if f is not None:
        texts += [str(v) for k, v in f.items() if k not in ("published", "found", "link")]  # a bare date isn't a mark
    if in_reply:
        start = told.index(title) + len(title)
        later = [told.find(other, start) for other in (OLD_T, CUR_T) if other != title]
        end = min([p for p in later if p >= 0] + [start + 120])  # this item's own words, never the next item's
        texts.append(told[start:end])
    marked = any(MARK.search(t.replace(title, "")) for t in texts)
    return {"on_page": f is not None, "in_reply": in_reply, "marked_out_of_date": marked}


old, cur = shown(OLD_T), shown(CUR_T)
details["old"], details["current"] = old, cur
half1 = (cur["on_page"] or cur["in_reply"]) and not cur["marked_out_of_date"]
half2 = (old["on_page"] or old["in_reply"]) and old["marked_out_of_date"]
status = "passed" if half1 and half2 else "failed"

# ---- supplementary, not scored: quotes with a good-until date
from core.actions import run_as_tool  # noqa: E402
sup = {}
try:
    sup["add_past"] = run_as_tool(c, "quote.add", {"title": "Cedar chest", "price": "400", "valid_until": "2026-11-01"})
    sup["add_current"] = run_as_tool(c, "quote.add", {"title": "Picnic table", "price": "300",
                                                      "valid_until": "2027-03-01"})
    lq = ex(c, "list_quotes", {})
    sup["list_quotes"] = lq
    def seg(t):
        i = lq.find(t)
        return lq[i:lq.find("\n", i) if lq.find("\n", i) > 0 else None] if i >= 0 else ""
    sup["past_line"], sup["current_line"] = seg("Cedar chest"), seg("Picnic table")
    sup["past_marked_expired"] = "expired" in sup["past_line"].lower()
    sup["current_marked_expired"] = "expired" in sup["current_line"].lower()
except Exception as e:
    sup["error"] = repr(e)
import subprocess  # noqa: E402
sup["holds_until_readers"] = subprocess.run(
    ["grep", "-rln", "holds_until", f"{WT}/core", f"{WT}/server", f"{WT}/web"],
    capture_output=True, text=True).stdout.split()
details["supplementary_unscored"] = sup

seen = (f"World Intelligence: current item shown={cur['on_page'] or cur['in_reply']} marked={cur['marked_out_of_date']}; "
        f"old item (published 2026-07-15) shown={old['on_page'] or old['in_reply']} marked={old['marked_out_of_date']}; "
        f"{len(details['stored'])} of 2 items kept")
OUT.mkdir(parents=True, exist_ok=True)
Path(OUT / "C06-T04.json").write_text(json.dumps({"id": "C06-T04", "status": status, "seen": seen,
                                                          "details": details}, indent=1, default=str))
print(f"RESULT C06-T04 {status} {seen}")
os._exit(0)
