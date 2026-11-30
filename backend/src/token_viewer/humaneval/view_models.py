"""The comparison's view-models: what its views receive, and the contract with the page.

The same rules as in token_viewer/view_models.py keep the generated types
simple: no default values in what the page receives, so that every field is
required in OpenAPI; no computed fields and no custom serializers. An optional
value is typed X | None and is always present. FastAPI describes these classes
at /api/humaneval/openapi.json, and npm run types:humaneval turns that
description into frontend/src/humaneval/schema.d.ts. After a change here,
restart the back end and run npm run types:humaneval in the frontend folder.

The docstring under each field becomes its description in OpenAPI, in
/api/humaneval/docs and in the generated TypeScript types.

The page follows the four steps of a comparison: choose the experiment,
inspect the exact input, inspect the recorded output, check the executable
verdict. It shows every field: the ones it does not draw appear as JSON under
"More from the view-model".
"""

from pydantic import BaseModel, ConfigDict

from token_viewer.humaneval.vocabulary import (
    AnswerStatus,
    Cause,
    Oracle,
    Owner,
    Presence,
    RunSource,
    RunState,
    Side,
    Thinking,
    VerdictStatus,
)


class StoreView(BaseModel):
    """Where the controller read the runs, and when."""

    model_config = ConfigDict(use_attribute_docstrings=True)

    path: str
    """The store's folder, as the back end sees it."""
    read_at: str
    """When the controller last read the store, in ISO 8601 with a time zone."""


class ExperimentOption(BaseModel):
    """One experiment a side can show: all runs with one generation identity."""

    model_config = ConfigDict(use_attribute_docstrings=True)

    key: str
    """What select_experiment receives: the generation identity's short form."""
    name: str
    """A name for people, such as the registry entry's."""
    runs: int
    """How many runs of this experiment the store holds."""
    answered: int
    """The most tasks any one of these runs has answered."""
    total: int
    """The number of tasks of the dataset, 164 for HumanEval+."""


class RunOption(BaseModel):
    """One stored run of the chosen experiment."""

    model_config = ConfigDict(use_attribute_docstrings=True)

    key: str
    """What select_run receives: the run's id."""
    label: str
    """A name for people, such as the run's start time."""
    state: RunState
    """Whether every task, some tasks or no task has a final answer."""
    answered: int
    """The tasks with a final answer: status ok, length or empty."""
    total: int
    """The number of tasks of the dataset."""
    source: RunSource
    """Whether the run was generated here or imported."""


class SentField(BaseModel):
    """One field of a request body, as it was sent."""

    model_config = ConfigDict(use_attribute_docstrings=True)

    name: str
    """The field's name in the request body, such as temperature."""
    value: str
    """The value as sent, as JSON text: 0.0, true, "low" or an object."""


class ReportedCount(BaseModel):
    """What the provider's answers said about who served them."""

    model_config = ConfigDict(use_attribute_docstrings=True)

    provider: str
    """The provider an answer named, or "not reported" when it named none."""
    model: str
    """The model an answer named, or "not reported" when it named none."""
    answers: int
    """How many answers of the run named this provider and model."""


class CheckResult(BaseModel):
    """The last check of an experiment: its declaration against today's state."""

    model_config = ConfigDict(use_attribute_docstrings=True)

    checked_at: str
    """When the check ran, in ISO 8601 with a time zone."""
    declared_revision: str | None
    """The revision the experiment declares, or None when it declares none."""
    current_commit: str | None
    """The repository's commit on Hugging Face today, or None if not known."""
    weights_same: bool | None
    """Whether the weight files' SHA-256 equal the declared revision's, or None."""
    run_state: Presence
    """Whether the store holds a complete run of it, a partial one or none."""
    command: str
    """The terminal command that creates or resumes the run."""
    note: str
    """What the check cannot tell, in words meant for the user."""


class Provenance(BaseModel):
    """What was run, what was only declared, and what the answers reported."""

    model_config = ConfigDict(use_attribute_docstrings=True)

    declared_repo: str | None
    """The Hugging Face repository the experiment declares, or None."""
    declared_revision: str | None
    """The declared revision of that repository, or None."""
    route: str
    """How the answers were obtained: a route of the registry, or an import's source."""
    model_id: str
    """The model as the route names it."""
    routing: str | None
    """The routing object as sent, as JSON text, or None when none was sent."""
    reported: list[ReportedCount]
    """Every provider and model the run's answers named, with their counts."""
    mixed: bool
    """Whether the answers named more than one provider or model."""
    thinking: Thinking
    """What the thinking switch meant for this experiment."""
    sampling: list[SentField]
    """The sampling and length fields as sent, or as an import declares them."""
    not_sent: list[str] | None
    """Sampling fields not sent: the provider chose them; None if not known."""
    runs: int
    """How many runs of this experiment the store holds."""
    distinct_answer_sets: int
    """How many different sets of answers those runs hold."""
    generation_identity: str
    """The generation identity in full."""
    prompt_set: str | None
    """The hash of the task prompts the answers were given for, or None if not known."""
    check: CheckResult | None
    """The last check of this experiment, or None before the first."""


class Score(BaseModel):
    """pass@1 of one side, with one oracle, over the tasks both sides share."""

    model_config = ConfigDict(use_attribute_docstrings=True)

    oracle: Oracle
    """The tests these verdicts come from."""
    passed: int
    """The shared tasks whose answer passed."""
    denominator: int
    """The shared tasks graded with this oracle on both sides."""
    pass_at_1: float | None
    """passed divided by denominator, or None when the denominator is 0."""
    excluded: list[str]
    """Tasks left out on purpose, such as an oracle that is not valid for a task."""
    verdict_identity: str | None
    """The verdict identity these verdicts belong to, or None before grading."""


