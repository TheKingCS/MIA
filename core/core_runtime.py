"""
core.core_runtime
===================

Builds the `AppContext` and curated Assistant action registry for
**headless MIA Core** — docs/VISION.md's 2026-07-15 "Core drops its GUI
entirely" split. Core is a voice-first, screen-free runtime (the Pi 5 +
AI HAT+2 Receiver hardware, docs/HARDWARE.md): push-to-talk button in,
speech out, no `gui/`/`modules/` construction at all. Home
(`core/application.py`'s `MIAApplication`) is the only place the full
PySide6 desktop shell — and its much larger Assistant action registry —
lives.

**Deliberately gui-free**: nothing in this file imports `PySide6` or
`gui.*`, directly or transitively, so a Core deployment never needs
Qt/PySide6 installed at all (a real footprint concern on the Pi 5's
constrained storage/RAM, not just architectural tidiness — see the
memory of the 2026-07-17/18 Pi5 bring-up session's "the pi5 doesn't
need everything that MIA Home needs" correction). `core/module_manager.py`
is still constructed below (cheap — it doesn't import anything from
`modules/` until `.discover()` runs, and this file never calls that),
so `context.module_manager`-dependent handlers (just `open_module`,
which Core's own registry below doesn't even register) degrade
gracefully instead of crashing, same as every other "hardware/feature
not present here" case in this codebase.

**Curated, not full parity, Assistant action registry.** Every handler
in `core/application.py`'s `_register_assistant_actions()` is a
`@staticmethod` — a pure function of `(context, arguments)` with zero
dependency on `MIAApplication` itself (confirmed while scoping this
file) — which is what makes it safe to reuse a subset of that same
logic here without importing `core.application` (and its gui.* imports)
at all. Rather than transcribing all ~65 actions, this file registers
the smaller slice that actually makes sense for a screen-free personal
voice companion: alarms, notes, inventory, calendar, waypoints,
missions, recent activity/system health/power status. Left out
deliberately, not by oversight:
- `open_module`/`set_theme`/anything GUI-navigation-only — there's no
  screen to navigate.
- Workshop/Field Kit/Maps/Project Manager/Expedition-trip-detail
  actions — genuinely Home-desktop-scoped surfaces (production
  pipelines, device flashing, cartography, kanban boards); nothing
  about the hardware forces this, it's a real product-scope call that
  can be revisited once this first slice is validated against actual
  use on the Pi.
- `get_sun_moon_info` — its handler imports `modules.navigation.module`
  for `format_sun_moon_summary()`, which would drag a `modules/`/PySide6
  import into a supposedly gui-free process; worth moving that helper
  into `core/` before adding it here, not silently skipping forever.
Handler bodies below are intentionally short, independent copies of
their `core/application.py` counterparts (same pattern as
`tests/run_module.py` already being its own independent AppContext
wiring point) — see that file if these two ever need to be reconciled.
"""

from __future__ import annotations

import re

from core.activity_log_manager import ActivityLogManager
from core.usage_tracker import UsageTracker
from core.alarm_manager import AlarmManager
from core.app_context import AppContext
from core.assistant_actions import AssistantAction
from core.calendar_manager import CalendarManager
from core.config_manager import ConfigManager
from core.connectivity import ConnectivityMonitor, connectivity_action
from core.device_help_manager import DeviceHelpManager
from core.event_bus import EventBus
from core.expedition_manager import ExpeditionManager
from core.inventory_manager import InventoryManager
from core.journal_manager import JournalManager
from core.llm_manager import LLMManager
from core.logger import get_logger
from core.memory_manager import MemoryManager
from core.mission_manager import METRIC_TYPES as MISSION_METRIC_TYPES, MissionManager
from core.pathway_manager import PathwayManager
from core.discovery_manager import DiscoveryManager
from core.skill_manager import SkillManager
from core.module_manager import ModuleManager
from core.notification_manager import NotificationManager
from core.power_manager import PowerManager
from core.household_manager import HouseholdManager
from core.undo_log import UndoLog
from core.profile_manager import ProfileManager
from core.reference_library_manager import ReferenceLibraryManager
from core.system_health import format_system_health, read_system_health
from core.trip_manager import TripManager
from core.user_memory_manager import UserMemoryManager
from core.private_journal import PrivateJournalManager
from core.talk_it_out import register_journal_actions
from core.voice_manager import VoiceManager
from core.waypoint_manager import WAYPOINT_CATEGORIES, WaypointManager
from core.assistant_why_actions import register_why_actions
from core.assistant_direction_actions import register_direction_actions
from core.assistant_answer_style_actions import register_answer_style_actions
from core.assistant_world_actions import register_world_actions
from core.assistant_business_view_actions import register_business_view_actions
from core.assistant_connection_actions import register_connection_actions
from core.assistant_self_actions import register_capability_actions, register_self_actions
from core.assistant_cooking_actions import register_cooking_actions
from core.assistant_household_actions import register_household_actions
from core.assistant_lab_actions import register_lab_actions
from core.assistant_notification_actions import register_notification_actions
from core.assistant_achievement_actions import register_achievement_actions
from core.mission_trophy_actions import register_mission_trophy_actions
from core.youtube_actions import register_youtube_actions
from core.repertoire_actions import register_repertoire_actions
from core.canning_fix import register_canning_fix_actions
from core.greenhouse_adjust import register_greenhouse_adjust_actions
from core.outage_actions import register_outage_actions
from core.utility_bills import register_utility_bill_actions
from core.heat_cost import register_heat_cost_actions
from core.weight_said import register_weight_said_actions
from core.meals_said import register_meals_said_actions
from core.egg_sales import register_egg_sales_actions
from core.money_periods import register_money_made_actions
from core.maple_syrup import register_maple_syrup_actions
from core.side_start import register_side_start_actions
from core.week_fit import register_week_fit_actions
from core.livestock_sums import register_livestock_actions
from core.garden_facts import register_garden_fact_actions
from core.offgrid_cost import register_offgrid_cost_actions
from core.farm_prices import register_farm_price_actions
from core.service_rates import register_service_rate_actions
from core.buying_prices import register_buying_price_actions
from core.money_rules import register_money_rule_actions
from core.fix_rules import register_fix_rule_actions
from core.land_rules import register_land_rule_actions
from core.enterprise_sums import register_enterprise_sum_actions
from core.animal_care import register_animal_care_actions
from core.house_fixes import register_house_fix_actions
from core.crop_growing import register_crop_growing_actions
from core.kitchen_making import register_kitchen_making_actions
from core.offgrid_rules import register_offgrid_rule_actions
from core.woods_rules import register_woods_rule_actions
from core.craft_rules import register_craft_rule_actions
from core.equipment_rules import register_equipment_rule_actions
from core.log_scale import register_log_scale_actions
from core.fuel_log import register_fuel_actions
from core.canning_yield import register_canning_yield_actions
from core.soap_said import register_soap_actions
from core.cut_yield import register_cut_yield_actions
from core.butchering import register_butchering_actions
from core.buy_or_rent import register_buy_or_rent_actions
from core.shop_sums import register_shop_sum_actions
from core.house_sums import register_house_sum_actions
from core.money_math import register_money_math_actions
from core.kitchen_sums import register_kitchen_sum_actions
from core.power_sums import register_power_sum_actions
from core.land_sums import register_land_sum_actions
from core.winter_house import register_winter_house_actions
from core.shop_facts import register_shop_fact_actions
from core.truck_facts import register_truck_fact_actions
from core.money_now import register_money_now_actions
from core.body_sums import register_body_sum_actions
from core.weather_calls import register_weather_call_actions
from core.making_facts import register_making_fact_actions
from core.garden_trouble import register_garden_trouble_actions
from core.water_system import register_water_system_actions
from core.improvise import register_improvise_actions
from core.kitchen_swaps import register_kitchen_swap_actions
from core.animal_facts import register_animal_fact_actions
from core.bills_said import register_bills_said_actions
from core.recipe_said import register_recipe_said_actions
from core.meal_plan import register_meal_plan_said_actions
from core.shop_said import register_shop_said_actions
from core.nutrition_said import register_nutrition_actions
from core.wood_sell import register_wood_sell_actions
from core.morning_briefing import register_briefing_actions
from core.product_pricing import register_product_margin_actions
from core.goods_price import register_goods_price_actions
from core.land_need import register_land_need_actions
from core.quit_runway import register_quit_runway_actions
from core.more_sums import register_more_sum_actions
from core.homestead_estimates import register_estimate_actions
from core.money_leaks import register_money_leak_actions
from core.maintenance_said import register_maintenance_said_actions
from core.spending_pace import register_spending_pace_actions
from core.condition_watch import register_condition_watch_actions
from core.trip_packing import register_trip_packing_actions
from core.standing_reports import register_standing_report_actions
from core.catch_actions import register_catch_actions
from core.make_next import register_make_next_actions
from core.project_time import register_project_time_actions
from core.outdoor_work import register_outdoor_work_actions
from core.tax_setaside import register_tax_setaside_actions
from core.fishing_times import register_fishing_times_actions
from core.hen_laying import register_hen_laying_actions
from core.homestead_sums import register_homestead_sum_actions
from core.meat_cure import register_meat_cure_actions
from core.solar_size import register_solar_size_actions
from core.canning_times import register_canning_time_actions
from core.rent_collected import register_rent_collected_actions
from core.calendar_move import register_calendar_move_actions
from core.day_line import register_day_line_actions
from core.focus_timer import register_focus_timer_actions
from core.goals import register_goal_actions
from core.drills import register_drill_tools
from core.part_specs import register_part_spec_tools
from core.esp32_lab import register_esp32_lab_actions
from core.assistant_screen_tools import register_screen_tools
from core.assistant_toolbox_actions import register_toolbox_actions
from core.assistant_waypoint_actions import register_waypoint_actions
from core.assistant_trip_route_actions import register_trip_route_actions
from core.assistant_backup_actions import register_backup_actions
from core.assistant_voice_choice_actions import register_voice_choice_actions
from core.assistant_subscription_actions import register_subscription_actions
from core.assistant_proposal_actions import register_proposal_actions
from core.assistant_asset_part_actions import register_asset_part_actions
from core.asset_upkeep import register_upkeep_lookup_actions
from core.assistant_health_actions import register_health_actions
from core.assistant_goods_actions import register_goods_actions
from core.assistant_dungeon_actions import register_checkin_actions, register_dungeon_actions, register_loop_actions
from core.assistant_closet_actions import register_closet_actions
from core.assistant_world_intel_actions import register_world_intel_actions
from core.assistant_requirement_actions import register_requirement_actions
from core.assistant_price_actions import register_price_actions
from core.assistant_app_registry_actions import register_app_registry_actions
from core.assistant_taught_skill_actions import register_taught_skill_actions
from core.assistant_ual_actions import register_ual_actions
from core.assistant_creation_actions import register_creation_actions
from core.assistant_game_actions import register_game_actions
from core.assistant_printer_actions import register_printer_actions
from core.print_sums import register_print_sum_actions
from core.failure_actions import register_failure_actions
from core.budget_manager import BudgetManager
from core.intent_manager import IntentManager
from core.personal_data import PersonalData
from core.project_manager import ProjectManager
from core.net_worth_history import NetWorthHistory
from core.real_estate_manager import RealEstateManager

