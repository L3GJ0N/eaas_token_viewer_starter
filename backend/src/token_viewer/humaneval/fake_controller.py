"""A fake comparison controller with made-up runs, so that the page works from day one.

It lets you try the comparison page, its routes, the generated TypeScript
types and the debugger before your store exists. Nothing here is real: the
tasks, the experiments, the answers, the verdicts and the scores are made up,
and the scores are invented numbers, not counted from the verdicts. No file is
read, no request is sent and no code runs. Keep this file when your own
controller works: the comparison's route tests use it. So it must grow with
the contract: when you add a command to ComparisonController or a field to a
view-model, add it here too, or the route tests fail.

As in the token viewer's fake, the controller keeps no state of its own: a
small stand-in model, _FakeComparison, holds the made-up data and the choices
of both sides, and refuses what breaks its rules. FakeComparisonController
calls one model operation per command, turns a refusal into a CommandError
and builds the view-model.
"""

from collections.abc import Callable
from dataclasses import dataclass

from token_viewer.humaneval.controller import CommandError, ComparisonController
from token_viewer.humaneval.view_models import (
    CheckResult,
    ComparisonViewModel,
    ExperimentOption,
    InputView,
    MessageView,
    OutputView,
    Provenance,
    ReportedCount,
    RunOption,
    Score,
    SentField,
    SideView,
    TaskDetail,
    TaskRow,
    TaskSide,
    VerdictCell,
    VerdictView,
)
from token_viewer.humaneval.vocabulary import (
    OWNER,
    AnswerStatus,
    Cause,
    Oracle,
    Presence,
    RunSource,
    Side,
    Thinking,
    VerdictStatus,
)

# The made-up tasks: id and prompt. Real tasks come from the HumanEval+ files.
_MADE_UP_TASKS: dict[str, str] = {
    "Fake/0": 'def add(a: int, b: int) -> int:\n    """Return a + b."""\n',
    "Fake/1": 'def is_even(n: int) -> bool:\n    """Return whether n is even."""\n',
    "Fake/2": 'def shout(text: str) -> str:\n    """Return text in capitals."""\n',
    "Fake/3": 'def largest(xs: list[int]) -> int:\n    """Return the largest."""\n',
    "Fake/4": 'def vowels(text: str) -> int:\n    """Count the vowels."""\n',
    "Fake/5": 'def half(n: int) -> float:\n    """Return n / 2."""\n',
}

_ORACLES: tuple[Oracle, Oracle] = ("base", "plus")


@dataclass(frozen=True)
class _MadeUpVerdict:
    """One made-up verdict: its outcome, its cause and a made-up detail."""

    status: VerdictStatus
    cause: Cause | None
    detail: str = ""


_PASSED: _MadeUpVerdict = _MadeUpVerdict("passed", "passed")
_NOT_GRADED: _MadeUpVerdict = _MadeUpVerdict("not_graded", None)


def _failed(cause: Cause, detail: str) -> _MadeUpVerdict:
    """Return a made-up failed verdict."""
    return _MadeUpVerdict("failed", cause, detail)


@dataclass(frozen=True)
class _MadeUpAnswer:
    """One task's made-up answer in one run, with its two verdicts."""

    status: AnswerStatus
    content: str | None
    code: str | None
    base: _MadeUpVerdict
    plus: _MadeUpVerdict
    reasoning: str | None = None
    finish_reason: str | None = "stop"
    completion_tokens: int | None = 20
    attempts: int = 1


def _answer(code: str, base: _MadeUpVerdict, plus: _MadeUpVerdict) -> _MadeUpAnswer:
    """Return a made-up answer with status ok, its code in a code block."""
    return _MadeUpAnswer(
        "ok", f"Here you go:\n\n```python\n{code}```", code, base, plus
    )


