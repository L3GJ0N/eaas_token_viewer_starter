"""The comparison's contract: the generated types, the vocabulary, the interface.

These tests read the sub-application's OpenAPI description and the starter's
own modules; none of them needs a server, the network or a dataset.
"""

import json
import re
from typing import Any, get_args

import pytest

from token_viewer.humaneval.api import create_humaneval_app
from token_viewer.humaneval.controller import ComparisonController
from token_viewer.humaneval.echo import ECHO_MODEL, echo_completion
from token_viewer.humaneval.fake_controller import FakeComparisonController
from token_viewer.humaneval.view_models import ComparisonViewModel
from token_viewer.humaneval.vocabulary import (
    OWNER,
    AnswerStatus,
    Cause,
    Owner,
    VerdictStatus,
)


def schemas() -> dict[str, Any]:
    """Return the schemas of the comparison's OpenAPI description."""
    description: dict[str, Any] = create_humaneval_app(
        FakeComparisonController()
    ).openapi()
    found: dict[str, Any] = description["components"]["schemas"]
    return found


def received(found: dict[str, Any], names: list[str]) -> list[str]:
    """Name these schemas and every schema they refer to, directly or not."""
    seen: list[str] = []
    waiting: list[str] = list(names)
    while waiting:
        name: str = waiting.pop()
        if name not in seen:
            seen.append(name)
            waiting += re.findall(
                r'"#/components/schemas/([^"]+)"', json.dumps(found[name])
            )
    return sorted(seen)


def enum_of(schema: dict[str, Any]) -> set[str]:
    """Return the string values a field's schema allows, also inside anyOf."""
    values: set[str] = set(schema.get("enum", []))
    for option in schema.get("anyOf", []):
        values |= set(option.get("enum", []))
    return values


def test_the_contract_keeps_the_generated_types_simple() -> None:
    found: dict[str, Any] = schemas()
    # Every field the page receives is required, so none is optional in
    # TypeScript; X | None becomes X | null, never undefined.
    optional: list[str] = [
        name
        for name in received(found, ["ComparisonViewModel", "Refusal"])
        if set(found[name].get("properties", {}))
        != set(found[name].get("required", []))
    ]
    assert optional == []
    assert [name for name in found if name.endswith(("-Input", "-Output"))] == []


def test_the_vocabulary_reaches_the_types_as_string_unions() -> None:
    found: dict[str, Any] = schemas()
    verdict: dict[str, Any] = found["VerdictView"]["properties"]
    assert enum_of(verdict["cause"]) == set(get_args(Cause))
    assert enum_of(verdict["owner"]) == set(get_args(Owner))
    assert enum_of(verdict["status"]) == set(get_args(VerdictStatus))
    assert enum_of(found["OutputView"]["properties"]["status"]) == set(
        get_args(AnswerStatus)
    )


def test_every_cause_has_exactly_one_owner() -> None:
    assert set(OWNER) == set(get_args(Cause))
    assert set(OWNER.values()) <= set(get_args(Owner))


def test_a_comparison_controller_that_misses_a_command_cannot_be_created() -> None:
    class Incomplete(ComparisonController):
        """Has view_model, and none of the other commands."""

        def view_model(self) -> ComparisonViewModel:
            """Show what the fake shows."""
            return FakeComparisonController().view_model()

    with pytest.raises(TypeError, match="select_experiment"):
        Incomplete()  # type: ignore[abstract]


def test_the_echo_answers_like_a_chat_completion() -> None:
    prompt: str = 'def add(a: int, b: int) -> int:\n    """Add."""\n'
    body: dict[str, Any] = echo_completion(prompt, "    return a + b\n")
    [choice] = body["choices"]
    assert body["object"] == "chat.completion"
    assert body["model"] == ECHO_MODEL
    assert choice["finish_reason"] == "stop"
    assert choice["message"]["content"] == (
        "```python\n" + prompt + "    return a + b\n```"
    )
    assert body["usage"]["completion_tokens"] == 0
    # Deterministic: a second call gives the same body.
    assert echo_completion(prompt, "    return a + b\n") == body


def test_the_fake_shows_every_status_on_its_page() -> None:
    # The page draws each status; the made-up runs together show all of them.
    controller: FakeComparisonController = FakeComparisonController()
    answers: set[str] = set()
    verdicts: set[str] = set()
    causes: set[str] = set()
    for key in ("fake-greedy", "fake-sampled", "fake-imported"):
        shown: ComparisonViewModel = controller.select_experiment("left", key)
        for row in shown.tasks:
            detail: ComparisonViewModel = controller.select_task(row.task_id)
            assert detail.task is not None
            output = detail.task.left.output
            answers.add("missing" if output is None else output.status)
            for verdict in detail.task.left.verdicts:
                verdicts.add(verdict.status)
                if verdict.cause is not None:
                    causes.add(verdict.cause)
    assert answers == set(get_args(AnswerStatus))
    assert verdicts == set(get_args(VerdictStatus))
    assert {"passed", "assertion_failed", "timeout", "cut_off", "excluded"} <= causes
