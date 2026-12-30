"""
core.web_progress
===================

Missions, Skills and Character on the web (2026-10-06, DEC-0017/0018,
answering H-0013): everything the PC app's screens show, assembled here
so `web/` holds no logic. Served as `/api/missions`, `/api/skills` and
`/api/character`; changes are the action kinds in core/mission_actions.py. The Character card's
portrait is a crest MIA paints from the two strongest attributes (`crest_words`, 2026-11-09), and the sheet carries
his class, earned titles and guild ranks (`guilds_block`, core/self_reliance.py, 2026-11-30).

Every number is the stores' own: levels from core.leveling and
core.skill_leveling (derived from total XP, never stored), objective
progress from MissionManager (trip and task objectives count themselves),
challenge chains and hidden achievements from core.rewards_manager.
Rarity (Common to Legendary) is only ever the rewards' own; missions
carry their difficulty, never an invented rarity (H-0013 item 4).
Each Skills category's tree (the desktop's, with its prerequisite lines)
is laid out here too (`skill_tree`); the page only draws it.
Reading a page never changes anything (no unlock scans here).
"""

from __future__ import annotations

from datetime import date, timedelta
from typing import Optional

from core.logger import get_logger

log = get_logger(__name__)

RECENT_DAYS = 60


def _person(context):
    """The signed-in person's id."""
    from core.person_settings import person_id

    return person_id(context)


def _profile(context):
    """The signed-in person's profile, or None."""
    pid = _person(context)
    profiles = getattr(context, "profiles", None)
    return profiles.get_profile(pid) if profiles is not None and pid else None


def level_block(profile) -> dict:
    """The person's level, as every screen shows it."""
    from core.leveling import compute_prestige_level_progress, is_eligible_to_prestige, prestige_color_for_tier

    if profile is None:
        return {"level": 1, "xp_into_level": 0, "xp_for_level": 100, "total_xp": 0, "credits": 0, "prestige_tier": 0,
                "prestige_color": None, "can_prestige": False, "name": ""}
    tier = profile.prestige_tier
    level, into, needed = compute_prestige_level_progress(profile.total_xp, tier)
    return {"level": level, "xp_into_level": into, "xp_for_level": needed, "total_xp": profile.total_xp,
            "credits": profile.total_credits, "prestige_tier": tier,
            "prestige_color": prestige_color_for_tier(tier) if tier > 0 else None,
            "next_prestige_color": prestige_color_for_tier(tier + 1),
            "can_prestige": is_eligible_to_prestige(profile.total_xp, tier), "name": profile.name}


def _rarity(index: int) -> dict:
    """A rarity's index and its name, for a card."""
    from core.rarity import rarity_name_for_index

    return {"rarity": index, "rarity_name": rarity_name_for_index(index)}


# ------------------------------------------------------------------ Missions