def _bare(code: str, base: _MadeUpVerdict, plus: _MadeUpVerdict) -> _MadeUpAnswer:
    """Return a made-up imported answer: code only, as an archive holds it."""
    return _MadeUpAnswer("ok", code, code, base, plus, None, None, None)


@dataclass(frozen=True)
class _MadeUpRun:
    """One made-up run: its label, its answers and its made-up scores."""

    label: str
    source: RunSource
    answers: dict[str, _MadeUpAnswer]
    # Invented, not counted: oracle, passed, denominator, excluded tasks.
    scores: tuple[tuple[Oracle, int, int, tuple[str, ...]], ...]


@dataclass(frozen=True)
class _MadeUpExperiment:
    """One made-up experiment: what was declared and sent, and its runs."""

    name: str
    route: str
    model_id: str
    declared_repo: str | None
    declared_revision: str | None
    thinking: Thinking
    sampling: dict[str, str]  # field name: value as JSON text
    not_sent: list[str] | None
    reported: list[tuple[str, str, int]]  # provider, model, answers
    distinct_answer_sets: int
    prompts_known: bool
    runs: dict[str, _MadeUpRun]


_GREEDY_RUN_1: dict[str, _MadeUpAnswer] = {
    "Fake/0": _answer("def add(a, b):\n    return a + b\n", _PASSED, _PASSED),
    "Fake/1": _answer(
        "def is_even(n):\n    return n % 2 == 0 if n > 0 else False\n",
        _PASSED,
        _failed("assertion_failed", "AssertionError: made up, for is_even(-2)"),
    ),
    "Fake/2": _answer("def shout(text):\n    return text.upper()\n", _PASSED, _PASSED),
    "Fake/3": _answer(
        "def largest(xs):\n    return sorted(xs)[len(xs)]\n",
        _failed("runtime_error", "IndexError: list index out of range (made up)"),
        _failed("runtime_error", "IndexError: list index out of range (made up)"),
    ),
    "Fake/4": _answer(
        "def vowels(text):\n    return sum(c in 'aeiou' for c in text)\n",
        _PASSED,
        _failed("timeout", "stopped after the made-up limit of 30 s"),
    ),
    "Fake/5": _answer(
        "def half(n):\n    return n / 2\n",
        _PASSED,
        _MadeUpVerdict("excluded", "excluded", "made up: no valid plus test here"),
    ),
}

