"""
core.wood_lineage
===================

Wood lineage, story cards and certificates (docs/future/MAKER_BUSINESS_OS_PLAN.md sections 5 and 6, "Wood lineage",
"Story cards and certificates for one-of-a-kind pieces"): a tree or log logged when it's cut; every piece made from it
remembers it ("one walnut, twelve pieces").

**What it does.**
- `wood.log`: a tree or log: its species, where it grew in his own words, the day it was cut, a photo, a note.
- `wood.link`: a build (core/job_manager.py) or a product made from it. "Pieces from it" counts what the linked builds
  produced (their products made, else one a build) and each linked product as one.
- `story_card(context, tree_id, piece)`: the card's text: the wood, where it grew (his words), when it was cut, how
  many pieces it has become, and the piece.
- `certificate.make`: a certificate of authenticity for a one-of-a-kind piece: a serial number, the piece, the wood,
  its source, the day it was made, his maker's mark (core/brand_kit.py's mark and name; unset ones are left off),
  written as text, a printable HTML page and a PNG (Pillow) in the household's `certificates/` folder.

**Serial numbers** (`serial_for`): [MARK-]YEAR-WOO-NNN: his mark's letters when he set one, the year made, the
species' first three letters, and the count of certificates that year (kept in the store, so a number is never
given twice; undoing a certificate takes it back as if it was never made, and its number with it).

**How.** The household's `wood_lineage.json` (core/maker_store.py, undoable): `trees`, `links`, `certificates`, and
the yearly counts in its settings. Nothing about a tree is guessed: only what he said. `say(context, words)` answers
"what's come from the walnut?"; `newsletter_stories` feeds core/maker_marketing.py's newsletter.
"""

from __future__ import annotations

import html
import re
from datetime import date
from pathlib import Path
from typing import Optional

from core.atomic_write import atomic_write_text
from core.logger import get_logger
from core.maker_store import MakerStore, day, plural, store_for

log = get_logger(__name__)

CERT_DIR = "certificates"


class LineageBook(MakerStore):
    """The household's wood (`wood_lineage.json`): `trees` {id, species, where, cut_on, photo, note}, `links`
    {id, tree_id, job_id, product_id}, `certificates` {id, serial, tree_id, piece, made_on, job_id, text, html, png},
    and `settings.serials` (year → how many certificates)."""

    FILE = "wood_lineage.json"
    ATTR = "wood_lineage"
    LISTS = ("trees", "links", "certificates")


def book(context) -> LineageBook:
    """The household's LineageBook, kept on the context."""
    return store_for(context, LineageBook)


def log_tree(context, species: str, where: str = "", cut_on: str = "", photo: str = "", note: str = "") -> dict:
    """A tree or log logged: species, where it grew (his words), the day cut (today when blank), a photo, a note."""
    species = str(species or "").strip()
    if not species:
        raise ValueError("What wood is it?")
    return book(context).add("trees", {"species": species, "where": str(where or "").strip(),
                                       "cut_on": (day(cut_on) or date.today()).isoformat(),
                                       "photo": str(photo or "").strip(), "note": str(note or "").strip()})


def tree_named(context, tree_id: str = "", words: str = "") -> dict:
    """A tree by id, else the one whose species (or where) his words name; ValueError when none or several."""
    store = book(context)
    if tree_id:
        found = store.get("trees", tree_id)
        if found is None:
            raise ValueError("That tree isn't logged anymore.")
        return found
    said = str(words or "").lower()
    trees = store.items("trees")
    hits = [t for t in trees if t["species"].lower() in said or (t["where"] and t["where"].lower() in said)]
    if len(hits) == 1:
        return hits[0]
    if not hits and len(trees) == 1 and not said:
        return trees[0]
    raise ValueError("Which tree? " + ", ".join(f"{t['species']} ({t['cut_on']})" for t in (hits or trees)[:6])
                     if trees else "No trees are logged yet.")


