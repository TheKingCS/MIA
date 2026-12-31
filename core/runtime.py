"""
core.runtime
==============

The MIA Runtime (DEC-0155; step 4 of
`docs/mia_os/preliminary/MIA_OS_INITIAL_IMPLEMENTATION_PLAN.md`): the whole
MIA, running with no window.

What it is:
- `build_services(context)`: the one place every core service is put on
  the context, in dependency order. Until 2026-11-15 this was inside the Qt
  window's `MIAApplication.__init__`, so the full MIA only existed while
  the desktop window did. The desktop now calls this too.
- `Runtime`: a MIA with no window. It takes the one-MIA-per-data-folder
  lock, builds the services, registers the full Assistant tool registry
  (`core.assistant_tools.AssistantTools`), runs the background schedule
  (`core.background_jobs.BackgroundJobs` on `core.scheduler.Scheduler`) on
  a thread, and starts the phone server when it's switched on
  (`core.phone_server.PhoneServer`). `health()` says how it's doing, with
  `stores_health()` (whether every store file reads) and the phone link.
- `python -m core.runtime` runs one until it's told to stop (Ctrl+C, or a
  service manager's stop): what a systemd user service on MIA OS or the Pi
  starts.

How it differs from `core/core_runtime.py`: that file builds a smaller,
hand-picked MIA (the phone app and a few tools still use it). This one is
the full MIA the desktop has, minus only what needs a window. The two will
be folded together once the phone runs this one.

What it doesn't do yet: no desktop window attaches to a running runtime
(step 5); nothing starts it automatically (step 6). The desktop app still
builds its own MIA in its own process, and the one-MIA lock keeps the two
from running on the same data folder at once.

Under systemd (MIA OS's `Type=notify` service, FW-04) she says when she's
ready, shows her readiness (started, core, models, all) as the service's
status, and pings the watchdog while her schedule runs (core/sd_notify.py).

Nothing here imports Qt, `gui/` or `modules/`.
"""

from __future__ import annotations

import threading
import time
from datetime import datetime
from typing import Optional

from core.actions import ActionCenter
from core.activity_log_manager import ActivityLogManager
from core.alarm_manager import AlarmManager
from core.avatar_manager import AvatarManager
from core.browser import Browsers
from core.budget_manager import BudgetManager
from core.business_use import BusinessUseManager
from core.calendar_manager import CalendarManager
from core.classroom_manager import ClassroomManager
from core.communication_gate import CommunicationGate
from core.component_manager import ComponentManager
from core.connectivity import ConnectivityMonitor
from core.conversation_manager import ConversationManager
from core.dashboard_widgets import DashboardWidgetRegistry
from core.data_logger_manager import DataLoggerManager
from core.device_framework import DeviceFramework
from core.device_help_manager import DeviceHelpManager
from core.discovery_manager import DiscoveryManager
from core.energy_manager import EnergyManager
from core.expedition_manager import ExpeditionManager
from core.finance_manager import FinanceManager
from core.homestead_manager import HomesteadManager
from core.household_manager import HouseholdManager
from core.inbox_mail import MailChecker, MailSettings, MailVault
from core.inbox_manager import InboxManager
from core.insight_manager import InsightManager
from core.intent_manager import IntentManager
from core.inventory_manager import InventoryManager
from core.job_manager import JobManager
from core.journal_manager import JournalManager
from core.kitchen_manager import KitchenManager
from core.ledger_manager import LedgerManager
from core.life_events import LifeEventLog
from core.links import LinkStore
from core.lite_capture_manager import LiteCaptureManager
from core.llm_manager import LLMManager
from core.maintenance_manager import MaintenanceManager
from core.map_tile_cache import MapTileCache
from core.material_manager import MaterialManager
from core.memory_manager import MemoryManager
from core.mission_manager import MissionManager
from core.module_manager import ModuleManager
from core.music_manager import MusicManager
from core.net_worth_history import NetWorthHistory
from core.notification_manager import NotificationManager
from core.ocr import OcrQueue
from core.online_watch import OnlineReminders
from core.pathway_manager import PathwayManager
from core.personal_data import PersonalData
from core.plaid_manager import PlaidManager
from core.plan_library import PlanLibrary
from core.project_plans import ProjectPlanBook
from core.power_manager import PowerManager
from core.private_journal import PrivateJournalManager
from core.product_manager import ProductManager
from core.profile_manager import ProfileManager
from core.project_manager import ProjectManager
from core.push_subscription_manager import PushSubscriptionManager
from core.real_estate_manager import RealEstateManager
from core.recurring_mission_manager import RecurringMissionManager
from core.reference_library_manager import ReferenceLibraryManager
from core.relationships_manager import RelationshipsManager
from core.rewards_manager import RewardsManager
from core.script_library_manager import ScriptLibraryManager
from core.search_manager import SearchManager
from core.skill_manager import SkillManager
from core.task_manager import TaskManager
from core.textbook_manager import TextbookManager
from core.trail_map_library import TrailMapLibrary
from core.trip_manager import TripManager
from core.undo_log import UndoLog
from core.usage_tracker import UsageTracker
from core.user_memory_manager import UserMemoryManager
from core.voice_manager import VoiceManager
from core.volume_manager import VolumeManager
from core.waypoint_manager import WaypointManager
from core.workout_manager import WorkoutManager
from core.workshop_machine import LaserEngraverMachine, WorkshopMachineRegistry
from core.app_context import AppContext
from core import data_root
from core.assistant_tools import AssistantTools
from core.background_jobs import JOBS, BackgroundJobs
from core.config_manager import ConfigManager
from core.event_bus import EventBus
from core.logger import get_logger
from core.scheduler import Scheduler

