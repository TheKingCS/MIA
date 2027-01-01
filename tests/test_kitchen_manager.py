"""
tests.test_kitchen_manager
=============================

Unit tests for core.kitchen_manager. Isolates _DATA_DIR/the four
per-record-type file constants into a tmp_path scratch area, same
monkeypatch pattern as test_real_estate_manager.py's isolated_paths.
"""

from __future__ import annotations

import json
from datetime import date

import pytest

import core.config_manager as config_manager_module
import core.kitchen_manager as kitchen_manager_module
import core.mission_manager as mission_manager_module
import core.skill_manager as skill_manager_module
from core.app_context import AppContext
from core.config_manager import ConfigManager
from core.event_bus import EventBus
from core.kitchen_manager import (
    GroceryListItem,
    KitchenManager,
    PantryItem,
    Recipe,
    days_until_expiration,
    recipe_missing_ingredients,
    recipes_makeable_from_pantry,
)
from core.mission_manager import MissionManager
from core.profile_manager import ProfileManager
from core.skill_manager import SkillManager


@pytest.fixture
def isolated_paths(tmp_path, monkeypatch):
    """Points the kitchen, missions, config and skills files at a temporary folder."""
    data_dir = tmp_path / "data"
    monkeypatch.setattr(kitchen_manager_module, "_DATA_DIR", data_dir)
    monkeypatch.setattr(kitchen_manager_module, "_RECIPES_FILE", data_dir / "kitchen_recipes.json")
    monkeypatch.setattr(kitchen_manager_module, "_PANTRY_FILE", data_dir / "kitchen_pantry.json")
    monkeypatch.setattr(kitchen_manager_module, "_GROCERY_LIST_FILE", data_dir / "kitchen_grocery_list.json")
    monkeypatch.setattr(kitchen_manager_module, "_MEAL_LOG_FILE", data_dir / "kitchen_meal_log.json")
    monkeypatch.setattr(kitchen_manager_module, "_RECIPE_USER_STATS_FILE", data_dir / "kitchen_recipe_user_stats.json")
    # "Cook it to unlock it" (2026-09-14) — needed once a test
    # constructs a real MissionManager too.
    monkeypatch.setattr(mission_manager_module, "_DATA_DIR", data_dir)
    monkeypatch.setattr(mission_manager_module, "_MISSIONS_FILE", data_dir / "missions.json")
    # Real once a test constructs a real ProfileManager too (2026-09-11
    # gamification hook tests below) — see test_workout_manager.py's
    # own isolated_paths for the identical reasoning.
    monkeypatch.setattr(config_manager_module, "_CONFIG_FILE", tmp_path / "config.json")
    # "My Hero's Path" (2026-09-11) — needed once a test constructs a
    # real SkillManager too, same reasoning as config_manager above.
    monkeypatch.setattr(skill_manager_module, "_DATA_DIR", data_dir)
    monkeypatch.setattr(skill_manager_module, "_SKILL_DEFINITIONS_FILE", data_dir / "skill_definitions.json")
    monkeypatch.setattr(skill_manager_module, "_SKILL_PROGRESS_FILE", data_dir / "skill_progress.json")
    return data_dir


def _make_context() -> AppContext:
    """A bare context: a config and an event bus."""
    return AppContext(config=ConfigManager(), events=EventBus())


def _make_manager(context: AppContext) -> KitchenManager:
    """A kitchen manager, put on the context as context.kitchen."""
    manager = KitchenManager(context)
    context.kitchen = manager
    return manager


def _recipe(recipe_id="r1", ingredients=None) -> Recipe:
    """A chili recipe with the given ingredients."""
    return Recipe(recipe_id=recipe_id, name="Weeknight Chili", ingredients=ingredients or [])


def _pantry_item(name="Ground Beef", quantity=2.0, unit="lbs", expiration_date="") -> PantryItem:
    """One pantry item (ground beef by default)."""
    return PantryItem(item_id="p1", name=name, quantity=quantity, unit=unit, expiration_date=expiration_date)


# ------------------------------------------------------------------
# Recipe CRUD
# ------------------------------------------------------------------