def missions_page(context, today: Optional[date] = None) -> dict:
    """The data the Missions screen shows, assembled here (the web only draws it): today's fitness missions made first, then each mission's card
    (objectives and who each is for, progress, skill rewards, the asset, task or recipes it's tied to, its streak,
    the project it's part of and, while something guides it, the step it's on: core/mission_projects.py and
    core/mission_guide.py, DEC-0152), the skills and projects to pick from, the forms, the person's level, and MIA's
    mission idea waiting for a yes or no (core/web_proposals.py).
    Each mission carries its trophies (said in words) and whether an objective counts from records, and for one that
    does, the achievement its chain leads to (core/mission_trophies.chain_toward); the forms
    include a reward and a counted objective. A goal's card says the day it's wanted by.
    """
    from core.mission_actions import ABANDON_LABELS, RECORDS, form_spec, is_mine

    today = today or date.today()
    from core.fitness_missions import ensure as ensure_fitness_missions

    ensure_fitness_missions(context, today)  # today's from the fitness plan (DEC-0020), made once
    missions = getattr(context, "missions", None)
    profile = _profile(context)
    pid = profile.profile_id if profile is not None else None
    from core.web_proposals import mission_idea

    page = {"available": missions is not None, "forms": form_spec(), "as_of": today.isoformat(),
            "me": level_block(profile), "idea": mission_idea(context)}
    if missions is None:
        return page
    skills = getattr(context, "skills", None)
    page["skills"] = [{"id": s.skill_id, "name": f"{s.icon} {s.name}"} for s in
                      sorted(skills.all_skills(), key=lambda s: (s.category, s.name))] if skills is not None else []
    from core.mission_guide import guide_for
    from core.mission_projects import project_choices, project_of

    page["projects"] = project_choices(context)
    names = {p.profile_id: p.name for p in context.profiles.list_profiles()} if getattr(context, "profiles", None) else {}
    pathway_of = _pathway_steps(context, pid)
    recurring = getattr(context, "recurring_missions", None)
    maintenance, tasks, kitchen = (getattr(context, a, None) for a in ("maintenance", "tasks", "kitchen"))

    from core.goals import by_text
    from core.mission_trophies import chain_toward, said as trophy_said

    def card(m) -> dict:
        objectives = []
        for i, o in enumerate(m.objectives):
            progress = missions.objective_progress(m.mission_id, i) or 0.0
            toward = (chain_toward(context, o.stat_id, o.assigned_profile_id or m.profile_id or pid)
                      if o.metric_type == "records" and o.stat_id and m.status == "active" else None)
            objectives.append({"index": i, "description": o.description, "progress": round(progress, 2),
                               "target": o.target, "done": progress >= o.target, "counts_itself": o.metric_type != "tally",
                               "from_records": o.metric_type == "records", "toward": toward,
                               "for": names.get(o.assigned_profile_id) if o.assigned_profile_id else None})
        done, total = missions.group_objective_progress(m.mission_id)
        skill_rewards = []
        for w in m.skill_rewards:
            skill = skills.get_skill(w.skill_id) if skills is not None else None
            skill_rewards.append({"id": w.skill_id, "name": skill.name if skill else w.skill_id,
                                  "icon": skill.icon if skill else "", "xp": w.xp})
        asset = maintenance.get_asset(m.maintenance_asset_id) if maintenance is not None and m.maintenance_asset_id else None
        task = tasks.get_task(m.task_id) if tasks is not None and m.task_id else None
        recipes = [r.name for r in (kitchen.get_recipe(rid) for rid in m.recipe_unlocks) if r is not None] \
            if kitchen is not None else []
        streak = recurring.current_streak_for_template(m.recurring_template_id, today) \
            if recurring is not None and m.recurring_template_id and m.recurring_kind == "daily" else None
        mine = missions.individual_objective_progress(m.mission_id, pid) if pid and m.participant_profile_ids else None
        project = project_of(context, m)
        return {
            "id": m.mission_id, "name": m.name, "icon": m.icon, "summary": m.summary, "area": m.region,
            "difficulty": m.difficulty, "type": m.mission_type, "status": m.status,
            "from_mia": m.assigned_by == "mia", "abandon_reason": ABANDON_LABELS.get(m.abandon_reason),
            "reward_xp": m.reward_xp, "reward_credits": m.reward_credits, "skill_rewards": skill_rewards,
            "rewards_given": m.rewards_credited, "objectives": objectives, "done": done, "total": total,
            "percent": round(100 * done / total) if total else (100 if m.status == "completed" else 0),
            "ready": bool(total) and done == total and m.status == "active",
            "daily": m.recurring_kind == "daily", "weekly": m.recurring_kind == "weekly", "streak": streak,
            "party": [names.get(p, "someone") for p in m.participant_profile_ids],
            "my_part": {"done": mine[0], "total": mine[1]} if mine and mine[1] else None,
            "pathway": pathway_of.get(m.mission_id),
            "asset": {"id": asset.asset_id, "name": asset.name} if asset is not None else None,
            "task": task.title if task is not None else None, "unlocks_recipes": recipes,
            "trophies": [{"kind": t.get("kind", ""), "name": t.get("name", ""), "said": trophy_said(t)}
                         for t in m.trophies],
            "project": {"id": project.project_id, "name": project.name} if project is not None else None,
            "guide": guide_for(context, m) if m.status == "active" else None,
            "updated": (m.updated_at or m.created_at or "")[:10],
            "by": by_text(m.target_date or "", today),  # a goal's day (core/goals.py)
            "by_passed": bool(m.target_date) and m.target_date < today.isoformat() and m.status == "active",
            "values": {f.name: getattr(m, f.name) for f in RECORDS["mission"].fields},
        }

    mine = [m for m in missions.all_missions() if is_mine(m, pid)]
    since = (today - timedelta(days=RECENT_DAYS)).isoformat()
    cards = [card(m) for m in mine if m.status == "active" or (m.updated_at or "")[:10] >= since]
    order = {"HARD": 0, "NORMAL": 1, "EASY": 2}
    active = [c for c in cards if c["status"] == "active"]
    page["daily"] = [c for c in active if c["daily"] or c["weekly"]]
    page["active"] = sorted((c for c in active if not (c["daily"] or c["weekly"])),
                            key=lambda c: (not c["ready"], c["from_mia"], order.get(c["difficulty"], 1), c["name"].lower()))
    page["completed"] = sorted((c for c in cards if c["status"] == "completed"), key=lambda c: c["updated"], reverse=True)
    page["set_aside"] = sorted((c for c in cards if c["status"] == "abandoned"), key=lambda c: c["updated"], reverse=True)
    page["counts"] = {"active": len(page["active"]) + len(page["daily"]), "ready": sum(c["ready"] for c in active),
                      "completed": sum(1 for m in mine if m.status == "completed")}
    try:  # boss battles (DEC-0028): debts and the missions made into bosses
        from core.boss_battles import bosses

        page["bosses"] = bosses(context, today)
    except Exception:
        log.exception("Missions: bosses failed")
        page["bosses"] = {"active": [], "defeated": [], "missions_to_pick": []}
    try:  # questlines and seasons (DEC-0028): Missions → Quests
        from core.questlines import quests_section

        page["quests"] = quests_section(context, today)
    except Exception:
        log.exception("Missions: questlines failed")
        page["quests"] = {"available": False, "season": None, "active": [], "finished": [], "offers": []}
    page["forms"]["quest"] = {"noun": "questline", "id_param": "quest_id", "fields": [
        {"name": "name", "label": "Questline", "type": "text", "required": True, "options": [], "default": None},
        {"name": "icon", "label": "Icon (an emoji)", "type": "text", "required": False, "options": [], "default": "🗺️"},
        {"name": "chapters", "label": "Chapters, one per line (Title: objective; objective)", "type": "textarea",
         "required": True, "options": [], "default": None}]}
    from core.mission_trophies import KINDS, STATS

    page["forms"]["trophy"] = {"noun": "reward", "id_param": "mission_id", "fields": [
        {"name": "kind", "label": "Kind of reward", "type": "choice", "required": True, "options": list(KINDS),
         "default": "structure"},
        {"name": "name", "label": "What it is (Chicken coop, Wagon Wheel, Canning...)", "type": "text",
         "required": True, "options": [], "default": None}]}
    page["forms"]["count"] = {"noun": "objective", "id_param": "mission_id", "fields": [
        {"name": "stat", "label": "Count from your records", "type": "choice", "required": True,
         "options": list(STATS.values()), "default": "jars put up"},
        {"name": "target", "label": "How many", "type": "number", "required": True, "options": [], "default": None}]}
    page["forms"]["debt_payment"] = {"noun": "payment", "id_param": "debt_id", "fields": [
        {"name": "amount", "label": "How much you paid", "type": "money", "required": True, "options": [], "default": None}]}
    return page