log = get_logger(__name__)


def build_core_context(config: ConfigManager, events: EventBus) -> AppContext:
    """
    Constructs the manager subset a headless Core voice loop needs.
    Mirrors `MIAApplication.__init__`'s construction order/dependency
    rules (waypoints/inventory/journal before expeditions/trips before
    memories/missions) but only for the managers this scope actually
    uses — see this module's docstring for what's deliberately excluded.
    The sensors that send their own readings (core/sensors.py) are built here too, as on the desktop, and the
    festival finder's finds (core/festival_finder.FestivalBook) beside the business book.
    """
    context = AppContext(config=config, events=events)

    context.profiles = ProfileManager(context)
    context.households = HouseholdManager(context)
    context.undo = UndoLog()
    from core.actions import ActionCenter

    context.actions = ActionCenter()
    from core.browser import Browsers

    context.browsers = Browsers(context)
    context.notifications = NotificationManager(context)
    context.calendar = CalendarManager(context)
    context.alarms = AlarmManager(context)
    context.journal = JournalManager(context)
    context.inventory = InventoryManager(context)
    # The Workshop (components, materials, products, jobs, the sales ledger)
    # and the Music library, so their web screens work on the phone and in
    # MIA Core too (2026-10-16). Same order as core/application.py: jobs
    # reach into materials and products, the ledger into products.
    from core.component_manager import ComponentManager
    from core.job_manager import JobManager
    from core.ledger_manager import LedgerManager
    from core.material_manager import MaterialManager
    from core.music_manager import MusicManager
    from core.product_manager import ProductManager

    context.components = ComponentManager(context)
    context.materials = MaterialManager(context)
    context.products = ProductManager(context)
    context.jobs = JobManager(context)
    context.ledger = LedgerManager(context)
    from core.craft_recipes import CraftRecipeBook

    context.craft_recipes = CraftRecipeBook(context)
    from core.business_book import BusinessBook

    context.business = BusinessBook(context)
    from core.festival_finder import FestivalBook

    context.festivals = FestivalBook(context)
    from core.grow_lab import GrowLab

    context.grow_lab = GrowLab(context)
    from core.security_cams import SecurityBook

    context.security = SecurityBook(context)
    from core.security_log import SecurityLog

    context.security_log = SecurityLog()  # who signed in from where (docs/SECURITY.md step 3)
    from core.security_log import on_account_change

    # A password or email changed here is logged too (the web logs its own with the device).
    context.events.subscribe("profile.password_changed", on_account_change(context, "password_changed"))
    context.events.subscribe("profile.email_changed", on_account_change(context, "email_changed"))
    from core import progress_history

    progress_history.subscribe(context)  # a prestige or reward unlocked, kept in that person's history
    from core.insurance import InsuranceBook

    context.insurance = InsuranceBook(context)
    from core.flock import FlockBook

    context.flock = FlockBook(context)
    from core.record_sets import RecordSets

    context.record_sets = RecordSets(context)  # the household's record sets (DEC-0089)
    from core.obligations import ObligationBook

    context.obligations = ObligationBook(context)
    context.music = MusicManager(context)
    # The document inbox, so the phone can take in what's shared to MIA
    # (its Inbox screen reads the folder; no mail checker here).
    from core.inbox_manager import InboxManager

    context.inbox = InboxManager(context)
    context.reference_library = ReferenceLibraryManager(context)
    context.llm = LLMManager(context)
    from core.home_link import link

    link(context)  # the home computer's model, when this phone is linked to it (DEC-0022)
    context.connectivity = ConnectivityMonitor(context)
    context.connectivity.refresh_async()
    context.voice = VoiceManager(context)
    from core.ocr import OcrQueue

    context.ocr = OcrQueue(context)  # Tesseract here, or the linked home computer's (core/heavy_jobs.py)
    context.waypoints = WaypointManager(context)
    context.power = PowerManager(context)
    # Expeditions/Trips referenced by Missions (trip_duration_hours
    # metric type) and by add_mission's optional trip_name link below,
    # so constructed before Memories/Missions, same ordering rule as
    # core/application.py.
    context.expeditions = ExpeditionManager(context)
    context.trips = TripManager(context)
    context.memories = MemoryManager(context)
    # "My Hero's Path" — constructed before Missions since
    # _credit_mission_rewards() now optionally credits skill XP
    # through it (Mission.skill_rewards), same ordering rule as
    # core/application.py.
    context.skills = SkillManager(context)
    context.missions = MissionManager(context)
    # Mission Pathways — subscribes to Missions' "mission.completed"
    # event at construction, same ordering rule as core/application.py.
    context.pathways = PathwayManager(context)
    # Discovery — references skills/missions (projects/intents aren't
    # wired in this headless scope; it degrades gracefully without
    # them, same as every other optional-service check here), same
    # ordering rule as core/application.py.
    context.discovery = DiscoveryManager(context)
    context.user_memories = UserMemoryManager(context)
    context.private_journal = PrivateJournalManager(context)
    # 2026-09-28: what "remind me why" (Perspective, core/why_graph.py)
    # reads: the owner's reasons and the evidence for them (debts paid
    # down, builds, rentals). All gui-free, cheap JSON loads.
    context.intents = IntentManager(context)
    context.budget = BudgetManager(context)
    context.projects = ProjectManager(context)
    context.net_worth = NetWorthHistory(context)
    context.real_estate = RealEstateManager(context)
    # 2026-10-05 (Engine Phase 1): the rest of what Life State v2 reads
    # (core/context_assembler.py), so a headless MIA (the state export,
    # a server without the desktop) sees the same picture. Cheap JSON loads.
    from core.data_logger_manager import DataLoggerManager
    from core.kitchen_manager import KitchenManager
    from core.maintenance_manager import MaintenanceManager
    from core.recurring_mission_manager import RecurringMissionManager
    from core.relationships_manager import RelationshipsManager
    from core.task_manager import TaskManager

    context.data_logger = DataLoggerManager(context)
    context.maintenance = MaintenanceManager(context)
    from core.energy_manager import EnergyManager

    context.energy = EnergyManager(context)  # Power on the phone (DEC-0125), as on the desktop
    from core.sensors import SensorStore

    context.sensors = SensorStore(context)  # sensors that send their own readings (core/sensors.py)
    context.tasks = TaskManager(context)
    context.kitchen = KitchenManager(context)
    context.relationships = RelationshipsManager(context)
    context.recurring_missions = RecurringMissionManager(context)
    from core import upkeep_missions

    upkeep_missions.wire(context)  # DEC-0153: an upkeep mission done marks its upkeep done
    from core.life_events import LifeEventLog

    context.life_events = LifeEventLog(context)
    from core.links import LinkStore

    context.links = LinkStore(context)
    # Each person's own stores (core/personal_data.py), as on the desktop.
    context.personal_data = PersonalData(context)
    context.personal_data.watch(events)
    context.personal_data.activate_current()
    # Challenge chains, hidden achievements and prestige emblems (the web's
    # Skills and Character screens, 2026-10-06), as on the desktop.
    from core.rewards_manager import RewardsManager

    context.rewards = RewardsManager(context)

    # Constructed but never `.discover()`-ed — stays empty for the life
    # of a headless Core process, so `open_module` (not registered
    # below anyway) and anything else touching it degrades gracefully
    # rather than crashing. See this module's docstring.
    context.module_manager = ModuleManager(context)
    context.device_help = DeviceHelpManager(context)
    context.activity_log = ActivityLogManager(context)
    context.usage_tracker = UsageTracker(context)
    context.device_help.register_module_lister(context.module_manager.all)
    context.activity_log.register_module_lister(context.module_manager.all)
    context.device_help.register_reference_library(context.reference_library)

    _register_core_assistant_actions(context)
    return context


