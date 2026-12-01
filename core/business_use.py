"""
core.business_use
====================

Finance #3 (2026-09-28): the business-use share of personal equipment,
starting with the owner's mower ("help me with write offs for my real
estate businesses with things like the mower if I do a certain amount
of contracted lawn care with it").

**Records and arithmetic, not tax advice.** A tool used partly for
business has a business-use percentage, and that share of its costs is
a business cost. What this module does is keep the record that backs
the percentage up (dated business jobs, and who they were for) and do
the arithmetic from MIA's own data. How to depreciate the purchase
(Section 179, bonus, regular depreciation) and which schedule each
share goes on are decisions for the owner or a tax preparer. The
worksheet says so and shows its work.

**How the percentage is measured.** The owner logs business use as it
happens ("mowed the Maple duplex, 2 hours"). Total use for the year
comes from the tool's hour meter (core/homestead_costs.hour_readings):
the last reading in the year minus the last reading before it (or the
first reading in the year, if there's nothing earlier). Personal use is
everything that isn't logged as business. Without meter readings, total
use is what was logged, business and personal, and the worksheet flags
that as a weaker record.

Costs come from Finance #2's expense tags (`ExpenseEntry.asset_id`):
this year's running costs (fuel, repairs, maintenance) and the purchase
price as the cost basis.

**Vehicles, in miles** (2026-09-28): a job logged in miles makes the
worksheet count miles instead of hours, with total use from the
odometer readings. It also shows the **standard mileage** figure
(business miles × the IRS rate for that year) next to the actual-cost
share, because vehicle owners choose between the two. MIA doesn't know
future IRS rates: the owner enters each year's rate once
(`business_use.mileage_rates`, from irs.gov), and until then the
worksheet says it's missing instead of guessing. `say_business_miles` answers "how many miles did I drive for the
business?" from the log, this year.
"""

from __future__ import annotations

from core.data_root import DATA_DIR

from core import life_events

import html
import json
import uuid
from collections import defaultdict
from dataclasses import asdict, dataclass, field
from datetime import date, datetime
from pathlib import Path
from typing import Optional

from core.at_rest import open_text
from core.atomic_write import atomic_write_text
from core.data_recovery import notify_data_corruption
from core.homestead_costs import hour_readings
from core.logger import get_logger
from core.region import money

log = get_logger(__name__)

_DATA_DIR = DATA_DIR
_USE_FILE = _DATA_DIR / "business_use.json"

BUSINESS = "business"
PERSONAL = "personal"
HOURS, MILES = "hours", "miles"

DISCLAIMER = (
    "These are records and arithmetic from MIA's own data, not tax advice. How to depreciate the purchase "
    "(for example Section 179, bonus or regular depreciation) and where each amount goes on your return are "
    "decisions for you or your tax preparer."
)


@dataclass
class UseEntry:
    """One logged use of a tool or vehicle: the day, hours (or miles for a vehicle), business or personal, the business
    and rental it was for, who it was for, and a note.
    """
    entry_id: str
    asset_id: str
    date: str  # ISO date
    hours: float  # hours of use; 0 for a job measured in miles
    purpose: str = BUSINESS  # "business" | "personal"
    entity_id: str = ""  # which business (core.budget_manager.BusinessEntity), if any
    property_id: str = ""  # a rental it was for (core.real_estate_manager.Property), if any
    client: str = ""  # who the work was for, free text ("Johnson lawn", "Maple duplex")
    note: str = ""
    created_at: str = ""
    miles: float = 0.0  # vehicles: miles driven for this job (2026-09-28)

    def amount(self, unit: str) -> float:
        """The entry's use in the asset's unit: miles or hours."""
        return self.miles if unit == MILES else self.hours

    @staticmethod
    def from_dict(data: dict) -> "UseEntry":
        """An entry from its saved dict, keeping only the fields an entry knows."""
        fields = UseEntry.__dataclass_fields__
        return UseEntry(**{k: v for k, v in data.items() if k in fields})


