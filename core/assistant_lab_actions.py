"""
core.assistant_lab_actions
============================

The Lab by voice, for what the web Lab added (DEC-0125: full use both ways).
"Delete the last soil moisture reading" takes out the newest reading in that
series with the same action kind the Lab's Delete button uses
(core/lab_reading_actions.py), so "undo that" brings it back. Logging and
listing readings were already voice tools (log_lab_reading,
list_lab_readings in core/application.py).
"""

from __future__ import annotations

from core.assistant_actions import AssistantAction


def _delete_last(context, arguments: dict) -> str:
    """Tool delete_lab_reading: deletes the newest reading in the series they named."""
    from core.actions import ACTION_TYPES, ActionError
    from core.web_lab import resolve_series

    logger = getattr(context, "data_logger", None)
    if logger is None:
        return "The Lab isn't on this MIA."
    wanted = str(arguments.get("series") or "").strip()
    series = resolve_series(logger.list_series(), wanted)
    readings = logger.readings_for(series) if wanted else []
    if not readings:
        return f"There are no readings in '{wanted}'." if wanted else "Which series?"
    params = {"reading_id": readings[-1].reading_id}
    try:
        ACTION_TYPES["lab_reading.delete"].describe(context, params)
        return ACTION_TYPES["lab_reading.delete"].execute(context, params)
    except ActionError as problem:
        return str(problem)



def _invention_ideas(context, arguments: dict) -> str:
    """Tool invention_ideas: the blocks his idea needs, the cheaper or simpler choices, and the questions only he can
    answer (core/inventions.brainstorm), from his words (`idea`, or the whole `question` when a turn's code route
    sends it); nothing kept until he says (keep_invention). With no block
    for it, the blocks there are, named from core/tech_blocks.BLOCKS."""
    from core import inventions
    from core.region import money
    from core.tech_blocks import BLOCKS

    words = str(arguments.get("idea") or arguments.get("question") or "")
    if not words.strip():
        return "Tell me the idea: what it should do, and for how many plants or animals."
    idea = inventions.brainstorm(words, "", inventions.need_plants(words))
    if not idea["blocks"]:
        return ("I don't have blocks for that yet. I can build from: "
                + "; ".join(b.name.lower() for b in BLOCKS.values()) + ".")
    cost = sum(BLOCKS[b].cost(c) for b, c in idea["blocks"].items())
    said = ("For that I'd use " + ", ".join(f"{BLOCKS[b].name}{' x' + str(c) if c > 1 else ''}"
                                            for b, c in idea["blocks"].items())
            + f": about {money(cost)} in parts at typical prices.")
    for alt in idea["alternatives"][:2]:
        name = BLOCKS[alt['use']].name
        said += f" Or {name[:1].lower() + name[1:]}: {alt['why']}."
    if idea["questions"]:
        said += " To design it: " + " ".join(idea["questions"][:3])
    return said + " Say \"keep it as an invention\" and I'll make the full design."


def _invention_design(context, arguments: dict) -> str:
    """Tool invention_design: one kept invention, named by his words (`name`, or the whole `question`): once
    connected, how it's doing now from its live panel (core/inventions.panel); before, its design in a few sentences
    (core/inventions.say_design) and its stage."""
    from core import inventions

    book = getattr(context, "inventions", None)
    if book is None or not book.inventions:
        return "You haven't kept any inventions yet: send me a sketch on the Inventions page, or tell me the idea."
    said = str(arguments.get("name") or arguments.get("question") or "")
    inv = book.named(said) or max(book.inventions, key=lambda i: i.created_at)
    try:
        live = inventions.panel(context, inv)
    except Exception:  # noqa: BLE001 - said without its readings
        live = None
    if live:  # connected: how it's doing now, from its readings
        now = "; ".join(r["said"] for r in live["readings"] if r["value"] is not None) or "no readings yet"
        need = (" " + " ".join(live["needs"])) if live["needs"] else ""
        return f"{inv.name}, right now: {now}.{need} Its panel is on the Inventions page."
    try:
        return inventions.say_design(inv) + (f" It's at the {inv.stage} stage; connect it to MIA once it's built and "
                                             "I'll watch its readings.") + " The parts, wiring and firmware are on the " \
            "Inventions page."
    except ValueError as problem:
        return f"{inv.name}: {problem}"


