from __future__ import annotations

# Standard library imports
import json
from typing import Dict, List, Type, Union

# Third-party imports
import pytest
from pydantic import ValidationError

# First-party imports
from hscaffold.model.engine.orchestrator.fix.blocker.blocker import FixBlocker
from hscaffold.model.engine.orchestrator.fix.routing.exception import (
    SEFixRoutingInvalidAssumptions,
    SEFixRoutingInvalidKept,
    SEFixRoutingInvalidRoutes,
    SEInvalidFixRoutingException,
)
from hscaffold.model.engine.orchestrator.fix.routing.routing import FixRouting


def a_blocker_dict(file: Union[str, None] = "src/a.py") -> Dict[str, Union[str, int, None]]:
    return {"source": "review", "text": "A problem.", "file": file}


def valid_fields() -> Dict[str, Union[Dict[str, List[Dict[str, Union[str, int, None]]]], List[str]]]:
    return {
        "routes": {"K01": [a_blocker_dict()]},
        "kept": {"K02": [a_blocker_dict("src/b.py")]},
        "assumptions": ["No task owns docs/x.md."],
    }


class TestFixRouting:
    def test_defaults(self) -> None:
        routing = FixRouting()

        assert routing.routes == {}
        assert routing.kept == {}
        assert routing.assumptions == []
        assert FixRouting.TASK_PATTERN == r"^[A-Za-z0-9][A-Za-z0-9._-]*$"

    def test_full_valid_construction(self) -> None:
        routing = FixRouting.model_validate(valid_fields())

        assert isinstance(routing.routes["K01"][0], FixBlocker)
        assert routing.routes["K01"][0].file == "src/a.py"
        assert routing.kept["K02"][0].file == "src/b.py"
        assert routing.assumptions == ["No task owns docs/x.md."]

    def test_full_construction_strips_the_assumptions(self) -> None:
        routing = FixRouting(assumptions=["  One.  "])

        assert routing.assumptions == ["One."]

    @pytest.mark.parametrize("field", ["routes", "kept", "assumptions"])
    def test_none_becomes_the_default(self, field: str) -> None:
        routing = FixRouting.model_validate({field: None})

        assert getattr(routing, field) == ({} if field != "assumptions" else [])

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("routes", ["K01"], SEFixRoutingInvalidRoutes),
            ("routes", "K01", SEFixRoutingInvalidRoutes),
            ("routes", True, SEFixRoutingInvalidRoutes),
            ("routes", {"": [a_blocker_dict()]}, SEFixRoutingInvalidRoutes),
            ("routes", {"K 01": [a_blocker_dict()]}, SEFixRoutingInvalidRoutes),
            ("routes", {"-K01": [a_blocker_dict()]}, SEFixRoutingInvalidRoutes),
            ("routes", {"K/01": [a_blocker_dict()]}, SEFixRoutingInvalidRoutes),
            ("routes", {"K01": a_blocker_dict()}, SEFixRoutingInvalidRoutes),
            ("routes", {"K01": ["text"]}, SEFixRoutingInvalidRoutes),
            ("routes", {"K01": [{"source": "review"}]}, SEFixRoutingInvalidRoutes),
            ("routes", {"K01": [a_blocker_dict(None)]}, SEFixRoutingInvalidRoutes),
            ("kept", ["K02"], SEFixRoutingInvalidKept),
            ("kept", {"K 02": [a_blocker_dict()]}, SEFixRoutingInvalidKept),
            ("kept", {"K02": a_blocker_dict()}, SEFixRoutingInvalidKept),
            ("kept", {"K02": [{"text": "x"}]}, SEFixRoutingInvalidKept),
            ("kept", {"K02": [a_blocker_dict(None)]}, SEFixRoutingInvalidKept),
            ("assumptions", "One.", SEFixRoutingInvalidAssumptions),
            ("assumptions", [""], SEFixRoutingInvalidAssumptions),
            ("assumptions", ["   "], SEFixRoutingInvalidAssumptions),
            ("assumptions", [5], SEFixRoutingInvalidAssumptions),
            ("assumptions", [True], SEFixRoutingInvalidAssumptions),
            ("assumptions", True, SEFixRoutingInvalidAssumptions),
        ],
    )
    def test_rejects_bad_values(
        self,
        field: str,
        value: Union[
            Dict[str, Union[Dict[str, Union[str, int, None]], List[Union[str, Dict[str, Union[str, int, None]]]]]],
            List[Union[str, int, bool]],
            str,
            bool,
        ],
        exception: Type[SEInvalidFixRoutingException],
    ) -> None:
        with pytest.raises(exception):
            FixRouting.model_validate({field: value})

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            FixRouting.model_validate({"owners": {}})

    def test_round_trip(self) -> None:
        routing = FixRouting.model_validate(valid_fields())

        assert FixRouting.model_validate(routing.model_dump(by_alias=True)) == routing
        assert FixRouting.model_validate_json(routing.model_dump_json()) == routing

    def test_a_routed_blocker_with_no_file_is_refused(self) -> None:
        with pytest.raises(SEFixRoutingInvalidRoutes):
            FixRouting.model_validate({"routes": {"K01": [a_blocker_dict(None)]}})

    def test_a_kept_blocker_with_no_file_is_refused(self) -> None:
        with pytest.raises(SEFixRoutingInvalidKept):
            FixRouting.model_validate({"kept": {"K01": [a_blocker_dict(None)]}})

    def test_blockers_given_as_models_are_accepted(self) -> None:
        blocker = FixBlocker.model_validate(a_blocker_dict())

        routing = FixRouting(routes={"K01": [blocker]})

        assert routing.routes["K01"] == [blocker]

    def test_a_default_routing_is_empty(self) -> None:
        assert FixRouting().empty is True

    @pytest.mark.parametrize("field", ["routes", "kept", "assumptions"])
    def test_a_routing_with_anything_is_not_empty(self, field: str) -> None:
        routing = FixRouting.model_validate({field: valid_fields()[field]})

        assert routing.empty is False

    def test_a_task_with_no_blocker_still_counts_as_a_route(self) -> None:
        assert FixRouting.model_validate({"routes": {"K01": []}}).empty is False

    def test_the_dump_uses_the_kebab_case_keys(self) -> None:
        dumped = json.loads(FixRouting.model_validate(valid_fields()).model_dump_json())

        assert set(dumped) == {"routes", "kept", "assumptions"}
        assert dumped["routes"]["K01"][0]["file"] == "src/a.py"

    def test_a_routing_is_frozen(self) -> None:
        routing = FixRouting()

        with pytest.raises(ValidationError):
            routing.assumptions = ["One."]