class BusinessUseManager:
    """The household's log of business and personal use of equipment (business_use.json, written through
    atomic_write_text): the record that backs up a business-use percentage. Records and arithmetic, not tax advice.
    """
    def __init__(self, context, data_dir: Optional[Path] = None) -> None:
        # Whose data: a household's own folder (core/personal_data.py), or data/ by default.
        """Points at the household's file (data/ by default) and loads it."""
        self.data_dir = Path(data_dir) if data_dir is not None else _DATA_DIR
        self._use_file = self.data_dir / "business_use.json" if data_dir is not None else _USE_FILE
        self.context = context
        self._entries: list[UseEntry] = []
        self._load()

    def _load(self) -> None:
        """Reads the log; an unreadable file is logged, reported and starts empty. Sealed at rest: read through open_text (WP-04)."""
        if not self._use_file.exists():
            return
        try:
            self._entries = [UseEntry.from_dict(d) for d in json.loads(open_text(self._use_file))]
        except (ValueError, OSError, TypeError):
            log.exception("business_use.json unreadable — starting empty.")
            notify_data_corruption(self.context, "business_use.json")
            self._entries = []

    def _save(self) -> None:
        """Writes the log atomically."""
        self.data_dir.mkdir(parents=True, exist_ok=True)
        atomic_write_text(self._use_file, json.dumps([asdict(e) for e in self._entries], indent=2))

    @life_events.on_change("business_use_logged", "business use", "business_use")
    def log_use(
        self, asset_id: str, hours: float = 0.0, purpose: str = BUSINESS, use_date: Optional[str] = None,
        entity_id: str = "", property_id: str = "", client: str = "", note: str = "", miles: float = 0.0,
    ) -> UseEntry:
        """Logs a use (hours or miles must be positive; business or personal; today unless a day is given)."""
        if hours <= 0 and miles <= 0:
            raise ValueError("hours or miles must be positive")
        if purpose not in (BUSINESS, PERSONAL):
            raise ValueError(f"purpose must be '{BUSINESS}' or '{PERSONAL}'")
        entry = UseEntry(
            entry_id=uuid.uuid4().hex[:10], asset_id=asset_id, date=use_date or date.today().isoformat(),
            hours=float(hours or 0), purpose=purpose, entity_id=entity_id, property_id=property_id,
            client=client, note=note, created_at=datetime.now().isoformat(timespec="seconds"), miles=float(miles or 0),
        )
        self._entries.append(entry)
        self._save()
        return entry

    @life_events.on_change("business_use_removed", "business use", "business_use")
    def delete_entry(self, entry_id: str) -> bool:
        """Deletes a log entry; False when it wasn't there."""
        before = len(self._entries)
        self._entries = [e for e in self._entries if e.entry_id != entry_id]
        if len(self._entries) != before:
            self._save()
            return True
        return False

    def entries_for(self, asset_id: str, year: Optional[int] = None) -> list[UseEntry]:
        """One asset's log entries (in one year, if given), by date."""
        return sorted(
            (e for e in self._entries if e.asset_id == asset_id and (year is None or e.date.startswith(f"{year}-"))),
            key=lambda e: e.date,
        )

    def assets_with_business_use(self) -> list[str]:
        """The assets with any business use logged."""
        return sorted({e.asset_id for e in self._entries if e.purpose == BUSINESS})


# ---------------------------------------------------------------------------
# The worksheet
# ---------------------------------------------------------------------------


def meter_hours_in_year(readings: list[tuple[str, float]], year: int) -> Optional[float]:
    """Pure logic. Hours the meter moved during `year`, or None without
    at least one reading in the year plus a starting point."""
    start = f"{year}-01-01"
    end = f"{year + 1}-01-01"
    before = [v for ts, v in readings if ts < start]
    during = [v for ts, v in readings if start <= ts < end]
    if not during:
        return None
    baseline = before[-1] if before else during[0]
    moved = max(during) - baseline
    return round(moved, 2) if moved > 0 else None


def mileage_rate(context, year: int) -> Optional[float]:
    """The owner-entered IRS standard mileage rate for `year` ($/mile), or None."""
    rates = context.config.get("business_use.mileage_rates", {}) or {} if getattr(context, "config", None) else {}
    try:
        return float(rates[str(year)]) if str(year) in rates else None
    except (TypeError, ValueError):
        return None