def test_add_recipe_persists_across_a_fresh_load(isolated_paths):
    context = _make_context()
    manager = _make_manager(context)
    manager.add_recipe(name="Weeknight Chili", category="Dinner", servings=6)

    reloaded = KitchenManager(context)
    recipes = reloaded.all_recipes()
    assert len(recipes) == 1
    assert recipes[0].name == "Weeknight Chili"
    assert recipes[0].servings == 6


def test_add_recipe_rejects_unknown_category(isolated_paths):
    context = _make_context()
    manager = _make_manager(context)
    recipe = manager.add_recipe(name="X", category="Nonsense")
    assert recipe.category == "Other"


def test_add_recipe_clamps_negative_servings_and_times(isolated_paths):
    context = _make_context()
    manager = _make_manager(context)
    recipe = manager.add_recipe(name="X", servings=-5, prep_time_minutes=-10, cook_time_minutes=-10)
    assert recipe.servings == 1
    assert recipe.prep_time_minutes == 0
    assert recipe.cook_time_minutes == 0


def test_update_recipe_changes_fields(isolated_paths):
    context = _make_context()
    manager = _make_manager(context)
    recipe = manager.add_recipe(name="X")
    manager.update_recipe(recipe.recipe_id, name="Y", servings=8)
    updated = manager.get_recipe(recipe.recipe_id)
    assert updated.name == "Y"
    assert updated.servings == 8


def test_delete_recipe_removes_it(isolated_paths):
    context = _make_context()
    manager = _make_manager(context)
    recipe = manager.add_recipe(name="X")
    manager.delete_recipe(recipe.recipe_id)
    assert manager.get_recipe(recipe.recipe_id) is None


def test_recipe_nutrition_defaults_to_none_not_zero(isolated_paths):
    context = _make_context()
    manager = _make_manager(context)
    recipe = manager.add_recipe(name="X")
    assert recipe.calories_per_serving is None
    assert recipe.protein_g is None
    assert recipe.carbs_g is None
    assert recipe.fat_g is None


# ------------------------------------------------------------------
# Ingredients
# ------------------------------------------------------------------

def test_add_ingredient_appends_to_recipe(isolated_paths):
    context = _make_context()
    manager = _make_manager(context)
    recipe = manager.add_recipe(name="X")
    manager.add_ingredient(recipe.recipe_id, "Flour", 2.0, "cups", "sifted")
    updated = manager.get_recipe(recipe.recipe_id)
    assert updated.ingredients == [{"name": "Flour", "quantity": 2.0, "unit": "cups", "notes": "sifted"}]


def test_remove_ingredient_by_index(isolated_paths):
    context = _make_context()
    manager = _make_manager(context)
    recipe = manager.add_recipe(name="X")
    manager.add_ingredient(recipe.recipe_id, "Flour", 2.0, "cups")
    manager.add_ingredient(recipe.recipe_id, "Sugar", 1.0, "cup")
    manager.remove_ingredient(recipe.recipe_id, 0)
    updated = manager.get_recipe(recipe.recipe_id)
    assert len(updated.ingredients) == 1
    assert updated.ingredients[0]["name"] == "Sugar"


def test_remove_ingredient_out_of_range_is_a_no_op(isolated_paths):
    context = _make_context()
    manager = _make_manager(context)
    recipe = manager.add_recipe(name="X")
    manager.add_ingredient(recipe.recipe_id, "Flour", 2.0, "cups")
    manager.remove_ingredient(recipe.recipe_id, 5)
    assert len(manager.get_recipe(recipe.recipe_id).ingredients) == 1


# ------------------------------------------------------------------
# Pantry CRUD
# ------------------------------------------------------------------

def test_add_pantry_item_persists_across_a_fresh_load(isolated_paths):
    context = _make_context()
    manager = _make_manager(context)
    manager.add_pantry_item(name="Flour", quantity=5.0, unit="lbs", category="Pantry/Dry Goods")

    reloaded = KitchenManager(context)
    items = reloaded.all_pantry_items()
    assert len(items) == 1
    assert items[0].name == "Flour"
    assert items[0].quantity == 5.0


