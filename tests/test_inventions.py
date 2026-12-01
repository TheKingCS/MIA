"""
tests.test_inventions
=======================

Homestead tech from his own ideas (core/inventions.py, core/tech_blocks.py): a sketch's words become building blocks
with cheaper choices and the questions to decide; a design's parts are priced, its pins safe with Wi-Fi on and never
used twice, its power budgeted, and its firmware whole (every pin filled, relays off at power-up, a low water tank
never watered from, a low fertilizer tank never dosed from); a sketch is kept by its content and read by the vision
model; kept, changed and put on his bench through the actions; connected to MIA (a Lab sensor a reading, its key
shown once, only its own person's old sensors removed, a reading added later not reported until reconnected); its
own live panel; the parts his printer can make for it; a coop door that opens at dawn, shuts after dusk and at
power-up, and a cover shut at power-up; a design that can't be built safely refused, and rules held to their range;
many plants sharing the board's six soil sensors; its build made a mission once; an idea in his words brainstormed in code (one no block answers goes on); what his inventions need said once a day through the daily
check (a coop door open at night, a quiet system's stale readings never said as fact); and by voice.
"""

from __future__ import annotations

import re
from types import SimpleNamespace as E

import pytest

from core import inventions, tech_blocks
from core.inventions import Invention

# What his sketch of a collapsible per-plant greenhouse says (Zac, 2026-11-30).
SKETCH = ("TITLE: collapsible per plant greenhouse\nclosed\nopen\nCould have rollers on track to auto open + adjust for "
          "temp\nH2O\nFertilizer\nCould connect to sensors to tell when to water/fertilize + open/close\nTHINGS:\n"
          "a water tank and a fertilizer tank joined by a tee with two valves\na tower planter with 12 pots")


def test_a_sketch_becomes_blocks_with_cheaper_choices_and_questions():
    idea = inventions.brainstorm("", SKETCH, plants=4)
    assert idea["blocks"] == {"air_temp": 1, "tank_level": 2, "water_valve": 1, "dosing_pump": 1, "track_motor": 1,
                              "drip_line": 4, "soil_moisture": 4, "controller": 1, "power_12v": 1}
    uses = {a["use"]: a["instead_of"] for a in idea["alternatives"]}
    assert uses == {"wax_opener": "track_motor", "water_pump": "water_valve", "power_solar": "power_12v"}
    assert any("above the plants" in q for q in idea["questions"])
    assert inventions.need_plants(SKETCH) == 12  # "a tower planter with 12 pots"


def test_pins_are_safe_with_wifi_and_never_shared_and_too_many_is_said():
    pins = tech_blocks.allocate([("a", ("analog",) * 6), ("b", ("output", "input")), ("c", ("i2c",)), ("d", ("i2c",))])
    assert pins["a"] == [34, 35, 36, 39, 32, 33]  # ADC1 only: ADC2 stops reading with Wi-Fi on
    assert pins["b"] == [25, 26] and pins["c"] == pins["d"] == [21, 22]
    flat = [p for k in ("a", "b") for p in pins[k]]
    assert len(flat) == len(set(flat)) and not set(flat) & {0, 2, 5, 12, 14, 15, 1, 3, 6, 7, 8, 9, 10, 11}
    with pytest.raises(ValueError, match="more pins than one ESP32"):
        tech_blocks.allocate([("a", ("analog",) * 7)])
    with pytest.raises(ValueError, match="more pins than one ESP32"):
        tech_blocks.allocate([("a", ("output",) * 13)])