def set_mileage_rate(context, year: int, rate: float) -> None:
    """Saves the per-mile rate the person entered for a year (business_use.mileage_rates)."""
    rates = dict(context.config.get("business_use.mileage_rates", {}) or {})
    rates[str(year)] = round(float(rate), 4)
    context.config.set("business_use.mileage_rates", rates)
    context.config.save()


def odometer_readings(context, asset) -> list[tuple[str, float]]:
    """Every odometer (miles) reading for the asset, oldest first: its own
    mileage meter plus any mileage-based maintenance task's readings."""
    maintenance = context.maintenance
    readings = []
    for meter in maintenance.asset_meter_names(asset.asset_id):
        if "mile" in meter.lower() or "odometer" in meter.lower():
            readings += maintenance.asset_readings(asset.asset_id, meter)
    for task in maintenance.tasks_for_asset(asset.asset_id):
        if task.trigger_type == "mileage":
            readings += maintenance.readings_for_task(task.task_id)
    return sorted(((r.timestamp or "", float(r.value)) for r in readings), key=lambda pair: pair[0])


@dataclass
class Worksheet:
    """One asset's business-use worksheet for a year: business and personal use, total use and how it was measured
    (hour meter, odometer, or what was logged), running costs by category, the cost basis and when it was placed in
    service, use by business, the jobs, notes on anything uncertain, and the mileage rate for a vehicle.
    """
    asset_id: str
    asset_name: str
    year: int
    business_hours: float  # business use, in `unit` (hours, or miles for a vehicle)
    personal_logged_hours: float
    total_hours: Optional[float]
    total_method: str  # "hour meter" | "odometer" | "logged use" | ""
    running_costs: float
    running_by_category: dict[str, float] = field(default_factory=dict)
    cost_basis: float = 0.0
    placed_in_service: str = ""
    by_business: list[tuple[str, float]] = field(default_factory=list)  # (label, business use in `unit`)
    jobs: list[UseEntry] = field(default_factory=list)
    notes: list[str] = field(default_factory=list)
    unit: str = HOURS
    mileage_rate: Optional[float] = None  # $/mile, owner-entered, vehicles only

    @property
    def business_pct(self) -> Optional[float]:
        """The business-use percentage (business over total, capped at 100), or None without a total."""
        if not self.total_hours:
            return None
        return round(min(100.0, 100 * self.business_hours / self.total_hours), 1)

    @property
    def business_running_costs(self) -> Optional[float]:
        """The business share of the running costs, or None without a percentage."""
        pct = self.business_pct
        return round(self.running_costs * pct / 100, 2) if pct is not None else None

    @property
    def business_basis(self) -> Optional[float]:
        """The business share of the cost basis, or None without a percentage or a basis."""
        pct = self.business_pct
        return round(self.cost_basis * pct / 100, 2) if pct is not None and self.cost_basis else None

    @property
    def standard_mileage(self) -> Optional[float]:
        """Business miles × the year's IRS rate, when both are known."""
        if self.unit != MILES or self.mileage_rate is None or not self.business_hours:
            return None
        return round(self.business_hours * self.mileage_rate, 2)

    def business_costs_by_business(self) -> list[tuple[str, float, float]]:
        """(label, business use, share of business running costs)."""
        total_business = self.business_running_costs
        if total_business is None or not self.business_hours:
            return []
        return [(label, hours, round(total_business * hours / self.business_hours, 2)) for label, hours in self.by_business]