def _pathway_steps(context, pid) -> dict:
    """mission id -> "Pathway name · step 2 of 5", for the person's active pathways."""
    pathways = getattr(context, "pathways", None)
    if pathways is None or not pid:
        return {}
    found = {}
    for progress in pathways.progress_for_profile(pid):
        pathway = pathways.get_pathway(progress.pathway_id)
        if pathway is not None and progress.status == "active" and progress.current_mission_id:
            found[progress.current_mission_id] = f"{pathway.name} · step {progress.current_step_index + 1} of {len(pathway.steps)}"
    return found


# ------------------------------------------------------------------ Skills


TREE_COL, TREE_ROW, TREE_BOX_W, TREE_BOX_H = 190, 64, 160, 44


def skill_tree(rows: list[dict], category: str) -> dict:
    """Pure logic. One category's skills as a tree to draw (the desktop's skill tree, with its prerequisite lines):
    a column per tier, the skills of a tier stacked in it, and a first column for prerequisites from other categories
    (marked `outside`); each box's x, y, name, whether it's unlocked or has XP; and a line from each prerequisite to
    the skill that needs it (`met` once the prerequisite has any XP, which is what unlocking asks). Sized to fit:
    {w, h, nodes, edges}; empty for a category with no prerequisite links."""
    by_id = {r["id"]: r for r in rows}
    mine = [r for r in rows if r["category"] == category]
    links = [(req, r["id"]) for r in mine for req in r.get("requires", []) if req in by_id]
    if not links:
        return {"w": 0, "h": 0, "nodes": [], "edges": []}
    outside = sorted({req for req, _ in links if by_id[req]["category"] != category}, key=lambda i: by_id[i]["name"])
    tiers = sorted({r["tier"] for r in mine})
    columns = ([outside] if outside else []) + [sorted((r["id"] for r in mine if r["tier"] == t),
                                                       key=lambda i: by_id[i]["name"].lower()) for t in tiers]
    nodes, at = [], {}
    for c, ids in enumerate(columns):
        for n, sid in enumerate(ids):
            r = by_id[sid]
            at[sid] = (c * TREE_COL, n * TREE_ROW)
            nodes.append({"id": sid, "name": r["name"], "x": c * TREE_COL, "y": n * TREE_ROW,
                          "unlocked": bool(r["unlocked"]), "started": r["total_xp"] > 0, "outside": sid in outside})
    edges = [{"from": req, "to": sid, "x1": at[req][0] + TREE_BOX_W, "y1": at[req][1] + TREE_BOX_H / 2,
              "x2": at[sid][0], "y2": at[sid][1] + TREE_BOX_H / 2, "met": by_id[req]["total_xp"] > 0}
             for req, sid in links]
    return {"w": (len(columns) - 1) * TREE_COL + TREE_BOX_W, "h": (max(len(c) for c in columns) - 1) * TREE_ROW + TREE_BOX_H,
            "box_w": TREE_BOX_W, "box_h": TREE_BOX_H, "nodes": nodes, "edges": edges}


