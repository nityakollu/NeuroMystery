
import json
import pytest

from game.engine import GameEngine
from llm.interpreter import LLMInterpreter
from llm.schemas import validate_action


class MockLLMClient:
    def __init__(self, response):
        self.response = response

    def generate(self, **kwargs):
        return self.response


class FailingLLMClient:
    def generate(self, **kwargs):
        raise RuntimeError("Simulated API failure")


@pytest.fixture
def game():
    return GameEngine()


def test_valid_llm_action(game):
    client = MockLLMClient(
        json.dumps({"action": "move", "room": "library"})
    )

    interpreter = LLMInterpreter(game.state, client)

    assert interpreter.parse("Take me to the books") == {
        "action": "move",
        "room": "library"
    }

    assert interpreter.last_source == "llm"


def test_invalid_json_fallback(game):
    client = MockLLMClient("Invalid JSON")
    interpreter = LLMInterpreter(game.state, client)

    assert interpreter.parse("Go to the library") == {
        "action": "move",
        "room": "library"
    }

    assert interpreter.last_source == "fallback"


def test_api_failure_fallback(game):
    interpreter = LLMInterpreter(
        game.state, FailingLLMClient()
    )

    assert interpreter.parse("search") == {
        "action": "search"
    }

    assert interpreter.last_source == "fallback"


def test_unsupported_action(game):
    client = MockLLMClient(
        '{"action": "teleport", "room": "library"}'
    )

    interpreter = LLMInterpreter(game.state, client)

    assert interpreter.parse("Teleport me") == {
        "action": "unknown"
    }


def test_hallucinated_room(game):
    client = MockLLMClient(
        '{"action": "move", "room": "basement"}'
    )

    interpreter = LLMInterpreter(game.state, client)

    assert interpreter.parse("Go downstairs") == {
        "action": "unknown"
    }


def test_locked_room_rejected(game):
    client = MockLLMClient(
        '{"action": "move", "room": "secret_passage"}'
    )

    interpreter = LLMInterpreter(game.state, client)

    assert interpreter.parse("Enter the secret passage") == {
        "action": "unknown"
    }


def test_undiscovered_evidence_rejected(game):
    client = MockLLMClient(json.dumps({
        "action": "confront",
        "character": "eleanor",
        "evidence": "torn_glove"
    }))

    interpreter = LLMInterpreter(game.state, client)

    assert interpreter.parse("Confront Eleanor") == {
        "action": "unknown"
    }


def test_context_excludes_hidden_information(game):
    interpreter = LLMInterpreter(game.state)
    context = interpreter._build_context()

    assert "world_truth" not in context
    assert "solution" not in context
    assert "secret_passage" not in context["rooms"]
    assert "passage" not in context["characters"]["eleanor"]["topics"]
    assert context["discovered_evidence"] == {}


def test_interpreter_does_not_change_state(game):
    client = MockLLMClient(
        '{"action": "move", "room": "library"}'
    )

    interpreter = LLMInterpreter(game.state, client)

    before = game.state.current_room
    interpreter.parse("Go to the library")

    assert game.state.current_room == before


def test_invalid_theory_type():
    with pytest.raises(ValueError):
        validate_action({
            "action": "solve",
            "theory": {"arthur_murdered": "false"}
        })


def test_unknown_input_does_not_trigger_fallback(game):
    client = MockLLMClient('{"action": "unknown"}')
    interpreter = LLMInterpreter(game.state, client)

    assert interpreter.parse("Don't go to the library") == {
        "action": "unknown"
    }

    assert interpreter.last_source == "llm"


def test_engine_uses_llm_when_enabled():
    client = MockLLMClient(json.dumps({"action": "move", "room": "library"}))
    game = GameEngine(use_llm=True, llm_client=client)

    result = game.process("take me to the room with all the books")

    assert result["success"] and result["room"] == "Library"
    assert game.interpreter.last_source == "llm"


def test_engine_falls_back_when_llm_fails():
    game = GameEngine(use_llm=True, llm_client=FailingLLMClient())

    assert game.process("go to the library")["room"] == "Library"
    assert game.interpreter.last_source == "fallback"
