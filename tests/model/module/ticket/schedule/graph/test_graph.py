from __future__ import annotations

# Standard library imports
from json import loads
from pathlib import Path
from typing import ClassVar, Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.ticket.schedule.external.external import ExternalGroup
from hscaffold.model.module.ticket.schedule.graph.exception import (
    SEInvalidTicketGraphException,
    SETicketGraphDuplicateScenario,
    SETicketGraphInvalidAbout,
    SETicketGraphInvalidExternalItems,
    SETicketGraphInvalidHours,
    SETicketGraphInvalidLanes,
    SETicketGraphInvalidTickets,
    SETicketGraphUnknownPrerequisite,
    SETicketGraphUnknownSize,
)
from hscaffold.model.module.ticket.schedule.graph.graph import TicketGraph
from hscaffold.model.module.ticket.schedule.hour.exception import SEGraphHoursSizesDiffer
from hscaffold.model.module.ticket.schedule.hour.hour import GraphHours
from hscaffold.model.module.ticket.schedule.node.exception import SEGraphTicketInvalidDeps
from hscaffold.model.module.ticket.schedule.node.node import GraphTicket
from hscaffold.model.module.ticket.schedule.scenario.exception import SEGraphScenarioInvalidLanes
from hscaffold.model.module.ticket.schedule.scenario.scenario import GraphScenario
from hscaffold.model.module.ticket.schedule.wait.exception import SEFieldWaitEndBeforeStart


