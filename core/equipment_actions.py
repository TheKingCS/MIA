"""
core.equipment_actions
========================

Every change the Garage, Property, Greenhouse and Maintenance screens can
make (2026-10-06, DEC-0017), as action kinds on the contract in
core/actions.py, from one table (core/record_actions.py): assets
(add, edit, delete), maintenance tasks (add, edit, delete), and logging a
reading, on a task's meter (engine hours toward the next oil change) or
on the asset's own meter (fuel, mileage). Adding or editing an asset also
takes its mileage or hours now (`METER_NOW`), logged as a reading. Marking a task done is
`maintenance.done` (core/actions.py), which also takes a meter value.
Removing a document from an asset keeps the stored file, so undo brings
it back whole; deleting an asset keeps its documents for the same reason.
"""

from __future__ import annotations

from core.actions import ACTION_TYPES, ActionError, ActionType, _need
from core.record_actions import Field, Record, field_dict, get, parse, record_form, record_kinds, show


def _lists():
    """The asset category, trigger type and priority choices, imported late so this module loads before the store."""
    from core.maintenance_manager import ASSET_CATEGORIES, PRIORITY_LEVELS, TRIGGER_TYPES

    return tuple(ASSET_CATEGORIES), tuple(TRIGGER_TYPES), tuple(PRIORITY_LEVELS)


_CATEGORIES, _TRIGGERS, _PRIORITIES = _lists()

RECORDS: dict[str, Record] = {r.key: r for r in (
    Record("asset", "asset", "asset_id", "get_asset", "add_asset", "update_asset", "delete_asset", store="maintenance",
           delete_note="Its maintenance tasks go with it; its documents are kept.", fields=(
               Field("name", "Name", "text", True),
               Field("category", "Kind", "choice", options=_CATEGORIES, default="Other", say="kind", quiet_default=True),
               Field("year", "Model year", "int", say="year"),
               Field("manufacturer", "Make", "text", say="make"),
               Field("model", "Model", "text"),
               Field("serial_number", "Serial number", "text", say="serial"),
               Field("purchase_date", "Bought on", "date", say="bought"),
               Field("purchase_price", "Price paid", "money", default=0.0, say="price"),
               Field("warranty_until", "Warranty until", "date", say="warranty until"),
               Field("notes", "Notes", "textarea"),
           )),
    Record("maintenance_task", "maintenance task", "task_id", "get_task", "add_task", "update_task", "delete_task",
           store="maintenance", title_attrs=("title",), fields=(
               Field("asset_id", "For", "asset", True, say="for"),
               Field("title", "What to do", "text", True),
               Field("trigger_type", "Goes by", "choice", options=_TRIGGERS, default="calendar", say="goes by",
                     quiet_default=True),
               Field("interval_days", "Every (days)", "int", say="every (days)"),
               Field("meter_unit", "Meter unit", "text", say="unit"),
               Field("meter_interval", "Every (meter units)", "amount", say="every"),
               # DEC-0131: a meter task may also come due by the calendar, whichever is first ("50 hours or a year")
               Field("calendar_fallback_days", "Or every (days), whichever comes first", "int", say="or every (days)"),
               Field("threshold_value", "Due at reading", "number", say="due at"),
               Field("threshold_direction", "Due when the reading is", "choice", options=("below", "above"),
                     default="below", say="due when", quiet_default=True),
               Field("priority", "Priority", "choice", options=_PRIORITIES, default="normal", quiet_default=True),
               Field("last_completed", "Last done", "date", say="last done"),
               Field("notes", "Notes", "textarea"),
           )),
)}


# ------------------------------------------------------------------ adding or editing an asset, with its meter


METER_NOW = Field("meter_now", "Mileage now (or hours, for a machine)", "amount", say="mileage or hours")
OLDEST_YEAR = 1900


def _meter_now(params):
    """The mileage or hours given with an asset, or None when it's blank; ActionError when it isn't a number, or the
    model year given with it can't be one."""
    from datetime import date

    year = parse(next(f for f in RECORDS["asset"].fields if f.name == "year"), params.get("year"))
    if year and not OLDEST_YEAR <= year <= date.today().year + 2:
        raise ActionError(f"{year} can't be its model year.")
    return parse(METER_NOW, params.get(METER_NOW.name))