def test_add_pantry_item_rejects_unknown_category(isolated_paths):
    context = _make_context()
    manager = _make_manager(context)
    item = manager.add_pantry_item(name="X", category="Nonsense")
    assert item.category == "Other"


def test_update_pantry_item_clamps_negative_quantity(isolated_paths):
    context = _make_context()
    manager = _make_manager(context)
    item = manager.add_pantry_item(name="X", quantity=5.0)
    manager.update_pantry_item(item.item_id, quantity=-3.0)
    assert manager.get_pantry_item(item.item_id).quantity == 0.0


def test_delete_pantry_item_removes_it(isolated_paths):
    context = _make_context()
    manager = _make_manager(context)
    item = manager.add_pantry_item(name="X")
    manager.delete_pantry_item(item.item_id)
    assert manager.get_pantry_item(item.item_id) is None


# ------------------------------------------------------------------
# days_until_expiration — pure logic
# ------------------------------------------------------------------

def test_days_until_expiration_none_when_not_tracked():
    item = _pantry_item(expiration_date="")
    assert days_until_expiration(item, date(2026, 9, 10)) is None


def test_days_until_expiration_negative_when_expired():
    item = _pantry_item(expiration_date="2026-09-01")
    assert days_until_expiration(item, date(2026, 9, 10)) == -9


def test_days_until_expiration_zero_when_today():
    item = _pantry_item(expiration_date="2026-09-10")
    assert days_until_expiration(item, date(2026, 9, 10)) == 0


def test_days_until_expiration_positive_when_future():
    item = _pantry_item(expiration_date="2026-09-15")
    assert days_until_expiration(item, date(2026, 9, 10)) == 5


# ------------------------------------------------------------------
# recipe_missing_ingredients / recipes_makeable_from_pantry
# ------------------------------------------------------------------

def test_recipe_missing_ingredients_empty_when_fully_stocked():
    recipe = _recipe(ingredients=[{"name": "Flour", "quantity": 2.0, "unit": "cups", "notes": ""}])
    pantry = [_pantry_item(name="Flour", quantity=5.0, unit="cups")]
    assert recipe_missing_ingredients(recipe, pantry) == []


def test_recipe_missing_ingredients_when_absent():
    recipe = _recipe(ingredients=[{"name": "Flour", "quantity": 2.0, "unit": "cups", "notes": ""}])
    assert recipe_missing_ingredients(recipe, []) == ["Flour"]


def test_recipe_missing_ingredients_matching_unit_checks_quantity():
    recipe = _recipe(ingredients=[{"name": "Eggs", "quantity": 3.0, "unit": "each", "notes": ""}])
    pantry = [_pantry_item(name="Eggs", quantity=2.0, unit="each")]
    assert recipe_missing_ingredients(recipe, pantry) == ["Eggs"]


def test_recipe_missing_ingredients_mismatched_unit_falls_back_to_presence_only():
    # Pantry has 5 lbs of flour; recipe wants 2 cups — units don't
    # match, so this is a real, honest "presence only" case, not a
    # fabricated cross-unit quantity comparison.
    recipe = _recipe(ingredients=[{"name": "Flour", "quantity": 2.0, "unit": "cups", "notes": ""}])
    pantry = [_pantry_item(name="Flour", quantity=5.0, unit="lbs")]
    assert recipe_missing_ingredients(recipe, pantry) == []


def test_recipe_missing_ingredients_case_insensitive_name_match():
    recipe = _recipe(ingredients=[{"name": "FLOUR", "quantity": 1.0, "unit": "", "notes": ""}])
    pantry = [_pantry_item(name="flour", quantity=1.0, unit="")]
    assert recipe_missing_ingredients(recipe, pantry) == []


def test_a_recipe_with_no_ingredients_saved_is_never_makeable():
    unnamed = _recipe(recipe_id="r2", ingredients=[{"name": " ", "quantity": 0.0, "unit": "", "notes": ""}])
    assert recipes_makeable_from_pantry([_recipe(recipe_id="r1", ingredients=[]), unnamed], []) == []


