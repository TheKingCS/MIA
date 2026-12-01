"""
tests.test_jarvis_round20
===========================

Jarvis brainstorm round 20 (docs/future/JARVIS_BRAINSTORM.md): a need said in his words becomes the part that answers
it at the size he said (core/print_catalog.suggest), and a filament spool running low is said once a week through the
communication gate with what to buy (core/filament.offer).
"""

from __future__ import annotations

from datetime import datetime, timedelta
from types import SimpleNamespace

import pytest

from core import filament, print_catalog, slicing
from tests.engine_world import build_world


def test_a_need_in_his_words_is_the_part_that_answers_it_at_his_size():
    found = print_catalog.suggest("the hose keeps falling off the post")
    assert found["item"].id == "pipe-clip" and found["sizes"] == {"pipe": 22.0}  # a 5/8 inch garden hose
    assert print_catalog.suggest("3/4 inch PVC keeps sagging in the greenhouse")["sizes"] == {"pipe": 26.7}
    assert print_catalog.suggest("the greenhouse plastic blows loose on the 3/4 inch EMT hoops")["item"].id == "film-clip"
    assert print_catalog.suggest("my seedlings get mixed up")["item"].id == "seed-pot"
    assert print_catalog.suggest("I need to hang my rake on the wall")["item"].id == "hook"
    assert print_catalog.suggest("the weather today") is None


def test_by_voice_a_need_is_made_into_its_part(tmp_path, monkeypatch):
    from core.assistant_printer_actions import _print_catalog

    monkeypatch.setattr(slicing, "slice_files", lambda paths, name, run=None: "Sliced (stand-in).")
    said = _print_catalog(SimpleNamespace(home_dir=tmp_path), {"item": "the hose keeps falling off the post"})
    assert said.startswith("A pipe wall clip would do it:") and "Made pipe-wall-clip.stl" in said
    assert "22 mm pipe" in said


def test_a_low_spool_is_said_once_a_week_through_the_gate(tmp_path, monkeypatch):
    from core.material_manager import MaterialManager

    world = build_world(tmp_path, monkeypatch)
    world.materials = MaterialManager(world, data_dir=world.home_dir)
    now = datetime(2026, 11, 30, 9)
    assert filament.offer(world, now) == []
    world.materials.add_material("PLA white", unit="g", quantity_on_hand=150, reorder_threshold=250)
    [offer] = filament.offer(world, now)
    assert offer.topic == "filament_reorder" and offer.message.startswith("Filament running low: PLA white (150 g)")
    assert filament.offer(world, now + timedelta(days=1))[0].key() == offer.key()  # the same week: the same message
    assert filament.offer(world, now + timedelta(days=8))[0].key() != offer.key()