def test_the_greenhouse_design_is_priced_budgeted_and_its_firmware_whole():
    inv = Invention("i1", "Per-plant greenhouse", blocks=inventions.brainstorm("", SKETCH, 4)["blocks"])
    got = inventions.design(inv)
    assert got["cost"] == round(sum(r["total"] for r in got["parts"]), 2) and 100 < got["cost"] < 200
    assert got["power"]["supply_ok"] and got["power"]["rails"]["12V"] == 2.8
    used = [p for pins in got["pins"].values() for p in pins]
    assert len(used) == len(set(used))
    fw = got["firmware"]
    assert "{" not in re.sub(r"\{[^{}]*\}", "", fw.replace("{0}", "")) or fw.count("{") == fw.count("}")
    assert fw.count("{") == fw.count("}") and not re.search(r"\{(?:pin\d|n)\}", fw)
    assert "const int RELAY_ON = LOW;" in fw
    for relay in ("VALVE_PIN_0", "DOSE_PIN_0"):  # off before it's an output: nothing switches on at power-up
        assert fw.index(f"digitalWrite({relay}, RELAY_OFF);") < fw.index(f"pinMode({relay}, OUTPUT);")
    assert "zone0 < WATER_BELOW && tankOk(0)" in fw and "if (tankOk(1) && (lastDose == 0" in fw
    assert "if (!coverOpen && air0 > OPEN_ABOVE) moveCover(true);" in fw
    assert fw.index("#include <DHT.h>") < fw.index("const int SOIL_PIN_0")  # includes first
    files = inventions.project_files(inv)
    assert "adafruit/DHT sensor library" in files["platformio.ini"] and files["src/main.cpp"] == fw


def test_a_passive_opener_needs_no_board_and_a_design_too_big_is_said():
    lid = Invention("i2", "Cold frame lid", blocks={"wax_opener": 2})
    got = inventions.design(lid)
    assert got["pins"] == {} and got["cost"] == 56.0 and got["power"]["rails"] == {}
    big = Invention("i3", "Big bed", blocks={"soil_moisture": 7, "controller": 1})
    with pytest.raises(ValueError, match="holds at most 6"):
        inventions.design(big)


@pytest.fixture
def home(tmp_path):
    """A household with its inventions."""
    context = E(home_dir=tmp_path, config=None)
    context.inventions = inventions.InventionBook(context, data_dir=tmp_path)
    return context


JPEG = b"\xff\xd8\xff\xe0" + b"sketch" * 10


def test_a_sketch_is_kept_by_its_content_and_read_by_the_vision_model(home):
    got = inventions.read_sketch(home, JPEG, ask=lambda model, prompt, image: SKETCH)
    assert got["title"] == "collapsible per plant greenhouse" and got["plants"] == 12
    assert inventions.sketch_path(home, got["file"]).read_bytes() == JPEG
    assert inventions.read_sketch(home, JPEG, ask=lambda *a: SKETCH)["file"] == got["file"]  # one file, not two
    assert inventions.sketch_path(home, "../inventions.json") is None
    with pytest.raises(ValueError, match="JPEG, PNG or WebP"):
        inventions.keep_sketch(home, b"not a picture")
    with pytest.raises(ValueError, match="aren't answering"):
        inventions.read_sketch(home, JPEG, ask=lambda *a: 1 / 0)


def test_kept_changed_and_put_on_his_bench_through_the_actions(home, tmp_path, monkeypatch):
    from core.actions import ACTION_TYPES, ActionError

    name = inventions.keep_sketch(home, JPEG)
    said = ACTION_TYPES["invention.add"].execute(home, {"name": "Per-plant greenhouse", "sketch_file": name,
                                                        "sketch_words": SKETCH, "plants": "4"})
    assert said.startswith("Kept Per-plant greenhouse in your inventions, with a first design. Per-plant greenhouse: "
                           "about $")
    inv = home.inventions.inventions[0]
    assert inv.blocks["soil_moisture"] == 4 and inv.sketch_file == name
    ACTION_TYPES["invention.update"].execute(home, {"invention_id": inv.invention_id,
                                                    "blocks": {**inv.blocks, "track_motor": 0, "wax_opener": 4},
                                                    "rules": {"open_above": 30}, "stage": "designing"})
    again = inventions.InventionBook(home, data_dir=tmp_path).inventions[0]
    assert "track_motor" not in again.blocks and again.blocks["wax_opener"] == 4 and again.rules == {"open_above": 30}
    with pytest.raises(ActionError, match="No block called"):
        ACTION_TYPES["invention.update"].execute(home, {"invention_id": inv.invention_id, "blocks": {"laser": 1}})
    with pytest.raises(ActionError, match="isn't kept here"):
        ACTION_TYPES["invention.add"].execute(home, {"name": "X", "sketch_file": "0123456789abcdef.jpg"})
    monkeypatch.setattr(inventions, "bench_folder", lambda inv: tmp_path / "labs" / "greenhouse")
    ACTION_TYPES["invention.bench"].execute(home, {"invention_id": inv.invention_id})
    assert (tmp_path / "labs" / "greenhouse" / "src" / "main.cpp").read_text(encoding="utf-8").startswith("#include")
    page = inventions.page(home)
    assert page["inventions"][0]["design"]["cost"] > 0 and page["blocks"]