def skills_page(context, today: Optional[date] = None) -> dict:
    """The data the Skills screen shows, assembled here (the web only draws it): each skill's level, status (locked, learning, demonstrated), what it
    needs (and its prerequisites' ids), the XP this week and its pathways; each category's tree (`skill_tree`); the one
    honest next step; counts; rewards; and recent achievements.
    """
    from core.skill_leveling import compute_skill_level_progress, next_honest_step

    today = today or date.today()
    skills = getattr(context, "skills", None)
    profile = _profile(context)
    pid = profile.profile_id if profile is not None else None
    page = {"available": skills is not None, "as_of": today.isoformat(), "me": level_block(profile)}
    if skills is None:
        return page
    definitions = skills.all_skills()
    totals = {d.skill_id: (skills.get_progress(pid, d.skill_id).total_xp if pid else 0) for d in definitions}
    by_id = {d.skill_id: d for d in definitions}
    focus = next_honest_step(definitions, totals) if pid else None
    pathways = getattr(context, "pathways", None)
    week_ago = today - timedelta(days=6)

    def pathway_rows(skill_id):
        rows = []
        for p in (pathways.pathways_for_skill(skill_id) if pathways is not None else []):
            status = pathways.status_for(pid, p.pathway_id) if pid else None
            step = p.steps[status.current_step_index] if status is not None and status.status == "active" \
                and status.current_step_index < len(p.steps) else None
            rows.append({"id": p.pathway_id, "name": p.name, "description": p.description, "steps": len(p.steps),
                         "status": status.status if status is not None else "not_started",
                         "step": status.current_step_index + 1 if step is not None else None,
                         "step_name": step.name if step is not None else None,
                         "first_step": p.steps[0].name if p.steps else None})
        return rows

    rows = []
    for d in definitions:
        level, into, needed = compute_skill_level_progress(totals[d.skill_id])
        unlocked = skills.is_unlocked(pid, d.skill_id) if pid else not d.prerequisite_skill_ids
        rows.append({
            "id": d.skill_id, "name": d.name, "icon": d.icon, "category": d.category, "tier": d.tier,
            "level": level, "xp_into_level": into, "xp_for_level": needed, "total_xp": totals[d.skill_id],
            "status": skills.capability_status(pid, d.skill_id) if pid else ("learning" if unlocked else "locked"),
            "unlocked": unlocked, "focus": d.skill_id == focus,
            "needs": [by_id[r].name if r in by_id else r for r in d.prerequisite_skill_ids],
            "requires": list(d.prerequisite_skill_ids),
            "this_week": skills.xp_earned_between(pid, d.skill_id, week_ago, today + timedelta(days=1)) if pid else 0,
            "pathways": pathway_rows(d.skill_id),
        })
    from core.skill_patterns import declining_categories, momentum_categories, untouched_interests

    interests = list(getattr(profile, "interests", []) or []) if profile is not None else []
    categories = skills.categories()
    # their windows end before the day given; counting today's work too
    tomorrow = today + timedelta(days=1)
    growing = set(momentum_categories(skills, pid, tomorrow)) if pid else set()
    declining = set(declining_categories(skills, pid, tomorrow)) if pid else set()
    untouched = set(untouched_interests(skills, profile)) if profile is not None else set()

    def trend(c):
        return "growing" if c in growing else "declining" if c in declining else "not started" if c in untouched else None

    page["categories"] = [{"name": c, "interest": c in interests, "trend": trend(c), "tree": skill_tree(rows, c)} for c in
                          [c for c in categories if c in interests] + [c for c in categories if c not in interests]]
    page["skills"] = sorted(rows, key=lambda r: (r["category"], r["tier"], r["name"]))
    page["focus"] = next(({"id": r["id"], "name": r["name"], "icon": r["icon"],
                           "to_next": r["xp_for_level"] - r["xp_into_level"]} for r in rows if r["focus"]), None)
    page["counts"] = {"skills": len(rows), "touched": sum(1 for r in rows if r["total_xp"] > 0),
                      "demonstrated": sum(1 for r in rows if r["status"] == "demonstrated"),
                      "unlocked": sum(r["unlocked"] for r in rows)}
    page["rewards"] = rewards_block(context, pid)
    notifications = getattr(context, "notifications", None)
    recent = [n for n in notifications.list_all() if n.source == "achievements"][:5] if notifications is not None else []
    page["achievements"] = [{"title": n.title, "message": n.message, "when": (n.created_at or "")[:10]} for n in recent]
    return page