class SideView(BaseModel):
    """One side of the comparison: an experiment, one of its runs, its scores."""

    model_config = ConfigDict(use_attribute_docstrings=True)

    side: Side
    """Which side this is."""
    experiment: str | None
    """The chosen experiment's key, or None before a choice."""
    run: str | None
    """The chosen run's key, or None while the experiment has no run."""
    runs: list[RunOption]
    """The runs of the chosen experiment."""
    provenance: Provenance | None
    """The provenance line of the chosen experiment, or None without one."""
    scores: list[Score]
    """pass@1 per oracle over the tasks both sides share."""
    truncated: int
    """How many answers of this run were cut off at max_tokens: status length."""
    notices: list[str]
    """What is partial, missing or not graded, and the command that fixes it."""


class VerdictCell(BaseModel):
    """One verdict in the task list: an oracle and its outcome."""

    model_config = ConfigDict(use_attribute_docstrings=True)

    oracle: Oracle
    """The tests of this verdict."""
    status: VerdictStatus
    """The outcome."""
    cause: Cause | None
    """Why, or None when the answer was not graded."""


class TaskRow(BaseModel):
    """One task of the dataset, with the verdicts of both sides."""

    model_config = ConfigDict(use_attribute_docstrings=True)

    task_id: str
    """The task's id, such as HumanEval/0: what select_task receives."""
    left: list[VerdictCell]
    """The left side's verdicts, one per oracle."""
    right: list[VerdictCell]
    """The right side's verdicts, one per oracle."""
    shared: bool
    """Whether both sides have a final answer for this task."""
    same_prompt: bool | None
    """Whether both answers were given for the same prompt text, or None."""


class MessageView(BaseModel):
    """One chat message of a request, as it was sent."""

    model_config = ConfigDict(use_attribute_docstrings=True)

    role: str
    """Who speaks, such as user."""
    content: str
    """What the message says."""


class InputView(BaseModel):
    """Step 2: the exact input of one request, as far as it is known."""

    model_config = ConfigDict(use_attribute_docstrings=True)

    messages: list[MessageView]
    """The chat messages as sent; empty when none were recorded."""
    sent: list[SentField]
    """Every other field of the request body, as sent."""
    prompt_tokens: int | None
    """The prompt's tokens as the provider reported them, or None."""
    note: str
    """What this is: the request as sent, a reconstruction, or nothing recorded."""


class OutputView(BaseModel):
    """Step 3: the recorded output of one request."""

    model_config = ConfigDict(use_attribute_docstrings=True)

    status: AnswerStatus
    """What became of the request."""
    content: str | None
    """The answer's text as received, or None."""
    reasoning: str | None
    """The reasoning text as received, or None."""
    reasoning_field: str | None
    """The response field the reasoning text came from, or None."""
    code: str | None
    """The code extracted from the content for grading, or None."""
    finish_reason: str | None
    """Why the provider stopped, as it said, or None."""
    completion_tokens: int | None
    """The answer's tokens as the provider reported them, or None."""
    attempts: int
    """How many requests it took, failed ones included."""


class VerdictView(BaseModel):
    """Step 4: the executable verdict of one answer with one oracle."""

    model_config = ConfigDict(use_attribute_docstrings=True)

    oracle: Oracle
    """The tests of this verdict."""
    status: VerdictStatus
    """The outcome."""
    cause: Cause | None
    """Why, or None when the answer was not graded."""
    owner: Owner | None
    """Whose fault the cause is, or None when the answer was not graded."""
    seconds: float | None
    """How long the test ran, or None."""
    limit_seconds: float | None
    """The time limit of the test, or None."""
    runner: str | None
    """The runner's version with its Python and numpy versions, or None."""
    detail: str
    """The end of the error message, or empty."""


class TaskSide(BaseModel):
    """One side of the chosen task: steps 2 to 4."""

    model_config = ConfigDict(use_attribute_docstrings=True)

    input: InputView | None
    """The exact input, or None when this side has no answer for the task."""
    output: OutputView | None
    """The recorded output, or None when this side has no answer for the task."""
    verdicts: list[VerdictView]
    """The verdicts, one per oracle."""


class TaskDetail(BaseModel):
    """The chosen task, side by side."""

    model_config = ConfigDict(use_attribute_docstrings=True)

    task_id: str
    """The task's id."""
    prompt: str | None
    """The task's prompt from the dataset, or None if the dataset is not at hand."""
    position: int
    """The task's place in the task list, counted from 1."""
    count: int
    """The number of tasks in the task list."""
    left: TaskSide
    """The left side."""
    right: TaskSide
    """The right side."""


class ComparisonViewModel(BaseModel):
    """Everything the comparison shows at one moment. Every command returns it."""

    model_config = ConfigDict(use_attribute_docstrings=True)

    title: str
    """The page's heading."""
    notice: str | None
    """A note the views show above everything else, or None."""
    store: StoreView | None
    """Where and when the runs were read, or None when no store was read."""
    experiments: list[ExperimentOption]
    """The experiments either side can show."""
    left: SideView
    """The left side."""
    right: SideView
    """The right side."""
    comparable: bool
    """Whether the two sides can be paired task by task."""
    comparison_note: str | None
    """What limits the pairing, such as prompts that differ, or None."""
    tasks: list[TaskRow]
    """Every task, with the verdicts of both sides."""
    task: TaskDetail | None
    """The chosen task, or None before select_task."""