def test_recipes_makeable_from_pantry_sorts_fewest_missing_first():
    fully_makeable = _recipe(recipe_id="r1", ingredients=[{"name": "Eggs", "quantity": 1.0, "unit": "each", "notes": ""}])
    fully_makeable.name = "A Recipe"
    partly_makeable = _recipe(recipe_id="r2", ingredients=[
        {"name": "Eggs", "quantity": 1.0, "unit": "each", "notes": ""},
        {"name": "Milk", "quantity": 1.0, "unit": "cup", "notes": ""},
    ])
    partly_makeable.name = "B Recipe"
    pantry = [_pantry_item(name="Eggs", quantity=5.0, unit="each")]

    results = recipes_makeable_from_pantry([partly_makeable, fully_makeable], pantry)
    assert [r.recipe_id for r, _ in results] == ["r1", "r2"]
    assert results[0][1] == []
    assert results[1][1] == ["Milk"]


# ------------------------------------------------------------------
# Grocery list CRUD + add_missing_ingredients_to_grocery_list
# ------------------------------------------------------------------

def test_add_grocery_item_persists_across_a_fresh_load(isolated_paths):
    context = _make_context()
    manager = _make_manager(context)
    manager.add_grocery_item(name="Milk", quantity=1.0, unit="gallon")

    reloaded = KitchenManager(context)
    items = reloaded.all_grocery_items()
    assert len(items) == 1
    assert items[0].name == "Milk"


def test_set_grocery_item_checked(isolated_paths):
    context = _make_context()
    manager = _make_manager(context)
    item = manager.add_grocery_item(name="Milk")
    manager.set_grocery_item_checked(item.item_id, True)
    assert manager.get_grocery_item(item.item_id).checked is True


def test_clear_checked_grocery_items_removes_only_checked(isolated_paths):
    context = _make_context()
    manager = _make_manager(context)
    checked = manager.add_grocery_item(name="Milk")
    unchecked = manager.add_grocery_item(name="Eggs")
    manager.set_grocery_item_checked(checked.item_id, True)
    manager.clear_checked_grocery_items()
    remaining = manager.all_grocery_items()
    assert len(remaining) == 1
    assert remaining[0].item_id == unchecked.item_id


def test_add_missing_ingredients_to_grocery_list_adds_only_missing(isolated_paths):
    context = _make_context()
    manager = _make_manager(context)
    recipe = manager.add_recipe(name="X")
    manager.add_ingredient(recipe.recipe_id, "Flour", 2.0, "cups")
    manager.add_ingredient(recipe.recipe_id, "Eggs", 2.0, "each")
    manager.add_pantry_item(name="Flour", quantity=5.0, unit="cups")

    added = manager.add_missing_ingredients_to_grocery_list(recipe.recipe_id)
    assert [a.name for a in added] == ["Eggs"]
    assert [g.name for g in manager.all_grocery_items()] == ["Eggs"]


def test_add_missing_ingredients_to_grocery_list_skips_existing_duplicates(isolated_paths):
    context = _make_context()
    manager = _make_manager(context)
    recipe = manager.add_recipe(name="X")
    manager.add_ingredient(recipe.recipe_id, "Eggs", 2.0, "each")
    manager.add_grocery_item(name="eggs")  # already on the list, different casing

    added = manager.add_missing_ingredients_to_grocery_list(recipe.recipe_id)
    assert added == []
    assert len(manager.all_grocery_items()) == 1


# ------------------------------------------------------------------
# Meal log + meal-frequency queries
# ------------------------------------------------------------------

def test_log_meal_persists_across_a_fresh_load(isolated_paths):
    context = _make_context()
    manager = _make_manager(context)
    recipe = manager.add_recipe(name="X")
    manager.log_meal(recipe.recipe_id, "2026-09-01", "family dinner")

    reloaded = KitchenManager(context)
    entries = reloaded.all_meal_log_entries()
    assert len(entries) == 1
    assert entries[0].recipe_id == recipe.recipe_id
    assert entries[0].notes == "family dinner"


def test_log_meal_defaults_to_today(isolated_paths):
    context = _make_context()
    manager = _make_manager(context)
    recipe = manager.add_recipe(name="X")
    entry = manager.log_meal(recipe.recipe_id)
    assert entry.date == date.today().isoformat()