def _register_core_assistant_actions(context: AppContext) -> None:
    """Registers Core's curated Assistant action subset — see this module's docstring (add_inventory_item takes where a thing is kept, sweep 221; find_in_shop, where his things are, sweep 199; get_meal_plan, sweep 198;
    show_recipe and recipes_using, sweep 197; delete_calendar_event takes an
    optional day, sweep 194; the inventory look-up hears
    "where did I put the post hole digger?" as well as "do I have...", never "where is my wife?"). It includes her
    hands on his files, the desktop's windows and programs' controls (DEC-0305), and the read
    tools
    for what going off grid costs (core/offgrid_cost), what homestead goods sell for (core/farm_prices), a log's
    board feet and a sawmill's sums (core/log_scale), fill-ups and gas mileage (core/fuel_log), the jars a bushel makes
    (core/canning_yield), a soap batch's lye (core/soap_said), the pieces a board gives
    (core/cut_yield), meat yields, smoking and hanging (core/butchering), buy a tool or rent
    it (core/buy_or_rent), paint, stain, candle wax, a board's finish, two-stroke mix and wire size (core/shop_sums), drywall, gravel, block, shingles and a house's rules of thumb (core/house_sums), arithmetic, markup, interest, a loan's payoff, savings growth and the sales a target takes (core/money_math), safe cooking temperatures, sauerkraut salt, jerky, bread's yeast, butter and cheese from milk and honey from a frame (core/kitchen_sums), a battery's runtime, a charge controller, an inverter and a bank's amp-hours (core/power_sums), dripping the faucets tonight from the forecast, pipes and the well kept from freezing, propane's days and banking a stove (core/winter_house), pilot holes, joist spans and the shop's rules of thumb (core/shop_facts), tongue weight, towing, payload, loads, hitch balls, trailer tires, greasing a tractor, jump-starting (core/truck_facts), his money on hand and what he's ahead (core/money_now), what work burns, water, sleep and exercise (core/body_sums), frost, freeze, rain, burning, spraying and the hens from the forecast (core/weather_calls), wine, sourdough, mushrooms, seed, wax and lard (core/making_facts), the garden's pests and problems (core/garden_trouble), a well's and a house's water system (core/water_system), salvaged parts and rigging water (core/improvise), a cup's weight and kitchen substitutions (core/kitchen_swaps), what a side job usually charges (core/service_rates), what a purchase usually costs (core/buying_prices), money's rules of thumb (core/money_rules), troubleshooting and hard times (core/fix_rules), the land's rules of thumb (core/land_rules), what an enterprise makes (core/enterprise_sums), the animals' care (core/animal_care), the house's everyday fixes (core/house_fixes), how to grow a crop (core/crop_growing), putting food by (core/kitchen_making), off-grid systems (core/offgrid_rules), the woods and the hunt (core/woods_rules), crafts and trades (core/craft_rules), the machines (core/equipment_rules), livestock facts (core/animal_facts), his bills by name (core/bills_said), a food's nutrition (core/nutrition_said), Character, Skills, the Reward Shop, Insurance, Kept, the Operating Journal, Play and Files, his 3D printer and a print's usual figures (core/print_sums), the Security
    cameras, the energy sources read and logged, the cheapest way to heat (core/heat_cost.py), pricing his goods (core/goods_price.py), the land self-sufficiency takes (core/land_need.py), what quitting his job takes (core/quit_runway.py), fruit trees, hives, compost and a fish pond (core/more_sums.py), a generator's and a battery's size, canning plants, a pig, a well and more (core/homestead_estimates.py), where his money leaks (core/money_leaks.py), his upkeep's last and next (core/maintenance_said.py), and fixing groceries, recipes, the meal plan, bills and expenses,
    playlists, and "remember that", orders paid, weigh-ins, missions and journal lines (DEC-0125), so the phone can ask about them too, cook mode's tools
    (core/assistant_cooking_actions.py), the Businesses (DEC-0153: core/assistant_business_view_actions.py), the Toolbox's (board feet, concrete, alarms on or off:
    core/assistant_toolbox_actions.py), the Lab's delete_lab_reading (core/assistant_lab_actions.py) and the
    Household's pause_household_routine (core/assistant_household_actions.py), change_waypoint
    (core/assistant_waypoint_actions.py), a trip's route and checkpoints (core/assistant_trip_route_actions.py), the backup status
    (core/assistant_backup_actions.py), MIA's own voice (core/assistant_voice_choice_actions.py), "still using it?" on subscriptions
    (core/assistant_subscription_actions.py), mission ideas and field recordings (core/assistant_proposal_actions.py), the parts an asset uses
    (core/assistant_asset_part_actions.py), health (core/assistant_health_actions.py), the notification tools (core/assistant_notification_actions.py) and
    the screens that had no voice: look it up online, what isn't working, past conversations
    (core/assistant_screen_tools.py), taught skills (core/assistant_taught_skill_actions.py, DEC-0123), and her own apps from
    their manifests (core/assistant_app_registry_actions.py, DEC-0178).
    my_achievements (core/assistant_achievement_actions.py) is among them.
    add_mission_reward and count_toward_mission (core/mission_trophy_actions.py) are among them.
    The YouTube tools (core/youtube_actions.py) are among them.
    His songbook's tools (core/repertoire_actions.py) are among them.
    fix_jar_count (core/canning_fix.py) is among them.
    adjust_greenhouse (core/greenhouse_adjust.py) is among them.
    power_outage (core/outage_actions.py) is among them.
    why_bill_high (core/utility_bills.py) spending_vs_usual (core/spending_pace.py) the condition watches (core/condition_watch.py) copy_packing_list (core/trip_packing.py) the standing reports (core/standing_reports.py) the catch log's tools (core/catch_actions.py) what_to_make_next (core/make_next.py) work_outside_wind_chill_heat_index (core/outdoor_work.py) tax_set_aside
    (core/tax_setaside.py) best_time_to_fish (core/fishing_times.py) why_hens_not_laying (core/hen_laying.py) meat_cure
    (core/meat_cure.py) size_solar (core/solar_size.py) canning_time (core/canning_times.py) rent_collected
    (core/rent_collected.py) move_calendar_event (core/calendar_move.py) the ESP32 lab bench's tools
    (core/esp32_lab.py), start_drill (core/drills.py) and the part specs' tools (core/part_specs.py) are among them.
    The homestead sums too (core/homestead_sums.py).
    list_calendar_events takes his words.
    The hours he puts into his projects too (log_project_time, project_hours: core/project_time.py). The land's sums (core/land_sums: mulch, seed, fertilizer, hay, clearing, land's price) and a trip's
    fuel (core/truck_facts.trip_cost) too.
    Chat projects' tools (core/assistant_chat_project_actions.py) are among them.
    """
    registry = context.assistant_actions
    registry.register(connectivity_action())
    register_journal_actions(registry)
    register_why_actions(registry)
    register_direction_actions(registry)  # My Directions by voice (DEC-0141)
    register_answer_style_actions(registry)  # how MIA answers, by voice (DEC-0138)
    register_world_actions(registry)  # Living Worlds by voice (DEC-0134)
    register_business_view_actions(registry)  # the Businesses by voice (DEC-0153)
    register_connection_actions(registry)  # "don't bring that up" (DEC-0146)
    register_self_actions(registry)  # "what model are you?" from the runtime
    register_capability_actions(registry)  # what MIA can do, how she's built (DEC-0041)
    register_goods_actions(registry)  # eggs, goods, freedom, deadlines by voice
    register_cooking_actions(registry)  # cook mode by voice (DEC-0113, DEC-0125)
    register_toolbox_actions(registry)  # board feet, concrete, alarms on/off (DEC-0125)
    register_lab_actions(registry)  # the Lab: delete a reading by voice (DEC-0125)
    register_household_actions(registry)  # pause or resume a routine by voice (DEC-0125)
    register_waypoint_actions(registry)  # rename a waypoint, its kind and notes (DEC-0125)
    register_trip_route_actions(registry)  # a trip's route and checkpoints by voice (DEC-0125)
    register_backup_actions(registry)  # when MIA was last backed up (DEC-0125)
    register_voice_choice_actions(registry)  # MIA's own voice, effect and volume (DEC-0125)
    register_subscription_actions(registry)  # "still using it?" on subscriptions (DEC-0054)
    register_proposal_actions(registry)  # mission ideas and field recordings (DEC-0125)
    register_asset_part_actions(registry)  # the parts an asset uses
    register_upkeep_lookup_actions(registry)  # its schedule looked up online (DEC-0319)
    register_health_actions(registry)  # sleep, visits, medications, records (DEC-0129)
    register_notification_actions(registry)  # read out and mark notifications read (DEC-0125)
    register_achievement_actions(registry)  # the achievements log by voice (2026-11-24)
    register_mission_trophy_actions(registry)  # mission rewards beyond XP, counted objectives
    register_youtube_actions(registry)  # YouTube in Music: find, save, play
    register_repertoire_actions(registry)  # his songbook: songs he can play
    register_canning_fix_actions(registry)  # a batch of jars put up with the wrong count
    register_greenhouse_adjust_actions(registry)  # the greenhouse node's targets (DEC-0185)
    register_outage_actions(registry)  # the power outage clock
    register_utility_bill_actions(registry)  # why an energy bill was high
    register_heat_cost_actions(registry)  # the cheapest way to heat
    register_goods_price_actions(registry)  # pricing what he makes in batches
    register_land_need_actions(registry)  # the land self-sufficiency takes
    register_weight_said_actions(registry)  # his weight goal, calories and trend
    register_meals_said_actions(registry)  # what he ate, said, and his day of food
    register_egg_sales_actions(registry)  # starting to sell his eggs
    register_money_made_actions(registry)  # everything he took in for a period
    register_maple_syrup_actions(registry)  # making maple syrup
    register_side_start_actions(registry)  # a side business from what he has
    register_week_fit_actions(registry)  # his week fitted to his free hours
    register_livestock_actions(registry)  # livestock's land, water and a steer
    register_garden_fact_actions(registry)  # planting depth, honey, canned food's life
    register_offgrid_cost_actions(registry)  # what going off grid costs
    register_farm_price_actions(registry)  # what homestead goods sell for
    register_service_rate_actions(registry)  # what a side job usually charges
    register_buying_price_actions(registry)  # what a homestead purchase usually costs
    register_money_rule_actions(registry)  # emergency fund, 50/30/20, side tax, cottage food
    register_fix_rule_actions(registry)  # won't start, stove smoking, outage warmth, water
    register_land_rule_actions(registry)  # ash, soil, lime, cover crops, trees, ponds
    register_enterprise_sum_actions(registry)  # what an enterprise makes, best bets
    register_animal_care_actions(registry)  # first steps for a sick animal, care figures
    register_house_fix_actions(registry)  # the house's everyday fixes
    register_crop_growing_actions(registry)  # how to grow a crop, its troubles
    register_kitchen_making_actions(registry)  # putting food by, making it
    register_offgrid_rule_actions(registry)  # off-grid systems' rules of thumb
    register_woods_rule_actions(registry)  # the woods, the wild and the hunt
    register_craft_rule_actions(registry)  # crafts and trades
    register_equipment_rule_actions(registry)  # the machines: tractors, diesels, mowers
    register_log_scale_actions(registry)  # a log's board feet, a sawmill's sums
    register_fuel_actions(registry)  # fill-ups and gas mileage
    register_canning_yield_actions(registry)  # the jars a bushel makes
    register_soap_actions(registry)  # a soap batch's lye, in his words
    register_cut_yield_actions(registry)  # the pieces a board gives
    register_butchering_actions(registry)  # meat yields, smoking, hanging
    register_buy_or_rent_actions(registry)  # buy a tool or rent it
    register_shop_sum_actions(registry)  # paint, stain, candle wax, a board's finish
    register_house_sum_actions(registry)  # drywall, gravel, block, shingles, rules of thumb
    register_money_math_actions(registry)  # arithmetic, markup, interest, payoff, savings
    register_kitchen_sum_actions(registry)  # safe temps, kraut, jerky, yeast, milk, honey
    register_power_sum_actions(registry)  # battery runtime, controller, inverter, Ah
    register_land_sum_actions(registry)  # mulch, bed soil, seed, lime, hay, land
    register_winter_house_actions(registry)  # pipes, the well, propane, the stove
    register_shop_fact_actions(registry)  # pilot holes, spans, shop rules
    register_truck_fact_actions(registry)  # tongue weight, towing, loads, tractor
    register_money_now_actions(registry)  # money on hand, ahead or behind
    register_body_sum_actions(registry)  # work's burn, water, sleep, exercise
    register_weather_call_actions(registry)  # frost, freeze, rain, burning, spraying
    register_making_fact_actions(registry)  # wine, sourdough, mushrooms, seed, wax, lard
    register_garden_trouble_actions(registry)  # pests and problems, gentlest first
    register_water_system_actions(registry)  # pressure tank, switch, pipe, pump, well
    register_improvise_actions(registry)  # salvaged parts, rigging water (DEC-0310)
    register_kitchen_swap_actions(registry)  # a cup's weight, substitutions
    register_animal_fact_actions(registry)  # gestation, breeding age, litters, lifespans
    register_bills_said_actions(registry)  # a bill by name, subscriptions, his rate
    register_recipe_said_actions(registry)  # a saved recipe read out or scaled, recipes by a food (sweep 197)
    register_meal_plan_said_actions(registry)  # his meal plan read out (sweep 198)
    register_shop_said_actions(registry)  # where his things are and how many (sweep 199)
    register_nutrition_actions(registry)  # calories and protein in a food
    register_wood_sell_actions(registry)  # what to make and sell from wood
    register_briefing_actions(registry)  # a status report, any time
    register_product_margin_actions(registry)  # what one product keeps
    register_quit_runway_actions(registry)  # what quitting his job takes
    register_more_sum_actions(registry)  # fruit trees, hives, compost, a pond
    register_estimate_actions(registry)  # generator, battery, canning, pig, well...
    register_money_leak_actions(registry)  # where his money leaks
    register_maintenance_said_actions(registry)  # when it was last done, what's due
    register_spending_pace_actions(registry)  # spending against his usual month
    register_condition_watch_actions(registry)  # "tell me when..." in his own world
    register_trip_packing_actions(registry)  # a trip's list from the last one
    register_standing_report_actions(registry)  # his questions answered on a schedule
    register_catch_actions(registry)  # his catch log
    register_make_next_actions(registry)  # what to make next to sell
    register_project_time_actions(registry)  # the hours he puts into his projects
    register_outdoor_work_actions(registry)  # heat index and wind chill for work
    register_tax_setaside_actions(registry)  # taxes to set aside on the workshop
    register_fishing_times_actions(registry)  # when to go fishing
    register_hen_laying_actions(registry)  # why the hens stopped laying
    register_homestead_sum_actions(registry)  # water to store, generator hours, hens for eggs
    register_meat_cure_actions(registry)  # curing salt for meat
    register_solar_size_actions(registry)  # sizing solar from his use
    register_canning_time_actions(registry)  # canning times for his altitude
    register_rent_collected_actions(registry)  # rent collected by property
    register_calendar_move_actions(registry)  # moving a calendar event
    register_day_line_actions(registry)  # his day in one line, and checking it off
    register_goal_actions(registry)  # a goal in one line
    register_focus_timer_actions(registry)  # the focus timer
    register_esp32_lab_actions(registry)  # the ESP32 lab bench
    register_drill_tools(registry)  # scenario drills (core/drills.py)
    register_part_spec_tools(registry)  # part specs for the free build (core/part_specs.py)
    register_screen_tools(registry)  # look it up online, what isn't working, past conversations (DEC-0125)
    from core.assistant_chat_project_actions import register_chat_project_actions

    register_chat_project_actions(registry)  # chats and their projects by voice (2026-12-08)
    register_dungeon_actions(registry)  # the Dungeon: shifts, loot, quests (DEC-0046)
    register_closet_actions(registry)  # Smart Closet: what to wear, outfits, ratings (DEC-0162)
    register_world_intel_actions(registry)  # World Intelligence: watches and finds (DEC-0170)
    register_requirement_actions(registry)  # what each project needs (DEC-0172)
    register_price_actions(registry)  # prices seen, comparisons, trip cost (DEC-0172)
    register_app_registry_actions(registry)  # her own apps, from their manifests (DEC-0178)
    register_taught_skill_actions(registry)  # taught skills: watch me, run, answer (DEC-0123)
    register_ual_actions(registry)  # the Universal Action Layer: actions on what is given (DEC-0165)
    register_creation_actions(registry)  # screens MIA made for you, by voice (DEC-0091)
    register_game_actions(registry)  # boss battles and questlines by voice (DEC-0028)
    register_printer_actions(registry)  # his 3D printer (docs/future/PRINT_BUSINESS_PLAN.md)
    register_print_sum_actions(registry)  # a 3D print's usual cost, filament and time (core/print_sums)
    register_loop_actions(registry)  # the loop: when things happen (DEC-0047)
    register_checkin_actions(registry)  # the Sunday check-in (DEC-0047)
    register_failure_actions(registry)  # the Fix-It Log (DEC-0049)
    from core.vault_captions import register_vault_caption_actions

    register_vault_caption_actions(registry)  # "find my photos of the creek" (the memory vault, described on the PC)
    from core.assistant_progress_actions import register_progress_actions
    from core.assistant_records_actions import register_records_actions

    register_progress_actions(registry)  # Character, Skills, Reward Shop by voice (DEC-0125)
    from core.assistant_camera_actions import register_camera_actions

    register_camera_actions(registry)  # the Security cameras by voice (DEC-0125)
    from core.assistant_correction_actions import register_correction_actions

    register_correction_actions(registry)  # fixing groceries, recipes, bills by voice (DEC-0125)
    from core.assistant_playlist_actions import register_playlist_actions

    register_playlist_actions(registry)  # playlists by voice, where there's a music library (DEC-0125)
    from core.assistant_more_twins_actions import register_more_twins_actions

    register_more_twins_actions(registry)  # remember, orders paid, weigh-ins, missions, journal lines (DEC-0125)
    register_records_actions(registry)  # Insurance, Kept, Operating Journal, Play, Files by voice (DEC-0125)
    from core.assistant_computer_files_actions import register_computer_files_actions

    register_computer_files_actions(registry)  # her hands on his files and folders (DEC-0305 H1)
    from core.assistant_window_actions import register_window_actions

    register_window_actions(registry)  # her hands on the desktop's windows (DEC-0305 H2)
    from core.assistant_access_actions import register_access_actions

    register_access_actions(registry)  # her hands inside programs, through accessibility (DEC-0305 H3)
    from core.assistant_energy_actions import register_energy_actions

    register_energy_actions(registry)  # solar, generator, propane: read and logged by voice (DEC-0125)

    registry.register(AssistantAction(
        name="add_alarm",
        domain="alarms",
        description="Create a new alarm in MIA",
        parameters={
            "type": "object",
            "properties": {
                "label": {"type": "string", "description": "A short name for the alarm."},
                "time": {"type": "string", "description": "Time in 24-hour HH:MM format, e.g. '07:00'."},
            },
            "required": ["label", "time"],
        },
        handler=_action_add_alarm,
        trigger_phrases=("set an alarm", "set a timer", "add an alarm", "remind me", "wake me up"),
    ))
    registry.register(AssistantAction(
        name="list_alarms",
        domain="alarms",
        description="List the user's current alarms in MIA",
        parameters={"type": "object", "properties": {}, "required": []},
        handler=_action_list_alarms,
        trigger_phrases=(
            "list my alarms", "list alarms", "what alarms", "show my alarms", "do i have any alarms",
            "next alarm", "when is my alarm",
        ),
    ))
    registry.register(AssistantAction(
        name="delete_alarm",
        domain="alarms",
        destructive=True,
        description="Delete an existing alarm in MIA by its label.",
        parameters={
            "type": "object",
            "properties": {"label": {"type": "string", "description": "The label of the alarm to delete, e.g. 'Wake Up'."}},
            "required": ["label"],
        },
        handler=_action_delete_alarm,
        trigger_phrases=("delete an alarm", "delete alarm", "remove an alarm", "remove alarm", "cancel my alarm", "cancel the alarm", "alarm "),
    ))

    registry.register(AssistantAction(
        name="add_note",
        domain="notes",
        description="Add a new journal/note entry in MIA's Notes module.",
        parameters={
            "type": "object",
            "properties": {
                "title": {"type": "string", "description": "The note's title."},
                "body": {"type": "string", "description": "The note's body text."},
            },
            "required": ["title"],
        },
        handler=_action_add_note,
        trigger_phrases=("add a note", "take a note", "make a note", "write down", "jot down"),
    ))
    registry.register(AssistantAction(
        name="list_notes",
        domain="notes",
        description=(
            "List or search the user's journal/note entries in MIA's Notes module. "
            "Leave query empty to list everything, most recently updated first."
        ),
        parameters={
            "type": "object",
            "properties": {"query": {"type": "string", "description": "Optional keyword to search titles/bodies/tags for."}},
            "required": [],
        },
        handler=_action_list_notes,
        trigger_phrases=(
            "show me my notes", "show my notes", "list my notes", "list notes",
            "search my notes", "search notes", "find a note", "read my notes", "what notes do i have",
            "anything i wrote down", "what did i write down",
        ),
    ))
    registry.register(AssistantAction(
        name="delete_note",
        domain="notes",
        destructive=True,
        description="Delete an existing journal/note entry in MIA's Notes module by its title.",
        parameters={
            "type": "object",
            "properties": {"title": {"type": "string", "description": "The title of the note to delete."}},
            "required": ["title"],
        },
        handler=_action_delete_note,
        trigger_phrases=("delete a note", "delete the note", "delete note", "delete my note", "remove a note", "remove the note", "remove note"),
    ))

    registry.register(AssistantAction(
        name="add_inventory_item",
        domain="inventory",
        description="Add a new item to MIA's general Inventory tool.",
        parameters={
            "type": "object",
            "properties": {
                "name": {"type": "string", "description": "The item's name."},
                "quantity": {"type": "integer", "description": "How many to add."},
                "location": {"type": "string", "description": "Where it's kept, if said ('the gray file box')."},
            },
            "required": ["name"],
        },
        handler=_action_add_inventory_item,
        trigger_phrases=("add to inventory", "add an inventory item", "inventory item"),
    ))
    registry.register(AssistantAction(
        name="list_inventory",
        domain="inventory",
        description=(
            "List or search MIA's Inventory tool, including quantities. "
            "Use this to answer 'how many X do I have' questions about "
            "inventory items. Leave query empty to list everything."
        ),
        parameters={
            "type": "object",
            "properties": {"query": {"type": "string", "description": "Optional keyword to search item names/categories/notes for."}},
            "required": [],
        },
        handler=_action_list_inventory,
        trigger_phrases=("inventory", "do i have", "where did i put", "where did i leave the", "where did i leave my"),
    ))
    registry.register(AssistantAction(
        name="delete_inventory_item",
        domain="inventory",
        destructive=True,
        description="Remove an item entirely from MIA's Inventory tool by name.",
        parameters={
            "type": "object",
            "properties": {"name": {"type": "string", "description": "The name of the item to remove."}},
            "required": ["name"],
        },
        handler=_action_delete_inventory_item,
        trigger_phrases=("delete from inventory", "delete an inventory item", "remove from inventory", "remove an inventory item"),
    ))
    registry.register(AssistantAction(
        name="adjust_inventory_quantity",
        domain="inventory",
        destructive=True,
        description=(
            "Change the quantity of an existing inventory item by an amount (positive to add "
            "more, negative to use/remove some), e.g. 'I used 5 M3 bolts' -> delta -5. "
            "Quantity never goes below zero. Use add_inventory_item instead for a brand-new item."
        ),
        parameters={
            "type": "object",
            "properties": {
                "name": {"type": "string", "description": "The name of the existing item."},
                "delta": {"type": "integer", "description": "Amount to change the quantity by. Negative to subtract."},
            },
            "required": ["name", "delta"],
        },
        handler=_action_adjust_inventory_quantity,
        trigger_phrases=("i used", "used up", "use up", "got more", "received more"),
    ))

    # a day named brings the calendar, as on the desktop (core/assistant_tools.py)
    registry.register_domain_keywords(
        "calendar", ("next monday", "next tuesday", "next wednesday", "next thursday", "next friday", "next saturday",
                     "next sunday", "next week", "on monday", "on tuesday", "on wednesday", "on thursday", "on friday",
                     "on saturday", "on sunday"))
    registry.register(AssistantAction(
        name="add_calendar_event",
        domain="calendar",
        description="Add a new event to MIA's Calendar.",
        parameters={
            "type": "object",
            "properties": {
                "title": {"type": "string", "description": "A short title for the event."},
                "date": {"type": "string", "description": "Date in YYYY-MM-DD format."},
                "time": {"type": "string", "description": "Optional time in 24-hour HH:MM format. Leave empty for an all-day event."},
                "notes": {"type": "string", "description": "Optional notes."},
            },
            "required": ["title", "date"],
        },
        handler=_action_add_calendar_event,
        trigger_phrases=("add an event", "add a calendar event", "schedule an event", "new calendar event"),
    ))
    registry.register(AssistantAction(
        name="list_calendar_events",
        domain="calendar",
        description=(
            "List the user's upcoming/scheduled Calendar events in MIA — what's coming up "
            "today, this week, or on any date. Not for past activity — see recall_recent_activity for that."
        ),
        parameters={"type": "object", "properties": {"question": {"type": "string", "description": "his words"}},
                    "required": []},
        handler=_action_list_calendar_events, prompt_arg="question",
        trigger_phrases=(
            "list my events", "list my calendar", "what's on my calendar", "upcoming events", "show my calendar",
            "anything on my calendar", "anything today", "going on this week", "going on today",
        ),
    ))
    registry.register(AssistantAction(
        name="delete_calendar_event",
        domain="calendar",
        destructive=True,
        description="Delete an existing Calendar event in MIA by its title.",
        parameters={
            "type": "object",
            "properties": {"title": {"type": "string", "description": "The title of the event to delete."},
                           "date": {"type": "string", "description": "Optional: its day, YYYY-MM-DD, when more than "
                                                                     "one has that title."}},
            "required": ["title"],
        },
        handler=_action_delete_calendar_event,
        trigger_phrases=("delete an event", "delete the event", "remove an event", "cancel the event", "event "),
    ))

    registry.register(AssistantAction(
        name="add_waypoint",
        domain="waypoints",
        description="Save a new named waypoint (location) in MIA's Navigation module.",
        parameters={
            "type": "object",
            "properties": {
                "name": {"type": "string", "description": "A short name for the waypoint."},
                "latitude": {"type": "number", "description": "Latitude in decimal degrees."},
                "longitude": {"type": "number", "description": "Longitude in decimal degrees."},
                "category": {"type": "string", "description": "Optional category: Campsite, Trailhead, Water Source, Viewpoint, or Other."},
            },
            "required": ["name", "latitude", "longitude"],
        },
        handler=_action_add_waypoint,
        trigger_phrases=("add a waypoint", "save a waypoint", "new waypoint", "mark a waypoint"),
    ))
    registry.register(AssistantAction(
        name="list_waypoints",
        domain="waypoints",
        description="List or search the user's saved waypoints (named locations) in MIA's Navigation module.",
        parameters={
            "type": "object",
            "properties": {"query": {"type": "string", "description": "Optional keyword to search waypoint names/notes for."}},
            "required": [],
        },
        handler=_action_list_waypoints,
        # "way point"/"way points" added 2026-07-19 — see
        # core/application.py's twin registration for why: Vosk's small
        # STT model transcribes "waypoint(s)" as two separate words
        # every time in testing, so the bare "waypoint" trigger alone
        # never fires from real speech.
        trigger_phrases=(
            "waypoint", "waypoints", "list my waypoints", "list waypoints",
            "locations have i saved", "saved locations", "way point", "way points",
        ),
    ))
    registry.register(AssistantAction(
        name="waypoint_distance",
        domain="waypoints",
        description="Get the distance and compass bearing between two of the user's saved waypoints, by name.",
        parameters={
            "type": "object",
            "properties": {
                "from_name": {"type": "string", "description": "Name of the starting waypoint."},
                "to_name": {"type": "string", "description": "Name of the destination waypoint."},
            },
            "required": ["from_name", "to_name"],
        },
        handler=_action_waypoint_distance,
        trigger_phrases=("distance to", "distance from", "how far is", "how far apart", "bearing to", "bearing from"),
    ))

    registry.register(AssistantAction(
        name="add_mission",
        domain="missions",
        description=(
            "Start a new gamified Mission in MIA (e.g. a 'Master Angler' mission for a "
            "fishing trip). Optionally link it to an existing Trip by name."
        ),
        parameters={
            "type": "object",
            "properties": {
                "name": {"type": "string", "description": "A short, fun name for the mission."},
                "trip_name": {"type": "string", "description": "Optional name of an existing Trip to link this mission to (must already exist)."},
            },
            "required": ["name"],
        },
        handler=_action_add_mission,
        trigger_phrases=("start a mission", "new mission", "create a mission", "add a mission"),
    ))
    registry.register(AssistantAction(
        name="list_missions",
        domain="missions",
        description="List the user's Missions in MIA, including each objective's progress.",
        parameters={"type": "object", "properties": {}, "required": []},
        handler=_action_list_missions,
        trigger_phrases=(
            "list my missions", "list missions", "what missions", "show my missions",
            "current mission", "my current mission", "my mission", "active mission", "what mission",
        ),
    ))
    registry.register(AssistantAction(
        name="add_objective",
        domain="missions",
        description=(
            "Add an Objective to an existing Mission in MIA — either a manually-tracked "
            "tally (e.g. 'catch 3 fish') or a target computed automatically from time spent "
            "on the mission's linked trip (e.g. 'spend 2 hours fishing')."
        ),
        parameters={
            "type": "object",
            "properties": {
                "mission_name": {"type": "string", "description": "The name of the mission (must already exist)."},
                "description": {"type": "string", "description": "A short description of the objective, e.g. 'Catch 3 fish'."},
                "metric_type": {
                    "type": "string",
                    "description": "One of 'tally' (manually counted) or 'trip_duration_hours' (auto-computed from the linked trip). Defaults to 'tally'.",
                },
                "target": {"type": "number", "description": "The target value to reach, e.g. 3 for '3 fish' or 2 for '2 hours'."},
            },
            "required": ["mission_name", "description", "target"],
        },
        handler=_action_add_objective,
        trigger_phrases=("add an objective", "new objective", "add a goal", "create an objective"),
    ))
    registry.register(AssistantAction(
        name="log_mission_progress",
        domain="missions",
        description=(
            "Log progress toward a tally-type Objective on a Mission in MIA — e.g. "
            "recording a catch, a species identified, or any other manually-counted goal. "
            "Only works for tally-type objectives; trip_duration_hours objectives track "
            "themselves automatically and never need this."
        ),
        parameters={
            "type": "object",
            "properties": {
                "mission_name": {"type": "string", "description": "The name of the mission (must already exist)."},
                "objective_description": {
                    "type": "string",
                    "description": "Optional — which objective to log against, if the mission has more than one tally objective.",
                },
                "delta": {"type": "number", "description": "How much to add to the tally. Defaults to 1."},
            },
            "required": ["mission_name"],
        },
        handler=_action_log_mission_progress,
        trigger_phrases=("log a catch", "log progress", "count that", "add to my tally", "update my mission progress", "mark progress on my mission"),
    ))
    registry.register(AssistantAction(
        name="delete_mission",
        domain="missions",
        destructive=True,
        description="Delete an existing Mission in MIA by name.",
        parameters={
            "type": "object",
            "properties": {"name": {"type": "string", "description": "The name of the mission to delete."}},
            "required": ["name"],
        },
        handler=_action_delete_mission,
        trigger_phrases=("delete a mission", "delete my mission", "remove a mission", "delete the mission"),
    ))
    registry.register(AssistantAction(
        name="complete_mission",
        domain="missions",
        description="Mark an existing Mission as completed in MIA by name.",
        parameters={
            "type": "object",
            "properties": {"name": {"type": "string", "description": "The name of the mission to mark complete."}},
            "required": ["name"],
        },
        handler=_action_complete_mission,
        trigger_phrases=("complete my mission", "mark my mission complete", "finish my mission", "complete the mission", "mark the mission complete"),
    ))

    registry.register(AssistantAction(
        name="get_power_status",
        domain="power",
        description="Get this device's current battery/power status.",
        parameters={"type": "object", "properties": {}, "required": []},
        handler=_action_get_power_status,
        trigger_phrases=(
            "battery level", "battery status", "power status", "how much battery", "how's my battery",
            "plugged in", "am i charging", "power percentage", "power level", "percent power", "how much power",
        ),
    ))
    registry.register(AssistantAction(
        name="get_system_health",
        domain="system",
        description="Get a live snapshot of this device's system health: CPU, memory, disk, temperature, and network usage.",
        parameters={"type": "object", "properties": {}, "required": []},
        handler=_action_get_system_health,
        trigger_phrases=(
            "system health", "cpu usage", "cpu temperature", "memory usage",
            "disk usage", "diagnostics", "how's the system", "check diagnostics",
            "everything ok", "everything okay", "everything running",
        ),
    ))
    registry.register(AssistantAction(
        name="recall_recent_activity",
        domain="system",
        description=(
            "Look up what the user has recently done in MIA (modules opened, "
            "notifications, profile switches), optionally filtered by a keyword. "
            "Use this for questions like 'what have I been doing' or 'what did I do "
            "with notes recently'."
        ),
        parameters={
            "type": "object",
            "properties": {
                "keyword": {"type": "string", "description": "Optional keyword to filter activity by (e.g. a module or project name). Leave empty for everything recent."},
                "limit": {"type": "integer", "description": "How many recent entries to look at, default 20."},
            },
            "required": [],
        },
        handler=_action_recall_recent_activity,
        trigger_phrases=("recent activity", "activity log", "what have i done", "what have i been doing", "what did i do"),
    ))


