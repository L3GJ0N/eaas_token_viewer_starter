"""The comparison page's back end: a FastAPI sub-application.

The token viewer's api.py mounts comparison_app() under /api/humaneval,
outside create_app. So the token viewer's routes, its lock and its
/openapi.json stay as they are, and this app has a lock and a description of
its own, at /api/humaneval/openapi.json; /api/humaneval/docs lists its routes.

Answers, as in the token viewer:
- 200 with the view-model.
- 422 when the JSON does not fit the request class; the controller never ran.
  The answer says where and why, without repeating the input.
- 400 when the controller refused the command (CommandError).

Commands are POST with a JSON body. As the token viewer's api.py explains,
other web pages can then not trigger them, because FastAPI reads a body only
when it is declared as JSON. That matters here: check may query Hugging Face.
"""

import threading
from typing import Annotated, TypeAlias

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import AfterValidator, BaseModel, ConfigDict

from token_viewer.humaneval.controller import CommandError, ComparisonController
from token_viewer.humaneval.view_models import ComparisonViewModel
from token_viewer.humaneval.vocabulary import Side
from token_viewer.humaneval.wiring import build_comparison_controller


def _whole_characters(text: str) -> str:
    """Refuse text that UTF-8 cannot encode: a lone surrogate."""
    try:
        text.encode("utf-8")
    except UnicodeEncodeError:
        raise ValueError(
            "not valid Unicode text: a lone surrogate, half of a UTF-16 pair"
        ) from None
    return text


# The same rule as Text in token_viewer/view_models.py, kept here so that the
# comparison depends on no file of the token viewer but api.py's mount line.
Text: TypeAlias = Annotated[str, AfterValidator(_whole_characters)]
"""A str for request fields: it refuses a lone surrogate with 422."""


class RequestBody(BaseModel):
    """A command's arguments, as JSON.

    Strict: "3" is not an int and true is not 1, and unknown keys are refused.
    """

    model_config = ConfigDict(
        strict=True, extra="forbid", use_attribute_docstrings=True
    )


class ExperimentChoice(RequestBody):
    """The arguments of select_experiment."""

    side: Side
    """The side to change."""
    key: Text
    """The experiment's key."""


class RunChoice(RequestBody):
    """The arguments of select_run."""

    side: Side
    """The side to change."""
    key: Text
    """The run's key."""


class TaskChoice(RequestBody):
    """The argument of select_task."""

    task_id: Text
    """The task's id, such as HumanEval/0."""


class CheckChoice(RequestBody):
    """The argument of check."""

    side: Side
    """The side whose experiment to check."""


class Refusal(BaseModel):
    """The body of a 400 answer: why the controller refused the command."""

    model_config = ConfigDict(use_attribute_docstrings=True)

    detail: str
    """The reason, in words meant for the user."""


def create_humaneval_app(controller: ComparisonController) -> FastAPI:
    """Build the comparison's web API around one controller."""
    app: FastAPI = FastAPI(
        title="HumanEval+ comparison",
        responses={400: {"model": Refusal, "description": "Command refused"}},
    )
    # Its own lock: a comparison command never waits for the token viewer's,
    # and the comparison's controller sees one command at a time.
    one_at_a_time: threading.Lock = threading.Lock()

    @app.exception_handler(CommandError)
    def refused(request: Request, error: CommandError) -> JSONResponse:
        return JSONResponse(
            status_code=400, content=Refusal(detail=str(error)).model_dump()
        )

    @app.exception_handler(RequestValidationError)
    def unfit(request: Request, error: RequestValidationError) -> JSONResponse:
        # As in the token viewer: FastAPI's own 422 answer repeats the input.
        detail: list[dict[str, object]] = [
            {"loc": problem["loc"], "msg": problem["msg"], "type": problem["type"]}
            for problem in error.errors()
        ]
        return JSONResponse(status_code=422, content={"detail": detail})

    @app.get("/view-model")
    def view_model() -> ComparisonViewModel:
        with one_at_a_time:
            return controller.view_model()

    @app.post("/experiment")
    def select_experiment(body: ExperimentChoice) -> ComparisonViewModel:
        with one_at_a_time:
            return controller.select_experiment(body.side, body.key)

    @app.post("/run")
    def select_run(body: RunChoice) -> ComparisonViewModel:
        with one_at_a_time:
            return controller.select_run(body.side, body.key)

    @app.post("/task")
    def select_task(body: TaskChoice) -> ComparisonViewModel:
        with one_at_a_time:
            return controller.select_task(body.task_id)

    @app.post("/check")
    def check(body: CheckChoice) -> ComparisonViewModel:
        with one_at_a_time:
            return controller.check(body.side)

    # Yours: for each command you add to ComparisonController, a route like
    # these, with a request class derived from RequestBody.

    return app


def comparison_app() -> FastAPI:
    """Build the sub-application that api.py mounts, with the wired controller."""
    return create_humaneval_app(build_comparison_controller())