_MADE_UP_EXPERIMENTS: dict[str, _MadeUpExperiment] = {
    "fake-greedy": _MadeUpExperiment(
        name="fake model A, greedy",
        route="fake_route",
        model_id="fake/model-a",
        declared_repo="fake/model-a-weights",
        declared_revision="0000000000000000000000000000000000000000",
        thinking="off",
        sampling={
            "temperature": "0.0",
            "top_p": "1.0",
            "seed": "1",
            "max_tokens": "512",
        },
        not_sent=[],
        reported=[("FakeProvider", "fake/model-a", 6)],
        distinct_answer_sets=2,
        prompts_known=True,
        runs={
            "fake-greedy-run-1": _MadeUpRun(
                label="run 1, made up",
                source="generated",
                answers=_GREEDY_RUN_1,
                scores=(("base", 5, 6, ()), ("plus", 2, 5, ("Fake/5",))),
            ),
            "fake-greedy-run-2": _MadeUpRun(
                label="run 2, a deliberate repeat, made up",
                source="generated",
                answers=_GREEDY_RUN_1
                | {
                    "Fake/3": _answer(
                        "def largest(xs):\n    return max(xs)\n", _PASSED, _PASSED
                    )
                },
                scores=(("base", 6, 6, ()), ("plus", 3, 5, ("Fake/5",))),
            ),
        },
    ),
    "fake-sampled": _MadeUpExperiment(
        name="fake model A, sampled, thinking on",
        route="fake_route",
        model_id="fake/model-a",
        declared_repo="fake/model-a-weights",
        declared_revision="0000000000000000000000000000000000000000",
        thinking="on",
        sampling={"temperature": "1.0", "top_p": "0.95", "max_tokens": "256"},
        not_sent=["seed", "top_k"],
        reported=[
            ("FakeProvider", "fake/model-a", 3),
            ("OtherFake", "fake/model-a", 1),
        ],
        distinct_answer_sets=1,
        prompts_known=True,
        runs={
            "fake-sampled-run-1": _MadeUpRun(
                label="run 1, partial, made up",
                source="generated",
                answers={
                    "Fake/0": _answer(
                        "def add(a, b):\n    return a + b\n", _PASSED, _PASSED
                    ),
                    "Fake/1": _MadeUpAnswer(
                        "length",
                        None,
                        None,
                        _failed("cut_off", "made up: cut off before any code"),
                        _failed("cut_off", "made up: cut off before any code"),
                        reasoning="Made-up reasoning that ran out of tokens: first I",
                        finish_reason="length",
                        completion_tokens=256,
                    ),
                    "Fake/2": _MadeUpAnswer(
                        "empty",
                        None,
                        None,
                        _failed("no_code", "made up: the answer is empty"),
                        _failed("no_code", "made up: the answer is empty"),
                        completion_tokens=0,
                    ),
                    "Fake/3": _answer(
                        "def largest(xs)\n    return max(xs)\n",
                        _failed("syntax_error", "SyntaxError: expected ':' (made up)"),
                        _failed("syntax_error", "SyntaxError: expected ':' (made up)"),
                    ),
                    "Fake/4": _MadeUpAnswer(
                        "error",
                        None,
                        None,
                        _NOT_GRADED,
                        _NOT_GRADED,
                        finish_reason=None,
                        completion_tokens=None,
                        attempts=3,
                    ),
                    "Fake/5": _MadeUpAnswer(
                        "missing",
                        None,
                        None,
                        _NOT_GRADED,
                        _NOT_GRADED,
                        finish_reason=None,
                        completion_tokens=None,
                        attempts=0,
                    ),
                },
                scores=(("base", 1, 4, ()), ("plus", 1, 4, ())),
            ),
        },
    ),
    "fake-imported": _MadeUpExperiment(
        name="fake model C, imported from a made-up archive",
        route="import: fake archive",
        model_id="fake/model-c",
        declared_repo=None,
        declared_revision=None,
        thinking="unavailable",
        sampling={"temperature": "0.0"},
        not_sent=None,
        reported=[],
        distinct_answer_sets=1,
        prompts_known=False,
        runs={
            "fake-imported-run-1": _MadeUpRun(
                label="imported, made up",
                source="imported",
                answers={
                    "Fake/0": _bare(
                        "def add(a, b):\n    return a + b\n", _PASSED, _PASSED
                    ),
                    "Fake/1": _bare(
                        "def is_even(n):\n    return n % 2 == 0\n", _PASSED, _PASSED
                    ),
                    "Fake/2": _bare(
                        "def upper(text):\n    return text.upper()\n",
                        _failed("missing_entry_point", "made up: no function shout"),
                        _failed("missing_entry_point", "made up: no function shout"),
                    ),
                    "Fake/3": _bare(
                        "def largest(xs):\n    return max(xs)\n", _PASSED, _PASSED
                    ),
                    "Fake/4": _bare(
                        "def vowels(text):\n"
                        "    return len([c for c in text if c in 'aeiou'])\n",
                        _PASSED,
                        _failed(
                            "test_load_error", "made up: the plus test did not load"
                        ),
                    ),
                    "Fake/5": _bare(
                        "def half(n):\n    return n // 2\n",
                        _failed("assertion_failed", "AssertionError: made up, half(3)"),
                        _MadeUpVerdict(
                            "excluded", "excluded", "made up: no valid plus test"
                        ),
                    ),
                },
                scores=(("base", 4, 6, ()), ("plus", 3, 5, ("Fake/5",))),
            ),
        },
    ),
}

