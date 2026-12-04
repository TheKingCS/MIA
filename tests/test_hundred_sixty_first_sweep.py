"""
tests.test_hundred_sixty_first_sweep
======================================

A whole-turn sweep (2026-12-04): "how much rain did we get this month?" and "what's due on the truck?" went to the
model. Now the rain is his gauge's log for the period asked (core/weather_watch.rain_said: today, yesterday, the last
seven days, this month, this year; never the forecast), and one thing's upkeep is its own tasks, dated, overdue first,
a meter task with no reading said with when it was last done (core/maintenance_said.due_for; only for one thing of
his the words name, so "what's due on the moon?" stays the model's).
"""

from __future__ import annotations

from datetime import date
from types import SimpleNamespace as E

from core import maintenance_said, weather_watch
from core.maintenance_manager import MaintenanceManager

TODAY = date(2026, 12, 4)


def test_the_rain_his_gauge_logged_by_the_period_asked():
    """This month, the last seven days, this year and yesterday each add up their own days; nothing logged says how
    to log it; "how much rain do we need?" isn't this."""
    rows = [E(timestamp="2026-12-01T08:00", value=0.5), E(timestamp="2026-12-03T08:00", value=1.25),
            E(timestamp="2026-11-20T08:00", value=0.4)]
    context = E(data_logger=E(readings_for=lambda series: rows))
    month = weather_watch.rain_said(context, "how much rain did we get this month?", TODAY)
    assert month.startswith("1.75 inches of rain logged this month, over 2 days") and "December 3" in month
    assert weather_watch.rain_said(context, "how much rain did we get?", TODAY).startswith(
        "1.75 inches of rain logged in the last seven days")
    assert weather_watch.rain_said(context, "how much rain have we had this year?", TODAY).startswith("2.15 inches")
    assert weather_watch.rain_said(context, "how much rain fell yesterday", TODAY) == \
        "1.25 inches of rain logged yesterday."
    assert weather_watch.rain_said(context, "how much rain do we need?", TODAY) is None
    empty = E(data_logger=E(readings_for=lambda series: []))
    assert weather_watch.rain_said(empty, "how much rain did we get today?", TODAY).startswith("No rain logged today.")


def test_one_thing_s_upkeep(tmp_path):
    """The truck's tasks, overdue first, a meter task with no reading by when it was last done, one never done said
    so; a thing he hasn't got, or words that aren't this, are the model's."""
    maint = MaintenanceManager(E(), data_dir=tmp_path)
    truck = maint.add_asset("Truck", "Vehicle")
    maint.add_asset("Mower", "Equipment")
    maint.add_task(truck.asset_id, "Rotate tires", interval_days=180, last_completed="2026-05-01")
    maint.add_task(truck.asset_id, "Renew tags", interval_days=365, last_completed="2026-01-01")
    maint.add_task(truck.asset_id, "Oil change", trigger_type="meter", meter_unit="miles", meter_interval=5000,
                   last_completed="2026-11-20")
    maint.add_task(truck.asset_id, "Brake fluid", interval_days=730)
    context = E(maintenance=maint)
    said = maintenance_said.due_for(context, "what's due on the truck?", TODAY)
    assert said.startswith("Truck: rotate tires ") and "overdue" in said.split(";")[0]
    assert said.index("renew tags due in 28 days") < said.index("oil change last done Nov 20, 2026")
    assert "(next by its miles: log a reading)" in said and said.endswith("not dated: brake fluid.")
    assert maintenance_said.due_for(context, "what does the truck need?", TODAY) == said
    assert maintenance_said.due_for(context, "what's due on the moon?", TODAY) is None
    assert maintenance_said.due_for(context, "what's the truck worth?", TODAY) is None