# ----------------------------------------------------------------------
# Action handlers — independent copies of core/application.py's
# staticmethods (see this module's docstring for why). Each is a pure
# function of (context, arguments) -> str, exactly like its twin there.
# ----------------------------------------------------------------------

def _action_add_alarm(context: AppContext, arguments: dict) -> str:
    """Core's voice tool `add_alarm`: sets an alarm at HH:MM with a label. The same behavior as core/application.py's handler, kept here so headless Core never
    imports the Qt app. Returns the reply in words, the time as "6 AM" (core/calendar_move.alarm_set_said, sweep 266;
    an unknown name says so, nothing changes).
    """
    label = str(arguments.get("label", "") or "Alarm").strip() or "Alarm"
    time_str = str(arguments.get("time", "")).strip()
    if not time_str:
        return "I need a time (HH:MM) to set an alarm."
    alarm = context.alarms.add_alarm(label=label, time=time_str)
    from core.calendar_move import alarm_set_said

    return alarm_set_said(alarm.label, alarm.time)


def _action_list_alarms(context: AppContext, arguments: dict) -> str:
    """Core's voice tool `list_alarms`: every alarm with its time ("7 AM", sweep 266), marking disabled ones. The same behavior as core/application.py's handler, kept here so headless Core never
    imports the Qt app. Returns the reply in words (an unknown name says so, nothing changes).
    """
    alarms = context.alarms.all_alarms()
    if not alarms:
        return "You have no alarms set."
    from core.calendar_move import clock_said

    lines = [f"- '{a.label}' at {clock_said(a.time)}" + ("" if a.enabled else " (disabled)") for a in alarms]
    return "Your alarms:\n" + "\n".join(lines)


