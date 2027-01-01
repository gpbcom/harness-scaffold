from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.engine.orchestrator.fix.blocker.blocker import FixBlocker
from hscaffold.model.engine.orchestrator.fix.routing.route.exception import (
    SEFixRouteInvalidBlockers,
    SEFixRouteInvalidTaskId,
    SEInvalidFixRouteException,
)
from hscaffold.model.engine.orchestrator.fix.routing.route.route import FixRoute


class TestFixRoute:
    @pytest.fixture
    def values(self) -> Dict[str, JsonValue]:
        return {"task_id": "K01", "blockers": [{"source": "review", "text": "A problem.", "file": "src/a.py"}]}

    def test_defaults(self) -> None:
        assert FixRoute(task_id="K01").blockers == []

    def test_full_valid_construction(self, values: Dict[str, JsonValue]) -> None:
        route = FixRoute.model_validate(values)
        assert route.task_id == "K01"
        assert route.blockers == [FixBlocker(source="review", text="A problem.", file="src/a.py")]

    def test_the_task_id_is_stripped_and_a_blocker_is_taken_as_it_is(self) -> None:
        blocker = FixBlocker(source="review", text="A problem.", file="src/a.py")
        route = FixRoute(task_id="  K01 ", blockers=[blocker])
        assert route.task_id == "K01"
        assert route.blockers == [blocker]

    def test_none_becomes_the_default(self) -> None:
        assert FixRoute.model_validate({"task_id": "K01", "blockers": None}).blockers == []

    @pytest.mark.parametrize("task_id", [None, "", "   ", 3, True])
    def test_rejects_bad_values(self, task_id: JsonValue) -> None:
        with pytest.raises(SEFixRouteInvalidTaskId):
            FixRoute.model_validate({"task_id": task_id})

    @pytest.mark.parametrize("blockers", ["text", 3, {}, ["text"], [1], [None], [{"source": "review"}]])
    def test_bad_blockers_are_refused(self, blockers: JsonValue) -> None:
        with pytest.raises(SEFixRouteInvalidBlockers):
            FixRoute.model_validate({"task_id": "K01", "blockers": blockers})

    def test_rejects_unknown_keys(self, values: Dict[str, JsonValue]) -> None:
        values["colour"] = "red"
        with pytest.raises(ValidationError):
            FixRoute.model_validate(values)

    def test_round_trip(self, values: Dict[str, JsonValue]) -> None:
        route = FixRoute.model_validate(values)
        assert FixRoute.model_validate(route.model_dump()) == route
        assert FixRoute.model_validate_json(route.model_dump_json()) == route

    def test_the_model_is_frozen(self, values: Dict[str, JsonValue]) -> None:
        route = FixRoute.model_validate(values)
        with pytest.raises(ValidationError):
            route.task_id = "K02"

    @pytest.mark.parametrize("exception", [SEFixRouteInvalidBlockers, SEFixRouteInvalidTaskId])
    def test_each_field_exception_is_an_invalid_fix_route_exception(
        self, exception: Type[SEInvalidFixRouteException]
    ) -> None:
        assert issubclass(exception, SEInvalidFixRouteException)
        assert issubclass(SEInvalidFixRouteException, SEInvalidModelException)