def test_log_meal_grants_xp_to_the_active_profile(isolated_paths):
    """2026-09-11 gamification pass — logging a meal is a fresh entry
    every call, never an idempotency risk."""
    context = _make_context()
    manager = _make_manager(context)
    context.profiles = ProfileManager(context)
    context.profiles.create_profile(name="Alex", make_active=True)
    recipe = manager.add_recipe(name="X")

    manager.log_meal(recipe.recipe_id)

    assert context.profiles.get_active_profile().total_xp == 5


def test_log_meal_grants_xp_with_no_active_profile_does_not_raise(isolated_paths):
    context = _make_context()
    manager = _make_manager(context)
    context.profiles = ProfileManager(context)
    recipe = manager.add_recipe(name="X")
    manager.log_meal(recipe.recipe_id)  # must not raise


def test_log_meal_stamps_the_active_profile_id(isolated_paths):
    """Multi-user pass (2026-09-14) — same auto-attribution precedent
    core.workout_manager.WorkoutSession.profile_id already established."""
    context = _make_context()
    manager = _make_manager(context)
    context.profiles = ProfileManager(context)
    profile = context.profiles.create_profile(name="Alex", make_active=True)
    recipe = manager.add_recipe(name="X")

    entry = manager.log_meal(recipe.recipe_id)

    assert entry.profile_id == profile.profile_id


def test_log_meal_with_no_active_profile_leaves_profile_id_none(isolated_paths):
    context = _make_context()
    manager = _make_manager(context)
    context.profiles = ProfileManager(context)
    recipe = manager.add_recipe(name="X")

    entry = manager.log_meal(recipe.recipe_id)

    assert entry.profile_id is None


def test_log_meal_completes_the_mission_that_unlocks_it(isolated_paths):
    """"Cook it to unlock it" (2026-09-14) — logging a meal for a
    recipe is the real completion trigger for whatever active Mission
    names that recipe in recipe_unlocks, not a separate manual step."""
    context = _make_context()
    manager = _make_manager(context)
    context.missions = MissionManager(context)
    recipe = manager.add_recipe(name="Homemade Ramen", locked=True)
    mission = context.missions.add_mission(name="Cook Homemade Ramen", recipe_unlocks=[recipe.recipe_id])

    manager.log_meal(recipe.recipe_id)

    assert context.missions.get_mission(mission.mission_id).status == "completed"
    assert manager.get_recipe(recipe.recipe_id).locked is False


def test_log_meal_does_not_touch_unrelated_active_missions(isolated_paths):
    context = _make_context()
    manager = _make_manager(context)
    context.missions = MissionManager(context)
    recipe = manager.add_recipe(name="X")
    other_recipe = manager.add_recipe(name="Y", locked=True)
    unrelated_mission = context.missions.add_mission(name="Cook Y", recipe_unlocks=[other_recipe.recipe_id])

    manager.log_meal(recipe.recipe_id)

    assert context.missions.get_mission(unrelated_mission.mission_id).status == "active"


def test_log_meal_with_no_missions_manager_does_not_raise(isolated_paths):
    context = _make_context()
    manager = _make_manager(context)
    recipe = manager.add_recipe(name="X")
    manager.log_meal(recipe.recipe_id)  # context.missions is None — must not raise


def test_log_meal_grants_nutrition_skill_xp(isolated_paths):
    """"My Hero's Path" (2026-09-11)."""
    isolated_paths.mkdir(parents=True, exist_ok=True)
    (isolated_paths / "skill_definitions.json").write_text(
        json.dumps({"skills": [{"skill_id": "nutrition", "name": "Nutrition", "category": "Body"}]})
    )
    context = _make_context()
    manager = _make_manager(context)
    context.profiles = ProfileManager(context)
    context.skills = SkillManager(context)
    profile = context.profiles.create_profile(name="Alex", make_active=True)
    recipe = manager.add_recipe(name="X")

    manager.log_meal(recipe.recipe_id)

    assert context.skills.get_progress(profile.profile_id, "nutrition").total_xp == 5