def _keep_invention(context, arguments: dict) -> str:
    """Tool keep_invention: his idea kept as an invention with a first design (invention.add)."""
    from core.actions import ActionError, run_as_tool

    name = str(arguments.get("name") or "").strip()
    idea = str(arguments.get("idea") or "").strip()
    if not name:
        return "What should I call it?"
    try:
        return run_as_tool(context, "invention.add", {"name": name, "need": idea})
    except ActionError as problem:
        return str(problem)


def _invention_mission(context, arguments: dict) -> str:
    """Tool invention_mission: an invention's build made a mission, step by step (invention.mission), the one his
    words name or his newest."""
    from core.actions import ActionError, run_as_tool

    book = getattr(context, "inventions", None)
    if book is None or not book.inventions:
        return "You haven't kept any inventions yet: send me a sketch on the Inventions page, or tell me the idea."
    inv = book.named(str(arguments.get("name") or arguments.get("question") or "")) or \
        max(book.inventions, key=lambda i: i.created_at)
    try:
        return run_as_tool(context, "invention.mission", {"invention_id": inv.invention_id})
    except ActionError as problem:
        return str(problem)

def register_lab_actions(registry) -> None:
    """Registers the Lab's added voice tools: delete_lab_reading, and for his homestead tech (core/inventions.py)
    invention_ideas, invention_design, keep_invention and invention_mission (its build as a mission)."""
    registry.register(AssistantAction(
        name="delete_lab_reading", domain="lab",
        description="Delete the newest reading in a Lab (Data Logger) series, when they logged it by mistake.",
        parameters={"type": "object", "properties": {
            "series": {"type": "string", "description": "The series' name as they said it."}}, "required": ["series"]},
        handler=_delete_last,
        trigger_phrases=("delete the last reading", "remove the last reading", "delete that reading",
                         "undo the last reading"),
        subjects=("reading",),
    ))
    registry.register(AssistantAction(
        name="invention_ideas", domain="lab",
        description="Brainstorm homestead tech from his idea: the building blocks (sensors, valves, pumps, motors, "
                    "power), the cheaper or simpler choices, a typical cost, and what to decide.",
        parameters={"type": "object", "properties": {
            "idea": {"type": "string", "description": "His idea in his words, with how many plants if he said."}},
            "required": ["idea"]},
        handler=_invention_ideas,
        trigger_phrases=("i have an idea for", "how could i build", "how would i make", "smart greenhouse",
                         "auto water", "self watering", "automatic watering"),
    ))
    registry.register(AssistantAction(
        name="invention_design", domain="lab",
        description="One of his kept inventions' design: cost, blocks, pins and what to know first.",
        parameters={"type": "object", "properties": {
            "name": {"type": "string", "description": "The invention's name, as he said it."}}},
        handler=_invention_design,
        trigger_phrases=("my invention", "the design for", "inventions"),
    ))
    registry.register(AssistantAction(
        name="keep_invention", domain="lab",
        description="Keep his idea as an invention with a first design (parts, wiring, firmware) on the Inventions "
                    "page.",
        parameters={"type": "object", "properties": {
            "name": {"type": "string", "description": "A short name for it."},
            "idea": {"type": "string", "description": "What it should do, in his words."}}, "required": ["name"]},
        handler=_keep_invention,
        trigger_phrases=("keep it as an invention", "save the idea", "save that idea", "make it an invention"),
    ))
    registry.register(AssistantAction(
        name="invention_mission", domain="lab",
        description="Make building one of his inventions a mission, step by step (order the parts, print, build, "
                    "connect), in Missions.",
        parameters={"type": "object", "properties": {
            "name": {"type": "string", "description": "The invention's name, as he said it."}}},
        handler=_invention_mission,
        trigger_phrases=("invention a mission", "help me build my invention", "build my invention step by step",
                         "invention step by step"),
    ))
