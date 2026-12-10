"""A small maker's world for the maker extras' tests (core/maker_extras_actions.py and its modules): the crafting
shop of tests/test_crafting.py plus the business book and email drafts, with the maker-extras action kinds added for
the test and taken away after it (so a test run before they're wired into core/actions.py leaves ACTION_TYPES as it
found it)."""

import pytest

from core.actions import ACTION_TYPES


@pytest.fixture
def maker(tmp_path, monkeypatch):
    """The crafting shop with a business book, email drafts and the maker-extras action kinds."""
    from core.business_book import BusinessBook
    from core.email_drafts import EmailDrafts

    world = _shop(tmp_path, monkeypatch)
    world.business = BusinessBook(world, data_dir=world.home_dir)
    world.email_drafts = EmailDrafts(world, data_dir=world.my_dir)
    before = set(ACTION_TYPES)
    import core.maker_extras_actions as extras

    extras._register()
    yield world
    for kind in set(ACTION_TYPES) - before:
        ACTION_TYPES.pop(kind, None)


def _shop(tmp_path, monkeypatch):
    """The crafting shop's world (tests/test_crafting.py's fixture body)."""
    from core.actions import ActionCenter
    from core.craft_recipes import CraftRecipeBook
    from core.job_manager import JobManager
    from core.ledger_manager import LedgerManager
    from core.material_manager import MaterialManager
    from core.product_manager import ProductManager
    from tests.engine_world import build_world

    world = build_world(tmp_path, monkeypatch)
    here = world.home_dir
    world.materials = MaterialManager(world, data_dir=here)
    world.products = ProductManager(world, data_dir=here)
    world.jobs = JobManager(world, data_dir=here)
    world.ledger = LedgerManager(world, data_dir=here)
    world.craft_recipes = CraftRecipeBook(world, data_dir=here)
    world.actions = ActionCenter()
    return world


def do(world, kind, **params):
    """Proposes and approves an action; the proposal (its result line, or its error)."""
    p = world.actions.propose(world, kind, params)
    return world.actions.approve(world, p.proposal_id)