def test_times_made_counts_within_range(isolated_paths):
    context = _make_context()
    manager = _make_manager(context)
    recipe = manager.add_recipe(name="X")
    manager.log_meal(recipe.recipe_id, "2026-01-01")
    manager.log_meal(recipe.recipe_id, "2026-06-01")
    manager.log_meal(recipe.recipe_id, "2026-09-01")

    assert manager.times_made(recipe.recipe_id) == 3
    assert manager.times_made(recipe.recipe_id, start_date="2026-05-01") == 2
    assert manager.times_made(recipe.recipe_id, start_date="2026-05-01", end_date="2026-07-01") == 1


def test_last_made_date_returns_most_recent(isolated_paths):
    context = _make_context()
    manager = _make_manager(context)
    recipe = manager.add_recipe(name="X")
    manager.log_meal(recipe.recipe_id, "2026-01-01")
    manager.log_meal(recipe.recipe_id, "2026-09-01")
    assert manager.last_made_date(recipe.recipe_id) == "2026-09-01"


def test_last_made_date_none_when_never_made(isolated_paths):
    context = _make_context()
    manager = _make_manager(context)
    recipe = manager.add_recipe(name="X")
    assert manager.last_made_date(recipe.recipe_id) is None


# ------------------------------------------------------------------
# Multi-user pass (2026-09-14) — per-profile times_made/last_made_date
# ------------------------------------------------------------------

def test_times_made_filters_to_one_profile_when_given(isolated_paths):
    """The vision doc's own worked example: one shared recipe, each
    profile's own times_made stays independent."""
    context = _make_context()
    manager = _make_manager(context)
    context.profiles = ProfileManager(context)
    zac = context.profiles.create_profile(name="Zac", make_active=True)
    faith = context.profiles.create_profile(name="Faith", make_active=False)
    recipe = manager.add_recipe(name="Japanese Curry")
    manager.log_meal(recipe.recipe_id, "2026-01-01")  # as Zac (active)
    manager.log_meal(recipe.recipe_id, "2026-01-02")  # as Zac (active)

    context.profiles.set_active_profile(faith.profile_id)
    manager.log_meal(recipe.recipe_id, "2026-01-03")  # as Faith

    assert manager.times_made(recipe.recipe_id) == 3  # household total, unchanged
    assert manager.times_made(recipe.recipe_id, profile_id=zac.profile_id) == 2
    assert manager.times_made(recipe.recipe_id, profile_id=faith.profile_id) == 1


def test_times_made_counts_unattributed_entries_toward_every_profile(isolated_paths):
    """Entries logged before this field existed (or with no active
    profile) stay shared — same convention core.rewards_manager.
    is_attributed_to() already established."""
    context = _make_context()
    manager = _make_manager(context)
    context.profiles = ProfileManager(context)
    profile = context.profiles.create_profile(name="Alex")
    recipe = manager.add_recipe(name="X")
    manager.log_meal(recipe.recipe_id, "2026-01-01")  # no active profile -> profile_id=None

    assert manager.times_made(recipe.recipe_id, profile_id=profile.profile_id) == 1


def test_last_made_date_filters_to_one_profile_when_given(isolated_paths):
    context = _make_context()
    manager = _make_manager(context)
    context.profiles = ProfileManager(context)
    zac = context.profiles.create_profile(name="Zac", make_active=True)
    faith = context.profiles.create_profile(name="Faith", make_active=False)
    recipe = manager.add_recipe(name="X")
    manager.log_meal(recipe.recipe_id, "2026-01-01")  # as Zac

    context.profiles.set_active_profile(faith.profile_id)
    manager.log_meal(recipe.recipe_id, "2026-09-01")  # as Faith

    assert manager.last_made_date(recipe.recipe_id, profile_id=zac.profile_id) == "2026-01-01"
    assert manager.last_made_date(recipe.recipe_id, profile_id=faith.profile_id) == "2026-09-01"
    assert manager.last_made_date(recipe.recipe_id) == "2026-09-01"  # household


# ------------------------------------------------------------------
# RecipeUserStats — "shared object + user relationship" pattern
# ------------------------------------------------------------------