log = get_logger(__name__)


def build_services(context: AppContext) -> AppContext:
    """Puts every core service on the context, in dependency order (a store that reaches into another is built after
    it), ending with each person's own stores, the module manager (nothing discovered yet), search and the usage
    and help services (the plans made together among the stores, core/project_plans.py, and the festival finder's finds,
    core/festival_finder.py); a download of her
    offline packs left waiting goes on (core/offline_library.resume). The
    same for the desktop and the headless runtime; returns the context."""
    # ProfileManager needs the context to already exist (it reads/
    # writes config through it), so it's attached right after
    # construction rather than passed into AppContext's constructor.
    # Its __init__ also runs the legacy-user migration — see
    # core/profile_manager.py.
    context.profiles = ProfileManager(context)
    context.households = HouseholdManager(context)
    context.undo = UndoLog()
    # Propose → Approve → Execute → Record → Undo (core/actions.py).
    context.actions = ActionCenter()
    # MIA's own browser (DEC-0117): nothing starts until she's asked to open a page.
    context.browsers = Browsers(context)
    context.notifications = NotificationManager(context)
    # Mobile access, Phase 1 (2026-09-12) — cheap to construct
    # unconditionally like every other manager here; only the
    # opt-in server thread itself (_start_mobile_server(), called
    # from run()) is gated behind server.enabled.
    context.push_subscriptions = PushSubscriptionManager(context)
    context.calendar = CalendarManager(context)
    context.alarms = AlarmManager(context)
    context.journal = JournalManager(context)
    context.inventory = InventoryManager(context)
    context.data_logger = DataLoggerManager(context)
    context.components = ComponentManager(context)
    context.materials = MaterialManager(context)
    context.products = ProductManager(context)
    # Jobs references both materials and products
    # (consume_material()/produce_product()/total_cost() reach into
    # context.materials/context.products), so it's
    # constructed after both already are — same ordering precedent
    # as Trips/Waypoints/Inventory in core/application.py.
    context.jobs = JobManager(context)
    # Ledger references products (record_sale() reaches into
    # context.products), so it's constructed after products
    # already is, same ordering precedent as above.
    context.ledger = LedgerManager(context)
    from core.craft_recipes import CraftRecipeBook

    context.craft_recipes = CraftRecipeBook(context)  # crafting recipes (DEC-0030)
    from core.business_book import BusinessBook

    context.business = BusinessBook(context)  # quotes, customers, orders (DEC-0030)
    from core.festival_finder import FestivalBook

    context.festivals = FestivalBook(context)  # selling events found for his shop (core/festival_finder.py)
    from core.grow_lab import GrowLab

    context.grow_lab = GrowLab(context)  # the grow lab (DEC-0030)
    from core.security_cams import SecurityBook

    context.security = SecurityBook(context)  # cameras (DEC-0033)
    from core.security_log import SecurityLog

    context.security_log = SecurityLog()  # who signed in from where (docs/SECURITY.md step 3)
    from core.security_log import on_account_change

    # A password or email changed at the desktop is logged too (the web logs its own with the device).
    context.events.subscribe("profile.password_changed", on_account_change(context, "password_changed"))
    context.events.subscribe("profile.email_changed", on_account_change(context, "email_changed"))
    from core import progress_history

    progress_history.subscribe(context)  # a prestige or reward unlocked, kept in that person's history
    from core.insurance import InsuranceBook

    context.insurance = InsuranceBook(context)  # the insurance check-up (DEC-0034)
    from core.flock import FlockBook

    context.flock = FlockBook(context)  # chickens (DEC-0037)
    from core.record_sets import RecordSets

    context.record_sets = RecordSets(context)  # the household's record sets (DEC-0089)
    from core.obligations import ObligationBook

    context.obligations = ObligationBook(context)  # tax and compliance deadlines (DEC-0040)
    context.reference_library = ReferenceLibraryManager(context)
    try:  # a download of her offline packs left waiting goes on (core/offline_library.py)
        from core.offline_library import resume

        resume(context, context.reference_library.root_path)
    except Exception:  # noqa: BLE001 - the library is never why she can't start
        pass
    # The Library's plans shelf: built-in plans, kept ones, and plan files (core/plan_library.py).
    context.plans = PlanLibrary(context)
    context.project_plans = ProjectPlanBook(context)  # plans made together, then missions (T-0060)
    context.llm = LLMManager(context)
    # Online/offline awareness — first check starts now in the
    # background; see core/connectivity.py.
    context.connectivity = ConnectivityMonitor(context)
    context.connectivity.refresh_async()
    context.online_reminders = OnlineReminders(context)
    context.voice = VoiceManager(context)
    context.waypoints = WaypointManager(context)
    context.power = PowerManager(context)
    context.volume = VolumeManager(context)
    context.devices = DeviceFramework(context)
    context.scripts = ScriptLibraryManager(context)
    # Trips references waypoints/inventory/journal, so it's
    # constructed after all three are already on the context.
    context.expeditions = ExpeditionManager(context)
    context.trips = TripManager(context)
    context.projects = ProjectManager(context)
    context.intents = IntentManager(context)
    context.tasks = TaskManager(context)
    # Memories is read-only aggregation over Expeditions/Trips/
    # Waypoints/Journal, so it's constructed after all four are
    # already on the context, same reasoning as Trips above.
    context.memories = MemoryManager(context)
    # "My Hero's Path" — constructed before Missions since
    # _credit_mission_rewards() now optionally credits skill XP
    # through it (Mission.skill_rewards).
    context.skills = SkillManager(context)
    # Missions references trips (for the trip_duration_hours metric
    # type) and skills (for skill_rewards crediting), so it's
    # constructed after both already are.
    context.missions = MissionManager(context)
    # Mission Pathways — subscribes to Missions' new
    # "mission.completed" event at construction, so it must be
    # constructed after context.missions already exists (the
    # subscription itself doesn't need Missions to exist yet, but
    # this ordering matches every other "reacts to X" manager's
    # own construction-order convention).
    context.pathways = PathwayManager(context)
    # Recurring Missions — same "subscribes to mission.completed at
    # construction" ordering rule as Pathways just above.
    context.recurring_missions = RecurringMissionManager(context)
    from core import upkeep_missions

    upkeep_missions.wire(context)  # DEC-0153: an upkeep mission done marks its upkeep done
    # Discovery references skills/projects/intents/missions (all
    # read-only, to build its generation prompt), so it's
    # constructed after all four already are — same reasoning as
    # Pathways above.
    context.discovery = DiscoveryManager(context)
    context.conversations = ConversationManager(context)
    context.user_memories = UserMemoryManager(context)
    context.private_journal = PrivateJournalManager(context)
    context.communication = CommunicationGate(context)
    context.business_use = BusinessUseManager(context)
    context.ocr = OcrQueue(context)
    context.textbooks = TextbookManager(context)
    context.inbox = InboxManager(context)
    context.inbox_mail = MailChecker(context.inbox, MailSettings(context), MailVault())
    context.dashboard_widgets = DashboardWidgetRegistry(context)
    context.avatar = AvatarManager(context)
    context.finance = FinanceManager(context)
    context.homestead = HomesteadManager(context)
    from core.greenhouse_link import GreenhouseLink

    context.greenhouse_link = GreenhouseLink(context)  # "take over the greenhouse" (DEC-0150)
    context.lite_captures = LiteCaptureManager(context)
    context.maintenance = MaintenanceManager(context)
    context.insights = InsightManager(context)
    context.budget = BudgetManager(context)
    context.net_worth = NetWorthHistory(context)
    context.real_estate = RealEstateManager(context)
    context.energy = EnergyManager(context)
    from core.sensors import SensorStore

    context.sensors = SensorStore(context)  # sensors that send their own readings (core/sensors.py)
    context.plaid = PlaidManager(context)
    context.map_tiles = MapTileCache(context)
    context.trail_maps = TrailMapLibrary(context)
    context.music = MusicManager(context)
    context.kitchen = KitchenManager(context)
    context.workout = WorkoutManager(context)
    # Rewards — reads real stat data from maintenance/missions/workout
    # and unlocks against context.profiles, so it's constructed last
    # among those four (see core/rewards_manager.py's own docstring).
    context.rewards = RewardsManager(context)
    context.relationships = RelationshipsManager(context)
    context.classroom = ClassroomManager(context)
    # What happened (core/life_events.py): the household's history.
    context.life_events = LifeEventLog(context)
    # How things relate (core/links.py): the household's stated links.
    context.links = LinkStore(context)
    # Each person's own things and their household's shared things
    # (core/personal_data.py): swapped in on every sign-in. After every
    # store above, so the device's first household keeps those.
    context.personal_data = PersonalData(context)
    context.personal_data.watch(context.events)
    context.personal_data.activate_current()
    context.workshop_machines = WorkshopMachineRegistry(context)
    # Registered by default so the registry has something real to
    # demonstrate end-to-end — it's a stub (no real driver), not a
    # working device, see core/workshop_machine.py's docstring.
    context.workshop_machines.register(LaserEngraverMachine())
    context.module_manager = ModuleManager(context)
    context.search = SearchManager(context)
    context.device_help = DeviceHelpManager(context)
    context.activity_log = ActivityLogManager(context)
    context.usage_tracker = UsageTracker(context)
    # module_manager.all is stored as a callable, not called now — it's
    # still empty until context.module_manager.discover() runs later in
    # the boot sequence (run()'s boot_steps), and device_help/
    # activity_log only invoke it lazily on their own first use anyway.
    context.device_help.register_module_lister(context.module_manager.all)
    context.activity_log.register_module_lister(context.module_manager.all)
    context.device_help.register_reference_library(context.reference_library)
    return context