_MADE_UP_CHECKED_AT: str = "2026-01-01T12:00:00+01:00"


class _FakeModelError(Exception):
    """The stand-in model refused an operation and kept its state."""


class _FakeComparison:
    """A stand-in for your model: the made-up runs and the choices of both sides.

    Read its attributes; change them only through its operations. Each
    operation checks its rule before it changes anything, so a refused
    operation changes nothing.
    """

    def __init__(self) -> None:
        """Start with the greedy experiment on the left, the import on the right."""
        self.experiment: dict[Side, str] = {
            "left": "fake-greedy",
            "right": "fake-imported",
        }
        self.run: dict[Side, str] = {
            "left": "fake-greedy-run-1",
            "right": "fake-imported-run-1",
        }
        self.task: str | None = "Fake/1"
        self.checked: set[str] = set()  # experiments with a made-up check

    def choose_experiment(self, side: Side, key: str) -> None:
        """Show an experiment on one side, with its first run.

        Raises:
            _FakeModelError: If there is no experiment with this key.
        """
        if key not in _MADE_UP_EXPERIMENTS:
            raise _FakeModelError(f"There is no experiment {key!r}.")
        self.experiment[side] = key
        self.run[side] = next(iter(_MADE_UP_EXPERIMENTS[key].runs))

    def choose_run(self, side: Side, key: str) -> None:
        """Show another run of the side's experiment.

        Raises:
            _FakeModelError: If the side's experiment has no run with this key.
        """
        experiment: str = self.experiment[side]
        if key not in _MADE_UP_EXPERIMENTS[experiment].runs:
            raise _FakeModelError(f"The experiment {experiment!r} has no run {key!r}.")
        self.run[side] = key

    def choose_task(self, task_id: str) -> None:
        """Show one task on both sides.

        Raises:
            _FakeModelError: If there is no task with this id.
        """
        if task_id not in _MADE_UP_TASKS:
            raise _FakeModelError(f"There is no task {task_id!r}.")
        self.task = task_id

    def check(self, side: Side) -> None:
        """Remember a made-up check of the side's experiment; nothing is sent."""
        self.checked.add(self.experiment[side])


def _answered(run: _MadeUpRun) -> int:
    """Return how many tasks of a made-up run have a final answer."""
    return sum(a.status in ("ok", "length", "empty") for a in run.answers.values())


