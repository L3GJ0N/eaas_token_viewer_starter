"""The comparison's sub-application, mounted under /api/humaneval.

The token viewer's tests/test_one_at_a_time.py lists the token viewer's
routes and cannot see these: api.py mounts the comparison as an app of its
own. So the comparison's routes, lock and answers are checked here, against
the fake comparison controller, without a server and without the network.
One test asks the app api.py serves: it reaches whatever controller
humaneval/wiring.py builds, which must answer before any run exists.
"""

import json
import threading
import time
from collections.abc import Iterator
from concurrent.futures import ThreadPoolExecutor
from typing import Any

import httpx2
import pytest
from fastapi import FastAPI
from fastapi.routing import APIRoute
from fastapi.testclient import TestClient

from token_viewer.api import app
from token_viewer.humaneval.api import create_humaneval_app
from token_viewer.humaneval.fake_controller import FakeComparisonController
from token_viewer.humaneval.view_models import ComparisonViewModel

# One request per route, method and path, that the fake controller carries
# out. Add a request here for every route you add, or the first test fails.
REQUESTS: list[tuple[str, str, dict[str, Any] | None]] = [
    ("GET", "/view-model", None),
    ("POST", "/experiment", {"side": "right", "key": "fake-sampled"}),
    ("POST", "/run", {"side": "left", "key": "fake-greedy-run-2"}),
    ("POST", "/task", {"task_id": "Fake/3"}),
    ("POST", "/check", {"side": "left"}),
]

# The first half of a UTF-16 pair, alone: JSON carries it as the escape \ud83d.
HALF_A_PAIR: str = "\ud83d"


@pytest.fixture
def client() -> Iterator[TestClient]:
    """A new comparison app with a new fake controller for every test."""
    with TestClient(create_humaneval_app(FakeComparisonController())) as test_client:
        yield test_client


def current(client: TestClient) -> ComparisonViewModel:
    """Fetch the view-model and check that it fits the class."""
    response: httpx2.Response = client.get("/view-model")
    assert response.status_code == 200
    return ComparisonViewModel.model_validate(response.json())


def command(client: TestClient, path: str, body: dict[str, Any]) -> ComparisonViewModel:
    """Send one command and check that it answers with a view-model."""
    response: httpx2.Response = client.post(path, json=body)
    assert response.status_code == 200
    return ComparisonViewModel.model_validate(response.json())


class CountingController(FakeComparisonController):
    """Counts how many commands build a view-model at the same time."""

    def __init__(self) -> None:
        """Start with no command running."""
        super().__init__()
        self.guard: threading.Lock = threading.Lock()
        self.running: int = 0
        self.most: int = 0

    def view_model(self) -> ComparisonViewModel:
        """Build the view-model slowly, so that requests would overlap."""
        with self.guard:
            self.running += 1
            self.most = max(self.most, self.running)
        time.sleep(0.05)
        with self.guard:
            self.running -= 1
        return super().view_model()


def test_the_requests_cover_every_route() -> None:
    comparison: FastAPI = create_humaneval_app(FakeComparisonController())
    routes: set[tuple[str, str]] = {
        (method, route.path)
        for route in comparison.routes
        if isinstance(route, APIRoute)
        for method in route.methods or ()
    }
    assert {(method, path) for method, path, _ in REQUESTS} == routes


def test_commands_run_one_at_a_time() -> None:
    controller: CountingController = CountingController()
    with (
        TestClient(create_humaneval_app(controller)) as client,
        ThreadPoolExecutor(max_workers=len(REQUESTS)) as pool,
    ):

        def send(request: tuple[str, str, dict[str, Any] | None]) -> int:
            method, path, body = request
            return client.request(method, path, json=body).status_code

        statuses: list[int] = list(pool.map(send, REQUESTS * 2))
    assert statuses == [200] * len(REQUESTS) * 2
    assert controller.most == 1


def test_the_page_reaches_the_comparison_under_api_humaneval() -> None:
    with TestClient(app) as client:
        answer: httpx2.Response = client.get("/api/humaneval/view-model")
        description: httpx2.Response = client.get("/api/humaneval/openapi.json")
    assert answer.status_code == 200
    assert "/view-model" in description.json()["paths"]