def test_by_voice_an_idea_is_brainstormed_then_kept(home, monkeypatch):
    from core import assistant_lab_actions as voice

    said = voice._invention_ideas(home, {"idea": "auto water my 6 tomato plants from a rain barrel"})
    assert said.startswith("For that I'd use ") and "Soil moisture (capacitive) x6" in said
    assert "keep it as an invention" in said
    assert voice._invention_design(home, {}).startswith("You haven't kept any inventions yet")
    monkeypatch.setattr("core.actions.run_as_tool", lambda context, kind, params: f"ran {kind} {params['name']}")
    assert voice._keep_invention(home, {"name": "Tomato waterer", "idea": "auto water"}) == "ran invention.add Tomato waterer"


def test_connect_to_mia_makes_a_lab_sensor_a_reading_and_the_firmware_reports_them(home, tmp_path):
    from core.sensors import SensorStore

    home.sensors = SensorStore(home, data_dir=tmp_path)
    inv = home.inventions.add("Bed waterer", need="water 2 plants from the tank", plants=2)
    got = inventions.connect(home, "p1", inv.invention_id, "http://pc:8000/api/sensors/reading")
    names = [s["name"] for s in got["sensors"]]
    assert names == ["Bed waterer soil 1", "Bed waterer soil 2", "Bed waterer tank"]
    assert '#define MIA_URL "http://pc:8000/api/sensors/reading"' in got["secrets_h"]
    keys = [line.split('"')[1] for line in got["secrets_h"].splitlines() if "SENSOR_KEY_" in line]
    assert len(keys) == 3 and all(home.sensors.by_key(k) for k in keys)
    kept = json_of(tmp_path / "inventions.json")
    assert not any(k in kept for k in keys)  # the keys are never kept with the invention, only their names
    fw = inventions.design(home.inventions.get(inv.invention_id))["firmware"]
    assert "reportToMia(0, SENSOR_KEY_SOIL0, soil0);" in fw and "WiFi.begin(WIFI_NAME, WIFI_PASSWORD);" in fw
    again = inventions.connect(home, "p1", inv.invention_id)  # new keys: the old ones stop working
    assert not any(home.sensors.by_key(k) for k in keys) and len(home.sensors.sensors) == 3
    assert again["secrets_h"].count("SENSOR_KEY_") == 3
    lid = home.inventions.add("Lid", need="a vent lid")
    lid = home.inventions.update(lid.invention_id, blocks={"wax_opener": 1})
    with pytest.raises(ValueError, match="no readings to send"):
        inventions.connect(home, "p1", lid.invention_id)


def json_of(path) -> str:
    """The text of a store's file, sealed or not (core/at_rest.open_text)."""
    from core.at_rest import open_text

    return open_text(path)


