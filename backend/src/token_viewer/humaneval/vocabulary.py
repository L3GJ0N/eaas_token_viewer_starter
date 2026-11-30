"""The comparison's fixed words: sides, oracles, statuses, causes and owners.

Each is a Literal type, so that the view-models carry exactly these values and
the generated TypeScript types turn them into string unions. Use them in your
model too: the page knows exactly these values. HUMANEVAL.md, section 5, says
when each one applies.
"""

from collections.abc import Mapping
from typing import Literal, TypeAlias

Side: TypeAlias = Literal["left", "right"]
"""One of the page's two sides."""

Oracle: TypeAlias = Literal["base", "plus"]
"""The tests an answer is graded with.

base: the original HumanEval tests. plus: the tests of HumanEval+, with many
more inputs.
"""

Thinking: TypeAlias = Literal["on", "off", "unavailable"]
"""What the thinking switch meant for a run.

unavailable: the model has no switch. A run that sends no switch gets the chat
template's default, which is on for Nemotron 3.5 Lightning: record what it
meant, never null.
"""

AnswerStatus: TypeAlias = Literal["ok", "length", "empty", "error", "missing"]
"""What became of one task's request.

ok: an answer with text, finished normally. length: cut off at max_tokens; its
content may be null. empty: finished normally, with null or empty content.
error: every attempt failed. missing: never requested. Answers with status
error or missing are not graded.
"""

VerdictStatus: TypeAlias = Literal["passed", "failed", "excluded", "not_graded"]
"""The outcome of grading one answer with one oracle."""

Cause: TypeAlias = Literal[
    "passed",
    "assertion_failed",
    "runtime_error",
    "syntax_error",
    "missing_entry_point",
    "recursion_error",
    "import_error",
    "no_code",
    "cut_off",
    "timeout",
    "memory_error",
    "environment_error",
    "test_load_error",
    "no_result",
    "excluded",
]
"""Why a verdict came out as it did; OWNER says whose fault that is."""

Owner: TypeAlias = Literal["none", "model", "limits", "environment", "pipeline"]
"""Whose fault a cause is.

model: the answer. limits: our time limit, memory or max_tokens. environment:
the runner environment, such as a missing numpy. pipeline: our own code, such
as a test that does not load.
"""

OWNER: Mapping[Cause, Owner] = {
    "passed": "none",
    "assertion_failed": "model",
    "runtime_error": "model",
    "syntax_error": "model",
    "missing_entry_point": "model",
    "recursion_error": "model",
    "import_error": "model",
    "no_code": "model",
    "cut_off": "limits",
    "timeout": "limits",
    "memory_error": "limits",
    "environment_error": "environment",
    "test_load_error": "pipeline",
    "no_result": "pipeline",
    "excluded": "none",
}
"""The owner of every cause. A cause has exactly one owner."""

RunState: TypeAlias = Literal["complete", "partial", "empty"]
"""How far a stored run got: every task answered, some, or none."""

Presence: TypeAlias = Literal["complete", "partial", "missing"]
"""Whether the store holds a run of an experiment: complete, partial or none."""

RunSource: TypeAlias = Literal["generated", "imported"]
"""Where a run came from: your generate command, or an import."""