STUCK_SECONDS = 1800  # a schedule that hasn't come round for this long is stuck: the watchdog's ping stops


def stores_health(data_dir=None) -> dict:
    """Whether MIA's stores read, for the health report (D-021): how many store files (every .json under the data
    folder but hidden ones), how many of them are sealed (DEC-0126: checked only as sealed, never opened here, so a
    look has no side effect), and the plain ones that aren't valid JSON, by their path in the data folder. `state` is
    "ok" or "unreadable"."""
    import json as _json
    from pathlib import Path

    from core.at_rest import is_sealed
    from core.data_root import DATA_DIR

    root = Path(data_dir) if data_dir is not None else DATA_DIR
    files, sealed, unreadable = 0, 0, []
    for path in sorted(root.rglob("*.json")) if root.is_dir() else []:
        if any(part.startswith(".") for part in path.relative_to(root).parts):
            continue
        files += 1
        try:
            text = path.read_text(encoding="utf-8")
            if is_sealed(text):
                sealed += 1
                continue
            _json.loads(text)
        except (OSError, ValueError):
            unreadable.append(path.relative_to(root).as_posix())
    return {"state": "unreadable" if unreadable else "ok", "files": files, "sealed": sealed, "unreadable": unreadable}


def _sync_health(context) -> dict:
    """The phone link for the health report: linked or not, the last sync and any problem (core/sync.status); a
    status that can't be read says so."""
    try:
        from core.sync import status

        found = status(context)
        return {"linked": bool(found.get("linked")), "last": found.get("last", ""), "problem": found.get("problem", "")}
    except Exception as exc:  # noqa: BLE001 - the report says it couldn't tell, never breaks
        return {"linked": None, "last": "", "problem": f"couldn't read the sync status: {type(exc).__name__}"}


