"""
core.personal_data
=====================

Each person's own MIA (2026-10-01, "People and ownership" in
docs/ROADMAP.md): MIA is built for any person or household, so what's
personal belongs to the person, not the device.

**Personal** (each profile's own folder, `data/profiles/<id>/`):
conversations, what MIA remembers about you, the private journal (each
person's own passphrase), notes, your reasons ("remember why") and their
monthly checkpoints, MIA's own message log and breaks
(core/communication_gate.py), and "remind me when we're back online".
Missions and skills were already per person (profile_id on each record).

Workouts, classes and notifications too (2026-10-01): a notification
raised on a person's view is theirs; the desktop shows a toast only for
whoever is signed in and the phone push goes only to that person's
phones.

**Household** (core/household_manager.py): maintenance, kitchen and
groceries, builds, rentals, inventory, chores, the document inbox, the
calendar, the budget and the rest of HOUSEHOLD_STORES are shared only
by the people in one household. The device's first household keeps the
main `data/` folder (the stores built at boot); any other household has
its own folder, `data/households/<id>/`.

How it works:
- Every personal store takes an optional `data_dir`; `stores_for(id)`
  builds (once) that person's set from their folder.
- `view(id)` is that person's AppContext: the shared services plus their
  own stores and their household's. Every Assistant tool already receives a context, so the phone
  server runs a phone user's turn on their view (core/phone_server.py,
  server/app.py), even while someone else is signed in at the desktop.
- `activate(id)` (on "profile.switched") puts the person's stores and
  their household's on the main context, so every screen shows their data.
  Joining or leaving a household ("household.changed") swaps the
  household half.
- **Moving existing data:** the first time, the files that used to be
  shared in `data/` move into the folder of the *first profile ever
  created* (the owner), whoever signs in first; a marker file records
  which files were claimed, so each moves once (files that became
  personal later, like workouts, are claimed then). Nothing is copied to
  anyone else.
"""

from __future__ import annotations

from core.data_root import DATA_DIR

import json
import shutil
from datetime import datetime
from pathlib import Path
from typing import Optional

from core.alarm_manager import AlarmManager
from core.budget_manager import BudgetManager
from core.net_worth_history import NetWorthHistory
from core.business_use import BusinessUseManager
from core.calendar_manager import CalendarManager
from core.classroom_manager import ClassroomManager
from core.communication_gate import CommunicationGate
from core.component_manager import ComponentManager
from core.conversation_manager import ConversationManager
from core.data_logger_manager import DataLoggerManager
from core.email_drafts import EmailDrafts
from core.energy_manager import EnergyManager
from core.expedition_manager import ExpeditionManager
from core.finance_manager import FinanceManager
from core.homestead_manager import HomesteadManager
from core.inbox_manager import InboxManager
from core.insight_manager import InsightManager
from core.intent_manager import IntentManager
from core.inventory_manager import InventoryManager
from core.job_manager import JobManager
from core.journal_manager import JournalManager
from core.kitchen_manager import KitchenManager
from core.ledger_manager import LedgerManager
from core.life_events import LifeEventLog, PersonalLifeEventLog
from core.links import LinkStore
from core.lite_capture_manager import LiteCaptureManager
from core.logger import get_logger
from core.maintenance_manager import MaintenanceManager
from core.material_manager import MaterialManager
from core.notification_manager import NotificationManager
from core.online_watch import OnlineReminders
from core.activity_watch import ActivityLog
from core.recall_index import RecallIndex
from core.reward_shop import RewardShop
from core.craft_recipes import CraftRecipeBook
from core.business_book import BusinessBook
from core.festival_finder import FestivalBook
from core.grow_lab import GrowLab
from core.security_cams import SecurityBook
from core.insurance import InsuranceBook
from core.flock import FlockBook
from core.obligations import ObligationBook
from core.freedom import FreedomLog
from core.boss_battles import BossBook
from core.work_dungeon import DungeonBook
from core.smart_closet import ClosetBook
from core.world_intel import WorldBook
from core.condition_watch import WatchList
from core.standing_reports import ReportList
from core.requirements import RequirementBook
from core.price_book import PriceBook
from core.focus_timer import FocusBook
from core.iou_book import IouBook
from core.taught_skills import SkillBook
from core.the_loop import LoopBook
from core.training_session import TrainingStore
from core.cooking_session import CookingStore
from core.trade_session import TradeStore
from core.failure_log import FailureLog
from core.answer_ratings import AnswerRatings
from core.connections import ConnectionBook
from core.direction import DirectionBook
from core.living_worlds import LivingWorldsBook
from core.response_style import StyleBook
from core.operating_journal import OperatingJournal
from core.recreation import RecreationLog
from core.paths import PathBook
from core.browser_routines import BrowserRoutines
from core.runs import RunBook
from core.shelf import Shelf
from core.teamwork import TeamworkBook
from core.step_plans import StepPlanBook
from core.plan_library import PlanLibrary
from core.project_plans import ProjectPlanBook
from core.inventions import InventionBook
from core.life_notes import LifeNotes
from core.gps_tracks import GpsTracks
from core.health_manager import HealthStore
from core.id_wallet import IdWallet
from core.art_studio import ArtStore
from core.turn_trace import TurnTraces
from core.saga import SagaMoments
from core.creations import Creations
from core.record_sets import RecordSets
from core.questlines import QuestBook
from core.world_map import WorldMap
from core.memory_vault import MemoryVault
from core.password_vault import PasswordVault
from core.places import Places
from core.plaid_manager import PlaidManager
from core.private_journal import PrivateJournalManager
from core.product_manager import ProductManager
from core.project_manager import ProjectManager
from core import region
from core.real_estate_manager import RealEstateManager
from core.relationships_manager import RelationshipsManager
from core.script_library_manager import ScriptLibraryManager
from core.task_manager import TaskManager
from core.textbook_manager import TextbookManager
from core.trip_manager import TripManager
from core.user_memory_manager import UserMemoryManager
from core.waypoint_manager import WaypointManager
from core.workout_manager import WorkoutManager
from core.fitness_manager import FitnessManager