def build_worksheet(context, asset, year: int) -> Worksheet:
    """One asset's business-use worksheet for a year, from MIA's own records: miles if any job logged miles, else
    hours; total use from the hour meter or odometer's movement in the year (or what was logged, with a note saying
    so; if more was logged than the meter moved, the logged total is used and flagged); the year's running costs
    tagged to the asset by category; the cost basis (its purchase price, or purchase expenses if more); use by
    business; and notes for what's missing (no business use, no purchase price).
    """
    entries = context.business_use.entries_for(asset.asset_id, year)
    unit = MILES if any(e.miles > 0 for e in entries) else HOURS
    word = "miles" if unit == MILES else "hours"
    business = [e for e in entries if e.purpose == BUSINESS and e.amount(unit) > 0]
    business_hours = round(sum(e.amount(unit) for e in business), 2)
    personal_hours = round(sum(e.amount(unit) for e in entries if e.purpose == PERSONAL), 2)

    meter = None
    try:
        readings = odometer_readings(context, asset) if unit == MILES else hour_readings(context, asset)
        meter = meter_hours_in_year(readings, year)
    except AttributeError:
        pass  # no data logger wired
    meter_name = "odometer" if unit == MILES else "hour meter"
    notes: list[str] = []
    if meter is not None:
        total, method = max(meter, business_hours + personal_hours), meter_name
        if business_hours + personal_hours > meter:
            notes.append(
                f"You logged {business_hours + personal_hours:g} {word} but the {meter_name} moved only {meter:g} this year; "
                f"the logged total is used. Check the {meter_name} readings."
            )
    elif business_hours + personal_hours > 0:
        total, method = business_hours + personal_hours, "logged use"
        notes.append(
            f"There are no {meter_name.replace(' ', '-')} readings for this year, so total use is only what you logged. Logging a "
            "reading at the start and end of the year makes the percentage much easier to back up."
        )
    else:
        total, method = None, ""

    expenses = [
        e for e in context.budget.all_expenses()
        if e.asset_id == asset.asset_id and not e.asset_purchase and e.date.startswith(f"{year}-")
    ]
    by_category: dict[str, float] = defaultdict(float)
    for e in expenses:
        by_category[e.category] += e.amount
    purchases = sum(e.amount for e in context.budget.all_expenses() if e.asset_id == asset.asset_id and e.asset_purchase)
    basis = max(asset.purchase_price, purchases)

    labels: dict[str, float] = defaultdict(float)
    for e in business:
        labels[_business_label(context, e)] += e.amount(unit)

    sheet = Worksheet(
        asset_id=asset.asset_id, asset_name=asset.name, year=year,
        business_hours=business_hours, personal_logged_hours=personal_hours,
        total_hours=total, total_method=method,
        running_costs=round(sum(e.amount for e in expenses), 2),
        running_by_category={k: round(v, 2) for k, v in sorted(by_category.items(), key=lambda kv: -kv[1])},
        cost_basis=round(basis, 2), placed_in_service=asset.purchase_date,
        by_business=sorted(labels.items(), key=lambda kv: -kv[1]),
        jobs=business, notes=notes, unit=unit,
        mileage_rate=mileage_rate(context, year) if unit == MILES else None,
    )
    if not business:
        sheet.notes.append("No business use is logged for this year yet.")
    if not basis:
        sheet.notes.append("No purchase price is recorded, so there's no cost basis to split. Add it in Maintenance.")
    pct = sheet.business_pct
    if pct is not None:
        side = "more" if pct > 50 else "not more"
        sheet.notes.append(
            f"Business use is {side} than 50%. That threshold matters for some depreciation choices, so mention it "
            "to your tax preparer."
        )
    if unit == MILES:
        if sheet.mileage_rate is None:
            sheet.notes.append(
                f"Enter the IRS standard mileage rate for {year} (from irs.gov) to see the standard-mileage figure; "
                "MIA doesn't guess it."
            )
        sheet.notes.append(
            "Vehicles have two methods: the standard mileage rate (business miles × the rate, in place of the actual "
            "gas, repairs, insurance and depreciation) or the actual-cost share. Rules decide which you may use, "
            "for example choosing standard mileage in the first year the vehicle is used for business. Ask your "
            "tax preparer; parking and tolls for business trips are separate either way."
        )
    return sheet


def _business_label(context, entry: UseEntry) -> str:
    """Which business the work belongs to, for splitting costs."""
    budget = getattr(context, "budget", None)
    if entry.entity_id and budget is not None:
        entity = budget.get_business_entity(entry.entity_id)
        if entity is not None:
            return entity.name
    real_estate = getattr(context, "real_estate", None)
    if entry.property_id and real_estate is not None:
        prop = real_estate.get_property(entry.property_id)
        if prop is not None:
            if prop.entity_id and budget is not None:
                entity = budget.get_business_entity(prop.entity_id)
                if entity is not None:
                    return entity.name
            return f"Rentals ({prop.name})"
    return UNASSIGNED_LABEL


