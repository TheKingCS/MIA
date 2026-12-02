"""
core.assistant_self_actions
=============================

MIA about herself (2026-10-21, the intelligence spec's first slice):
"What AI model are you using?" answered from the runtime
(core/model_registry.py), never from the model's guess about itself.

And her care of herself (DEC-0222, DEC-0225; Zac, 2026-11-17, Q-76 to Q-78):
what she changed in herself (core/self_merges.py) and undoing one
(`lab.revert`, after he says yes to the change she names), what she put
right (core/self_repair.py), and what she can never change
(core/protected_list.py).
"""

from __future__ import annotations

from core.assistant_actions import AssistantAction, AssistantActionRegistry


def _action_get_model_info(context, arguments: dict) -> str:
    """Tool get_model_info: which model MIA is answering with, asked of the runtime (model_registry), never
    from memory.
    """
    from core.model_registry import assistant_info, describe

    return describe(assistant_info(context))


def register_self_actions(registry: AssistantActionRegistry) -> None:
    """Registers the get_model_info tool."""
    registry.register(AssistantAction(
        name="get_model_info", domain="system",
        description=("Which AI model MIA is answering with right now, asked of the runtime: its name, family, size, "
                     "quantization, context, where it runs (this phone, the home computer) and the fallback. Use it "
                     "for any question about MIA's own model or AI; never answer that from memory."),
        parameters={"type": "object", "properties": {}, "required": []},
        handler=_action_get_model_info,
        # About MIA herself only: "what model of mower do I have?" isn't this.
        trigger_phrases=("model are you", "model do you", "model you use", "model you're using", "your model",
                         "your ai", "what ai are you", "which ai are you", "ai model", "what llm", "which llm",
                         "are you running on", "what are you running", "what brain", "model is mia", "model does mia",
                         "mia's model", "model mia"),
        subjects=("model", "ai", "llm", "brain"),
    ))


# ---------------------------------------------------------------- DEC-0041: what MIA can do, and how she's built


def _action_what_can_you_do(context, arguments: dict) -> str:
    """Tool what_can_you_do: everything MIA can do, app by app, from her own app list; only the areas his words name
    ("on the homestead", "for my woodworking business") when they name one."""
    from core.capabilities import overview

    return overview(context, str(arguments.get("question", "") or ""))


def _action_know_about(context, arguments: dict) -> str:
    """Tool know_about: what MIA answers about one topic ("what do you know about goats?"), from her own tools'
    descriptions (core/capabilities.know_about), else the closest app (core/capabilities.can_i)."""
    from core.capabilities import can_i, know_about

    words = str(arguments.get("question", "") or "")
    return know_about(context, words) or can_i(context, words)


def _action_about_yourself(context, arguments: dict) -> str:
    """Tool get_introduction: who MIA is, in her own words."""
    from core.capabilities import introduction

    return introduction(context)


def _action_specialties(context, arguments: dict) -> str:
    """Tool get_specialties: what MIA is trained for and built to do, read from her own code."""
    from core.capabilities import specialties

    return specialties(context)


def _action_can_you(context, arguments: dict) -> str:
    """Tool get_capability: whether MIA can do a named thing, and how."""
    from core.capabilities import can_i

    return can_i(context, str(arguments.get("thing") or ""))


def _action_about_mia(context, arguments: dict) -> str:
    """Tool get_mia_docs: an answer to a question about MIA from her own documentation (self_docs)."""
    from core.self_docs import answer

    return answer(str(arguments.get("question") or ""))


def inspection_subject(words: str) -> str:
    """Pure logic. Which subject the words ask to inspect: MIA herself
    ("yourself", "your system", "a self-check") or this computer."""
    said = (words or "").lower()
    return "mia" if any(w in said for w in ("yourself", "your own", "your system", "self-check", "self check",
                                            "your code", "your health", "mia")) else "this_computer"


def _action_inspect(context, arguments: dict) -> str:
    """Universal Inspection (DEC-0056): this computer or MIA herself, every
    passive method; a short summary, or the whole report when asked."""
    from core import inspection

    words = str(arguments.get("subject") or "")
    subject = inspection_subject(words)
    if "report" in words.lower() or "everything" in words.lower() or "full" in words.lower():
        found = inspection.latest(subject)
        if found is None or inspection.stale(found):
            found = inspection.inspect(context, subject)
        return inspection.report_text(found)
    return inspection.summary(inspection.inspect(context, subject))


def _action_lab_proposals(context, arguments: dict) -> str:
    """The development lab's proposals (DEC-0058): what's waiting for the owner, and how each went."""
    from core import dev_lab

    proposals = dev_lab.all_proposals()
    if not proposals:
        return "No lab proposals yet."
    waiting = [p for p in proposals if p.status == dev_lab.READY]
    head = (f"{len(waiting)} ready for your approval. " if waiting else "Nothing waiting for your approval. ")
    return head + " ".join(f"{p.proposal_id}: {dev_lab.describe(p)}" for p in proposals[-5:])