log = get_logger(__name__)

# Where the formerly shared personal files used to live (moved once to
# the owner's folder). tests/conftest.py points this at a temp folder so
# a test run can never move anyone's real files.
_DATA_DIR = DATA_DIR
_CLAIM_MARKER = ".shared_data_claimed"


def _profiles_dir() -> Path:
    """The same folder ProfileManager keeps each profile's data in."""
    import core.profile_manager as profile_manager_module

    return profile_manager_module._DATA_PROFILES_DIR

# (AppContext attribute, store class), in construction order.
PERSONAL_STORES: tuple[tuple[str, type], ...] = (
    ("journal", JournalManager),
    ("intents", IntentManager),
    ("conversations", ConversationManager),
    ("user_memories", UserMemoryManager),
    ("private_journal", PrivateJournalManager),
    ("communication", CommunicationGate),
    ("online_reminders", OnlineReminders),
    ("activity", ActivityLog),  # the app and title in front of him (DEC-0197, Q-44)
    ("recall", RecallIndex),  # recall by meaning: refs and vectors only (DEC-0210, Q-71)
    ("reward_shop", RewardShop),
    ("boss_book", BossBook),
    ("dungeon", DungeonBook),
    ("closet", ClosetBook),  # Smart Closet (DEC-0162): their clothes and outfits
    ("world_intel", WorldBook),  # World Intelligence (DEC-0170): what they watch for and what it found
    ("condition_watches", WatchList),  # "tell me when..." in their own world (core/condition_watch.py)
    ("standing_reports", ReportList),  # "every Sunday tell me what's due" (core/standing_reports.py)
    ("prices", PriceBook),  # prices they've seen, per product (DEC-0172)
    ("focus", FocusBook),  # their focus timer and the time they kept (DEC-0306)
    ("ious", IouBook),  # money people owe them (DEC-0301)
    ("taught_skills", SkillBook),  # what they taught her, and how practised each is (DEC-0123)
    ("loop", LoopBook),
    ("training", TrainingStore),  # the live workout session (DEC-0055)
    ("cooking", CookingStore),  # the recipe being cooked in cook mode (DEC-0113)
    ("trade_session", TradeStore),  # the job or diagnosis being walked through (Trade Master, DEC-0149)
    ("failures", FailureLog),
    ("traces", TurnTraces),  # how each turn was answered (DEC-0067)
    ("saga_moments", SagaMoments),  # moments kept for MIA: The Chronicles (DEC-0084)
    ("creations", Creations),  # screens MIA made for this person (DEC-0091)
    ("my_record_sets", RecordSets),  # their own record sets (DEC-0089)
    ("ratings", AnswerRatings),  # 👍 and 👎 on her answers (DEC-0067)
    ("response_style", StyleBook),  # how they like MIA to answer, learned from A/B picks (DEC-0138)
    ("direction", DirectionBook),  # the standing values MIA holds and encourages (DEC-0141)
    ("living_worlds", LivingWorldsBook),  # their fictional universes, campaigns and characters (DEC-0134)
    ("connections", ConnectionBook),  # remarks that tie into things started weeks ago, raised once (2026-11-08)
    ("operating_journal", OperatingJournal),  # how they mean to operate, and how they do (DEC-0097)
    ("recreation", RecreationLog),  # games and sports played (DEC-0098)
    ("paths", PathBook),  # learning paths: guitar and anything else they learn, practice and checks (DEC-0112)
    ("browser_routines", BrowserRoutines),  # browser tasks they showed MIA, and how practised (DEC-0117)
    ("step_plans", StepPlanBook),  # plans across apps, done one step at a time (UI-7, REQ-FUN-220)
    ("shelf", Shelf),  # what they sent to their shelf, short-lived (UI-4, Q-43)
    ("teamwork", TeamworkBook),  # each project's workspace of entries and its teams of specialists (T2, DEC-0198)
    ("runs", RunBook),  # what MIA is running in steps for them, where each is, why each ended (DEC-0188, UI-1)
    ("life_notes", LifeNotes),  # what they promised, decided, want to try, set aside (DEC-0054)
    ("gps_tracks", GpsTracks),  # walks, rides and drives from GPX: where they went is theirs (DEC-0099)
    ("health", HealthStore),  # sleep, visits, medications and records, sealed at rest (DEC-0129)
    ("id_wallet", IdWallet),  # IDs, passports, insurance cards, registrations, sealed with their photos
    ("art", ArtStore),  # pictures MIA painted for them, and what from (DEC-0140)
    ("quest_book", QuestBook),
    ("world_map", WorldMap),
    ("memory_vault", MemoryVault),
    ("passwords", PasswordVault),
    ("freedom_log", FreedomLog),
    ("places", Places),
    ("workout", WorkoutManager),
    ("fitness", FitnessManager),
    ("classroom", ClassroomManager),
    ("notifications", NotificationManager),
    ("email_drafts", EmailDrafts),
    ("personal_life_events", PersonalLifeEventLog),
)