class TestTicketGraph:
    GRAPH_PATH: ClassVar[Path] = (
        Path(__file__).resolve().parents[6] / "docs/specs/00-vision/roadmap/phases/gantt/ticket-graph.json"
    )

    @staticmethod
    def _data() -> Dict[str, JsonValue]:
        return {
            "hours": {"agent": {"S": 0.28, "M": 0.57}, "human": {"S": 0.3, "M": 0.5}, "per_day": 6.0},
            "lanes": [["serial", 1, 1.0], ["k2", 2, 1.0]],
            "tickets": {"T0.02": {"size": "M"}, "T0.01": {"size": "S", "deps": ["T0.02"]}},
        }

    def test_defaults(self) -> None:
        graph = TicketGraph.model_validate(self._data())

        assert graph.about is None
        assert graph.external_items == []
        for name in ("hours", "lanes", "tickets"):
            assert TicketGraph.model_fields[name].is_required(), name

    def test_full_valid_construction(self) -> None:
        graph = TicketGraph.model_validate(
            {**self._data(), "about": "A graph.", "external_items": {"pilot": [["T0.01", "A pilot signs."]]}}
        )

        assert graph.about == "A graph."
        assert graph.external_items == [ExternalGroup(key="pilot", items=[["T0.01", "A pilot signs."]])]
        assert isinstance(graph.hours, GraphHours)
        assert graph.hours.per_day_h == 6.0
        assert [ticket.id for ticket in graph.tickets] == ["T0.02", "T0.01"]
        assert graph.tickets[1].deps == ["T0.02"]

    @pytest.mark.parametrize(("field", "default"), [("about", None), ("external_items", [])])
    def test_none_becomes_the_default(self, field: str, default: JsonValue) -> None:
        graph = TicketGraph.model_validate({**self._data(), field: None})

        assert getattr(graph, field) == default

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("about", 5, SETicketGraphInvalidAbout),
            ("about", ["a"], SETicketGraphInvalidAbout),
            ("hours", None, SETicketGraphInvalidHours),
            ("hours", 5, SETicketGraphInvalidHours),
            ("hours", "six", SETicketGraphInvalidHours),
            ("lanes", None, SETicketGraphInvalidLanes),
            ("lanes", [], SETicketGraphInvalidLanes),
            ("lanes", {}, SETicketGraphInvalidLanes),
            ("lanes", "k2", SETicketGraphInvalidLanes),
            ("lanes", [5], SETicketGraphInvalidLanes),
            ("lanes", [["k2", 2]], SETicketGraphInvalidLanes),
            ("lanes", [["k2", 2, 1.0, 3]], SETicketGraphInvalidLanes),
            ("external_items", 5, SETicketGraphInvalidExternalItems),
            ("external_items", [5], SETicketGraphInvalidExternalItems),
            ("external_items", {"pilot": [[" "]]}, SETicketGraphInvalidExternalItems),
            ("external_items", {"pilot": "x"}, SETicketGraphInvalidExternalItems),
            ("external_items", {"pilot": ["x"]}, SETicketGraphInvalidExternalItems),
            ("external_items", {"pilot": [[5]]}, SETicketGraphInvalidExternalItems),
            ("tickets", None, SETicketGraphInvalidTickets),
            ("tickets", {}, SETicketGraphInvalidTickets),
            ("tickets", [], SETicketGraphInvalidTickets),
            ("tickets", {"K01": {"size": "M"}}, SETicketGraphInvalidTickets),
            ("tickets", {"T0.1": {"size": "M"}}, SETicketGraphInvalidTickets),
            ("tickets", {"T0.01": {"id": "T0.01", "size": "M"}}, SETicketGraphInvalidTickets),
            ("tickets", "T0.01", SETicketGraphInvalidTickets),
            ("tickets", [5], SETicketGraphInvalidTickets),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        data = self._data()
        data[field] = value

        with pytest.raises(exception):
            TicketGraph.model_validate(data)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            TicketGraph.model_validate({**self._data(), "colour": "red"})

    def test_round_trip(self) -> None:
        graph = TicketGraph.model_validate({**self._data(), "about": "A graph."})

        assert TicketGraph.model_validate(graph.model_dump(by_alias=True)) == graph
        assert TicketGraph.model_validate_json(graph.model_dump_json(by_alias=True)) == graph

    def test_the_triples_of_the_graph_are_read_as_scenarios(self) -> None:
        graph = TicketGraph.model_validate({**self._data(), "lanes": [["k2", 2, 1.0]]})

        assert graph.lanes == [GraphScenario(name="k2", lanes=2, review_factor=1.0)]

    @pytest.mark.parametrize(
        "item",
        [{"name": "k2", "lanes": 2, "review_factor": 1.0}, GraphScenario(name="k2", lanes=2, review_factor=1.0)],
        ids=["mapping", "model"],
    )
    def test_a_scenario_may_also_be_a_mapping_or_a_model(self, item: GraphScenario) -> None:
        graph = TicketGraph.model_validate({**self._data(), "lanes": [item]})

        assert graph.lanes == [GraphScenario(name="k2", lanes=2, review_factor=1.0)]

    def test_the_order_of_the_tickets_of_the_graph_is_kept(self) -> None:
        graph = TicketGraph.model_validate(self._data())

        assert [ticket.id for ticket in graph.tickets] == ["T0.02", "T0.01"]

    def test_a_ticket_whose_size_has_no_agent_hours_is_refused(self) -> None:
        data = {**self._data(), "tickets": {"T0.01": {"size": "XL"}}}

        with pytest.raises(SETicketGraphUnknownSize) as caught:
            TicketGraph.model_validate(data)

        assert "T0.01" in caught.value.cause
        assert "XL" in caught.value.cause

    def test_a_prerequisite_naming_no_ticket_of_the_graph_is_refused(self) -> None:
        data: Dict[str, JsonValue] = {**self._data(), "tickets": {"T0.01": {"size": "M", "deps": ["T9.99"]}}}

        with pytest.raises(SETicketGraphUnknownPrerequisite) as caught:
            TicketGraph.model_validate(data)

        assert "T0.01" in caught.value.cause
        assert "T9.99" in caught.value.cause

    def test_two_scenarios_with_one_name_are_refused(self) -> None:
        data: Dict[str, JsonValue] = {**self._data(), "lanes": [["k2", 2, 1.0], ["k2", 3, 0.5]]}

        with pytest.raises(SETicketGraphDuplicateScenario):
            TicketGraph.model_validate(data)

    @pytest.mark.parametrize(
        ("changes", "exception"),
        [
            pytest.param(
                {"hours": {"agent": {"M": 1.0}, "human": {"S": 1.0}, "per_day": 6.0}},
                SEGraphHoursSizesDiffer,
                id="hours",
            ),
            pytest.param(
                {"tickets": {"T0.01": {"size": "M", "deps": ["nope"]}}},
                SEGraphTicketInvalidDeps,
                id="ticket",
            ),
            pytest.param({"lanes": [["k0", 0, 1.0]]}, SEGraphScenarioInvalidLanes, id="scenario"),
            pytest.param(
                {
                    "tickets": {
                        "T0.01": {"size": "M", "field": {"after": "A.", "start": "2027-01-02", "end": "2027-01-01"}}
                    }
                },
                SEFieldWaitEndBeforeStart,
                id="field-wait",
            ),
        ],
    )
    def test_the_exception_of_a_nested_model_is_raised_unchanged(
        self, changes: Dict[str, JsonValue], exception: Type[Exception]
    ) -> None:
        with pytest.raises(exception):
            TicketGraph.model_validate({**self._data(), **changes})

    def test_the_committed_graph_of_the_roadmap_loads(self) -> None:
        raw = loads(self.GRAPH_PATH.read_text(encoding="utf-8"))

        graph = TicketGraph.model_validate(raw)

        assert [ticket.id for ticket in graph.tickets] == list(raw["tickets"])
        assert [scenario.name for scenario in graph.lanes] == [lane[0] for lane in raw["lanes"]]
        assert graph.hours.per_day_h == raw["hours"]["per_day"]
        assert TicketGraph.model_validate(graph.model_dump(by_alias=True)) == graph

    def test_the_model_is_frozen(self) -> None:
        graph = TicketGraph.model_validate(self._data())

        with pytest.raises(ValidationError):
            graph.about = "Other."

    @pytest.mark.parametrize(
        "exception",
        [
            SETicketGraphDuplicateScenario,
            SETicketGraphInvalidAbout,
            SETicketGraphInvalidExternalItems,
            SETicketGraphInvalidHours,
            SETicketGraphInvalidLanes,
            SETicketGraphInvalidTickets,
            SETicketGraphUnknownPrerequisite,
            SETicketGraphUnknownSize,
        ],
    )
    def test_every_exception_is_an_invalid_model_exception(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidTicketGraphException)
        assert issubclass(SEInvalidTicketGraphException, SEInvalidModelException)

    def test_the_committed_graph_is_written_back_with_its_mappings_in_their_order(self) -> None:
        raw = loads(self.GRAPH_PATH.read_text(encoding="utf-8"))

        dumped = TicketGraph.model_validate(raw).model_dump(mode="json", by_alias=True)

        assert dumped["hours"]["agent"] == raw["hours"]["agent"]
        assert dumped["hours"]["human"] == raw["hours"]["human"]
        assert list(dumped["tickets"]) == list(raw["tickets"])
        assert list(dumped["hours"]["calibration"]["sizes"]) == list(raw["hours"]["calibration"]["sizes"])

    def test_the_mapping_and_the_list_of_entries_give_equal_models(self) -> None:
        mapping = TicketGraph.model_validate(
            {**self._data(), "external_items": {" pilot ": [[" T0.01 ", "A pilot signs."]]}}
        )

        models = TicketGraph.model_validate(
            {
                **self._data(),
                "tickets": [GraphTicket(id="T0.02", size="M"), GraphTicket(id="T0.01", size="S", deps=["T0.02"])],
                "external_items": [ExternalGroup(key="pilot", items=[["T0.01", "A pilot signs."]])],
            }
        )
        mappings = TicketGraph.model_validate(
            {
                **self._data(),
                "tickets": [{"id": "T0.02", "size": "M"}, {"id": "T0.01", "size": "S", "deps": ["T0.02"]}],
                "external_items": [{"key": "pilot", "items": [["T0.01", "A pilot signs."]]}],
            }
        )

        assert models == mapping
        assert mappings == mapping

    def test_a_ticket_id_given_twice_is_refused(self) -> None:
        tickets = [GraphTicket(id="T0.01", size="M"), GraphTicket(id="T0.01", size="S")]

        with pytest.raises(SETicketGraphInvalidTickets):
            TicketGraph.model_validate({**self._data(), "tickets": tickets})

    @pytest.mark.parametrize(
        "items",
        [
            {"pilot": [], " pilot ": []},
            [ExternalGroup(key="pilot"), ExternalGroup(key="pilot")],
        ],
        ids=["mapping", "list"],
    )
    def test_an_external_group_given_twice_is_refused(self, items: JsonValue) -> None:
        with pytest.raises(SETicketGraphInvalidExternalItems):
            TicketGraph.model_validate({**self._data(), "external_items": items})

    def test_the_dumps_write_the_mappings_of_before(self) -> None:
        graph = TicketGraph.model_validate(
            {**self._data(), "external_items": {"pilot": [["T0.01", "A."]], "beta": [["T0.02", "B."]]}}
        )
        ticket: Dict[str, JsonValue] = {
            "deps": [],
            "external": [],
            "area": "",
            "size": "M",
            "sprint": None,
            "field": None,
        }
        expected = {
            "external_items": {"pilot": [["T0.01", "A."]], "beta": [["T0.02", "B."]]},
            "tickets": {"T0.02": ticket, "T0.01": {**ticket, "deps": ["T0.02"], "size": "S"}},
        }
        fields = {"external_items", "tickets"}

        assert graph.model_dump(include=fields) == expected
        assert graph.model_dump(mode="json", by_alias=True, include=fields) == expected
        assert graph.model_dump_json(by_alias=True, include=fields) == (
            '{"external_items":{"pilot":[["T0.01","A."]],"beta":[["T0.02","B."]]},'
            '"tickets":{"T0.02":{"deps":[],"external":[],"area":"","size":"M","sprint":null,"field":null},'
            '"T0.01":{"deps":["T0.02"],"external":[],"area":"","size":"S","sprint":null,"field":null}}}'
        )
