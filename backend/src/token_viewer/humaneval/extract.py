"""The starter's minimal extraction: the code in a chat answer, for grading.

The tests need a Python function; a chat answer is text. The template
humaneval-chat-v1 asks for the complete function in one Python code block, and
an answer that obeys is Markdown: a line of three backticks with the label
python, the code, and a line of three backticks. extract_code turns such text
into code with three rules, and with nothing more:

1. The first closed block labelled python, py or python3, or not labelled at
   all: its code.
2. No backticks at all: the whole content. EvalPlus's archive holds its
   programs this way, as bare code.
3. Anything else: None, no code.

Yours: these rules are deliberately minimal. An answer can be right as text
and still give no code, or the wrong code, because its form is not what the
rules expect; the verdict then blames the model for the parser's failure. Such
a false zero changes your counts and every comparison built on them. Find out
what the rules miss, decide what to do about it, record every change under a
new EXTRACTOR_VERSION, and never search an answer's reasoning for code
(HUMANEVAL.md, section 6). The tests in test_humaneval_extract.py show two
answers the rules get wrong.
"""

import re
from typing import Final

EXTRACTOR_VERSION: Final[str] = "starter-1"
"""The version of these rules: it belongs in your verdict identity."""

_BLOCK: Final[re.Pattern[str]] = re.compile(
    r"^```[ \t]*(?P<language>[A-Za-z0-9_+-]*)[^\n]*\n(?P<code>.*?)^```[ \t\r]*$",
    re.MULTILINE | re.DOTALL,
)
"""A closed block: an opening line of backticks, the code, a closing line."""

_PYTHON: Final[frozenset[str]] = frozenset({"python", "py", "python3", ""})
"""The labels that count as Python; a block without a label counts too."""


def extract_code(content: str | None) -> str | None:
    """Return the code in an answer's content, or None if the rules find none.

    Args:
        content: The answer's content as stored, never its reasoning.
    """
    if content is None or not content.strip():
        return None
    for block in _BLOCK.finditer(content):
        if block["language"].lower() in _PYTHON:
            return block["code"]
    if "```" not in content:
        return content
    return None