# Shared by the people in one household (core/household_manager.py), in
# the order the app builds them.
HOUSEHOLD_STORES: tuple[tuple[str, type], ...] = (
    ("calendar", CalendarManager),
    ("record_sets", RecordSets),  # the household's record sets (DEC-0089)
    ("alarms", AlarmManager),
    ("inventory", InventoryManager),
    ("plans", PlanLibrary),  # the Library's plans shelf: plans the household kept (core/plan_library.py)
    ("project_plans", ProjectPlanBook),  # plans made together, then missions (core/project_plans.py, T-0060)
    ("inventions", InventionBook),  # his homestead tech ideas, sketch to design (core/inventions.py)
    ("data_logger", DataLoggerManager),
    ("components", ComponentManager),
    ("materials", MaterialManager),
    ("products", ProductManager),
    ("jobs", JobManager),
    ("ledger", LedgerManager),
    ("craft_recipes", CraftRecipeBook),
    ("business", BusinessBook),
    ("festivals", FestivalBook),  # selling events found for the shop (core/festival_finder.py)
    ("grow_lab", GrowLab),
    ("security", SecurityBook),
    ("insurance", InsuranceBook),
    ("flock", FlockBook),
    ("obligations", ObligationBook),
    ("waypoints", WaypointManager),
    ("scripts", ScriptLibraryManager),
    ("expeditions", ExpeditionManager),
    ("trips", TripManager),
    ("projects", ProjectManager),
    ("requirements", RequirementBook),  # what each project needs (DEC-0172), beside the projects
    ("tasks", TaskManager),
    ("business_use", BusinessUseManager),
    ("textbooks", TextbookManager),
    ("inbox", InboxManager),
    ("finance", FinanceManager),
    ("homestead", HomesteadManager),
    ("lite_captures", LiteCaptureManager),
    ("maintenance", MaintenanceManager),
    ("insights", InsightManager),
    ("budget", BudgetManager),
    ("net_worth", NetWorthHistory),  # one net worth point a day, for Money's line (DEC-0113)
    ("real_estate", RealEstateManager),
    ("energy", EnergyManager),
    ("plaid", PlaidManager),
    ("kitchen", KitchenManager),
    ("relationships", RelationshipsManager),
    ("life_events", LifeEventLog),
    ("links", LinkStore),
)