def _meter_words(category: str, value: float) -> str:
    """Pure logic. A meter reading in words: "112,000 miles" for a vehicle, "120 hours" for anything else."""
    return f"{value:,g} {'miles' if category == 'Vehicle' else 'hours'}" if value < 1e6 else f"{value:,.0f}"


def _with_meter(kind: ActionType, adding: bool) -> ActionType:
    """An asset record's add or edit kind that also takes the mileage or hours now, and logs it as a reading on the
    asset's own meter in the same undoable change."""
    from dataclasses import replace

    def describe(context, params) -> str:
        """The record's own sentence with the reading; a reading alone is a change too."""
        value = _meter_now(params)
        if value is None:
            return kind.describe(context, params)
        if adding:
            said, category = kind.describe(context, params), params.get("category") or "Other"
            return f"{said}{',' if ': ' in said else ':'} at {_meter_words(category, value)}"
        asset = get(context, RECORDS["asset"], params)
        reading = _meter_words(params.get("category") or asset.category, value)
        try:
            return f"{kind.describe(context, params)}; now at {reading}"
        except ActionError as nothing:
            if str(nothing) != "Nothing to change.":
                raise
            return f"Log {reading} on {asset.name}"

    def execute(context, params) -> str:
        """Saves the asset, then logs the reading on it."""
        value = _meter_now(params)
        store = _need(context, "maintenance")
        if value is not None:
            _need(context, "data_logger")
        before = {a.asset_id for a in store.all_assets()}
        said = kind.execute(context, params)
        if value is not None:
            asset_id = params.get("asset_id") if not adding else next(
                a.asset_id for a in store.all_assets() if a.asset_id not in before)
            store.log_meter_now(asset_id, value)
        return said

    return replace(kind, params={**kind.params, METER_NOW.name: METER_NOW.label}, describe=describe, execute=execute)


# ------------------------------------------------------------------ deleting an asset (documents kept)


def _delete_asset(context, params) -> str:
    """Does `asset.delete` once approved, and says what happened. Its tasks go with it; its documents are kept, so undo brings it back whole."""
    asset = get(context, RECORDS["asset"], params)
    _need(context, "maintenance").delete_asset(asset.asset_id, keep_documents=True)
    return f"Deleted {asset.name} and its tasks. Undo brings them back."


# ------------------------------------------------------------------ readings


_VALUE = Field("value", "Reading", "number", True)
_NOTE = Field("note", "Note", "textarea")
_METER = Field("meter_name", "Meter", "text", True, say="meter")
_UNIT = Field("unit", "Unit", "text")


def _task_and_asset(context, params):
    """The maintenance task the params name and its asset, or ActionError."""
    task = _need(context, "maintenance").get_task(str(params.get("task_id", "")))
    if task is None:
        raise ActionError("That maintenance task isn't there anymore.")
    return task, context.maintenance.get_asset(task.asset_id)


def _describe_task_reading(context, params) -> str:
    """The sentence the approval card shows for `maintenance.reading` (Propose); raises ActionError when it can't be done."""
    task, asset = _task_and_asset(context, params)
    value = parse(_VALUE, params.get("value"))
    unit = f" {task.meter_unit}" if task.meter_unit else ""
    return f"Log {value:g}{unit} for {task.title}" + (f" on {asset.name}" if asset else "")


def _log_task_reading(context, params) -> str:
    """Does `maintenance.reading` once approved, and says what happened. The reading goes on the task's meter (toward its next service)."""
    task, asset = _task_and_asset(context, params)
    value = parse(_VALUE, params.get("value"))
    _need(context, "data_logger")
    context.maintenance.log_reading(task.task_id, value, note=parse(_NOTE, params.get("note")))
    return f"Logged {value:g} {task.meter_unit}".rstrip() + f" for {task.title}."


def _describe_asset_reading(context, params) -> str:
    """The sentence the approval card shows for `asset.reading` (Propose); raises ActionError when it can't be done."""
    asset = get(context, RECORDS["asset"], params)
    meter, value = parse(_METER, params.get("meter_name")), parse(_VALUE, params.get("value"))
    unit = parse(_UNIT, params.get("unit"))
    return f"Log {meter} {value:g}{(' ' + unit) if unit else ''} on {asset.name}"


