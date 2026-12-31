"""
tools.qa_live.make_pack
=======================

Builds the made-up library pack of the source-checking test (C06-T02; QA only): tools/qa_live/fixtures/source_pack.json
written out as a Kiwix ZIM file (fixtures/juniper_hollow_handbook.zim) with a full-text index, the format MIA's offline
library reads (core/reference_library_manager.py).

What it does: each article becomes one HTML page (its title as the heading, its paragraphs), with the pack's
metadata (name, title, description, date). The .zim is committed beside its source, so a run on any computer installs
the same bytes and needs no ZIM writer; this script only rebuilds it after the source changes (a new test version).

How: ``python -m tools.qa_live.make_pack`` with libzim installed (its writer, ``libzim.writer.Creator``).
"""
import html
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent / "fixtures"
SOURCE = HERE / "source_pack.json"
PACK = HERE / "juniper_hollow_handbook.zim"


def page(article):
    """One article as a small HTML page: its title as the heading, then its paragraphs."""
    title = html.escape(article["title"])
    body = "".join(f"<p>{html.escape(p)}</p>" for p in article["paragraphs"])
    return f"<html><head><title>{title}</title></head><body><h1>{title}</h1>{body}</body></html>"


def build(source=SOURCE, target=PACK):
    """Writes the pack from its source; returns the target path."""
    from libzim.writer import Creator, Hint, Item, StringProvider

    class Article(Item):
        """One article of the pack, as libzim's writer wants it."""

        def __init__(self, article):
            """Keeps the article."""
            super().__init__()
            self.article = article

        def get_path(self):
            """The article's path in the pack."""
            return self.article["path"]

        def get_title(self):
            """The article's title."""
            return self.article["title"]

        def get_mimetype(self):
            """Every article is an HTML page."""
            return "text/html"

        def get_contentprovider(self):
            """The page's bytes."""
            return StringProvider(page(self.article))

        def get_hints(self):
            """Each article is a front article (listed and searched)."""
            return {Hint.FRONT_ARTICLE: True}

    spec = json.loads(Path(source).read_text(encoding="utf-8"))
    target = Path(target)
    target.unlink(missing_ok=True)
    with Creator(str(target)).config_indexing(True, "eng") as creator:
        creator.set_mainpath(spec["articles"][0]["path"])
        for key, value in (("Name", spec["name"]), ("Title", spec["title"]), ("Description", spec["description"]),
                           ("Date", spec["date"]), ("Language", "eng"), ("Creator", "MIA QA"),
                           ("Publisher", "MIA QA")):
            creator.add_metadata(key, value)
        for article in spec["articles"]:
            creator.add_item(Article(article))
    return target


if __name__ == "__main__":
    print(build(*sys.argv[1:3]))