def register_capability_actions(registry: AssistantActionRegistry) -> None:
    """Registers the tools about MIA herself: get_lab_proposals, get_inspection, what_can_you_do, know_about (what
    she answers on one topic), get_introduction, get_specialties (what she's trained for), get_capability and get_mia_docs.
    what_can_you_do takes his words (its prompt_arg) and is reached by "what can you help me with...", so an area he
    names is said alone.
    """
    registry.register(AssistantAction(
        name="get_lab_proposals", domain="system",
        description="MIA's development lab: the improvements she has proposed, how their tests went, which wait "
                    "for the owner's approval.",
        parameters={"type": "object", "properties": {}, "required": []},
        handler=_action_lab_proposals,
        trigger_phrases=("lab proposals", "proposals waiting", "what proposals", "development lab", "your lab",
                         "improvements you've proposed", "what have you proposed"),
        subjects=("lab", "proposal", "proposals", "proposed"),
    ))
    registry.register(AssistantAction(
        name="get_inspection", domain="system",
        description=("Inspect this computer (hardware, operating system, drives, network adapters, firewall, the AI "
                     "model) or MIA herself (her code, decisions, capabilities, health), with every fact's source and "
                     "how sure it is, and what couldn't be determined. Read-only."),
        parameters={"type": "object", "properties": {
            "subject": {"type": "string", "description": "What to inspect, in the person's words."}}, "required": []},
        handler=_action_inspect, prompt_arg="subject",
        trigger_phrases=("inspect this computer", "inspect the computer", "inspect this pc", "inspect yourself",
                         "inspect your", "investigate this computer", "self-check", "self check",
                         "what hardware", "what's in this computer", "what is in this computer", "inspection report",
                         "tell me everything about this computer"),
        subjects=("computer", "pc", "yourself", "hardware", "inspect", "inspection", "self"),
    ))
    registry.register(AssistantAction(
        name="what_can_you_do", domain="system",
        description="Everything MIA can do (or what she can help with in one area: the homestead, his business, "
                    "money, outdoors), app by app, from her own app list (never from memory).",
        parameters={"type": "object", "properties": {"question": {"type": "string", "description": "his words"}},
                    "required": []},
        handler=_action_what_can_you_do, prompt_arg="question",
        trigger_phrases=("what can you do", "what are you able to do", "what features do you", "what can mia do",
                         "what apps do you have", "what all can you", "what do you do", "you capable of",
                         "mia capable of", "your capabilities", "mia's capabilities", "what are your features",
                         "what are you good at", "what all do you", "what can you help me with",
                         "how can you help me with", "what can you help with", "what can you do for my"),
        subjects=("you", "mia"),
    ))
    registry.register(AssistantAction(
        name="know_about", domain="system",
        description="What MIA answers about one topic (goats, canning, the well, generators...), from her own tools' "
                    "descriptions, so it's what she can really answer.",
        parameters={"type": "object", "properties": {"question": {"type": "string", "description": "his words"}},
                    "required": []},
        handler=_action_know_about, prompt_arg="question",
        trigger_phrases=(),  # the route reaches it; bare phrases fire inside other apps' sentences (the suite)
        subjects=("you", "mia"),
    ))
    registry.register(AssistantAction(
        name="get_introduction", domain="system",
        description="Who MIA is, in her own words: where she runs, what she keeps track of, how she works.",
        parameters={"type": "object", "properties": {}, "required": []},
        handler=_action_about_yourself,
        trigger_phrases=("about yourself", "who are you", "introduce yourself", "describe yourself", "who is mia",
                         "what is mia?", "what is mia exactly", "what are you exactly", "what exactly are you"),
        subjects=("you", "mia"),
    ))
    registry.register(AssistantAction(
        name="get_specialties", domain="system",
        description=("What MIA is trained for and built to do: her specialties (aquaponics greenhouse scientist, her "
                     "specialists, Night School, teaching, building plans, homestead planning, experimenting, game "
                     "master, her own models, her browser, painting), read from her own code, never from memory."),
        parameters={"type": "object", "properties": {}, "required": []},
        handler=_action_specialties,
        trigger_phrases=("your specialties", "your specialty", "what are you trained", "what were you trained",
                         "what have you been trained", "what are you an expert", "your expertise",
                         "what do you specialize", "what are you specialized", "cool things you can do",
                         "what are you programmed", "what's your training"),
        subjects=("you", "mia"),
    ))
    registry.register(AssistantAction(
        name="get_capability", domain="system",
        description=("Whether MIA can do something, and where: only when the user asks WHETHER MIA can (\"can you "
                     "track my chickens?\"), never when they ask MIA to do it. Answers from MIA's own app and tool "
                     "list, with what's missing."),
        parameters={"type": "object", "properties": {
            "thing": {"type": "string", "description": "What the user wants to know if MIA can do, in their words."}},
            "required": ["thing"]},
        handler=_action_can_you, prompt_arg="thing",
        # Not "can you do": that's inside "what can you do" (what_can_you_do's own).
        trigger_phrases=("are you able to", "is it possible to", "do you support", "does mia support", "can mia",
                         "do you have a feature", "is there a feature", "could you ever", "can you handle",
                         "can you track", "can you keep track", "can you manage", "can you help me with",
                         "can you help with", "do you track", "do you keep track"),
        subjects=("you", "mia", "feature"),
    ))
    registry.register(AssistantAction(
        name="get_mia_docs", domain="system",
        description=("How MIA herself is designed and why: her decisions, specs and docs, with the file each "
                     "answer comes from. For questions about MIA's own design, limits or decisions, not the user's "
                     "records."),
        parameters={"type": "object", "properties": {
            "question": {"type": "string", "description": "The user's question about MIA, in their words."}},
            "required": ["question"]},
        handler=_action_about_mia, prompt_arg="question",
        trigger_phrases=("what did we decide", "did we decide", "decision about", "decision on", "why can't you",
                         "why cant you", "why can't mia", "why doesn't mia", "why don't you", "how is mia built",
                         "how are you built", "how were you built", "mia's design", "your design", "how does mia",
                         "which decision"),
        subjects=("decide", "decision", "design", "mia", "you"),
    ))


