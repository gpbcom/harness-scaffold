from __future__ import annotations

# Standard library imports
from typing import Dict, List, Optional, Tuple

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.extension.adapter.pm.jira.reader.reader import JiraReader
from hscaffold.model.extension.adapter.pm.column.mapping.mapping import ColumnMapping
from hscaffold.model.extension.adapter.pm.enums import TicketState


def a_mapping(**changes: str) -> ColumnMapping:
    values = {
        "backlog": "Backlog",
        "ready": "Selected for development",
        "planned": "Planned",
        "running": "In progress",
        "in_review": "In review",
        "done": "Done",
    }
    values.update(changes)
    return ColumnMapping(**values)


def an_entry(identifier: str, name: str, status: str) -> Dict[str, JsonValue]:
    return {"id": identifier, "name": name, "to": {"name": status}}


class TestJiraReaderTransitions:
    def test_a_well_formed_answer_is_read_in_order(self) -> None:
        answer: JsonValue = {"transitions": [an_entry("11", "Start", "In progress"), an_entry("21", "Finish", "Done")]}
        assert JiraReader("https://example.atlassian.net").transitions(answer) == [
            ("11", "Start", "In progress"),
            ("21", "Finish", "Done"),
        ]

    @pytest.mark.parametrize(
        "entry",
        [
            "text",
            None,
            {"id": 11, "name": "Start", "to": {"name": "In progress"}},
            {"id": "11", "name": 3, "to": {"name": "In progress"}},
            {"id": "11", "name": "Start", "to": {"name": 5}},
            {"id": "11", "name": "Start", "to": "In progress"},
            {"id": "11", "name": "Start"},
        ],
    )
    def test_malformed_entries_are_skipped(self, entry: JsonValue) -> None:
        answer: JsonValue = {"transitions": [entry, an_entry("21", "Finish", "Done")]}
        assert JiraReader("https://example.atlassian.net").transitions(answer) == [("21", "Finish", "Done")]

    @pytest.mark.parametrize(
        "answer",
        [None, [], ["a"], "text", 3, {}, {"transitions": None}, {"transitions": "x"}],
    )
    def test_anything_else_reads_as_no_transition(self, answer: JsonValue) -> None:
        assert JiraReader("https://example.atlassian.net").transitions(answer) == []

    @pytest.mark.parametrize(
        ("current", "target", "expected"),
        [
            (TicketState.BACKLOG, TicketState.RUNNING, ["Planned", "Selected for development"]),
            (TicketState.BACKLOG, TicketState.READY, []),
            (
                TicketState.BACKLOG,
                TicketState.DONE,
                ["In review", "In progress", "Planned", "Selected for development"],
            ),
            (TicketState.DONE, TicketState.READY, ["Planned", "In progress", "In review"]),
            (TicketState.IN_REVIEW, TicketState.RUNNING, []),
            (
                TicketState.DONE,
                TicketState.BACKLOG,
                ["Selected for development", "Planned", "In progress", "In review"],
            ),
        ],
    )
    def test_waypoints_lie_strictly_between_current_and_target(
        self, current: TicketState, target: TicketState, expected: List[str]
    ) -> None:
        assert JiraReader("https://example.atlassian.net").waypoints(a_mapping(), current, target) == expected

    def test_waypoints_without_a_current_state_are_every_state_before_the_target(self) -> None:
        result = JiraReader("https://example.atlassian.net").waypoints(a_mapping(), None, TicketState.RUNNING)
        assert result == ["Planned", "Selected for development", "Backlog"]

    def test_waypoints_without_a_current_state_for_the_first_state_are_empty(self) -> None:
        assert JiraReader("https://example.atlassian.net").waypoints(a_mapping(), None, TicketState.BACKLOG) == []

    def test_two_states_mapped_to_one_column_give_it_once(self) -> None:
        mapping = a_mapping(ready="Planned")
        result = JiraReader("https://example.atlassian.net").waypoints(
            mapping, TicketState.BACKLOG, TicketState.RUNNING
        )
        assert result == ["Planned"]

    def test_the_column_of_the_target_is_dropped_whatever_its_case(self) -> None:
        mapping = a_mapping(running="planned")
        result = JiraReader("https://example.atlassian.net").waypoints(
            mapping, TicketState.BACKLOG, TicketState.RUNNING
        )
        assert result == ["Selected for development"]

    def test_the_direct_transition_is_preferred(self) -> None:
        available = [("1", "Plan", "Planned"), ("2", "Start", "In progress")]
        chosen = JiraReader("https://example.atlassian.net").next_transition(available, "In progress", ["Planned"], [])
        assert chosen == ("2", "Start", "In progress")

    def test_the_nearest_waypoint_is_taken_when_the_target_is_not_offered(self) -> None:
        available = [("1", "Select", "Selected for development"), ("2", "Plan", "Planned")]
        chosen = JiraReader("https://example.atlassian.net").next_transition(
            available, "In progress", ["Planned", "Selected for development"], []
        )
        assert chosen == ("2", "Plan", "Planned")

    def test_visited_statuses_are_skipped(self) -> None:
        available = [("1", "Select", "Selected for development"), ("2", "Plan", "Planned")]
        chosen = JiraReader("https://example.atlassian.net").next_transition(
            available, "In progress", ["Planned", "Selected for development"], ["PLANNED"]
        )
        assert chosen == ("1", "Select", "Selected for development")

    @pytest.mark.parametrize(
        ("status", "target"),
        [("in progress", "In Progress"), ("IN PROGRESS", "in progress")],
    )
    def test_the_target_matches_whatever_its_case(self, status: str, target: str) -> None:
        available = [("2", "Start", status)]
        assert JiraReader("https://example.atlassian.net").next_transition(available, target, [], []) == (
            "2",
            "Start",
            status,
        )

    def test_a_waypoint_matches_whatever_its_case(self) -> None:
        available = [("2", "Plan", "PLANNED")]
        assert JiraReader("https://example.atlassian.net").next_transition(
            available, "In progress", ["planned"], []
        ) == ("2", "Plan", "PLANNED")

    @pytest.mark.parametrize(
        ("available", "waypoints", "visited"),
        [
            ([], ["Planned"], []),
            ([("1", "Close", "Done")], ["Planned"], []),
            ([("2", "Plan", "Planned")], ["Planned"], ["Planned"]),
            ([("2", "Plan", "Planned")], [], []),
        ],
    )
    def test_nothing_is_chosen_when_nothing_fits(
        self, available: List[Tuple[str, str, str]], waypoints: List[str], visited: List[str]
    ) -> None:
        chosen: Optional[Tuple[str, str, str]] = JiraReader("https://example.atlassian.net").next_transition(
            available, "In progress", waypoints, visited
        )
        assert chosen is None