def test_a_design_names_the_parts_his_printer_can_make_at_sizes_the_catalog_takes():
    from core import print_catalog

    inv = Invention("i4", "Per-plant greenhouse", blocks=inventions.brainstorm("", SKETCH, 4)["blocks"])
    prints = inventions.design(inv)["prints"]
    assert [p["item"] for p in prints] == ["enclosure", "spacer", "film-clip", "enclosure"]
    for p in prints:  # every size inside the item's own range, so Make It never refuses it
        item = print_catalog.BY_ID[p["item"]]
        for size in item.sizes:
            assert size.least <= p["sizes"][size.key] <= size.most, (p["item"], size.key)


def test_a_coop_door_opens_at_dawn_shuts_after_dusk_and_at_power_up():
    idea = inventions.brainstorm("an automatic chicken coop door that opens at dawn and closes at dusk, and a fan "
                                 "when it's too hot")
    assert idea["blocks"] == {"air_temp": 1, "daylight": 1, "coop_door": 1, "fan": 1, "controller": 1, "power_12v": 1}
    got = inventions.design(Invention("c1", "Coop", blocks=idea["blocks"]))
    fw = got["firmware"]
    assert got["pins"]["daylight:0"] == [34] and fw.count("{") == fw.count("}")
    setup = fw[fw.index("void setup()"):fw.index("void loop()")]
    assert "digitalWrite(DOOR_CLOSE_0, HIGH);" in setup  # a known, safe place after a power cut
    assert "if (millis() - darkSince > DOOR_CLOSE_DELAY)" in fw and "if (!doorOpen && light0 > DOOR_OPEN_LIGHT)" in fw
    assert "digitalWrite(FAN_PIN_0, air0 > FAN_ABOVE ? RELAY_ON : RELAY_OFF);" in fw
    assert fw.index("digitalWrite(FAN_PIN_0, RELAY_OFF);") < fw.index("pinMode(FAN_PIN_0, OUTPUT);")
    assert inventions.brainstorm("a light for the shed")["blocks"] == {}  # light alone drives nothing yet


def test_a_design_that_cant_be_built_safely_is_refused_and_rules_stay_in_their_range(home):
    inv = home.inventions.add("Bed", need="water 4 plants from the tank", plants=4)
    refused = {
        "A valve or a pump": {**inv.blocks, "water_pump": 1},
        "never runs dry": {"water_pump": 1, "soil_moisture": 1, "controller": 1},
        "dosed into the water": {"dosing_pump": 1, "tank_level": 1, "controller": 1},
        "not both": {"track_motor": 1, "vent_servo": 1, "air_temp": 1, "controller": 1},
        "at most 1 of": {"track_motor": 2, "air_temp": 1, "controller": 1},
    }
    for said, blocks in refused.items():
        with pytest.raises(ValueError, match=said):
            home.inventions.update(inv.invention_id, blocks=blocks)
    with pytest.raises(ValueError, match="Each block's count"):
        home.inventions.update(inv.invention_id, blocks={"soil_moisture": "lots"})
    for rules, said in (({"water_seconds": -60}, "goes from 5"), ({"dose_days": 60}, "goes from 1"),
                        ({"open_above": 22, "close_below": 22}, "at least 2"), ({"water_below": "inf"}, "goes from")):
        with pytest.raises(ValueError, match=said):
            home.inventions.update(inv.invention_id, rules=rules)
    inv.rules = {"water_seconds": -60, "dose_days": 99}  # a record written before the checks: held to its range
    assert inventions.rules_of(inv)["water_seconds"] == 5 and inventions.rules_of(inv)["dose_days"] == 30


def test_the_cover_shuts_at_power_up_and_motor_drivers_wait_for_the_board(home):
    inv = Invention("c2", "Cover", blocks={"track_motor": 1, "air_temp": 1, "controller": 1, "power_12v": 1})
    fw = inventions.design(inv)["firmware"]
    setup = fw[fw.index("void setup()"):fw.index("void loop()")]
    assert "moveCover(false);" in setup  # after a power cut on a cold night, never left open
    assert setup.index("digitalWrite(TRACK_EN_0, LOW);") < setup.index("pinMode(TRACK_OPEN_0, OUTPUT);") < \
        setup.index("digitalWrite(TRACK_EN_0, HIGH);") < setup.index("moveCover(false);")