UNASSIGNED_LABEL = "Business (no entity set)"


def describe_worksheet(sheet: Worksheet) -> str:
    """Pure logic: a short spoken summary."""
    if sheet.total_hours is None:
        return f"I don't have any use logged for the {sheet.asset_name} in {sheet.year} yet."
    verb = "was driven" if sheet.unit == MILES else "ran"
    text = (
        f"In {sheet.year} the {sheet.asset_name} {verb} {sheet.total_hours:g} {sheet.unit} ({sheet.total_method}), "
        f"{sheet.business_hours:g} of them for business: {sheet.business_pct:g}% business use."
    )
    if sheet.business_running_costs is not None and sheet.running_costs:
        text += f" Business share of this year's running costs: {money(sheet.business_running_costs, ',.2f')} of {money(sheet.running_costs, ',.2f')}."
    if sheet.business_basis is not None:
        text += f" Business share of its {money(sheet.cost_basis, ',.2f')} cost: {money(sheet.business_basis, ',.2f')}."
    if sheet.standard_mileage is not None:
        text += f" At the standard mileage rate ({money(sheet.mileage_rate, 'g')} a mile) the business miles come to {money(sheet.standard_mileage, ',.2f')}."
    text += f" That's backed by {len(sheet.jobs)} logged business job{'s' if len(sheet.jobs) != 1 else ''}."
    return text


def build_worksheet_html(sheet: Worksheet, generated_at: str) -> str:
    """Pure logic: the printable worksheet."""
    esc = html.escape
    cash = lambda v: f"{money(v, ',.2f')}"  # noqa: E731
    pct = sheet.business_pct
    rows = [
        ("Total use this year", f"{sheet.total_hours:g} {sheet.unit} ({sheet.total_method})" if sheet.total_hours else "Unknown"),
        ("Business use (logged)", f"{sheet.business_hours:g} {sheet.unit}"),
        ("Personal use", f"{(sheet.total_hours or 0) - sheet.business_hours:g} {sheet.unit}" if sheet.total_hours else "Unknown"),
        ("Business-use percentage", f"{pct:g}%" if pct is not None else "Unknown"),
        ("Running costs this year", cash(sheet.running_costs)),
        ("Business share of running costs", cash(sheet.business_running_costs) if sheet.business_running_costs is not None else "Unknown"),
        ("Cost basis (purchase price)", cash(sheet.cost_basis) if sheet.cost_basis else "Not recorded"),
        ("Placed in service", sheet.placed_in_service or "Not recorded"),
        ("Business share of cost basis", cash(sheet.business_basis) if sheet.business_basis is not None else "Unknown"),
    ]
    if sheet.unit == MILES:
        rows.append(("Standard mileage rate", f"{money(sheet.mileage_rate, 'g')} a mile" if sheet.mileage_rate is not None else "Not entered"))
        rows.append(("Standard mileage figure (business miles × rate)",
                     cash(sheet.standard_mileage) if sheet.standard_mileage is not None else "Needs the rate"))
    table = '<table border="1" cellspacing="0" cellpadding="4" width="100%" style="border-collapse:collapse">'
    parts = [
        f"<h2>Business use worksheet: {esc(sheet.asset_name)}, {sheet.year}</h2>",
        f"<p><i>Generated {esc(generated_at)} by MIA.</i></p>",
        table + "".join(f"<tr><td><b>{esc(k)}</b></td><td>{esc(v)}</td></tr>" for k, v in rows) + "</table>",
    ]
    if sheet.running_by_category:
        parts.append("<h3>Running costs by category</h3>" + table + "".join(
            f"<tr><td>{esc(cat)}</td><td>{cash(amount)}</td></tr>" for cat, amount in sheet.running_by_category.items()
        ) + "</table>")
    split = sheet.business_costs_by_business()
    if split:
        parts.append("<h3>Business share by business</h3>" + table
                     + f"<tr><th>Business</th><th>{sheet.unit.title()}</th><th>Share of running costs</th></tr>" + "".join(
            f"<tr><td>{esc(label)}</td><td>{hours:g}</td><td>{cash(share)}</td></tr>" for label, hours, share in split
        ) + "</table>")
    if sheet.jobs:
        parts.append("<h3>Business use log</h3>" + table
                     + f"<tr><th>Date</th><th>{sheet.unit.title()}</th><th>For</th><th>Note</th></tr>" + "".join(
            f"<tr><td>{esc(e.date)}</td><td>{e.amount(sheet.unit):g}</td><td>{esc(e.client)}</td><td>{esc(e.note)}</td></tr>" for e in sheet.jobs
        ) + "</table>")
    if sheet.notes:
        parts.append("<h3>Notes</h3><ul>" + "".join(f"<li>{esc(n)}</li>" for n in sheet.notes) + "</ul>")
    parts.append(f"<p><i>{esc(DISCLAIMER)}</i></p>")
    return "\n".join(parts)