def rewards_block(context, pid) -> dict:
    """Challenge chains (earned title, progress toward the next tier),
    hidden achievements found, prestige emblems. Read only."""
    from core.rewards_manager import CHALLENGE_CHAINS, STAT_DEFINITIONS, highest_unlocked_tier, next_locked_tier, \
        reward_progress_fraction

    rewards = getattr(context, "rewards", None)
    if rewards is None or not pid:
        return {"available": False, "chains": [], "hidden": [], "emblems": []}
    values = rewards.all_stat_values(pid)
    unlocked = set(rewards.unlocked_reward_ids(pid))
    stats = {s.stat_id: s for s in STAT_DEFINITIONS}
    chains = []
    for chain in CHALLENGE_CHAINS:
        stat = stats.get(chain.stat_id)
        earned, upcoming = highest_unlocked_tier(chain.tiers, unlocked), next_locked_tier(chain.tiers, unlocked)
        value = values.get(chain.stat_id, 0.0)
        chains.append({
            "stat": stat.name if stat else chain.chain_id, "icon": stat.icon if stat else "", "unit": stat.unit if stat else "",
            "value": round(value, 1),
            "earned": {"name": earned.name, "icon": earned.icon, **_rarity(earned.rarity_index)} if earned else None,
            "next": {"name": upcoming.name, "icon": upcoming.icon, "description": upcoming.description,
                     "threshold": upcoming.threshold, "percent": round(100 * reward_progress_fraction(value, upcoming.threshold)),
                     **_rarity(upcoming.rarity_index)} if upcoming else None,
            "maxed": upcoming is None,
        })
    hidden = [{"name": h.name, "icon": h.icon, "description": h.description, **_rarity(h.rarity_index)}
              for h in rewards.unlocked_hidden_achievements(pid)]
    return {"available": True, "chains": chains, "hidden": hidden, "emblems": rewards.prestige_rewards_for_profile(pid)}