class FakeComparisonController(ComparisonController):
    """Carries out every command as one operation on the stand-in model."""

    def __init__(self) -> None:
        """Start with a new stand-in model."""
        self._model: _FakeComparison = _FakeComparison()

    def view_model(self) -> ComparisonViewModel:
        """Build the view-model from the stand-in model's made-up state."""
        # Yours: when you add a field to a view-model, give it a made-up value
        # here too, or the route tests fail.
        model: _FakeComparison = self._model
        prompts_known: bool = all(
            _MADE_UP_EXPERIMENTS[model.experiment[side]].prompts_known
            for side in ("left", "right")
        )
        note: str | None = None
        if not prompts_known:
            note = (
                "Made up: one side's prompts were not recorded, so its answers "
                "are paired with the other side's by task id."
            )
        return ComparisonViewModel(
            title="HumanEval+ comparison",
            notice=(
                "Made-up data from the fake comparison controller: no store was "
                "read, no answer was graded, and the scores are invented, not "
                "counted."
            ),
            store=None,
            experiments=[
                ExperimentOption(
                    key=key,
                    name=experiment.name,
                    runs=len(experiment.runs),
                    answered=max(_answered(run) for run in experiment.runs.values()),
                    total=len(_MADE_UP_TASKS),
                )
                for key, experiment in _MADE_UP_EXPERIMENTS.items()
            ],
            left=self._side("left"),
            right=self._side("right"),
            comparable=True,
            comparison_note=note,
            tasks=[self._row(task_id, prompts_known) for task_id in _MADE_UP_TASKS],
            task=None if model.task is None else self._detail(model.task),
        )

    def select_experiment(self, side: Side, key: str) -> ComparisonViewModel:
        """Show a made-up experiment on one side, with its first run."""
        return self._carry_out(lambda: self._model.choose_experiment(side, key))

    def select_run(self, side: Side, key: str) -> ComparisonViewModel:
        """Show another made-up run of the side's experiment."""
        return self._carry_out(lambda: self._model.choose_run(side, key))

    def select_task(self, task_id: str) -> ComparisonViewModel:
        """Show one made-up task on both sides."""
        return self._carry_out(lambda: self._model.choose_task(task_id))

    def check(self, side: Side) -> ComparisonViewModel:
        """Show a made-up check result; nothing is sent to Hugging Face."""
        return self._carry_out(lambda: self._model.check(side))

    def _carry_out(self, operation: Callable[[], None]) -> ComparisonViewModel:
        """Run one model operation and return the new view-model.

        Raises:
            CommandError: If the model refused; then nothing changed.
        """
        try:
            operation()
        except _FakeModelError as refusal:
            raise CommandError(str(refusal)) from refusal
        return self.view_model()

    def _run(self, side: Side) -> tuple[_MadeUpExperiment, _MadeUpRun]:
        """Return the made-up experiment and run a side shows."""
        experiment: _MadeUpExperiment = _MADE_UP_EXPERIMENTS[
            self._model.experiment[side]
        ]
        return experiment, experiment.runs[self._model.run[side]]

    def _side(self, side: Side) -> SideView:
        """Build one side's view from its made-up experiment and run."""
        key: str = self._model.experiment[side]
        experiment, run = self._run(side)
        answered: int = _answered(run)
        check: CheckResult | None = None
        if key in self._model.checked:
            presence: Presence = (
                "complete" if answered == len(_MADE_UP_TASKS) else "partial"
            )
            check = CheckResult(
                checked_at=_MADE_UP_CHECKED_AT,
                declared_revision=experiment.declared_revision,
                current_commit=experiment.declared_revision,
                weights_same=None if experiment.declared_revision is None else True,
                run_state=presence,
                command="(yours) the command that creates or resumes this run",
                note="Made up: no request was sent to Hugging Face.",
            )
        notices: list[str] = []
        if answered < len(_MADE_UP_TASKS):
            notices.append(
                f"Made up: {len(_MADE_UP_TASKS) - answered} tasks have no final "
                "answer; (yours) the command that resumes this run."
            )
        return SideView(
            side=side,
            experiment=key,
            run=self._model.run[side],
            runs=[
                RunOption(
                    key=run_key,
                    label=made_up.label,
                    state=(
                        "complete"
                        if _answered(made_up) == len(_MADE_UP_TASKS)
                        else "partial"
                    ),
                    answered=_answered(made_up),
                    total=len(_MADE_UP_TASKS),
                    source=made_up.source,
                )
                for run_key, made_up in experiment.runs.items()
            ],
            provenance=Provenance(
                declared_repo=experiment.declared_repo,
                declared_revision=experiment.declared_revision,
                route=experiment.route,
                model_id=experiment.model_id,
                routing=None,
                reported=[
                    ReportedCount(provider=provider, model=model, answers=count)
                    for provider, model, count in experiment.reported
                ],
                mixed=len(experiment.reported) > 1,
                thinking=experiment.thinking,
                sampling=[
                    SentField(name=name, value=value)
                    for name, value in experiment.sampling.items()
                ],
                not_sent=experiment.not_sent,
                runs=len(experiment.runs),
                distinct_answer_sets=experiment.distinct_answer_sets,
                generation_identity=f"made-up-generation-identity-of-{key}",
                prompt_set="made-up-prompt-set" if experiment.prompts_known else None,
                check=check,
            ),
            scores=[
                Score(
                    oracle=oracle,
                    passed=passed,
                    denominator=denominator,
                    pass_at_1=passed / denominator,
                    excluded=list(excluded),
                    verdict_identity=f"made-up-verdict-identity-{oracle}",
                )
                for oracle, passed, denominator, excluded in run.scores
            ],
            truncated=sum(answer.status == "length" for answer in run.answers.values()),
            notices=notices,
        )

    def _answer(self, side: Side, task_id: str) -> _MadeUpAnswer:
        """Return a side's made-up answer to one task."""
        return self._run(side)[1].answers[task_id]

    def _row(self, task_id: str, prompts_known: bool) -> TaskRow:
        """Build one row of the task list from both sides' made-up verdicts."""
        left: _MadeUpAnswer = self._answer("left", task_id)
        right: _MadeUpAnswer = self._answer("right", task_id)
        return TaskRow(
            task_id=task_id,
            left=self._cells(left),
            right=self._cells(right),
            shared=all(a.status in ("ok", "length", "empty") for a in (left, right)),
            same_prompt=True if prompts_known else None,
        )

    @staticmethod
    def _cells(answer: _MadeUpAnswer) -> list[VerdictCell]:
        """Return the task list's cells for one made-up answer."""
        return [
            VerdictCell(oracle=oracle, status=verdict.status, cause=verdict.cause)
            for oracle, verdict in zip(
                _ORACLES, (answer.base, answer.plus), strict=True
            )
        ]

    def _detail(self, task_id: str) -> TaskDetail:
        """Build the chosen task's detail, side by side."""
        return TaskDetail(
            task_id=task_id,
            prompt=_MADE_UP_TASKS[task_id],
            position=list(_MADE_UP_TASKS).index(task_id) + 1,
            count=len(_MADE_UP_TASKS),
            left=self._task_side("left", task_id),
            right=self._task_side("right", task_id),
        )

    def _task_side(self, side: Side, task_id: str) -> TaskSide:
        """Build steps 2 to 4 of one side for the chosen task."""
        experiment, _ = self._run(side)
        answer: _MadeUpAnswer = self._answer(side, task_id)
        verdicts: list[VerdictView] = [
            VerdictView(
                oracle=oracle,
                status=verdict.status,
                cause=verdict.cause,
                owner=None if verdict.cause is None else OWNER[verdict.cause],
                seconds=None if verdict.status != "passed" else 0.01,
                limit_seconds=None if verdict.cause is None else 30.0,
                runner=None if verdict.cause is None else "made-up runner 0",
                detail=verdict.detail,
            )
            for oracle, verdict in zip(
                _ORACLES, (answer.base, answer.plus), strict=True
            )
        ]
        if answer.status == "missing":
            return TaskSide(input=None, output=None, verdicts=verdicts)
        if experiment.prompts_known:
            input_view: InputView = InputView(
                messages=[
                    MessageView(
                        role="user",
                        content=(
                            "Made-up request: complete this function.\n\n"
                            f"```python\n{_MADE_UP_TASKS[task_id]}```"
                        ),
                    )
                ],
                sent=[
                    SentField(name="model", value=f'"{experiment.model_id}"'),
                    *(
                        SentField(name=name, value=value)
                        for name, value in experiment.sampling.items()
                    ),
                ],
                prompt_tokens=30,
                note="Made up: the request as a route would have sent it.",
            )
        else:
            input_view = InputView(
                messages=[],
                sent=[],
                prompt_tokens=None,
                note="Made up: the archive recorded no request.",
            )
        return TaskSide(
            input=input_view,
            output=OutputView(
                status=answer.status,
                content=answer.content,
                reasoning=answer.reasoning,
                reasoning_field=None if answer.reasoning is None else "reasoning",
                code=answer.code,
                finish_reason=answer.finish_reason,
                completion_tokens=answer.completion_tokens,
                attempts=answer.attempts,
            ),
            verdicts=verdicts,
        )