def link(context, tree_id: str = "", job_id: str = "", product_id: str = "", tree: str = "") -> dict:
    """A build or product linked to the tree it came from (once)."""
    t = tree_named(context, tree_id, tree)
    if not job_id and not product_id:
        raise ValueError("Which build or product came from it?")
    jobs, products = getattr(context, "jobs", None), getattr(context, "products", None)
    if job_id and (jobs is None or jobs.get_job(job_id) is None):
        raise ValueError("That build isn't there anymore.")
    if product_id and (products is None or products.get_product(product_id) is None):
        raise ValueError("That product isn't there anymore.")
    store = book(context)
    same = next((x for x in store.items("links") if x["tree_id"] == t["id"] and x["job_id"] == (job_id or "")
                 and x["product_id"] == (product_id or "")), None)
    return same or store.add("links", {"tree_id": t["id"], "job_id": job_id or "", "product_id": product_id or ""})


def pieces_from(context, tree_id: str) -> tuple:
    """(how many pieces, their names) from a tree: each linked build's products made (else one), each product one."""
    jobs, products = getattr(context, "jobs", None), getattr(context, "products", None)
    count, names = 0.0, []
    for x in book(context).items("links"):
        if x["tree_id"] != tree_id:
            continue
        job = jobs.get_job(x["job_id"]) if jobs is not None and x["job_id"] else None
        if job is not None:
            made = sum(float(p.quantity_produced or 0) for p in job.products_produced or [])
            count += made or 1
            names.append(job.name)
        product = products.get_product(x["product_id"]) if products is not None and x["product_id"] else None
        if product is not None:
            count += 1
            names.append(product.name)
    return count, names


def story_text(tree: dict, pieces: float, piece: str = "") -> str:
    """Pure logic. A story card's words from the tree's record (his words) and the count."""
    cut = day(tree.get("cut_on"))
    parts = [f"This {piece + ' ' if piece else ''}was made from {tree['species'].lower()}"
             + (f" that grew {tree['where']}" if tree.get("where") else "")
             + (f", cut in {cut.strftime('%B %Y')}" if cut else "") + "."]
    if pieces > 1:
        parts.append(f"One {tree['species'].lower()}, {pieces:g} pieces so far.")
    if tree.get("note"):
        parts.append(tree["note"].rstrip(".") + ".")
    return " ".join(parts)


def story_card(context, tree_id: str = "", piece: str = "", tree: str = "") -> str:
    """The story card's text for a piece from a tree."""
    t = tree_named(context, tree_id, tree)
    count, _names = pieces_from(context, t["id"])
    return story_text(t, count, piece)


def newsletter_stories(context, limit: int = 2) -> list:
    """Story cards for the trees that have become pieces, the newest tree first."""
    out = []
    for t in sorted(book(context).items("trees"), key=lambda t: t["cut_on"], reverse=True):
        count, _names = pieces_from(context, t["id"])
        if count:
            out.append(story_text(t, count))
        if len(out) >= limit:
            break
    return out


# ---------------------------------------------------------------- certificates


def serial_for(mark: str, year: int, species: str, n: int) -> str:
    """Pure logic. [MARK-]YEAR-WOO-NNN: the mark's letters (up to 4), the year, the species' first three letters, the
    count."""
    letters = re.sub(r"[^A-Za-z0-9]", "", str(mark or "")).upper()[:4]
    wood = (re.sub(r"[^A-Za-z]", "", species).upper() + "XXX")[:3]
    return (f"{letters}-" if letters else "") + f"{year}-{wood}-{n:03d}"


def certificate_text(serial: str, piece: str, tree: dict, made_on: str, maker: str = "", mark: str = "") -> str:
    """Pure logic. The certificate's words."""
    lines = ["CERTIFICATE OF AUTHENTICITY", "", f"Serial number: {serial}", f"Piece: {piece}",
             f"Wood: {tree['species']}"]
    if tree.get("where"):
        lines.append(f"Source: {tree['where']}")
    lines.append(f"Cut: {tree['cut_on']}")
    lines.append(f"Made: {made_on}")
    lines.append("")
    lines.append("This is a one-of-a-kind piece, made by hand" + (f" by {maker}" if maker else "") + ".")
    if mark:
        lines.append(f"Maker's mark: {mark}")
    return "\n".join(lines)


