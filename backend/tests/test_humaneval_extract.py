"""The starter's minimal extraction: what it takes, and two answers it gets wrong.

Offline: plain strings and the echo; no network, no model. The last two tests
record known gaps of the minimal rules: answers that are right as text but
give no code, or the wrong code. When you close a gap, change its test and
raise EXTRACTOR_VERSION.
"""

from token_viewer.humaneval.echo import echo_completion
from token_viewer.humaneval.extract import extract_code

FENCE: str = "`" * 3
CODE: str = "def add(a: int, b: int) -> int:\n    return a + b\n"


def block(code: str, label: str = "python") -> str:
    """Return code in a closed block with a label."""
    return f"{FENCE}{label}\n{code}{FENCE}"


def test_one_python_block_gives_its_code() -> None:
    assert extract_code(block(CODE)) == CODE


def test_the_text_around_the_block_is_left_out() -> None:
    content = f"Here is the function:\n\n{block(CODE)}\n\nIt adds two numbers."
    assert extract_code(content) == CODE


def test_a_block_without_a_label_counts_as_python() -> None:
    assert extract_code(block(CODE, label="")) == CODE


def test_a_block_of_another_language_is_skipped() -> None:
    content = block("pip install nothing\n", label="bash") + "\n" + block(CODE)
    assert extract_code(content) == CODE


def test_bare_code_without_backticks_is_taken_whole() -> None:
    assert extract_code(CODE) == CODE


def test_a_block_that_never_closes_gives_no_code() -> None:
    assert extract_code(f"{FENCE}python\n{CODE}") is None


def test_an_empty_answer_gives_no_code() -> None:
    assert extract_code(None) is None
    assert extract_code("  \n") is None


def test_the_echo_gives_back_the_prompt_and_the_reference_solution() -> None:
    prompt = 'def add(a: int, b: int) -> int:\n    """Add two numbers."""\n'
    solution = "    return a + b\n"
    content = echo_completion(prompt, solution)["choices"][0]["message"]["content"]
    assert extract_code(content) == prompt + solution


def test_known_gap_a_closing_fence_on_the_last_line_of_code() -> None:
    """Right as text, but the closing backticks follow the code: no code."""
    content = f"{FENCE}python\n{CODE.rstrip()}{FENCE}"
    assert extract_code(content) is None


def test_known_gap_an_example_before_the_function() -> None:
    """Right as text, but the first block is an example: the wrong code."""
    example = "print(add(1, 2))\n"
    content = f"Usage first:\n\n{block(example)}\n\nThe function:\n\n{block(CODE)}"
    assert extract_code(content) == example