# The files that used to live in the shared data/ folder, moved into the
# owner's folder once each. The first nine moved on 2026-10-01 together
# (an older marker without a "claimed" list means exactly those).
FIRST_LEGACY_FILES = (
    "journal_entries.json", "intents.json", "why_checkpoints.json", "conversations.json", "user_memories.json",
    "private_journal_keys.json", "private_journal.json", "communication_log.json", "online_reminders.json",
)
LEGACY_FILES = FIRST_LEGACY_FILES + (
    "workout_exercises.json", "workout_templates.json", "workout_sessions.json",
    "classroom_subjects.json", "classroom_courses.json", "classroom_lessons.json", "notifications.json",
)

# A person who keeps their money private gets these from their own folder
# instead of the household's (set_private_budget()).
PRIVATE_MONEY_STORES: tuple[tuple[str, type], ...] = (
    ("budget", BudgetManager),
    ("net_worth", NetWorthHistory),
    ("plaid", PlaidManager),
)

PERSONAL_ATTRIBUTES = tuple(attr for attr, _ in PERSONAL_STORES)
HOUSEHOLD_ATTRIBUTES = tuple(attr for attr, _ in HOUSEHOLD_STORES)


class ScopedView:
    """An AppContext with some stores of its own (`own`: the attributes it
    keeps), and everything else read live from the main context (so a
    model, voice or service set up later is seen too). Setting another
    attribute sets it on the main context."""

    def __init__(self, base, own: tuple[str, ...], **ids) -> None:
        """A person's (or a household's) view of the app: the shared context underneath, the store names this view owns,
        and ids such as profile_id or household_id set on it.
        """
        object.__setattr__(self, "_base", base)
        object.__setattr__(self, "_own", own)
        object.__setattr__(self, "_stores", {})
        for key, value in ids.items():
            object.__setattr__(self, key, value)

    def __getattr__(self, name):
        """A store this view owns, else whatever the shared context has under that name."""
        stores = object.__getattribute__(self, "_stores")
        if name in stores:
            return stores[name]
        return getattr(object.__getattribute__(self, "_base"), name)

    def __setattr__(self, name, value) -> None:
        """Setting a store this view owns keeps it on the view; anything else is set on the shared context."""
        if name in self._own:
            self._stores[name] = value
        else:
            setattr(self._base, name, value)


def PersonView(base, profile_id: str) -> ScopedView:
    """One person's AppContext: their own stores and their household's."""
    return ScopedView(base, PERSONAL_ATTRIBUTES + HOUSEHOLD_ATTRIBUTES, profile_id=profile_id)