def _log_asset_reading(context, params) -> str:
    """Does `asset.reading` once approved, and says what happened. The reading goes on one of the asset's own meters (fuel, mileage)."""
    asset = get(context, RECORDS["asset"], params)
    meter, value = parse(_METER, params.get("meter_name")), parse(_VALUE, params.get("value"))
    _need(context, "data_logger")
    context.maintenance.log_asset_reading(asset.asset_id, meter, value, unit=parse(_UNIT, params.get("unit")),
                                          note=parse(_NOTE, params.get("note")))
    return f"Logged {meter} on {asset.name}."


# ------------------------------------------------------------------ documents


def _document(context, params):
    """The asset and document the params name, or ActionError when the document isn't on it."""
    asset = get(context, RECORDS["asset"], params)
    name = str(params.get("filename", ""))
    if name not in asset.documents:
        raise ActionError("That document isn't on it anymore.")
    return asset, name


def _describe_document_remove(context, params) -> str:
    """The sentence the approval card shows for `asset.document_remove` (Propose); raises ActionError when it can't be done."""
    asset, name = _document(context, params)
    return f"Remove {name} from {asset.name}"


def _remove_document(context, params) -> str:
    """Does `asset.document_remove` once approved, and says what happened. Only the asset's list changes; the stored file stays, so undo
    restores it.
    """
    asset, name = _document(context, params)
    # Only the list changes; the stored copy stays so undo restores it.
    context.maintenance.update_asset(asset.asset_id, documents=[d for d in asset.documents if d != name])
    return f"{name} is removed from {asset.name}."


# ------------------------------------------------------------------ the kinds


def _kinds() -> list[ActionType]:
    """Every equipment action kind: the asset and task record kinds (adding or editing an asset takes its meter now;
    deleting one keeps its documents), and the reading and document kinds.
    """
    kinds = []
    for record in RECORDS.values():
        kinds += record_kinds(record)
    kinds = [_with_meter(k, k.kind == "asset.add") if k.kind in ("asset.add", "asset.edit") else k
             for k in kinds if k.kind != "asset.delete"]
    kinds += [
        ActionType("asset.delete", "Delete", {"asset_id": "the asset"},
                   lambda c, p: f"Delete the asset {get(c, RECORDS['asset'], p).name}. "
                                f"{RECORDS['asset'].delete_note}", _delete_asset),
        ActionType("maintenance.reading", "Log reading", {"task_id": "the task", "value": "the reading",
                                                          "note": "optional"},
                   _describe_task_reading, _log_task_reading),
        ActionType("asset.reading", "Log reading", {"asset_id": "the asset", "meter_name": "e.g. Fuel",
                                                    "value": "the reading", "unit": "optional", "note": "optional"},
                   _describe_asset_reading, _log_asset_reading),
        ActionType("asset.document_remove", "Remove", {"asset_id": "the asset", "filename": "the document"},
                   _describe_document_remove, _remove_document),
    ]
    return kinds


EQUIPMENT_ACTIONS: dict[str, ActionType] = {k.kind: k for k in _kinds()}
ACTION_TYPES.update(EQUIPMENT_ACTIONS)


def form_spec() -> dict:
    """The forms the equipment screens use: each record's fields (an asset's with its mileage or hours now, after the
    model), a task reading, an asset reading, and marking done with an optional meter reading.
    """
    forms = {key: record_form(r) for key, r in RECORDS.items()}
    fields = forms["asset"]["fields"]
    fields.insert(1 + next(i for i, f in enumerate(fields) if f["name"] == "model"), field_dict(METER_NOW))
    forms["task_reading"] = {"noun": "reading", "id_param": "task_id", "fields": [field_dict(_VALUE), field_dict(_NOTE)]}
    forms["asset_reading"] = {"noun": "reading", "id_param": "asset_id",
                              "fields": [field_dict(_METER), field_dict(_VALUE), field_dict(_UNIT), field_dict(_NOTE)]}
    forms["done"] = {"noun": "completion", "id_param": "task_id",
                     "fields": [field_dict(Field("meter_value", "Meter reading now (optional)", "number"))]}
    return forms


__all__ = ["RECORDS", "EQUIPMENT_ACTIONS", "form_spec", "show"]