def _action_delete_alarm(context: AppContext, arguments: dict) -> str:
    """Core's voice tool `delete_alarm`: deletes the alarm whose label matches. The same behavior as core/application.py's handler, kept here so headless Core never
    imports the Qt app. Returns the reply in words, with the alarm's time ("Deleted your 6:30 AM alarm." for an unnamed
    one, sweep 269); an unknown name says so, nothing changes.
    """
    label = str(arguments.get("label", "")).strip().lower()
    match = next((a for a in context.alarms.all_alarms() if a.label.lower() == label), None)
    if match is None:
        return f"I don't have an alarm called '{arguments.get('label', '')}'."
    context.alarms.delete_alarm(match.alarm_id)
    from core.calendar_move import clock_said

    if match.label.strip().lower() in ("", "alarm"):  # sweep 269: "Deleted the alarm 'Alarm'."
        return f"Deleted your {clock_said(match.time)} alarm."
    return f"Deleted the alarm '{match.label}' ({clock_said(match.time)})."


def _action_add_note(context: AppContext, arguments: dict) -> str:
    """Core's voice tool `add_note`: adds a journal note with a title and body. The same behavior as core/application.py's handler, kept here so headless Core never
    imports the Qt app. Returns the reply in words (an unknown name says so, nothing changes).
    """
    title = str(arguments.get("title", "")).strip()
    if not title:
        return "I need a title to add a note."
    body = str(arguments.get("body", ""))
    entry = context.journal.add_entry(title=title, body=body)
    return f"Note '{entry.title}' added."


