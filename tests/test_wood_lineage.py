"""Wood lineage (core/wood_lineage.py): a tree logged in his words, builds linked to it ("one walnut, twelve pieces"),
its story card, and a certificate of authenticity with a serial number that's never reused, as text, HTML and PNG."""

from pathlib import Path

from core import wood_lineage as wl
from tests.maker_world import do, maker  # noqa: F401  (the fixture)


def test_the_serial_and_the_story_are_plain_logic():
    assert wl.serial_for("H.O.W.", 2026, "Black walnut", 7) == "HOW-2026-BLA-007"
    assert wl.serial_for("", 2027, "Ash", 12) == "2027-ASH-012"
    tree = {"species": "Walnut", "where": "by the creek behind the barn", "cut_on": "2026-03-14", "note": ""}
    assert wl.story_text(tree, 12, "bowl") == ("This bowl was made from walnut that grew by the creek behind the barn, "
                                               "cut in March 2026. One walnut, 12 pieces so far.")


def test_a_tree_its_pieces_and_a_certificate(maker):  # noqa: F811
    from core.job_manager import ProductionEntry

    w = maker
    do(w, "wood.log", species="Walnut", where="by the creek behind the barn", cut_on="2026-03-14")
    bowls = w.products.add_product("Walnut bowl")
    job = w.jobs.add_job("Walnut bowls", status="Complete")
    w.jobs.update_job(job.job_id, finished_at="2026-11-20",
                      products_produced=[ProductionEntry(product_id=bowls.product_id, quantity_produced=11)])
    p = do(w, "wood.link", tree="walnut", job_id=job.job_id)
    assert p.status == "executed" and "11 pieces" in p.result
    do(w, "wood.link", tree="walnut", product_id=bowls.product_id)
    assert wl.pieces_from(w, wl.book(w).items("trees")[0]["id"])[0] == 12
    assert "One walnut, 12 pieces so far." in wl.say(w, "what's come from the walnut?")
    do(w, "brand.set", name="Hollow Oak Works", mark="HOW")
    cert = do(w, "certificate.make", tree="walnut", job_id=job.job_id, piece="Walnut burl bowl")
    assert cert.status == "executed" and "HOW-2026-WAL-001" in cert.result
    c = wl.book(w).items("certificates")[0]
    assert "Source: by the creek behind the barn" in c["text"] and "made by hand by Hollow Oak Works" in c["text"]
    assert "Made: 2026-11-20" in c["text"]
    assert Path(c["html"]).read_text(encoding="utf-8").startswith("<!DOCTYPE html>")
    assert Path(c["png"]).stat().st_size > 1000
    w.actions.undo(w, cert.proposal_id)
    assert wl.book(w).items("certificates") == []
    again = do(w, "certificate.make", tree="walnut", piece="Walnut burl bowl", made_on="2026-11-21")
    assert "HOW-2026-WAL-001" in again.result  # the undone one gave its number back