def _action_undo_my_change(context, arguments: dict) -> str:
    """Tool undo_my_change: names the change and leaves a card for `lab.revert`; the lab takes it back out only on
    his press or his spoken "approve it" (matched in code), never on an argument the model passes."""
    from core.actions import ActionError
    from core.lab_actions import _describe_revert

    params = {"proposal_id": str(arguments.get("change") or "").strip()}
    if not params["proposal_id"]:
        from core import self_merges

        return self_merges.said() + " Which one should I undo? Tell me its number."
    try:
        card = _describe_revert(context, params)
    except ActionError as problem:
        return str(problem)
    actions = getattr(context, "actions", None)
    if actions is None:
        return "I can't undo from here."
    # A card, never run on my own say-so: taking code out of myself always asks (the tier's rule), and whether he
    # said yes is decided by his press or his spoken "approve it" (matched in code), not by what I pass here.
    actions.propose(context, "lab.revert", params)
    return card + ". It's waiting for your yes: press Approve, or say \"approve it\"."


def register_self_care_actions(registry: AssistantActionRegistry) -> None:
    """Registers my_own_changes, undo_my_change, what_i_put_right and what_i_cant_change."""
    registry.register(AssistantAction(
        name="my_own_changes", domain="system",
        description="The changes MIA made to her own code that went in on Claude's pass lately, each with its number "
                    "(core/self_merges.py, DEC-0225).",
        parameters={"type": "object", "properties": {}, "required": []},
        handler=lambda context, arguments: __import__("core.self_merges", fromlist=["said"]).said(),
        trigger_phrases=("what did you change in yourself", "changes you made to yourself", "your own changes",
                         "what have you changed about yourself", "did you change yourself"),
        subjects=("change", "changes", "yourself"),
    ))
    registry.register(AssistantAction(
        name="undo_my_change", domain="system",
        description="Undo one change MIA made to her own code, by its number: say what it is first, and only with "
                    "confirm after the person said yes.",
        parameters={"type": "object", "properties": {
            "change": {"type": "string", "description": "The change's number, like the one in her summary."},
            "confirm": {"type": "boolean", "description": "True only after the person said yes to undoing it."}},
            "required": []},
        handler=_action_undo_my_change,
        trigger_phrases=("undo my change", "undo your change", "take that change out", "undo the change you made"),
        subjects=("change", "undo"),
    ))
    registry.register(AssistantAction(
        name="what_i_put_right", domain="system",
        description="What MIA restarted or ran again in herself lately when a check failed (Ollama, her model, a "
                    "stuck job), and whether it worked (core/self_repair.py, DEC-0222).",
        parameters={"type": "object", "properties": {}, "required": []},
        handler=lambda context, arguments: __import__("core.self_repair", fromlist=["said"]).said(),
        trigger_phrases=("did you restart", "what did you fix in yourself", "what did you put right",
                         "did anything stop working"),
        subjects=("restart", "repair"),
    ))
    registry.register(AssistantAction(
        name="what_i_cant_change", domain="system",
        description="The parts of herself MIA can never change, whoever writes the change: her safety rules, what she "
                    "may do on her own, the stop, the lab and what judges her (core/protected_list.py, DEC-0225).",
        parameters={"type": "object", "properties": {}, "required": []},
        handler=lambda context, arguments: __import__("core.protected_list", fromlist=["said"]).said(),
        trigger_phrases=("what can't you change", "what can you never change", "your protected list",
                         "what are you not allowed to change"),
        subjects=("protected", "safeguards"),
    ))