def test_get_recipe_user_stats_returns_a_fresh_default_when_none_exists(isolated_paths):
    context = _make_context()
    manager = _make_manager(context)
    stats = manager.get_recipe_user_stats("zac-id", "recipe-id")
    assert stats.rating is None
    assert stats.favorite is False
    assert stats.personal_notes == ""


def test_set_recipe_rating_persists_across_a_fresh_load(isolated_paths):
    context = _make_context()
    manager = _make_manager(context)
    recipe = manager.add_recipe(name="Japanese Curry")
    manager.set_recipe_rating("zac-id", recipe.recipe_id, 4.5)

    reloaded = KitchenManager(context)
    assert reloaded.get_recipe_user_stats("zac-id", recipe.recipe_id).rating == 4.5


def test_set_recipe_favorite_persists(isolated_paths):
    context = _make_context()
    manager = _make_manager(context)
    recipe = manager.add_recipe(name="Japanese Curry")
    manager.set_recipe_favorite("zac-id", recipe.recipe_id, True)
    assert manager.get_recipe_user_stats("zac-id", recipe.recipe_id).favorite is True


def test_set_recipe_personal_notes_persists(isolated_paths):
    context = _make_context()
    manager = _make_manager(context)
    recipe = manager.add_recipe(name="Japanese Curry")
    manager.set_recipe_personal_notes("zac-id", recipe.recipe_id, "Add more carrots")
    assert manager.get_recipe_user_stats("zac-id", recipe.recipe_id).personal_notes == "Add more carrots"


def test_recipe_user_stats_stay_independent_per_profile(isolated_paths):
    context = _make_context()
    manager = _make_manager(context)
    recipe = manager.add_recipe(name="Japanese Curry")
    manager.set_recipe_rating("zac-id", recipe.recipe_id, 4.5)
    manager.set_recipe_rating("faith-id", recipe.recipe_id, 5.0)

    assert manager.get_recipe_user_stats("zac-id", recipe.recipe_id).rating == 4.5
    assert manager.get_recipe_user_stats("faith-id", recipe.recipe_id).rating == 5.0


def test_setting_one_field_does_not_reset_another_already_set(isolated_paths):
    context = _make_context()
    manager = _make_manager(context)
    recipe = manager.add_recipe(name="X")
    manager.set_recipe_rating("zac-id", recipe.recipe_id, 4.5)
    manager.set_recipe_favorite("zac-id", recipe.recipe_id, True)

    stats = manager.get_recipe_user_stats("zac-id", recipe.recipe_id)
    assert stats.rating == 4.5
    assert stats.favorite is True


def test_favorite_recipe_ids_returns_only_this_profiles_favorites(isolated_paths):
    context = _make_context()
    manager = _make_manager(context)
    r1 = manager.add_recipe(name="X")
    r2 = manager.add_recipe(name="Y")
    manager.set_recipe_favorite("zac-id", r1.recipe_id, True)
    manager.set_recipe_favorite("faith-id", r2.recipe_id, True)

    assert manager.favorite_recipe_ids("zac-id") == [r1.recipe_id]
    assert manager.favorite_recipe_ids("faith-id") == [r2.recipe_id]


# ------------------------------------------------------------------
# Recipe.unlocked_by_profile_id / unlocked_at
# ------------------------------------------------------------------

def test_unlock_recipe_stamps_who_and_when(isolated_paths):
    context = _make_context()
    manager = _make_manager(context)
    context.profiles = ProfileManager(context)
    profile = context.profiles.create_profile(name="Faith", make_active=True)
    recipe = manager.add_recipe(name="X", locked=True)

    unlocked = manager.unlock_recipe(recipe.recipe_id)

    assert unlocked.unlocked_by_profile_id == profile.profile_id
    assert unlocked.unlocked_at is not None


def test_unlock_recipe_with_no_active_profile_leaves_unlocked_by_none(isolated_paths):
    context = _make_context()
    manager = _make_manager(context)
    context.profiles = ProfileManager(context)
    recipe = manager.add_recipe(name="X", locked=True)

    unlocked = manager.unlock_recipe(recipe.recipe_id)

    assert unlocked.unlocked_by_profile_id is None
    assert unlocked.unlocked_at is not None