def test_the_token_viewer_description_does_not_list_the_comparison() -> None:
    # The token viewer's npm run types:check compares its schema.d.ts with
    # /openapi.json: the comparison must not change that description.
    with TestClient(app) as client:
        description: dict[str, Any] = client.get("/openapi.json").json()
    assert [path for path in description["paths"] if "humaneval" in path] == []
    assert "ComparisonViewModel" not in description["components"]["schemas"]


@pytest.mark.parametrize(
    ("path", "body", "reason"),
    [
        ("/experiment", {"side": "left", "key": "nope"}, "nope"),
        ("/run", {"side": "left", "key": "fake-sampled-run-1"}, "fake-sampled-run-1"),
        ("/task", {"task_id": "HumanEval/999"}, "HumanEval/999"),
    ],
)
def test_a_refused_command_answers_400_and_changes_nothing(
    client: TestClient, path: str, body: dict[str, Any], reason: str
) -> None:
    command(client, "/task", {"task_id": "Fake/3"})
    before: ComparisonViewModel = current(client)
    response: httpx2.Response = client.post(path, json=body)
    assert response.status_code == 400
    assert reason in response.json()["detail"]
    assert current(client) == before


@pytest.mark.parametrize(
    ("path", "body"),
    [
        ("/experiment", {"side": "middle", "key": "fake-greedy"}),
        ("/experiment", {"side": "left"}),
        ("/experiment", {"side": "left", "key": "fake-greedy", "x": 1}),
        ("/run", {"side": "left", "key": 3}),
        ("/task", {"task_id": None}),
        ("/check", {}),
    ],
)
def test_json_that_does_not_fit_answers_422_before_the_controller(
    client: TestClient, path: str, body: dict[str, Any]
) -> None:
    before: ComparisonViewModel = current(client)
    response: httpx2.Response = client.post(path, json=body)
    assert response.status_code == 422
    assert all(
        set(problem) == {"loc", "msg", "type"} for problem in response.json()["detail"]
    )
    assert current(client) == before


@pytest.mark.parametrize(
    "content_type",
    [
        "text/plain",
        "application/x-www-form-urlencoded",
        "multipart/form-data; boundary=x",
        None,
    ],
)
def test_a_body_not_declared_as_json_answers_422(
    client: TestClient, content_type: str | None
) -> None:
    # Any web page can make the browser send these without asking first.
    before: ComparisonViewModel = current(client)
    headers: dict[str, str] = (
        {} if content_type is None else {"Content-Type": content_type}
    )
    response: httpx2.Response = client.post(
        "/check", content=b'{"side": "left"}', headers=headers
    )
    assert response.status_code == 422
    assert current(client) == before


@pytest.mark.parametrize(
    ("path", "body"),
    [
        ("/experiment", {"side": "left", "key": HALF_A_PAIR}),
        ("/run", {"side": "left", "key": HALF_A_PAIR}),
        ("/task", {"task_id": HALF_A_PAIR}),
    ],
)
def test_half_a_utf16_pair_answers_422(
    client: TestClient, path: str, body: dict[str, Any]
) -> None:
    before: ComparisonViewModel = current(client)
    response: httpx2.Response = client.post(
        path, content=json.dumps(body), headers={"Content-Type": "application/json"}
    )
    assert response.status_code == 422
    assert current(client) == before


def test_every_route_carries_out_its_own_command(client: TestClient) -> None:
    shown: ComparisonViewModel = command(
        client, "/experiment", {"side": "right", "key": "fake-sampled"}
    )
    assert shown.right.experiment == "fake-sampled"
    assert shown.right.run == "fake-sampled-run-1"
    shown = command(client, "/run", {"side": "left", "key": "fake-greedy-run-2"})
    assert shown.left.run == "fake-greedy-run-2"
    shown = command(client, "/task", {"task_id": "Fake/3"})
    assert shown.task is not None
    assert shown.task.task_id == "Fake/3"
    assert shown.left.provenance is not None
    assert shown.left.provenance.check is None
    shown = command(client, "/check", {"side": "left"})
    assert shown.left.provenance is not None
    assert shown.left.provenance.check is not None


def test_another_experiment_brings_its_own_first_run(client: TestClient) -> None:
    command(client, "/run", {"side": "left", "key": "fake-greedy-run-2"})
    shown: ComparisonViewModel = command(
        client, "/experiment", {"side": "left", "key": "fake-imported"}
    )
    assert shown.left.run == "fake-imported-run-1"
    assert [run.key for run in shown.left.runs] == ["fake-imported-run-1"]
