"""A hundred-and-sixty-ninth mixed day (2026-12-18): the small talk of a day.

What it is: "say that again" and "can you repeat that", which went to the model (it retold her answer in other
words), and "I'm heading to town", which went to the model though she keeps the grocery list. What it does: checks a
repeat gives her last answer word for word through a whole turn (and goes to the model when she hasn't said
anything), that only repeats are read as one, and that going to town reads the list out before the trip's habits.
How: through `run_assistant_turn` with a stand-in model, `talk_it_out._REPEAT`, `_own_tool_for` and
`money_rules.money_rule`.
"""

from types import SimpleNamespace

import pytest

from core.assistant_turn import _own_tool_for
from core.money_rules import money_rule
from core.talk_it_out import _REPEAT
from tests.engine_world import build_world


@pytest.mark.parametrize("said", ["say that again", "can you repeat that?", "repeat that please", "what did you say",
                                  "what did you just say?", "come again?", "Could you say it again"])
def test_a_repeat_is_read_as_one(said):
    assert _REPEAT.match(said)


@pytest.mark.parametrize("said", ["say that again and add milk", "repeat that recipe for four", "what did you say about "
                                  "the goats", "I said that again"])
def test_more_than_a_repeat_is_not_read_as_one(said):
    assert not _REPEAT.match(said)


def test_a_repeat_gives_her_last_answer_word_for_word(tmp_path, monkeypatch):
    from core.assistant_turn import run_assistant_turn
    from core.conversation_manager import ConversationManager
    from core.llm_manager import ChatReply

    world = build_world(tmp_path, monkeypatch)
    world.conversations = ConversationManager(world, data_dir=world.my_dir)
    asked = []
    world.llm = SimpleNamespace(chat_with_tools=lambda m, t: asked.append(1) or ChatReply(content="Hello there."))
    fresh = world.conversations.create_conversation()
    assert run_assistant_turn(world, fresh, "say that again").replies == ["Hello there."] and asked
    conversation = world.conversations.create_conversation()
    [said] = run_assistant_turn(world, conversation, "how many cups in a quart").replies
    asked.clear()
    assert run_assistant_turn(world, conversation, "say that again").replies == [said] and not asked


@pytest.mark.parametrize("said", ["I'm heading to town", "we're going into town later", "I am driving to town now"])
def test_going_to_town_reads_the_grocery_list_first(said, tmp_path, monkeypatch):
    world = build_world(tmp_path, monkeypatch)
    assert _own_tool_for(SimpleNamespace(), said) == ("money_rule", True)
    answer = money_rule(world, said)
    open_items = [g.name for g in world.kitchen.all_grocery_items() if not g.checked]
    assert answer.startswith(f"On the grocery list: {', '.join(open_items)}." if open_items else
                             "Your grocery list is empty") and "Gas up" in answer


def test_staying_in_town_is_not_a_trip():
    found = _own_tool_for(SimpleNamespace(), "I'm in town")
    assert not found or found[0] != "money_rule"