def test_many_plants_share_the_boards_six_soil_sensors_and_the_words_pick_the_right_blocks():
    idea = inventions.brainstorm("water 12 plants from the tank", "", 12)
    assert idea["blocks"]["soil_moisture"] == 6 and inventions.design(Invention("b", "Bed", blocks=idea["blocks"]))
    assert any("one sensor watches about 2 plants" in q for q in idea["questions"])
    assert inventions.boards_needed({"soil_moisture": 7}) == 2
    assert "coop_door" not in inventions.brainstorm("open the greenhouse door when it's hot")["blocks"]
    assert "dosing_pump" not in inventions.brainstorm("feed the chickens and fill their water tank")["blocks"]
    assert "coop_door" in inventions.brainstorm("a door for the chicken coop that shuts at dusk")["blocks"]


def test_a_reading_added_after_connecting_is_not_reported_until_reconnected(home, tmp_path):
    from core.sensors import SensorStore

    home.sensors = SensorStore(home, data_dir=tmp_path)
    inv = home.inventions.add("Bed", need="water 2 plants from the tank", plants=2)
    inventions.connect(home, "p1", inv.invention_id)
    home.inventions.update(inv.invention_id, blocks={**inv.blocks, "air_temp": 1})
    got = inventions.design(home.inventions.get(inv.invention_id))
    assert "SENSOR_KEY_AIR0" not in got["firmware"] and "SENSOR_KEY_SOIL0" in got["firmware"]
    assert got["notes"][0].startswith("Reconnect it to MIA to send air too")


def test_connecting_never_removes_another_persons_sensors(home, tmp_path):
    from core.sensors import SensorStore

    home.sensors = SensorStore(home, data_dir=tmp_path)
    inv = home.inventions.add("Bed", need="water 2 plants from the tank", plants=2)
    first = inventions.connect(home, "p1", inv.invention_id)
    inventions.connect(home, "p2", inv.invention_id)  # someone else in the house connects it too
    assert all(home.sensors.get(s["id"]) for s in first["sensors"])  # p1's keep working


def test_a_connected_invention_gets_its_own_live_panel_from_its_blocks():
    from datetime import datetime

    inv = Invention("p1", "Bed", blocks={"soil_moisture": 1, "tank_level": 1, "water_valve": 1, "air_temp": 1,
                                         "track_motor": 1, "controller": 1, "power_12v": 1},
                    sensor_ids=["s1"], connected_keys=["SENSOR_KEY_SOIL0"])
    now = datetime(2026, 11, 30, 18, 0)
    logged = {"Bed soil": [E(value=40.0, timestamp="2026-11-30T17:00:00"), E(value=33.0, timestamp="2026-11-30T17:58:00")],
              "Bed tank": [E(value=0.0, timestamp="2026-11-30T17:58:00")],
              "Bed cover open": [E(value=1.0, timestamp="2026-11-30T17:58:00")]}
    context = E(data_logger=E(list_series=lambda: list(logged), readings_for=lambda s: logged.get(s, [])))
    got = inventions.panel(context, inv, now)
    said = [r["said"] for r in got["readings"]]
    assert said == ["Soil 33%", "Air: no reading yet", "Tank low: refill it", "Cover open"]
    assert got["readings"][0]["trend"] == [40.0, 33.0] and not got["quiet"]
    assert got["needs"] == ["Tank is low: refill it."]
    later = inventions.panel(context, inv, datetime(2026, 11, 30, 19, 0))
    assert later["quiet"] and later["needs"][0].startswith("Not heard from since Nov 30 17:58")
    assert inventions.panel(context, Invention("p2", "Unconnected", blocks={"soil_moisture": 1})) is None