# ------------------------------------------------------------------ Character


CREST_SYMBOLS = {"strength": "a hammer", "stamina": "a running stag", "vitality": "an oak leaf", "wisdom": "an open book",
                 "charisma": "two clasped hands", "craft": "an anvil with a gear"}


def crest_words(attributes: list, level: int) -> str:
    """Pure logic. What MIA paints for a person's crest, from their two strongest attributes (each its symbol) and
    their level (more ornate as it climbs): never a person or a face."""
    top = [a["key"] for a in sorted(attributes or [], key=lambda a: -float(a.get("value") or 0))[:2]
           if a.get("key") in CREST_SYMBOLS]
    symbols = " and ".join(CREST_SYMBOLS[k] for k in top) or "a rising star"
    finish = "gold filigree" if level >= 20 else "silver inlay" if level >= 10 else "bronze"
    return f"a shield bearing {symbols}, {finish}, deep blue and cyan glow"


def character_page(context, today: Optional[date] = None) -> dict:
    """The data the Character screen shows, assembled here (the web only draws it): the person's level, their
    lifetime stats, the collection of rewards by rarity, emblems, buffs, this week's Chronicle, the six attributes
    (a part that fails is logged and left empty), their top five skills, missions completed and the latest, and
    when they joined; their class, earned titles and guild ranks (`guilds_block`); and the crest on the portrait card (`crest`: the picture's address when MIA painted one, and
    the words she'd paint a new one from, `crest_words`).
    """
    from core.rarity import RARITY_NAMES
    from core.rewards_manager import STAT_DEFINITIONS

    today = today or date.today()
    profile = _profile(context)
    pid = profile.profile_id if profile is not None else None
    page = {"available": profile is not None, "as_of": today.isoformat(), "me": level_block(profile)}
    rewards = getattr(context, "rewards", None)
    if profile is None:
        return page
    if rewards is not None:
        values = rewards.all_stat_values(pid)
        page["stats"] = [{"icon": s.icon, "name": s.name, "unit": s.unit, "value": round(values.get(s.stat_id, 0.0), 1)}
                         for s in STAT_DEFINITIONS]
        entries = list(rewards.all_unlocked_tiers(pid)) + list(rewards.unlocked_hidden_achievements(pid))
        page["collection"] = [{"name": e.name, "icon": e.icon, "description": e.description, **_rarity(e.rarity_index)}
                              for e in sorted(entries, key=lambda e: (-e.rarity_index, e.name))]
        tally = [0] * len(RARITY_NAMES)
        for e in entries:
            tally[min(max(e.rarity_index, 0), len(tally) - 1)] += 1
        page["rarity"] = [{"rarity": i, "rarity_name": name, "count": tally[i]} for i, name in enumerate(RARITY_NAMES)]
        page["emblems"] = rewards.prestige_rewards_for_profile(pid)
    else:
        page.update(stats=[], collection=[], rarity=[], emblems=[])
    try:  # real character stats (DEC-0028)
        from core.buffs import buffs
        from core.character_stats import character_stats

        page["buffs"] = buffs(context, today)
        from core.chronicle import chronicle_page

        week = chronicle_page(context, today)["this_week"]
        page["chronicle"] = {k: week[k] for k in ("title", "dates", "name", "so_far")} | {"story": week["story"][:2]}
        page["attributes"] = character_stats(context, pid, today, page["buffs"])
    except Exception:
        log.exception("Character: stats failed")
        page.setdefault("buffs", [])
        page.setdefault("chronicle", None)
        page["attributes"] = []
    skills = getattr(context, "skills", None)
    if skills is not None:
        from core.skill_leveling import compute_skill_level_progress

        top = sorted(((compute_skill_level_progress(p.total_xp)[0], p.total_xp, skills.get_skill(p.skill_id))
                      for p in skills.progress_for_profile(pid)), key=lambda t: (-t[0], -t[1]))
        page["top_skills"] = [{"name": s.name, "icon": s.icon, "level": lvl} for lvl, _xp, s in top if s is not None][:5]
    missions = getattr(context, "missions", None)
    if missions is not None:
        from core.mission_actions import is_mine

        done = [m for m in missions.all_missions() if m.status == "completed" and is_mine(m, pid)]
        page["missions_completed"] = len(done)
        page["latest_missions"] = [{"name": m.name, "icon": m.icon, "when": (m.updated_at or "")[:10]}
                                   for m in sorted(done, key=lambda m: m.updated_at or "", reverse=True)[:5]]
    page["member_since"] = (profile.created_at or "")[:10]
    page["guilds"] = guilds_block(context)
    page["crest"] = _crest(context, page)
    return page


