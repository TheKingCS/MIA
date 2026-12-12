"""The maker extras' shared store (core/maker_store.py): records by id in named lists, settings, kept in the
household's folder through the atomic write, a damaged file starting empty, and one store kept on the context."""

from core.maker_store import MakerStore, home_of, number, store_for
from tests.maker_world import maker  # noqa: F401  (the fixture)


class Things(MakerStore):
    """A store for the test."""

    FILE = "things.json"
    ATTR = "things_store"
    LISTS = ("things",)


def test_records_and_settings_round_trip_in_the_households_folder(maker):  # noqa: F811
    store = store_for(maker, Things)
    assert store is store_for(maker, Things) and store.data_dir == home_of(maker) == maker.home_dir
    made = store.add("things", {"name": "spoon"})
    store.update("things", made["id"], name="ladle")
    store.set_settings(colour="green", gone=None)
    again = Things(maker)
    assert again.get("things", made["id"])["name"] == "ladle" and again.settings == {"colour": "green"}
    again.remove("things", made["id"])
    assert Things(maker).items("things") == []


def test_a_damaged_file_starts_empty_and_numbers_are_checked(maker):  # noqa: F811
    import pytest

    (maker.home_dir / "things.json").parent.mkdir(parents=True, exist_ok=True)
    (maker.home_dir / "things.json").write_text("{not json", encoding="utf-8")
    assert Things(maker).items("things") == []
    assert number("$1,200.50", "The price") == 1200.5 and number("", "x", 3) == 3
    with pytest.raises(ValueError):
        number("-2", "The price")
