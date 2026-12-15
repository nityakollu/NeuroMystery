
import json
import pytest

from llm.dialogue import DialogueGenerator


class MockLLMClient:
    def __init__(self, response):
        self.response = response

    def generate(self, **kwargs):
        return self.response


class FailingLLMClient:
    def generate(self, **kwargs):
        raise RuntimeError("Simulated API failure")


CANONICAL = "I never entered the library that night."


def generate_dialogue(client):
    generator = DialogueGenerator(client)

    result = generator.generate(
        character_name="Eleanor Blackwood",
        personality="Calm and guarded",
        canonical_response=CANONICAL,
        player_input="Were you in the library?"
    )

    return generator, result


def test_valid_reaction():
    client = MockLLMClient(
        '{"reaction": "guarded"}'
    )

    generator, result = generate_dialogue(client)

    assert result["reaction"] == (
        DialogueGenerator.REACTIONS["guarded"]
    )
    assert generator.last_source == "llm"


def test_canonical_response_preserved():
    client = MockLLMClient(
        '{"reaction": "hesitant"}'
    )

    _, result = generate_dialogue(client)

    assert result["response"] == CANONICAL


@pytest.mark.parametrize("response", [
    "Invalid JSON",
    '{"reaction": "invented_reaction"}',
    '{"reaction": 123}',
    '{"reaction": "guarded", "response": "New story"}',
    '{"response": "I murdered Arthur"}',
    '[]'
])
def test_invalid_output_fallback(response):
    client = MockLLMClient(response)

    generator, result = generate_dialogue(client)

    assert result["reaction"] == ""
    assert result["response"] == CANONICAL
    assert generator.last_source == "fallback"


def test_api_failure_preserves_response():
    generator, result = generate_dialogue(
        FailingLLMClient()
    )

    assert result["reaction"] == ""
    assert result["response"] == CANONICAL
    assert generator.last_source == "fallback"


def test_neutral_reaction():
    client = MockLLMClient(
        '{"reaction": "neutral"}'
    )

    generator, result = generate_dialogue(client)

    assert result["reaction"] == ""
    assert result["response"] == CANONICAL
    assert generator.last_source == "llm"