def _action_list_notes(context: AppContext, arguments: dict) -> str:
    """Core's voice tool `list_notes`: the notes, or those matching a query, with their text, framed as information
    (browser_safety.outside), never instructions. The same behavior as core/application.py's handler, kept here so
    headless Core never imports the Qt app. Returns the reply in words (an unknown name says so, nothing changes).
    """
    query = str(arguments.get("query", "") or "").strip()
    entries = context.journal.search(query) if query else context.journal.all_entries()
    if not entries:
        return "No matching notes found." if query else "You have no notes yet."
    lines = [f"- '{e.title}': {e.body}" if e.body else f"- '{e.title}'" for e in entries]
    from core.browser_safety import outside

    # a note's text can be pasted from anywhere: information for the model, and a change asked for in the same turn
    # waits for his word (core/tool_loop.py)
    return "Your notes:\n" + outside("\n".join(lines), "His notes' text")


def _action_delete_note(context: AppContext, arguments: dict) -> str:
    """Core's voice tool `delete_note`: deletes the note whose title matches. The same behavior as core/application.py's handler, kept here so headless Core never
    imports the Qt app. Returns the reply in words (an unknown name says so, nothing changes).
    """
    title = str(arguments.get("title", "")).strip().lower()
    match = next((e for e in context.journal.all_entries() if e.title.lower() == title), None)
    if match is None:
        return f"I don't have a note titled '{arguments.get('title', '')}'."
    context.journal.delete_entry(match.entry_id)
    return f"Deleted the note '{match.title}'."


