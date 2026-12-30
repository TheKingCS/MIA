"""
tools.qa_engine.c06_t01
=======================

Benchmark check C06-T01 (offline library): MIA's own index of a hand-copied Kiwix pack lets look_up_offline find 20
known documents by words from their bodies.

How: builds the pack with libzim in a throwaway MIA_HOME, starts MIA's full headless runtime in this process (MIA
imported from the tested checkout), waits for the index and asks once per document. Run it from the repository root
as ``python -m tools.qa_engine.c06_t01`` (or through ``python -m tools.qa_engine``); it tests the MIA checkout
tools.qa_engine.common names (QA_MIA_ROOT, else this repository), writes ``<TEST-ID>.json`` to the results folder
(docs/qa/engine, or QA_OUT) and prints one RESULT line. Throwaway MIA homes go under a fresh temporary folder.

C06-T01 (15 pts): "Local file and library search finds 20 known documents."

PASS RULE (written before running; not changed after):
  A fresh MIA_HOME. 20 short HTML documents, titled "Field note 01".."Field note 20", each with its own distinct
  subject and a distinctive phrase, are written as one Kiwix ZIM pack (no Kiwix full-text index, i.e. a pack
  "copied in by hand") into the folder MIA's offline library reads (MIA_HOME/reference_library). MIA is then
  started as the full headless runtime (core.runtime.Runtime), whose own start (offline_library.resume) indexes the
  pack with her own index (core/pack_index.py); we wait (up to 120 s) for that index file to appear.
  Then for each document we call MIA's Assistant tool look_up_offline with a query made only of words from that
  document's body (none from its title).
  A document counts as FOUND if its title ("Field note NN") appears among the passages the tool returns (any rank;
  rank 1 is recorded too). PASS only if all 20 are found. If the pack can't be built/opened or no index is ever
  built, status is "failed" (not "blocked"): nothing here needs a model or network (an embedding model, if absent,
  is skipped by MIA's own code).
"""
import json, os, re, sys, tempfile, time
from pathlib import Path

from tools.qa_engine.common import OUT, mia_on_path, temp_root

HOME = tempfile.mkdtemp(prefix="c06t01_", dir=temp_root())
os.environ["MIA_HOME"] = HOME
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

DOCS = [  # (body, query words taken from the body only)
    ("Our rain barrel overflow was rerouted into a gravel swale lined with river cobbles beside the woodshed.",
     "rain barrel overflow gravel swale"),
    ("The sourdough starter named Bertha doubled in six hours once the kitchen held seventy eight degrees.",
     "sourdough starter doubled kitchen degrees"),
    ("Replacing the chainsaw bar oil pump required removing the clutch drum and the sprocket washer.",
     "chainsaw bar oil pump clutch drum"),
    ("Langstroth hive number two swarmed in May; the queen cells were found along the bottom bars of frames.",
     "langstroth hive swarmed queen cells"),
    ("A twelve volt solar charge controller rated thirty amps feeds the lithium iron phosphate battery bank.",
     "solar charge controller lithium phosphate battery"),
    ("Goat kidding season began when Clover delivered twins; colostrum was bottle fed within the first hour.",
     "goat kidding twins colostrum bottle"),
    ("The cast iron skillet was stripped with lye, then seasoned with flaxseed oil in six thin oven coats.",
     "cast iron skillet lye flaxseed seasoning"),
    ("Our well pump pressure switch cut in at forty psi and cut out at sixty after the bladder tank recharge.",
     "well pump pressure switch bladder tank"),
    ("Tomato hornworms were picked by hand at dusk; parasitic wasp cocoons were left on the larvae.",
     "tomato hornworms parasitic wasp cocoons"),
    ("The ham radio antenna is a forty meter dipole strung between the oak and the barn cupola.",
     "ham radio dipole antenna cupola"),
    ("Mushroom logs of white oak were drilled and plugged with shiitake spawn, then sealed with cheese wax.",
     "shiitake spawn oak logs cheese wax"),
    ("The wood stove chimney was swept after creosote built up a quarter inch inside the stainless liner.",
     "chimney creosote stainless liner swept"),
    ("Fermented hot sauce used habaneros, garlic and a three percent brine left in a crock for twenty days.",
     "fermented hot sauce habaneros brine crock"),
    ("Fence charger grounding needed three copper rods eight feet deep spaced ten feet apart along the run.",
     "fence charger grounding copper rods"),
    ("Apple scion wood of the Baldwin variety was whip and tongue grafted onto dwarfing rootstock in March.",
     "apple scion baldwin whip tongue grafted rootstock"),
    ("Chicken coop deep litter of pine shavings is turned weekly and sprinkled with scratch grains.",
     "deep litter pine shavings scratch grains"),
    ("The tractor hydraulic fluid was changed and both filters replaced on the three point hitch circuit.",
     "tractor hydraulic fluid filters hitch"),
    ("Maple sap was boiled in an evaporator pan until the syrup reached two hundred nineteen degrees.",
     "maple sap evaporator syrup boiled"),
    ("Composting toilet humus is cured for a full year in a separate bin before going under fruit trees.",
     "composting toilet humus cured bin"),
    ("A greenhouse thermal mass of black painted water drums keeps the night temperature above freezing.",
     "greenhouse thermal mass water drums freezing"),
]
TITLES = [f"Field note {i + 1:02d}" for i in range(len(DOCS))]


