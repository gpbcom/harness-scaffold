from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.engine.orchestrator.routing.route.exception.agent_route_exceptions import (
    SEAgentRouteInvalidKind,
    SEAgentRouteInvalidTool,
    SEInvalidAgentRouteException,
)
from hscaffold.model.engine.orchestrator.routing.route.route import AgentRoute
from hscaffold.model.extension.adapter.ai.run.enums import AgentKind


def valid_data() -> Dict[str, JsonValue]:
    return {"kind": "reviewer", "tool": "codex"}


class TestAgentRoute:
    @pytest.mark.parametrize("field", ["kind", "tool"])
    def test_defaults(self, field: str) -> None:
        data = valid_data()
        del data[field]

        with pytest.raises(ValidationError):
            AgentRoute.model_validate(data)

    def test_full_valid_construction(self) -> None:
        route = AgentRoute(kind=AgentKind.REVIEWER, tool="codex")

        assert route.kind is AgentKind.REVIEWER
        assert route.tool == "codex"

    @pytest.mark.parametrize("kind", list(AgentKind))
    def test_the_value_of_a_kind_is_read_as_its_member(self, kind: AgentKind) -> None:
        assert AgentRoute.model_validate({"kind": kind.value, "tool": "codex"}).kind is kind

    def test_the_tool_is_stripped(self) -> None:
        assert AgentRoute(kind=AgentKind.PLANNER, tool="  codex\n").tool == "codex"

    @pytest.mark.parametrize(
        ("field", "exception"), [("kind", SEAgentRouteInvalidKind), ("tool", SEAgentRouteInvalidTool)]
    )
    def test_none_becomes_the_default(self, field: str, exception: Type[Exception]) -> None:
        data = valid_data()
        data[field] = None

        with pytest.raises(exception):
            AgentRoute.model_validate(data)

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("kind", "nobody", SEAgentRouteInvalidKind),
            ("kind", "", SEAgentRouteInvalidKind),
            ("kind", 5, SEAgentRouteInvalidKind),
            ("kind", True, SEAgentRouteInvalidKind),
            ("tool", "", SEAgentRouteInvalidTool),
            ("tool", "   ", SEAgentRouteInvalidTool),
            ("tool", 5, SEAgentRouteInvalidTool),
            ("tool", True, SEAgentRouteInvalidTool),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        data = valid_data()
        data[field] = value

        with pytest.raises(exception):
            AgentRoute.model_validate(data)

    @pytest.mark.parametrize("exception", [SEAgentRouteInvalidKind, SEAgentRouteInvalidTool])
    def test_every_exception_is_an_invalid_model_exception(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidAgentRouteException)
        assert issubclass(SEInvalidAgentRouteException, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        data = valid_data()
        data["provider"] = "first-tool"

        with pytest.raises(ValidationError):
            AgentRoute.model_validate(data)

    def test_the_model_is_frozen(self) -> None:
        route = AgentRoute.model_validate(valid_data())

        with pytest.raises(ValidationError):
            route.tool = "gemini"

    def test_round_trip(self) -> None:
        route = AgentRoute.model_validate(valid_data())

        assert AgentRoute.model_validate(route.model_dump(mode="json")) == route