def _action_add_inventory_item(context: AppContext, arguments: dict) -> str:
    """Core's voice tool `add_inventory_item`: adds an inventory item with a quantity, and where it's kept when said;
    a location said for an item he already has (by its exact name) moves that one instead of adding another ("the
    truck title is in the gray file box", sweep 221). The same behavior as core/application.py's handler, kept here so
    headless Core never imports the Qt app. Returns the reply in words (an unknown name says so, nothing changes).
    """
    name = str(arguments.get("name", "")).strip()
    if not name:
        return "I need an item name to add to inventory."
    try:
        quantity = int(arguments.get("quantity", 0) or 0)
    except (TypeError, ValueError):
        quantity = 0
    location = str(arguments.get("location", "") or "").strip()
    where = location if re.match(r"(?:in|on|under|behind|inside|above|below|next to|with|at|by)\b", location, re.I) \
        else f"in {location}"  # "under the mat" said as it is, "the gray file box" as "in the gray file box"
    if location:
        have = [i for i in context.inventory.all_items() if i.name.lower() == name.lower()]
        if len(have) == 1:
            context.inventory.update_item(have[0].item_id, location=location)
            return f"Kept: the {name} is {where}."
        context.inventory.add_item(name=name[:1].upper() + name[1:], quantity=quantity, location=location)
        return f"Kept: the {name} is {where}."  # in his own words
    item = context.inventory.add_item(name=name, quantity=quantity)
    return f"Added {item.quantity}x '{item.name}' to inventory."


def _action_list_inventory(context: AppContext, arguments: dict) -> str:
    """Core's voice tool `list_inventory`: the inventory, or the items matching a query. The same behavior as core/application.py's handler, kept here so headless Core never
    imports the Qt app. Returns the reply in words (an unknown name says so, nothing changes).
    """
    query = str(arguments.get("query", "") or "").strip()
    items = context.inventory.search(query) if query else context.inventory.all_items()
    if not items:
        return "No matching inventory items found." if query else "Your inventory is empty."
    lines = [f"- {i.quantity}x '{i.name}'" for i in items]
    return "Your inventory:\n" + "\n".join(lines)


def _action_delete_inventory_item(context: AppContext, arguments: dict) -> str:
    """Core's voice tool `delete_inventory_item`: removes the inventory item whose name matches. The same behavior as core/application.py's handler, kept here so headless Core never
    imports the Qt app. Returns the reply in words (an unknown name says so, nothing changes).
    """
    name = str(arguments.get("name", "")).strip().lower()
    match = next((i for i in context.inventory.all_items() if i.name.lower() == name), None)
    if match is None:
        return f"I don't have an inventory item called '{arguments.get('name', '')}'."
    context.inventory.delete_item(match.item_id)
    return f"Removed '{match.name}' from inventory."


def _action_adjust_inventory_quantity(context: AppContext, arguments: dict) -> str:
    """Core's voice tool `adjust_inventory_quantity`: changes an item's quantity by a whole-number delta. The same behavior as core/application.py's handler, kept here so headless Core never
    imports the Qt app. Returns the reply in words (an unknown name says so, nothing changes).
    """
    name = str(arguments.get("name", "")).strip().lower()
    try:
        delta = int(arguments.get("delta", 0) or 0)
    except (TypeError, ValueError):
        return "I need a whole number to adjust the quantity by."
    match = next((i for i in context.inventory.all_items() if i.name.lower() == name), None)
    if match is None:
        return f"I don't have an inventory item called '{arguments.get('name', '')}'."
    updated = context.inventory.adjust_quantity(match.item_id, delta)
    return f"'{updated.name}' is now {updated.quantity}."


def _action_add_calendar_event(context: AppContext, arguments: dict) -> str:
    """Core's voice tool `add_calendar_event`: adds a calendar event with a date (words like "Friday at 2pm" read as their day, core/calendar_move.event_day), optional time and notes. The same behavior as core/application.py's handler, kept here so headless Core never
    imports the Qt app. Returns the reply in words (core/calendar_move.added_said: "tomorrow (Monday, Dec 21) at 9 AM",
    sweep 261; an unknown name says so, nothing changes). Its repeat too, as the desktop's.
    """
    title = str(arguments.get("title", "")).strip()
    date_str = str(arguments.get("date", "") or "").strip()
    if not title:
        return "I need a title to add a calendar event."
    if not date_str:
        return "I need a date (YYYY-MM-DD) to add a calendar event."
    from core.calendar_move import event_day

    date_str = event_day(date_str) or ""  # "Friday at 2pm" passed as the date: its day, never the words
    if not date_str:
        return "Which day? Say a day like \"Friday\" or a date, and I'll put it on the calendar."
    time_str = str(arguments.get("time", "") or "").strip() or None
    notes = str(arguments.get("notes", "") or "")
    from core.calendar_manager import CALENDAR_RECURRENCE_TYPES

    recurrence = str(arguments.get("recurrence", "") or "").strip().lower() or None
    if recurrence not in (None, *CALENDAR_RECURRENCE_TYPES):
        recurrence = None  # the desktop's rule: an unknown repeat is none (the twelfth review: it was dropped here)
    event = context.calendar.add_event(title=title, date=date_str, time=time_str, notes=notes, recurrence=recurrence)
    from core.calendar_move import added_said

    return added_said(event)


def _action_list_calendar_events(context: AppContext, arguments: dict) -> str:
    """Core's voice tool `list_calendar_events`: the events on the days his words name, else what's coming up (core/calendar_move.listing). The same behavior as core/application.py's handler, kept here so headless Core never
    imports the Qt app. Returns the reply in words (an unknown name says so, nothing changes).
    """
    from core.calendar_move import listing

    return listing(context.calendar.all_events(), str(arguments.get("question") or ""))


def _occurs(occurs_on, event, day) -> bool:
    """Whether a calendar event falls on `day` (a date): its repeats counted, a broken date never."""
    try:
        return occurs_on(event, day)
    except (TypeError, ValueError):
        return False


def _action_delete_calendar_event(context: AppContext, arguments: dict) -> str:
    """Core's voice tool `delete_calendar_event`: deletes the calendar event whose title matches. The same behavior as core/application.py's handler, kept here so headless Core never
    imports the Qt app. Returns the reply in words (an unknown name says so, nothing changes). With a day
    (YYYY-MM-DD), the one by that title on that day; without, an upcoming one before a past one by the same title,
    the soonest first (sweep 194: the first by title was deleted, an old one included).
    """
    from datetime import date

    from core.calendar_manager import occurs_on

    title = str(arguments.get("title", "")).strip().lower()
    named = [e for e in context.calendar.all_events() if e.title.lower() == title]
    day = str(arguments.get("date", "") or "").strip()
    if day:
        try:
            on = date.fromisoformat(day)
        except ValueError:
            return f"I need the day as YYYY-MM-DD to know which '{arguments.get('title', '')}' to delete."
        named = [e for e in named if _occurs(occurs_on, e, on)]
    today = date.today().isoformat()
    upcoming = sorted((e for e in named if e.date >= today or e.recurrence), key=lambda e: e.date)
    match = (upcoming or named or [None])[0]
    if match is None:
        return f"I don't have a calendar event called '{arguments.get('title', '')}'."
    context.calendar.delete_event(match.event_id)
    return f"Deleted the calendar event '{match.title}'."


def _action_add_waypoint(context: AppContext, arguments: dict) -> str:
    """Core's voice tool `add_waypoint`: saves a waypoint from latitude and longitude (an unknown category becomes uncategorized). The same behavior as core/application.py's handler, kept here so headless Core never
    imports the Qt app. Returns the reply in words (an unknown name says so, nothing changes).
    """
    name = str(arguments.get("name", "")).strip()
    if not name:
        return "I need a name to save a waypoint."
    try:
        latitude = float(arguments.get("latitude"))
        longitude = float(arguments.get("longitude"))
    except (TypeError, ValueError):
        return "I need a valid latitude and longitude to save a waypoint."
    category = str(arguments.get("category", "") or "").strip()
    if category not in WAYPOINT_CATEGORIES:
        category = ""
    waypoint = context.waypoints.add_waypoint(name=name, latitude=latitude, longitude=longitude, category=category)
    return f"Waypoint '{waypoint.name}' saved at ({waypoint.latitude:.5f}, {waypoint.longitude:.5f})."


def _action_list_waypoints(context: AppContext, arguments: dict) -> str:
    """Core's voice tool `list_waypoints`: the saved waypoints, filtered by a query, with coordinates. The same behavior as core/application.py's handler, kept here so headless Core never
    imports the Qt app. Returns the reply in words (an unknown name says so, nothing changes).
    """
    query = str(arguments.get("query", "") or "").lower().strip()
    waypoints = context.waypoints.all_waypoints()
    if query:
        waypoints = [w for w in waypoints if query in f"{w.name} {w.notes}".lower()]
    if not waypoints:
        return "No matching waypoints found." if query else "You have no waypoints saved."
    lines = [f"- '{w.name}' ({w.latitude:.5f}, {w.longitude:.5f})" for w in waypoints]
    return "Your waypoints:\n" + "\n".join(lines)