class PersonalData:
    """Each person's own MIA: builds (once) each person's personal stores from data/profiles/<id>/, each household's
    shared stores from its folder, and a private budget for someone who keeps theirs apart; gives each person a
    view (their AppContext) and, on sign-in, puts their stores and their household's on the main context.
    """
    def __init__(self, context, profiles_dir: Optional[Path] = None, shared_dir: Optional[Path] = None) -> None:
        """Remembers where profiles' folders and the shared data are; nothing is built until someone is used."""
        self.context = context  # the main (desktop) context
        self.profiles_dir = Path(profiles_dir) if profiles_dir is not None else _profiles_dir()
        self.shared_dir = Path(shared_dir) if shared_dir is not None else _DATA_DIR
        self._personal: dict[str, dict] = {}  # profile_id -> their own stores
        self._households: dict[str, dict] = {}  # household_id -> its stores
        self._boot_household: Optional[dict] = None  # the stores built at boot: the first household's
        self._views: dict[str, ScopedView] = {}
        self._private: dict[str, dict] = {}  # profile_id -> their private budget and bank sync
        self.active_profile_id: Optional[str] = None

    # ------------------------------------------------------------------

    def folder(self, profile_id: str) -> Path:
        """A person's own folder (data/profiles/<id>/)."""
        return self.profiles_dir / profile_id

    def _household_manager(self):
        """The household manager, or None."""
        return getattr(self.context, "households", None)

    def household_stores(self, household_id: Optional[str]) -> dict:
        """The household's shared stores: the ones built at boot for the
        device's first household, built from its own folder for any other.
        Only stores this app has (the Core runtime builds fewer)."""
        if self._boot_household is None:  # before anything is swapped
            self._boot_household = {attr: getattr(self.context, attr, None) for attr in HOUSEHOLD_ATTRIBUTES}
            self._boot_household = {k: v for k, v in self._boot_household.items() if v is not None}
        households = self._household_manager()
        if households is None or not household_id:
            return self._boot_household
        folder = households.folder(household_id)
        if folder is None:
            return self._boot_household
        if household_id not in self._households:
            view = ScopedView(self.context, HOUSEHOLD_ATTRIBUTES, household_id=household_id)
            for attr, store in HOUSEHOLD_STORES:
                if attr in self._boot_household:
                    setattr(view, attr, store(view, data_dir=folder))
            self._households[household_id] = {attr: getattr(view, attr) for attr in self._boot_household}
            log.info("Loaded household %s's shared things.", household_id)
        return self._households[household_id]

    def _personal_stores(self, profile_id: str, view: ScopedView) -> dict:
        """A person's personal stores, built once from their folder (the first time, moving the owner's formerly shared
        files into it).
        """
        if profile_id not in self._personal:
            self._claim_shared_data_if_owner(profile_id)
            folder = self.folder(profile_id)
            for attr, store in PERSONAL_STORES:
                setattr(view, attr, store(view, data_dir=folder))
            self._personal[profile_id] = {attr: view._stores[attr] for attr in PERSONAL_ATTRIBUTES}
            log.info("Loaded personal data for profile %s.", profile_id)
        return self._personal[profile_id]

    def view(self, profile_id: str):
        """That person's AppContext: shared services, their own stores and
        their household's."""
        if profile_id not in self._views:
            view = PersonView(self.context, profile_id)
            households = self._household_manager()
            household_id = households.household_of(profile_id) if households is not None else None
            # Household first: a personal store built next may read it.
            for attr, store in self.household_stores(household_id).items():
                setattr(view, attr, store)
            for attr, store in self._personal_stores(profile_id, view).items():
                setattr(view, attr, store)
            # A private budget (and its bank sync) instead of the household's.
            if self.has_private_budget(profile_id):
                for attr, store in self._private_money(profile_id, view).items():
                    setattr(view, attr, store)
            object.__setattr__(view, "household_id", household_id)
            self._views[profile_id] = view
        return self._views[profile_id]

    # ------------------------------------------------------------------
    # A private budget (2026-10-01): one person's money kept apart from
    # the household's. Budget and bank sync come from the person's own
    # folder; everyone else keeps the shared ones.
    # ------------------------------------------------------------------

    def has_private_budget(self, profile_id: str) -> bool:
        """Whether this person keeps their budget private from the household (their budget.private setting)."""
        record = (self.context.config.get(f"profiles.{profile_id}") or {}) if getattr(self.context, "config", None) else {}
        return bool((record.get("settings") or {}).get("budget.private"))

    def _private_money(self, profile_id: str, view) -> dict:
        """A person's private budget and bank sync, built once from private_budget/ in their folder; its bank balances
        are kept out of the household's net worth.
        """
        if profile_id not in self._private:
            folder = self.folder(profile_id) / "private_budget"
            stores = {attr: store(view, data_dir=folder) for attr, store in PRIVATE_MONEY_STORES
                      if attr in (self._boot_household or {})}
            if "plaid" in stores:
                stores["plaid"].private = True  # keeps its balances out of the household's net worth
            self._private[profile_id] = stores
            log.info("Loaded a private budget for profile %s.", profile_id)
        return self._private[profile_id]

    def set_private_budget(self, profile_id: str, private: bool) -> None:
        """Turn a person's private budget on or off. Off keeps it saved;
        turning it on again brings it back."""
        record = dict(self.context.config.get(f"profiles.{profile_id}") or {})
        record["settings"] = {**(record.get("settings") or {}), "budget.private": bool(private)}
        self.context.config.set(f"profiles.{profile_id}", record)
        self.context.config.save()
        self._views.pop(profile_id, None)  # rebuilt with the right budget
        if profile_id == self.active_profile_id:
            self.activate(profile_id)
        publish = getattr(self.context.events, "publish", None)
        if publish is not None:
            publish("records.changed", action="budget.private")

    def stores_for(self, profile_id: str) -> dict:
        """A person's own stores, from their view."""
        view = self.view(profile_id)
        return dict(view._stores)

    def activate(self, profile_id: Optional[str]) -> None:
        """Put this person's stores and their household's on the main
        context (every screen)."""
        if not profile_id:
            return
        stores = self.stores_for(profile_id)
        known = self._all_stores()
        for attr, store in stores.items():
            previous = getattr(self.context, attr, None)
            if previous is not None and previous is not store and not any(previous is k for k in known):
                _close(previous)  # a boot-time store for personal data: stop it listening
            setattr(self.context, attr, store)
        self.active_profile_id = profile_id
        region.use_for(self.context)  # money in this person's currency (core/region.py)

    def watch(self, events) -> None:
        """Follow sign-ins: a switch, and a new profile made active
        (the setup wizard creates the first one that way, without a switch),
        and joining or leaving a household."""
        events.subscribe("profile.switched", self._on_switched)
        events.subscribe("profile.created", self._on_created)
        events.subscribe("household.changed", self._on_household_changed)
        events.subscribe("profile.deleted", self._on_deleted)

    def _on_switched(self, profile_id: str = "", **_kwargs) -> None:
        """On profile.switched: the newly signed-in person's stores go on the main context."""
        self.activate(profile_id)

    def _on_created(self, profile_id: str = "", **_kwargs) -> None:
        """On profile.created: when the new profile is the one signed in, activate it."""
        profiles = getattr(self.context, "profiles", None)
        active = profiles.get_active_profile() if profiles is not None else None
        if active is not None and active.profile_id == profile_id:
            self.activate(profile_id)

    def _on_household_changed(self, profile_id: str = "", **_kwargs) -> None:
        """On household.changed: rebuild that person's view with their new household, swap it in if they're signed in,
        and tell the screens records changed.
        """
        self._views.pop(profile_id, None)  # rebuilt with the new household's stores
        if profile_id and profile_id == self.active_profile_id:
            self.activate(profile_id)
            publish = getattr(self.context.events, "publish", None)
            if publish is not None:
                publish("records.changed", action="household.changed")

    def _on_deleted(self, profile_id: str = "", **_kwargs) -> None:
        """A deleted account's stores stop, so nothing writes into its
        archived (or erased) folder again."""
        for store in list(self._personal.pop(profile_id, {}).values()) + list(self._private.pop(profile_id, {}).values()):
            _close(store)
        self._views.pop(profile_id, None)
        if self.active_profile_id == profile_id:
            self.active_profile_id = None

    def activate_current(self) -> None:
        """Activates whoever is signed in now (at boot)."""
        profiles = getattr(self.context, "profiles", None)
        active = profiles.get_active_profile() if profiles is not None else None
        if active is not None:
            self.activate(active.profile_id)

    # ------------------------------------------------------------------
    # Undo (core/undo_log.py): a store re-read from its restored files
    # ------------------------------------------------------------------

    @staticmethod
    def registered_store_types() -> set:
        """Every store class in PERSONAL_STORES and HOUSEHOLD_STORES: what undo (core/undo_log.reload_stores) knows how
        to reload.
        """
        return {store for _attr, store in PERSONAL_STORES + HOUSEHOLD_STORES}

    def all_known_stores(self) -> list:
        """Every store built so far, so undo can reload whichever read a restored file."""
        return self._all_stores()

    def replace_store(self, old, new) -> None:
        """Swap a store everywhere it's referenced: the main context, every
        person's view, and the household and personal caches."""
        groups = [self._boot_household or {}] + list(self._personal.values()) + list(self._households.values())
        groups += list(self._private.values())
        groups += [view._stores for view in self._views.values()]
        for group in groups:
            for attr, store in list(group.items()):
                if store is old:
                    group[attr] = new
        for attr, value in list(vars(self.context).items()):
            if value is old:
                setattr(self.context, attr, new)
        _close(old)

    def _all_stores(self) -> list:
        """Every store built so far: the boot household's, each person's, each household's and each private budget."""
        stores = list((self._boot_household or {}).values())
        for group in list(self._personal.values()) + list(self._households.values()) + list(self._private.values()):
            stores.extend(group.values())
        return stores

    # ------------------------------------------------------------------
    # Moving the formerly shared files to the owner, once
    # ------------------------------------------------------------------

    def owner_profile_id(self) -> Optional[str]:
        """The device's first profile (the earliest created), whose folder receives the data that used to be shared."""
        profiles = getattr(self.context, "profiles", None)
        listed = profiles.list_profiles() if profiles is not None else []
        if not listed:
            return None
        # Stable sort: profiles made in the same second keep the order they
        # were created in (their order in the config).
        return sorted(listed, key=lambda p: p.created_at or "")[0].profile_id

    def _claim_shared_data_if_owner(self, profile_id: str) -> None:
        """The one-time move: when this is the owner and the files that used to live in data/ (LEGACY_FILES) haven't
        all been claimed, move each one not already in their folder there, and write a marker saying what moved (an
        unreadable marker counts as all claimed, so nothing moves twice).
        """
        marker = self.profiles_dir / _CLAIM_MARKER
        record = {}
        if marker.exists():
            try:
                record = json.loads(marker.read_text(encoding="utf-8"))
            except (OSError, ValueError):
                record = {"claimed": list(LEGACY_FILES)}  # unreadable: never risk moving twice
            claimed = set(record.get("claimed", FIRST_LEGACY_FILES))
            owner = record.get("profile_id")
        else:
            claimed, owner = set(), self.owner_profile_id()
        if profile_id != owner or claimed.issuperset(LEGACY_FILES):
            return
        folder = self.folder(profile_id)
        folder.mkdir(parents=True, exist_ok=True)
        moved = []
        for name in LEGACY_FILES:
            if name in claimed:
                continue
            source, target = self.shared_dir / name, folder / name
            if source.exists() and not target.exists():
                shutil.move(str(source), str(target))
                moved.append(name)
        self.profiles_dir.mkdir(parents=True, exist_ok=True)
        marker.write_text(json.dumps({"profile_id": profile_id, "claimed": list(LEGACY_FILES),
                                      "moved": list(record.get("moved", [])) + moved,
                                      "at": datetime.now().isoformat(timespec="seconds")}, indent=2), encoding="utf-8")
        if moved:
            log.info("Moved %d formerly shared personal file(s) to the owner's folder: %s", len(moved), ", ".join(moved))


def _close(store) -> None:
    """Closes a store that has a close(); a failure is logged, never breaks a sign-in."""
    close = getattr(store, "close", None)
    if callable(close):
        try:
            close()
        except Exception:  # never let cleanup break a sign-in
            log.exception("Closing %s failed.", type(store).__name__)


def view_for(context, profile_id: Optional[str]):
    """The context to run a person's turn on: their own view when personal
    data is set up, else the context itself (tests, single-store setups)."""
    personal = getattr(context, "personal_data", None)
    if personal is None or not profile_id:
        return context
    return personal.view(profile_id)