# ---------------------------------------------------------------------------
# The Business Report's "Equipment business use" section (2026-09-28)
# ---------------------------------------------------------------------------


def equipment_report_rows(sheets: list[Worksheet], entity_name: Optional[str], entity_names: set[str]) -> list[dict]:
    """Pure logic. One row per tool with business use, scoped like the
    report: entity_name None = every business; a business's name = only
    its share; "" = the unassigned bucket (work not tied to one of the
    owner's businesses)."""
    rows = []
    for sheet in sheets:
        if not sheet.business_hours:
            continue
        if entity_name is None:
            amount = sheet.business_hours
        elif entity_name == "":
            amount = sum(v for label, v in sheet.by_business if label not in entity_names)
        else:
            amount = dict(sheet.by_business).get(entity_name, 0.0)
        if not amount:
            continue
        fraction = amount / sheet.business_hours
        scale = lambda value: round(value * fraction, 2) if value is not None else None  # noqa: E731
        rows.append({
            "name": sheet.asset_name, "unit": sheet.unit, "total": sheet.total_hours, "business": round(amount, 2),
            "pct": round(100 * amount / sheet.total_hours, 1) if sheet.total_hours else None,
            "running_share": scale(sheet.business_running_costs), "basis_share": scale(sheet.business_basis),
            "standard_mileage": scale(sheet.standard_mileage),
        })
    return rows


def say_business_miles(context, year: Optional[int] = None) -> str:
    """For "how many miles did I drive for the business?": this year's business miles from his log, by vehicle and
    by who they were for, and the standard mileage figure at the IRS rate he entered for the year (never a guessed
    rate). Records and arithmetic, not tax advice."""
    from datetime import date as _date

    from core.region import money

    year = year or _date.today().year
    log_ = getattr(context, "business_use", None)
    entries = [e for e in (getattr(log_, "_entries", []) or [])
               if e.purpose == BUSINESS and e.miles and str(e.date).startswith(f"{year}-")]
    if not entries:
        return (f"No business miles logged in {year}. Log a trip as you make it (\"drove 34 miles to the Maple "
                "duplex for the business\") against the truck, and I'll keep the total and the standard mileage.")
    miles = sum(float(e.miles) for e in entries)
    maint = getattr(context, "maintenance", None)
    by_vehicle: dict = {}
    for e in entries:
        asset = maint.get_asset(e.asset_id) if maint is not None and hasattr(maint, "get_asset") else None
        name = getattr(asset, "name", "") or "a vehicle"
        by_vehicle[name] = by_vehicle.get(name, 0.0) + float(e.miles)
    said = f"{miles:,.0f} business miles in {year} over {len(entries)} trip{'s' if len(entries) != 1 else ''}"
    if len(by_vehicle) > 1:
        said += " (" + ", ".join(f"{n} {m:,.0f}" for n, m in by_vehicle.items()) + ")"
    rate = mileage_rate(context, year)
    if rate:
        said += f": at the IRS's {money(rate)} a mile, {money(miles * rate)} as standard mileage."
    else:
        said += (f". Enter the IRS standard mileage rate for {year} once (from irs.gov) and I'll give the deduction "
                 "figure; I won't guess it.")
    return said + " Records and arithmetic, not tax advice."