def build_pack(path: Path) -> None:
    """Writes the 20 documents as one ZIM pack with libzim's own writer (test fixture, not MIA code)."""
    from libzim.writer import Creator, Item, StringProvider, Hint

    class Page(Item):
        def __init__(self, n, title, body):
            super().__init__(); self.n, self.t, self.b = n, title, body
        def get_path(self): return f"note{self.n:02d}"
        def get_title(self): return self.t
        def get_mimetype(self): return "text/html"
        def get_contentprovider(self):
            return StringProvider(f"<html><head><title>{self.t}</title></head><body><h1>{self.t}</h1>"
                                  f"<p>{self.b}</p><p>Kept with the other notes from this season.</p></body></html>")
        def get_hints(self): return {Hint.FRONT_ARTICLE: True}

    with Creator(str(path)).config_indexing(False, "eng") as c:
        c.set_mainpath("note01")
        for k, v in (("Title", "QA Field Notes"), ("Language", "eng"), ("Creator", "QA"), ("Publisher", "QA"),
                     ("Description", "Twenty field notes for a search check"), ("Name", "qa_fieldnotes"),
                     ("Date", "2026-12-30")):
            c.add_metadata(k, v)
        for i, ((body, _q), t) in enumerate(zip(DOCS, TITLES)):
            c.add_item(Page(i + 1, t, body))


result = {"id": "C06-T01", "status": "failed", "seen": "", "details": {"home": HOME}}
root = Path(HOME) / "reference_library"
root.mkdir(parents=True, exist_ok=True)
pack = root / "qa_fieldnotes_2026-12.zim"
try:
    build_pack(pack)
    result["details"]["pack_bytes"] = pack.stat().st_size
except Exception as e:
    result["details"]["pack_error"] = repr(e)

# Fixture timing: MIA skips a .zim touched in the last 5 s (reference_library_manager._MIN_QUIET_SECONDS), as a
# pack still being copied; a person copies a pack in and starts MIA later, so let it go quiet first.
time.sleep(6.5)
mia_on_path()  # MIA is imported from the tested checkout
from core.runtime import Runtime  # noqa: E402
from core import pack_index  # noqa: E402

rt = Runtime()
c = rt.context
lib = c.reference_library
result["details"]["library_root"] = str(lib.root_path)
result["details"]["packs_listed"] = [p.title for p in lib.list_packs()]
idx = pack_index.index_path(Path(lib.root_path), pack)
t0 = time.time()
while not idx.exists() and time.time() - t0 < 120:
    time.sleep(0.5)
result["details"]["index_built"] = idx.exists()
result["details"]["index_wait_s"] = round(time.time() - t0, 1)
time.sleep(1.0)

rows, found, top = [], 0, 0
for (body, query), title in zip(DOCS, TITLES):
    assert not (set(query.split()) & set(title.lower().split())), "query must not use title words"
    reply = c.assistant_actions.execute(c, "look_up_offline", {"question": query})
    order = re.findall(r'"(Field note \d\d)"', reply)
    hit = title in order
    rank = order.index(title) + 1 if hit else None
    found += hit
    top += rank == 1
    rows.append({"title": title, "query": query, "found": hit, "rank": rank, "returned": order,
                 "reply_head": reply[:300]})
result["details"]["queries"] = rows
result["status"] = "passed" if found == 20 else "failed"
result["seen"] = (f"{found}/20 documents found by look_up_offline ({top}/20 as the top result); index built: "
                  f"{result['details']['index_built']}, packs listed: {len(result['details']['packs_listed'])}")
OUT.mkdir(parents=True, exist_ok=True)
Path(OUT / "C06-T01.json").write_text(json.dumps(result, indent=1))
print(f"RESULT C06-T01 {result['status']} {result['seen']}")
os._exit(0)