def test_what_his_inventions_need_is_said_once_a_day_and_an_open_coop_door_at_night():
    from datetime import datetime

    inv = Invention("d1", "Coop", blocks={"daylight": 1, "coop_door": 1, "tank_level": 1, "controller": 1,
                                          "power_12v": 1}, sensor_ids=["s"], connected_keys=["SENSOR_KEY_LIGHT0"])
    logged = {"Coop light": [E(value=2.0, timestamp="2026-12-01T22:55:00")],
              "Coop tank": [E(value=0.0, timestamp="2026-12-01T22:55:00")],
              "Coop door open": [E(value=1.0, timestamp="2026-12-01T22:55:00")]}
    context = E(data_logger=E(list_series=lambda: list(logged), readings_for=lambda s: logged.get(s, [])),
                inventions=E(inventions=[inv]))
    found = inventions.findings(context, datetime(2026, 12, 1, 23, 0))
    assert [f["text"] for f in found] == ["Coop: Tank is low: refill it.",
                                          "Coop says the coop door is still open at 23:00: check it shut and every "
                                          "hen is in."]
    keys = [f["key"] for f in found]
    for series in logged.values():  # still reporting after midnight
        series.append(E(value=series[-1].value, timestamp="2026-12-02T00:28:00"))
    after_midnight = inventions.findings(context, datetime(2026, 12, 2, 0, 30))
    assert after_midnight[-1]["key"] == keys[-1]  # the same night: said once
    quiet = inventions.findings(context, datetime(2026, 12, 2, 3, 0))  # nothing heard since 00:28
    assert quiet[0]["text"].startswith("Coop: Not heard from since") and len(quiet) == 1  # a quiet door isn't trusted
    logged["Coop door open"] = [E(value=1.0, timestamp="2026-12-01T12:55:00")]
    logged["Coop light"] = [E(value=80.0, timestamp="2026-12-01T12:55:00")]
    logged["Coop tank"] = [E(value=1.0, timestamp="2026-12-01T12:55:00")]
    assert inventions.findings(context, datetime(2026, 12, 1, 13, 0)) == []  # open by day: as it should be


def test_an_invention_is_built_step_by_step_as_a_mission_once(tmp_path, monkeypatch):
    from core.actions import ACTION_TYPES, ActionError
    from tests.engine_world import build_world

    world = build_world(tmp_path, monkeypatch)
    world.inventions = inventions.InventionBook(world, data_dir=tmp_path)
    inv = world.inventions.add("Bed waterer", need="water 2 plants from the tank", plants=2)
    said = ACTION_TYPES["invention.mission"].execute(world, {"invention_id": inv.invention_id})
    assert said.startswith('Made the mission "Build: Bed waterer" with ') and "first: Order the parts (about $" in said
    mission = next(m for m in world.missions.all_missions() if m.name == "Build: Bed waterer")
    steps = [o.description for o in mission.objectives]
    assert steps[0].startswith("Order the parts") and steps[-1].startswith("Connect it to MIA")
    assert any(s.startswith("Calibrate each soil sensor") for s in steps)
    assert world.inventions.get(inv.invention_id).stage == "building"
    with pytest.raises(ActionError, match="already in your Missions"):
        ACTION_TYPES["invention.mission"].execute(world, {"invention_id": inv.invention_id})


def test_an_idea_in_his_words_is_brainstormed_in_code_and_one_no_block_answers_goes_on():
    from core import assistant_turn
    from core.parity import desktop_registry

    context = E(assistant_actions=desktop_registry(), inventions=None)
    door = assistant_turn._own_tool_reply(context, "how could I automate the chicken coop door")
    assert door.startswith("For that I'd use Coop door (12 V linear actuator), Daylight") and "plants" not in door
    assert "keep it as an invention" in door
    assert assistant_turn._own_tool_reply(context, "I have an idea for a better birthday party") is None
    planter = assistant_turn._own_tool_reply(context, "I have an idea for a self-watering planter for 6 tomato plants")
    assert "Soil moisture (capacitive) x6" in planter and "How many plants" not in planter