def certificate_html(text: str, photo: str = "") -> str:
    """Pure logic. A printable page for the certificate's text (one page, a border, the tree's photo when there is
    one)."""
    rows = text.split("\n")
    body = f"<h1>{html.escape(rows[0])}</h1>" + "".join(f"<p>{html.escape(r)}</p>" if r else "<br>" for r in rows[1:])
    picture = f'<img src="{html.escape(Path(photo).as_uri())}" alt="">' if photo and Path(photo).is_absolute() else ""
    return ("<!DOCTYPE html><html><head><meta charset=\"utf-8\"><title>" + html.escape(rows[0]) + "</title><style>"
            "@page{size:letter landscape;margin:0.5in}body{font-family:Georgia,serif;margin:0}"
            ".c{border:6px double #333;padding:40px 60px;text-align:center}h1{letter-spacing:3px;font-size:28px}"
            "p{font-size:18px;margin:6px 0}img{max-height:180px;margin-top:12px}</style></head><body><div class=\"c\">"
            + body + picture + "</div></body></html>")


def certificate_png(text: str, path: Path) -> bool:
    """Draws the certificate's text as a PNG with Pillow (a white page, a double border). False when Pillow can't."""
    try:
        from PIL import Image, ImageDraw, ImageFont
    except ImportError:
        return False
    width, height = 1650, 1275  # letter landscape at 150 dpi
    image = Image.new("RGB", (width, height), "white")
    draw = ImageDraw.Draw(image)
    for inset, thick in ((40, 6), (60, 2)):
        draw.rectangle((inset, inset, width - inset, height - inset), outline="black", width=thick)
    rows = text.split("\n")

    def font(size: int):
        """Pillow's own scalable font at a size, else its small default."""
        try:
            return ImageFont.load_default(size=size)
        except TypeError:
            return ImageFont.load_default()

    y = 160
    for i, row in enumerate(rows):
        f = font(56 if i == 0 else 34)
        box = draw.textbbox((0, 0), row, font=f)
        draw.text(((width - (box[2] - box[0])) / 2, y), row, fill="black", font=f)
        y += (90 if i == 0 else 52) if row else 30
    path.parent.mkdir(parents=True, exist_ok=True)
    image.save(path, "PNG")
    return True


def make_certificate(context, piece: str, tree_id: str = "", made_on: str = "", job_id: str = "",
                     tree: str = "") -> dict:
    """A certificate for a one-of-a-kind piece: its serial, text, and the HTML and PNG files in the household's
    certificates folder. The record."""
    piece = str(piece or "").strip()
    jobs = getattr(context, "jobs", None)
    job = jobs.get_job(job_id) if jobs is not None and job_id else None
    if not piece and job is not None:
        piece = job.name
    if not piece:
        raise ValueError("Which piece is the certificate for?")
    t = tree_named(context, tree_id, tree)
    when = day(made_on) or (day(job.finished_at) if job is not None else None) or date.today()
    from core.brand_kit import kit

    k = kit(context)
    store = book(context)
    serials = dict(store.settings.get("serials") or {})
    n = int(serials.get(str(when.year), 0)) + 1
    serial = serial_for(k.get("mark", ""), when.year, t["species"], n)
    text = certificate_text(serial, piece, t, when.isoformat(), k.get("name", ""), k.get("mark", ""))
    folder = store.data_dir / CERT_DIR
    folder.mkdir(parents=True, exist_ok=True)
    page = folder / f"{serial}.html"
    atomic_write_text(page, certificate_html(text, t.get("photo", "")), encoding="utf-8")
    png = folder / f"{serial}.png"
    drawn = certificate_png(text, png)
    serials[str(when.year)] = n
    store.settings["serials"] = serials
    if job is not None:
        link(context, t["id"], job_id=job.job_id)
    return store.add("certificates", {"serial": serial, "tree_id": t["id"], "piece": piece,
                                      "made_on": when.isoformat(), "job_id": job_id or "", "text": text,
                                      "html": str(page), "png": str(png) if drawn else ""})


def say(context, words: str = "") -> str:
    """What's come from the tree his words name (or every tree): the pieces and its story card."""
    trees = book(context).items("trees")
    if not trees:
        return ("No trees or logs logged yet. Say \"log a walnut from the creek bank, cut in March\" and every piece "
                "made from it will remember it.")
    said = str(words or "").lower()
    chosen = [t for t in trees if t["species"].lower() in said] or trees
    parts = []
    for t in chosen[:5]:
        count, names = pieces_from(context, t["id"])
        parts.append(f"{t['species']} (cut {t['cut_on']}): {plural(count, 'piece')}"
                     + (" - " + ", ".join(names[:6]) if names else ""))
    if len(chosen) == 1:
        parts.append("Story card: " + story_card(context, chosen[0]["id"]))
    return ". ".join(parts) + "."
