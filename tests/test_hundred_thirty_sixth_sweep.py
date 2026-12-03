"""
tests.test_hundred_thirty_sixth_sweep
=======================================

"When do I need to order propane?" went to the model (a whole-turn sweep, 2026-12-03). Now core/winter_house
.propane_order works his tank's readings out to the day it reaches 20% (the usual time to order), or says to order
now; with no readings it stays the model's, never "how many gallons?".
"""

from __future__ import annotations

from datetime import datetime
from types import SimpleNamespace as E

from core import assistant_turn, winter_house


def _tank(*readings):
    """His propane tank with these (when, percent) readings."""
    source = E(source_id="p", name="Propane tank", source_type="Propane")
    found = [E(timestamp=at, value=v, unit="%") for at, v in readings]
    return E(energy=E(all_energy_sources=lambda: [source], energy_source_meter_names=lambda sid: ["Level"],
                      energy_source_readings=lambda sid, meter: found))


def test_the_day_to_order():
    """From its fall a day to 20%; at or under 20%, now; one reading, the level to order at."""
    now = datetime(2026, 12, 3)
    said = winter_house.propane_order(_tank(("2026-11-20T09:00:00", 60), ("2026-12-01T09:00:00", 45)), "", now)
    assert said == ("Your propane read 45% on Dec 1, dropping about 1.4% a day: it reaches 20%, the usual time to order, "
                    "about Dec 19 (16 days). Cold snaps burn it faster.")
    assert winter_house.propane_order(_tank(("2026-12-01T09:00:00", 18)), "", now).endswith("order now (suppliers "
                                                                                            "usually want the call at "
                                                                                            "about 20%, a week or two "
                                                                                            "ahead).")
    assert "Order when it reaches about 20%" in winter_house.propane_order(_tank(("2026-12-01T09:00:00", 50)), "", now)


def test_no_readings_is_the_models():
    """No tank logged: no answer here, and the route steps aside."""
    empty = E(energy=E(all_energy_sources=lambda: [], energy_source_meter_names=lambda s: [],
                       energy_source_readings=lambda a, b: []))
    assert winter_house.propane_order(empty) is None
    assert assistant_turn._own_tool_for(empty, "when do I need to order propane?") is None