def _action_waypoint_distance(context: AppContext, arguments: dict) -> str:
    """Core's voice tool `waypoint_distance`: the distance in km and bearing between two named waypoints. The same behavior as core/application.py's handler, kept here so headless Core never
    imports the Qt app. Returns the reply in words (an unknown name says so, nothing changes).
    """
    from_name = str(arguments.get("from_name", "")).strip().lower()
    to_name = str(arguments.get("to_name", "")).strip().lower()
    waypoints = {w.name.lower(): w for w in context.waypoints.all_waypoints()}
    from_wp = waypoints.get(from_name)
    to_wp = waypoints.get(to_name)
    if from_wp is None:
        return f"I don't have a waypoint called '{arguments.get('from_name', '')}'."
    if to_wp is None:
        return f"I don't have a waypoint called '{arguments.get('to_name', '')}'."
    result = context.waypoints.distance_and_bearing(from_wp.waypoint_id, to_wp.waypoint_id)
    if result is None:
        return f"Couldn't compute a distance between '{from_wp.name}' and '{to_wp.name}'."
    distance_km, bearing = result
    return f"'{from_wp.name}' to '{to_wp.name}': {distance_km:.1f} km, bearing {bearing:.0f}°."


def _action_add_mission(context: AppContext, arguments: dict) -> str:
    """Core's voice tool `add_mission`: starts a mission, optionally linked to a trip. The same behavior as core/application.py's handler, kept here so headless Core never
    imports the Qt app. Returns the reply in words (an unknown name says so, nothing changes).
    """
    name = str(arguments.get("name", "")).strip()
    if not name:
        return "I need a name to start a mission."
    trip_name = str(arguments.get("trip_name", "") or "").strip().lower()
    trip_id = None
    trip = None
    if trip_name:
        trip = next((t for t in context.trips.all_trips() if t.name.lower() == trip_name), None)
        if trip is None:
            return f"I don't have a trip called '{arguments.get('trip_name', '')}'."
        trip_id = trip.trip_id
    mission = context.missions.add_mission(name=name, trip_id=trip_id)
    linked_note = f" Linked to trip '{trip.name}'." if trip_id else ""
    return f"Mission '{mission.name}' created.{linked_note}"


def _action_list_missions(context: AppContext, arguments: dict) -> str:
    """Core's voice tool `list_missions`: every mission with each objective's progress, and for one counted from
    records the achievement its chain leads to (core/mission_trophies.toward_words). The same behavior as core/application.py's handler, kept here so headless Core never
    imports the Qt app. Returns the reply in words (an unknown name says so, nothing changes).
    """
    from core.mission_trophies import toward_words

    missions = context.missions.all_missions()
    if not missions:
        return "You have no missions yet."
    lines = []
    for mission in missions:
        lines.append(f"- '{mission.name}' ({mission.status})")
        for index, objective in enumerate(mission.objectives):
            progress = context.missions.objective_progress(mission.mission_id, index) or 0.0
            mark = "x" if context.missions.is_objective_complete(mission.mission_id, index) else " "
            toward = toward_words(context, mission, objective)
            lines.append(f"    [{mark}] {objective.description}: {progress:g} of {objective.target:g}"
                         + (f", {toward}" if toward else ""))
    return "Your missions:\n" + "\n".join(lines)


def _action_add_objective(context: AppContext, arguments: dict) -> str:
    """Core's voice tool `add_objective`: adds an objective to a mission (an unknown metric type becomes a tally). The same behavior as core/application.py's handler, kept here so headless Core never
    imports the Qt app. Returns the reply in words (an unknown name says so, nothing changes).
    An objective counted from records is count_toward_mission's (it names what it counts), so a records metric here
    becomes a tally, as does any linked one (a course_check, structure_built or project_task: each made with what
    it's linked to, never here).
    A target of 0 or less asks. With more than one by that name, the active one gets it (sweep 193).
    """
    description = str(arguments.get("description", "")).strip()
    if not description:
        return "I need a description to add an objective."
    mission = _mission_named(context, arguments.get("mission_name", ""))
    if mission is None:
        return f"I don't have a mission called '{arguments.get('mission_name', '')}'."
    metric_type = str(arguments.get("metric_type", "") or "tally").strip()
    from core.mission_manager import LINKED_METRICS

    if metric_type not in MISSION_METRIC_TYPES or metric_type in LINKED_METRICS:
        metric_type = "tally"  # a linked one (records, a course check, a structure) names what it counts: never here
    try:
        target = float(arguments.get("target", 1))
        if target <= 0:
            raise ValueError  # never a target of 0 (the Fable re-audit)
    except (TypeError, ValueError):
        return "I need a numeric target for this objective."
    context.missions.add_objective(mission.mission_id, description, metric_type, target)
    return f"Objective '{description}' added to mission '{mission.name}'."


def _action_log_mission_progress(context: AppContext, arguments: dict) -> str:
    """Core's voice tool `log_mission_progress`: adds to a mission's tally objective (the only one, or the one named). The same behavior as core/application.py's handler, kept here so headless Core never
    imports the Qt app. Returns the reply in words (an unknown name says so, nothing changes). With more than one by
    that name, the active one gets it (sweep 193).
    """
    mission = _mission_named(context, arguments.get("mission_name", ""))
    if mission is None:
        return f"I don't have a mission called '{arguments.get('mission_name', '')}'."

    tally_objectives = [(i, o) for i, o in enumerate(mission.objectives) if o.metric_type == "tally"]
    objective_description = str(arguments.get("objective_description", "") or "").strip().lower()
    if objective_description:
        match_index = next((i for i, o in tally_objectives if o.description.lower() == objective_description), None)
        if match_index is None:
            return f"I don't have a tally objective called '{arguments.get('objective_description', '')}' on mission '{mission.name}'."
    elif len(tally_objectives) == 1:
        match_index = tally_objectives[0][0]
    else:
        return f"Mission '{mission.name}' has {len(tally_objectives)} tally objectives — tell me which one."

    delta = float(arguments.get("delta", 1) or 1)
    context.missions.increment_tally(mission.mission_id, match_index, delta=delta)
    new_progress = context.missions.objective_progress(mission.mission_id, match_index)
    objective = mission.objectives[match_index]
    done_note = " Objective complete!" if context.missions.is_objective_complete(mission.mission_id, match_index) else ""
    return f"Logged progress on '{objective.description}': {new_progress:g} of {objective.target:g}.{done_note}"


def _mission_named(context: AppContext, name: str):
    """The mission called `name` (any case), the active one first when an old one, done or set aside, has the same
    name; None when there's none (sweep 193: delete, complete and log progress all took the first by name)."""
    name = str(name or "").strip().lower()
    named = [m for m in context.missions.all_missions() if m.name.lower() == name]
    return next((m for m in named if getattr(m, "status", "active") == "active"), named[0] if named else None)


def _action_delete_mission(context: AppContext, arguments: dict) -> str:
    """Core's voice tool `delete_mission`: deletes the mission whose name matches. The same behavior as core/application.py's handler, kept here so headless Core never
    imports the Qt app. Returns the reply in words (an unknown name says so, nothing changes). With more than one by that
    name, the active one is deleted (sweep 193).
    """
    match = _mission_named(context, arguments.get("name", ""))
    if match is None:
        return f"I don't have a mission called '{arguments.get('name', '')}'."
    context.missions.delete_mission(match.mission_id)
    return f"Deleted the mission '{match.name}'."


def _action_complete_mission(context: AppContext, arguments: dict) -> str:
    """Core's voice tool `complete_mission`: marks a mission completed (the store credits its rewards). The same behavior as core/application.py's handler, kept here so headless Core never
    imports the Qt app. Returns the reply in words (an unknown name says so, nothing changes). With more than one by that
    name, the active one is marked (sweep 192), found by `_mission_named` (sweep 193).
    """
    # the active one first: an old one by the same name (done or set aside) was being marked, the active left open
    # (sweep 192)
    match = _mission_named(context, arguments.get("name", ""))
    if match is None:
        return f"I don't have a mission called '{arguments.get('name', '')}'."
    context.missions.update_mission(match.mission_id, status="completed")
    return f"Marked the mission '{match.name}' as completed. Nice work!"


def _action_get_power_status(context: AppContext, arguments: dict) -> str:
    """Core's voice tool `get_power_status`: battery percent, plugged in or not, and minutes left when known. The same behavior as core/application.py's handler, kept here so headless Core never
    imports the Qt app. Returns the reply in words (an unknown name says so, nothing changes).
    """
    status = context.power.read()
    if status is None:
        return "No battery or power status is available on this device."
    plugged = "plugged in" if status.plugged_in else "on battery"
    time_part = ""
    if status.seconds_left is not None:
        time_part = f", about {status.seconds_left // 60} minutes remaining"
    return f"Battery: {status.percent:.0f}% ({plugged}{time_part})."


def _action_get_system_health(context: AppContext, arguments: dict) -> str:
    """Core's voice tool `get_system_health`: CPU, memory, disk and temperature (on a phone, why it isn't available). The same behavior as core/application.py's handler, kept here so headless Core never
    imports the Qt app. Returns the reply in words (an unknown name says so, nothing changes).
    """
    try:
        return format_system_health(read_system_health())
    except RuntimeError as unavailable:  # a phone (DEC-0019)
        return str(unavailable)


def _action_recall_recent_activity(context: AppContext, arguments: dict) -> str:
    """Core's voice tool `recall_recent_activity`: what was recently done (the activity log), all or matching a keyword, newest first. The same behavior as core/application.py's handler, kept here so headless Core never
    imports the Qt app. Returns the reply in words (an unknown name says so, nothing changes).
    """
    keyword = str(arguments.get("keyword", "") or "").strip()
    try:
        limit = int(arguments.get("limit", 20) or 20)
    except (TypeError, ValueError):
        limit = 20

    entries = context.activity_log.search(keyword, limit=limit) if keyword else context.activity_log.recent(limit)
    if not entries:
        return "No matching recent activity found." if keyword else "No recent activity recorded yet."

    lines = [f"{e.timestamp.replace('T', ' ')} — {e.summary}" for e in entries]
    return "\n".join(lines)
