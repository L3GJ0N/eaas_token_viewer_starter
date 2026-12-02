"""The echo answer source: a task's reference solution, shaped like a chat answer.

The registry's route echo answers every task with its own reference solution:
no network, no key, no cost. Your generate command treats it as a route like
any other, so you can build your store, your extraction and your runner
before a single request leaves your machine. With a working extraction and
runner, the echo passes every task it can (HUMANEVAL.md, section 4).

echo_completion only builds the body of an answer. It reads no dataset and
extracts nothing: your code reads the task's prompt and reference solution
from the dataset and passes them in.
"""

from typing import Any, Final

ECHO_MODEL: Final[str] = "reference"
"""The model name an echo answer reports."""


def echo_completion(prompt: str, canonical_solution: str) -> dict[str, Any]:
    """Return a chat completion body that answers a task with its reference solution.

    The answer's content is the prompt followed by the reference solution, in
    one Python code block, as a chat model would write it: the complete
    function, with the helper functions and imports the prompt holds. The body
    is the same on every call: the echo is deterministic.

    Args:
        prompt: The task's prompt, from the dataset.
        canonical_solution: The task's reference solution, from the dataset.
    """
    code: str = prompt + canonical_solution
    if not code.endswith("\n"):
        code += "\n"
    return {
        "id": "echo",
        "object": "chat.completion",
        "created": 0,
        "model": ECHO_MODEL,
        "choices": [
            {
                "index": 0,
                "message": {
                    "role": "assistant",
                    "content": f"```python\n{code}```",
                },
                "finish_reason": "stop",
            }
        ],
        "usage": {"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0},
    }