def test_delete_meal_log_entry_removes_it(isolated_paths):
    context = _make_context()
    manager = _make_manager(context)
    recipe = manager.add_recipe(name="X")
    entry = manager.log_meal(recipe.recipe_id, "2026-09-01")
    manager.delete_meal_log_entry(entry.entry_id)
    assert manager.all_meal_log_entries() == []


# ------------------------------------------------------------------
# recipes_makeable_now — manager convenience wrapper
# ------------------------------------------------------------------

def test_recipes_makeable_now_uses_current_recipes_and_pantry(isolated_paths):
    context = _make_context()
    manager = _make_manager(context)
    recipe = manager.add_recipe(name="X")
    manager.add_ingredient(recipe.recipe_id, "Eggs", 2.0, "each")
    manager.add_pantry_item(name="Eggs", quantity=6.0, unit="each")

    results = manager.recipes_makeable_now()
    assert len(results) == 1
    assert results[0][0].recipe_id == recipe.recipe_id
    assert results[0][1] == []


# ------------------------------------------------------------------
# locked / unlock_recipe — "Recipe Unlocked" (2026-09-12)
# ------------------------------------------------------------------

class _FakeNotifications:
    """Notifications that are only remembered, so a test can see what was raised."""
    def __init__(self):
        """None raised yet."""
        self.calls: list[dict] = []

    def notify(self, title, message, level="info", source="system"):
        """Remembers a notification."""
        self.calls.append({"title": title, "message": message, "level": level, "source": source})


def test_recipe_locked_defaults_to_false(isolated_paths):
    manager = _make_manager(_make_context())
    recipe = manager.add_recipe(name="Homemade Ramen")
    assert recipe.locked is False


def test_recipe_locked_round_trips_through_to_dict_from_dict(isolated_paths):
    recipe = Recipe(recipe_id="r1", name="Homemade Ramen", locked=True)
    assert Recipe.from_dict(recipe.to_dict()).locked is True


def test_recipe_locked_backward_compatible_with_old_shape(isolated_paths):
    recipe = Recipe.from_dict({"recipe_id": "r1", "name": "Chili"})
    assert recipe.locked is False


def test_add_recipe_accepts_locked_true(isolated_paths):
    manager = _make_manager(_make_context())
    recipe = manager.add_recipe(name="Homemade Ramen", locked=True)
    assert recipe.locked is True


def test_unlock_recipe_transitions_locked_to_unlocked_and_notifies(isolated_paths):
    context = _make_context()
    context.notifications = _FakeNotifications()
    manager = _make_manager(context)
    recipe = manager.add_recipe(name="Homemade Ramen", locked=True)

    unlocked = manager.unlock_recipe(recipe.recipe_id)

    assert unlocked.locked is False
    assert manager.get_recipe(recipe.recipe_id).locked is False
    assert len(context.notifications.calls) == 1
    assert context.notifications.calls[0]["title"] == "\U0001F513 Recipe Unlocked!"
    assert "Homemade Ramen" in context.notifications.calls[0]["message"]


def test_unlock_recipe_already_unlocked_is_a_silent_no_op(isolated_paths):
    context = _make_context()
    context.notifications = _FakeNotifications()
    manager = _make_manager(context)
    recipe = manager.add_recipe(name="Chili")  # locked=False by default

    result = manager.unlock_recipe(recipe.recipe_id)

    assert result.locked is False
    assert context.notifications.calls == []


def test_unlock_recipe_called_twice_only_notifies_once(isolated_paths):
    context = _make_context()
    context.notifications = _FakeNotifications()
    manager = _make_manager(context)
    recipe = manager.add_recipe(name="Homemade Ramen", locked=True)

    manager.unlock_recipe(recipe.recipe_id)
    manager.unlock_recipe(recipe.recipe_id)

    assert len(context.notifications.calls) == 1


def test_unlock_recipe_unknown_id_returns_none(isolated_paths):
    manager = _make_manager(_make_context())
    assert manager.unlock_recipe("does-not-exist") is None