class Runtime(BackgroundJobs, AssistantTools):
    """A whole MIA with no window: every service, the full tool registry, the background schedule and the phone
    server (see the module's opening)."""

    def __init__(self, config: Optional[ConfigManager] = None, events: Optional[EventBus] = None,
                 take_lock: bool = True) -> None:
        """Builds MIA without starting anything: the one-MIA lock for this data folder (RuntimeError when another MIA
        holds it), a restore chosen before the restart, the sweep of every temporary file a forced stop left part way
        through a save (core/atomic_write.sweep_leftovers; nothing else can be writing then), the config, the event bus, the store lock, every service,
        the tools and the schedule. `take_lock=False` is for tests on a temporary folder."""
        from core import instance_lock
        from core.backup_manager import apply_pending_restore
        from core.store_lock import StoreLock

        if take_lock:
            if not instance_lock.acquire():
                raise RuntimeError("MIA is already running on this data folder.")
            apply_pending_restore()  # before anything has read its files
            from core.atomic_write import sweep_leftovers

            sweep_leftovers(older_than=0)  # a forced stop's half-saved temp files: under the lock nothing else writes (D-020)
        context = AppContext(config=config or ConfigManager(), events=events or EventBus())
        context.store_lock = StoreLock()  # shared with the phone server (server/app.py)
        build_services(context)
        BackgroundJobs.__init__(self, context, context.module_manager)
        self._register_assistant_actions()
        self.scheduler = Scheduler(lock=context.store_lock)
        self.schedule(self.scheduler)
        context.scheduler = self.scheduler
        context.runtime = self
        self.started_at = ""
        self._started = 0.0
        self._stop = threading.Event()
        self._thread: Optional[threading.Thread] = None

    def start(self, serve: bool = True) -> None:
        """Starts the schedule on its own thread and, with `serve`, the phone server when it's switched on
        (server.enabled). A phone server that can't start is logged and doesn't stop the rest. In MIA's own desktop
        session (`MIA_DESKTOP_SESSION_FILE` set), her server starts on 127.0.0.1 and the session file is written for
        her shell (tried again later when her server couldn't start: `_keep_session`), with her apps' desktop entries
        and, once, the eight destinations on his desktop (core/desktop_entries.py, D4), and her notifications shown in
        his desktop's tray too (core/desktop_notify.py, D5), and her folder in his file manager's sidebar
        (core/desktop_places.py, D6; tried again until his Places file appears: `_keep_place`). Once up, she tells systemd she's ready (`READY=1`, core/sd_notify.py)."""
        if self._thread is not None:
            return
        self.started_at = datetime.now().isoformat(timespec="seconds")
        self._started = time.monotonic()
        self._stop.clear()
        with self.context.store_lock:
            try:  # a mission already overdue is assigned now, not in five minutes (as the desktop does at boot)
                self._check_mission_auto_assignment()
            except Exception:  # noqa: BLE001 - never stops the start
                log.exception("The first mission check failed.")
        self._thread = threading.Thread(target=self.scheduler.run_forever, args=(self._stop,), name="mia-schedule",
                                        daemon=True)
        self._thread.start()
        if serve:
            try:
                from core.phone_server import PhoneServer

                self.context.phone_server = PhoneServer(self.context)
                if self.context.phone_server.enabled:
                    self.context.phone_server.start()
            except Exception:  # noqa: BLE001 - the schedule runs with or without the phone
                log.exception("The phone server couldn't start.")
        if serve:  # in MIA's own desktop session: where her shell finds her (core/desktop_session.py, FW-03)
            from core import desktop_session

            where = desktop_session.path_from_env()
            if where is not None:
                self._session_written = desktop_session.write(self.context, where)
                from core import desktop_entries  # her apps in his start menu, the destinations on his desktop (D4)

                desktop_entries.write_for_session(self.context)
                from core import desktop_notify  # her notifications in his desktop's tray too (D5)

                desktop_notify.install(self.context)
                from core import desktop_places  # her folder in his file manager's sidebar (D6)

                self._place_added = desktop_places.write_for_session(self.context)
        log.info("The MIA Runtime is up: %d services, %d tools, %d scheduled jobs.", len(self.services()),
                 len(self.context.assistant_actions._actions), len(JOBS))
        from core import sd_notify

        sd_notify.notify("READY=1", f"STATUS=MIA is up ({self.readiness()})")  # systemd: Type=notify (FW-04)

    def stop(self) -> None:
        """Stops the schedule (waiting for a job in progress, up to 30 seconds) and the phone server, and removes the
        desktop session file (its token ends with the server)."""
        self._stop.set()
        from core import desktop_session

        desktop_session.clear(desktop_session.path_from_env())
        if self._thread is not None:
            self._thread.join(timeout=30)
            self._thread = None
        server = getattr(self.context, "phone_server", None)
        if server is not None:
            try:
                server.stop()
            except Exception:  # noqa: BLE001 - stopping is best effort
                log.exception("The phone server didn't stop cleanly.")

    def services(self) -> list[str]:
        """The names of the services on the context (the fields that hold one)."""
        from dataclasses import fields

        return sorted(f.name for f in fields(self.context) if getattr(self.context, f.name, None) is not None)

    def health(self) -> dict:
        """How this MIA is doing: whether the schedule is running, since when and for how long, each job's record
        (core.scheduler.Scheduler.status), how many jobs have failed or never run, whether the model answers, and
        whether the phone server is up, where her files are (core/data_root.describe), and what she's easing off and why
        (core/homeostasis.py), how far up she is (`readiness`), whether every store file reads (`stores_health`) and
        whether the phone is linked and when it last synced (`sync`). For /api/runtime/health and Diagnostics."""
        jobs = self.scheduler.status()
        running = self._thread is not None and self._thread.is_alive()
        llm = getattr(self.context, "llm", None)
        try:
            model = bool(llm is not None and llm.is_available())
        except Exception:  # noqa: BLE001 - a model that can't be asked isn't available
            model = False
        server = getattr(self.context, "phone_server", None)
        return {
            "stores": stores_health(), "sync": _sync_health(self.context),  # the database and sync lines (C15-T01)
            "running": running, "started_at": self.started_at,
            "uptime_seconds": round(time.monotonic() - self._started) if running else 0,
            "jobs": jobs, "jobs_failing": [j["name"] for j in jobs if j["last_error"]],
            "services": len(self.services()), "tools": len(self.context.assistant_actions._actions),
            "model_available": model, "phone_server": bool(server is not None and getattr(server, "running", False)),
            "window": False, "home": data_root.describe(),
            "homeostasis": self.homeostasis.report(),  # what isn't clear and what's waiting (DEC-0173)
            "readiness": self.readiness(),  # started, core, models or all (core/sd_notify.py, FW-04)
        }

    def readiness(self, quick: bool = False) -> str:
        """How far up she is (core/sd_notify.READINESS): started, core (stores and schedule), models (the model
        server answers), all (and the phone server, where it's switched on). `quick` asks nothing of the model
        server: it uses what the last full look found."""
        from core import sd_notify

        running = self._thread is not None and self._thread.is_alive()
        if quick:  # the main loop's status line: never a network call there (it would delay the watchdog's ping)
            models = bool(getattr(self, "_models_up", False))
        else:
            llm = getattr(self.context, "llm", None)
            try:
                models = bool(llm is not None and llm.is_available())
            except Exception:  # noqa: BLE001 - a model that can't be asked isn't up
                models = False
            self._models_up = models
        server = getattr(self.context, "phone_server", None)
        wanted = bool(server is not None and getattr(server, "enabled", False))
        return sd_notify.level(running, models, wanted, bool(server is not None and getattr(server, "running", False)))

    def _tell_systemd(self, now: float, state: dict) -> None:
        """From the main loop: the watchdog's ping while her schedule is turning, and her readiness as the service's
        status every 30 seconds. The ping stops when the schedule's thread has died or hasn't come round for
        `STUCK_SECONDS` (a job that never returns), so systemd restarts her; and when this loop itself hangs.
        Nothing here waits on the network."""
        from core import sd_notify

        every = state.setdefault("every", sd_notify.watchdog_seconds())
        alive = (self._thread is not None and self._thread.is_alive()
                 and now - getattr(getattr(self, "scheduler", None), "beat", now) < STUCK_SECONDS)
        if every and alive and now - state.get("pinged", 0.0) >= every:
            sd_notify.notify("WATCHDOG=1")
            state["pinged"] = now
        if now - state.get("said", 0.0) >= 30:
            sd_notify.notify(f"STATUS=MIA is up ({self.readiness(quick=True)})")
            state["said"] = now

    def _keep_session(self, now: float, state: dict) -> None:
        """In MIA's own desktop session: when the session file couldn't be written at the start (her server's port
        was busy), her server is tried again every 30 seconds and the file written once it's up, so her shell's
        "Try again" finds her."""
        if getattr(self, "_session_written", True) or now - state.get("session_tried", 0.0) < 30:
            return
        state["session_tried"] = now
        from core import desktop_session

        where = desktop_session.path_from_env()
        if where is not None:
            self._session_written = desktop_session.write(self.context, where)

    def _keep_place(self, now: float, state: dict) -> None:
        """On his desktop: his Places file only appears once his file manager first runs, so until her folder is in
        it (core/desktop_places.py, D6) she looks again every 30 seconds and adds it then."""
        if getattr(self, "_place_added", True) or now - state.get("place_tried", 0.0) < 30:
            return
        state["place_tried"] = now
        from core import desktop_places

        self._place_added = desktop_places.write_for_session(self.context)

    def run_until_stopped(self) -> None:
        """Starts, then waits for Ctrl+C or a stop signal (SIGTERM, what a service manager sends), telling systemd
        each second what it should hear (`_tell_systemd`) and trying again for her desktop session's file when it
        couldn't be written (`_keep_session`) and for her Place in his file manager until it's there
        (`_keep_place`), and stops."""
        import signal

        def asked(*_args) -> None:
            """A stop was asked for."""
            self._stop.set()
        for name in ("SIGTERM", "SIGINT"):
            try:
                signal.signal(getattr(signal, name), asked)
            except (ValueError, OSError, AttributeError):  # not the main thread, or not on this system
                pass
        self.start()
        told: dict = {"said": time.monotonic()}
        try:
            while not self._stop.wait(1.0):
                self._tell_systemd(time.monotonic(), told)
                self._keep_session(time.monotonic(), told)
                self._keep_place(time.monotonic(), told)
        finally:
            self.stop()
            log.info("The MIA Runtime has stopped.")


def main() -> int:
    """`python -m core.runtime`: runs MIA with no window until told to stop. 1 when another MIA already holds this
    data folder; 3 when her sealed files can't be opened here (`at_rest.start_problem`): with no screen to say so,
    she doesn't start over stores that would come up empty."""
    from core import at_rest

    locked = at_rest.start_problem()
    if locked:
        log.error("The MIA Runtime didn't start: %s", locked)
        print(locked)
        return 3
    try:
        runtime = Runtime()
    except RuntimeError as problem:
        print(problem)
        return 1
    runtime.run_until_stopped()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
