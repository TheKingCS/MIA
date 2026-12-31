"""
tools.qa_web
==============
The certification benchmark's two web checks that need a real browser (docs/qa/MASTER_BENCHMARK.md, C12-T02 and
C12-T03), run in headless Edge through Playwright, the way tools/page_check.py opens the pages:

- **C12-T02, empty and error states:** each page opened with no engine behind it (every /api/ call fails, as when
  the home computer is away). Passes when every page shows readable words, never a broken value ("undefined",
  "NaN", "[object Object]", a bare "null") and never throws.
- **C12-T03, accessibility (WCAG 2.1 AA):** each page opened in demo mode (`?demo`, filled with the placeholder
  example) and audited with axe-core's WCAG 2.0 and 2.1 A and AA rules. Passes when no page has any violation. Each
  broken rule keeps what axe measured on its first three elements (for colour contrast: the colours and the ratio).

**How:** web/ is served on a local port (the page_check server, /schema/ from docs/schema); a page that only
redirects (a meta refresh, or a script that only redirects) is skipped. axe-core comes from the
`axe-playwright-python` package's bundled axe.min.js, injected into each page. Results go to
docs/qa/web_results.json (every violation with its rule, impact and how many elements), and one line per check is
printed. Exit 0 always: the results say passed or failed, the run itself only fails when it can't run.

    python -m tools.qa_web            # both checks, every page
    python -m tools.qa_web notes.html # just these pages
"""

from __future__ import annotations

import json
import re
import sys
import threading
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WEB = ROOT / "web"
RESULTS = ROOT / "docs" / "qa" / "web_results.json"
SETTLE_MS = 2500
BROKEN = re.compile(r"\bundefined\b|\bNaN\b|\[object Object\]|(?<![\w-])null(?![\w-])")
AXE_TAGS = ["wcag2a", "wcag2aa", "wcag21a", "wcag21aa"]


def pages(names: list[str]) -> list[str]:
    """The pages to open: those named, else every web/*.html that isn't only a redirect."""
    from tools.page_check import pages as all_pages

    found = all_pages(names)
    keep = []
    for name in found:
        text = (WEB / name).read_text(encoding="utf-8", errors="replace")
        if 'http-equiv="refresh"' in text.lower() or re.search(r"<script src=\"[\w-]*redirect\.js\"", text):
            continue
        keep.append(name)
    return keep


def _axe_source() -> str:
    """axe-core's script, from the axe-playwright-python package."""
    import axe_playwright_python

    return (Path(axe_playwright_python.__file__).parent / "axe.min.js").read_text(encoding="utf-8")


def _serve():
    """web/ on a free local port, as tools/page_check.py serves it, on its own thread."""
    import functools
    import http.server

    from tools.page_check import _Pages

    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(_Pages, directory=str(WEB)))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server


def run(names: list[str]) -> list[dict]:
    """Both checks over the pages; one result dict per check, with every page's findings."""
    from playwright.sync_api import sync_playwright

    axe = _axe_source()
    names = pages(names)
    server = _serve()
    base = f"http://127.0.0.1:{server.server_port}"
    states, audits = {}, {}
    try:
        with sync_playwright() as pw:
            browser = pw.chromium.launch(channel="msedge", headless=True)
            for name in names:
                page = browser.new_page()
                thrown = []
                page.on("pageerror", lambda error, thrown=thrown: thrown.append(str(error)[:200]))
                try:
                    page.goto(f"{base}/{name}", wait_until="load", timeout=20000)
                    page.wait_for_timeout(SETTLE_MS)
                    text = page.evaluate("document.body ? document.body.innerText : ''") or ""
                    broken = sorted(set(BROKEN.findall(text)))
                    states[name] = {"words": len(text.split()), "broken": broken, "thrown": thrown[:3]}
                except Exception as exc:  # noqa: BLE001 - a page that can't open is its own finding
                    states[name] = {"words": 0, "broken": [], "thrown": [f"didn't open: {exc}"[:200]]}
                page.close()

                page = browser.new_page()
                try:
                    page.goto(f"{base}/{name}?demo", wait_until="load", timeout=20000)
                    page.wait_for_timeout(SETTLE_MS)
                    page.add_script_tag(content=axe)
                    found = page.evaluate(
                        "tags => axe.run(document, {runOnly: {type: 'tag', values: tags}, resultTypes: ['violations']})"
                        ".then(r => r.violations.map(v => ({rule: v.id, impact: v.impact, count: v.nodes.length,"
                        " help: v.help, example: (v.nodes[0] || {}).target,"
                        " data: v.nodes.slice(0, 3).map(n => ((n.any || [])[0] || {}).data || null)})))", AXE_TAGS)
                    audits[name] = found
                except Exception as exc:  # noqa: BLE001
                    audits[name] = [{"rule": "audit-could-not-run", "impact": "critical", "count": 1,
                                     "help": str(exc)[:200]}]
                page.close()
            browser.close()
    finally:
        server.shutdown()

    bad_states = {n: s for n, s in states.items() if s["words"] < 3 or s["broken"] or s["thrown"]}
    rules: dict = {}
    for name, found in audits.items():
        for v in found:
            r = rules.setdefault(v["rule"], {"impact": v["impact"], "pages": 0, "elements": 0, "help": v["help"]})
            r["pages"] += 1
            r["elements"] += v["count"]
    with_violations = [n for n, found in audits.items() if found]
    by_impact: dict = {}
    for r in rules.values():
        by_impact[r["impact"]] = by_impact.get(r["impact"], 0) + r["pages"]
    return [
        {"id": "C12-T02", "status": "passed" if names and not bad_states else "failed",
         "seen": f"{len(names)} pages opened with no engine behind them: {len(bad_states)} showed no words, a broken "
                 f"value or an error", "pages": len(names), "problems": bad_states},
        {"id": "C12-T03", "status": "passed" if names and not with_violations else "failed",
         "seen": f"{len(names)} pages audited (axe-core, WCAG 2.1 A and AA): {len(with_violations)} with violations, "
                 f"{len(rules)} rules broken; page-rule pairs by impact {by_impact}",
         "pages": len(names), "rules": rules, "by_page": {n: f for n, f in audits.items() if f}},
    ]


def main(argv: list[str]) -> int:
    """Runs both checks, prints one line each and writes docs/qa/web_results.json."""
    sys.path.insert(0, str(ROOT))
    results = run(argv)
    for r in results:
        print(f"{r['id']}  {r['status']}  {r['seen']}")
    RESULTS.parent.mkdir(parents=True, exist_ok=True)
    RESULTS.write_text(json.dumps(results, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