def guilds_block(context) -> dict:
    """The character sheet's guilds (docs/MISSION_SYSTEM.md sections 3 and 5, core/self_reliance.py): {class, titles
    (earned, by name), ranks [{guild, rank}] for each area started, highest first}; empty when the homestead's areas
    can't be read."""
    try:
        from core import self_reliance

        states = self_reliance.areas(context)
        ranks = [{"guild": s["guild"], "rank": s["rank"], "tier": s["tier"]} for s in states
                 if s.get("tier") and s.get("guild") and s.get("rank")]
        return {"class": self_reliance.life_class(states),
                "titles": [t["name"] for t in self_reliance.titles(states) if t["earned"]],
                "ranks": sorted(ranks, key=lambda r: (-r["tier"], r["guild"]))}
    except Exception:  # noqa: BLE001 - the sheet shows without its guilds
        log.exception("Character: the guilds couldn't be read")
        return {"class": "", "titles": [], "ranks": []}


def _crest(context, page: dict) -> dict:
    """The Character card's crest: the painting's address when there's one (and it's still in their pictures), the
    words for a new one, and whether MIA can paint here."""
    from core import person_settings

    art_id = person_settings.get(context, "character.crest", "") or ""
    store = getattr(context, "art", None)
    have = bool(art_id) and store is not None and store.path(art_id) is not None
    return {"image": f"/api/art/{art_id}/image" if have else "", "words": crest_words(page.get("attributes") or [],
                                                                                        (page.get("me") or {}).get("level", 1) or 1),
            "can_paint": store is not None}
