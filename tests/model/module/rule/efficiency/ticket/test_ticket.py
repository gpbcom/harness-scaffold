from __future__ import annotations

# Standard library imports
import json
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.core.entry.count.count import CountEntry
from hscaffold.model.core.entry.group.group import CountGroup
from hscaffold.model.module.rule.efficiency.ticket import exception as ticket_exceptions
from hscaffold.model.module.rule.efficiency.ticket.exception import (
    SEInvalidTicketFactsException,
    SETicketFactsInvalidAgentTimeS,
    SETicketFactsInvalidCalls,
    SETicketFactsInvalidDone,
    SETicketFactsInvalidEvents,
    SETicketFactsInvalidPullRequestOpenS,
    SETicketFactsInvalidTicket,
    SETicketFactsInvalidTokens,
    SETicketFactsInvalidUntrustedRuns,
)
from hscaffold.model.module.rule.efficiency.ticket.ticket import TicketFacts


class TestTicketFacts:
    def test_defaults(self) -> None:
        facts = TicketFacts.model_validate({"ticket": "T5.12", "done": False})

        assert facts.ticket == "T5.12"
        assert facts.done is False
        assert facts.calls == 0
        assert facts.agent_time_s is None
        assert facts.tokens is None
        assert facts.events == []
        assert facts.pull_request_open_s is None
        assert facts.untrusted_runs == 0
        assert facts.cost is None
        assert facts.approval_to_start_s is None
        assert facts.held_reasons == []

    def test_full_valid_construction(self) -> None:
        facts = TicketFacts.model_validate(
            {
                "ticket": " T5.12 ",
                "done": True,
                "calls": 42,
                "agent-time-s": 3600,
                "tokens": {" planner ": {" opus ": 100, "sonnet": 0}},
                "events": ["started", "reviewed"],
                "pull-request-open-s": 120,
                "untrusted-runs": 2,
                "cost": 1.75,
                "approval-to-start-s": 90,
                "held-reasons": [" areas overlap ", "T4.01 is not done"],
            }
        )

        assert facts.ticket == "T5.12"
        assert facts.done is True
        assert facts.calls == 42
        assert facts.agent_time_s == 3600
        assert facts.tokens == [
            CountGroup(key="planner", counts=[CountEntry(key="opus", count=100), CountEntry(key="sonnet", count=0)])
        ]
        assert facts.events == ["started", "reviewed"]
        assert facts.pull_request_open_s == 120
        assert facts.untrusted_runs == 2
        assert facts.cost == 1.75
        assert facts.approval_to_start_s == 90
        assert facts.held_reasons == ["areas overlap", "T4.01 is not done"]

    def test_none_becomes_the_default(self) -> None:
        facts = TicketFacts.model_validate(
            {
                "ticket": "T5.12",
                "done": True,
                "calls": None,
                "agent-time-s": None,
                "tokens": None,
                "events": None,
                "pull-request-open-s": None,
                "untrusted-runs": None,
                "cost": None,
                "approval-to-start-s": None,
                "held-reasons": None,
            }
        )

        assert facts.calls == 0
        assert facts.agent_time_s is None
        assert facts.tokens is None
        assert facts.events == []
        assert facts.pull_request_open_s is None
        assert facts.untrusted_runs == 0
        assert facts.cost is None
        assert facts.approval_to_start_s is None
        assert facts.held_reasons == []

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("ticket", "5.12", SETicketFactsInvalidTicket),
            ("ticket", "T5.1", SETicketFactsInvalidTicket),
            ("ticket", "T5.123", SETicketFactsInvalidTicket),
            ("ticket", "P5", SETicketFactsInvalidTicket),
            ("ticket", "", SETicketFactsInvalidTicket),
            ("ticket", 5, SETicketFactsInvalidTicket),
            ("ticket", None, SETicketFactsInvalidTicket),
            ("done", "yes", SETicketFactsInvalidDone),
            ("done", 1, SETicketFactsInvalidDone),
            ("done", None, SETicketFactsInvalidDone),
            ("calls", True, SETicketFactsInvalidCalls),
            ("calls", -1, SETicketFactsInvalidCalls),
            ("calls", "3", SETicketFactsInvalidCalls),
            ("calls", 1.5, SETicketFactsInvalidCalls),
            ("agent-time-s", True, SETicketFactsInvalidAgentTimeS),
            ("agent-time-s", -1, SETicketFactsInvalidAgentTimeS),
            ("agent-time-s", "3", SETicketFactsInvalidAgentTimeS),
            ("tokens", 5, SETicketFactsInvalidTokens),
            ("tokens", {"planner": 5}, SETicketFactsInvalidTokens),
            ("tokens", {"": {"opus": 1}}, SETicketFactsInvalidTokens),
            ("tokens", {"planner": {"  ": 1}}, SETicketFactsInvalidTokens),
            ("tokens", {"planner": {"opus": True}}, SETicketFactsInvalidTokens),
            ("tokens", {"planner": {"opus": -1}}, SETicketFactsInvalidTokens),
            ("tokens", ["planner"], SETicketFactsInvalidTokens),
            ("tokens", [5], SETicketFactsInvalidTokens),
            ("tokens", [{"key": "", "counts": []}], SETicketFactsInvalidTokens),
            ("tokens", [{"key": "planner", "counts": [{"key": "opus", "count": -1}]}], SETicketFactsInvalidTokens),
            (
                "tokens",
                [{"key": "planner", "counts": []}, {"key": "planner", "counts": []}],
                SETicketFactsInvalidTokens,
            ),
            ("events", "started", SETicketFactsInvalidEvents),
            ("events", [""], SETicketFactsInvalidEvents),
            ("events", ["  "], SETicketFactsInvalidEvents),
            ("events", [5], SETicketFactsInvalidEvents),
            ("pull-request-open-s", True, SETicketFactsInvalidPullRequestOpenS),
            ("pull-request-open-s", -1, SETicketFactsInvalidPullRequestOpenS),
            ("pull-request-open-s", "3", SETicketFactsInvalidPullRequestOpenS),
            ("untrusted-runs", True, SETicketFactsInvalidUntrustedRuns),
            ("untrusted-runs", -1, SETicketFactsInvalidUntrustedRuns),
            ("untrusted-runs", "3", SETicketFactsInvalidUntrustedRuns),
            ("untrusted-runs", 1.5, SETicketFactsInvalidUntrustedRuns),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        data: Dict[str, JsonValue] = {"ticket": "T5.12", "done": True}
        data[field] = value

        with pytest.raises(exception):
            TicketFacts.model_validate(data)

    @pytest.mark.parametrize("value", [True, False, -1, 1.5, 90.0, "3", [1]])
    def test_rejects_a_bad_time_from_approval_to_start(self, value: JsonValue) -> None:
        with pytest.raises(ticket_exceptions.SETicketFactsInvalidApprovalToStart):
            TicketFacts.model_validate({"ticket": "T5.12", "done": True, "approval-to-start-s": value})

    @pytest.mark.parametrize("value", ["areas overlap", 5, {"areas": "overlap"}, [""], ["  "], [5], [None]])
    def test_rejects_bad_held_reasons(self, value: JsonValue) -> None:
        with pytest.raises(ticket_exceptions.SETicketFactsInvalidHeldReasons):
            TicketFacts.model_validate({"ticket": "T5.12", "done": True, "held-reasons": value})

    def test_a_time_from_approval_to_start_of_nothing_is_kept(self) -> None:
        facts = TicketFacts.model_validate({"ticket": "T5.12", "done": True, "approval-to-start-s": 0})

        assert facts.approval_to_start_s == 0
        assert TicketFacts.APPROVAL_TO_START_S_MIN == 0

    def test_the_exceptions_of_the_queue_figures_are_exported_in_order(self) -> None:
        for name in ("SETicketFactsInvalidApprovalToStart", "SETicketFactsInvalidHeldReasons"):
            assert name in ticket_exceptions.__all__
            assert issubclass(getattr(ticket_exceptions, name), SEInvalidTicketFactsException)
        assert ticket_exceptions.__all__ == sorted(ticket_exceptions.__all__)

    @pytest.mark.parametrize("value", [True, False, -1, -0.01, "3", [1.5]])
    def test_rejects_a_bad_cost(self, value: JsonValue) -> None:
        with pytest.raises(ticket_exceptions.SETicketFactsInvalidCost):
            TicketFacts.model_validate({"ticket": "T5.12", "done": True, "cost": value})

        assert issubclass(ticket_exceptions.SETicketFactsInvalidCost, SEInvalidTicketFactsException)

    @pytest.mark.parametrize(("value", "cost"), [(0, 0.0), (3, 3.0), (0.25, 0.25)])
    def test_a_cost_is_held_as_a_float(self, value: JsonValue, cost: float) -> None:
        facts = TicketFacts.model_validate({"ticket": "T5.12", "done": True, "cost": value})

        assert isinstance(facts.cost, float)
        assert facts.cost == cost

    @pytest.mark.parametrize(
        "exception",
        [
            SETicketFactsInvalidAgentTimeS,
            SETicketFactsInvalidCalls,
            SETicketFactsInvalidDone,
            SETicketFactsInvalidEvents,
            SETicketFactsInvalidPullRequestOpenS,
            SETicketFactsInvalidTicket,
            SETicketFactsInvalidTokens,
            SETicketFactsInvalidUntrustedRuns,
        ],
    )
    def test_every_field_exception_is_an_invalid_model_exception(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidTicketFactsException)
        assert issubclass(SEInvalidTicketFactsException, SEInvalidModelException)

    def test_the_tokens_are_accepted_as_entries_or_their_mappings(self) -> None:
        group = CountGroup(key="planner", counts=[CountEntry(key="opus", count=3)])
        mapping = {"key": "worker", "counts": [{"key": "sonnet", "count": 7}]}

        facts = TicketFacts.model_validate({"ticket": "T5.12", "done": True, "tokens": [group, mapping]})

        assert facts.tokens == [group, CountGroup(key="worker", counts=[CountEntry(key="sonnet", count=7)])]
        assert facts.model_dump()["tokens"] == {"planner": {"opus": 3}, "worker": {"sonnet": 7}}

    def test_the_efficiency_facts_of_a_ticket_are_dumped_back_unchanged(self) -> None:
        data = {
            "ticket": "T5.12",
            "done": True,
            "calls": 3,
            "agent-time-s": 10,
            "tokens": {"worker": {"sonnet": 7, "haiku": 1}, "planner": {"opus": 100}},
            "events": ["started"],
            "pull-request-open-s": 5,
            "untrusted-runs": 1,
            "cost": 0.25,
            "approval-to-start-s": 90,
            "held-reasons": ["areas overlap"],
        }
        text = json.dumps(data, separators=(",", ":"))

        facts = TicketFacts.model_validate_json(text)

        assert [group.key for group in facts.tokens or []] == ["worker", "planner"]
        assert facts.model_dump_json() == text
        assert json.dumps(facts.model_dump(), separators=(",", ":")) == text
        assert json.dumps(facts.model_dump(mode="json", by_alias=True), separators=(",", ":")) == text

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            TicketFacts.model_validate({"ticket": "T5.12", "done": True, "colour": "red"})

    def test_the_model_is_frozen(self) -> None:
        facts = TicketFacts.model_validate({"ticket": "T5.12", "done": True})

        with pytest.raises(ValidationError):
            facts.calls = 2

    def test_round_trip(self) -> None:
        facts = TicketFacts.model_validate(
            {
                "ticket": "T5.12",
                "done": True,
                "calls": 3,
                "agent-time-s": 10,
                "tokens": {"worker": {"sonnet": 7}},
                "events": ["started"],
                "pull-request-open-s": 5,
                "untrusted-runs": 1,
                "cost": 0.25,
                "approval-to-start-s": 90,
                "held-reasons": ["areas overlap"],
            }
        )

        assert "agent-time-s" in facts.model_dump()
        assert facts.model_dump()["untrusted-runs"] == 1
        assert facts.model_dump()["cost"] == 0.25
        assert facts.model_dump()["approval-to-start-s"] == 90
        assert facts.model_dump()["held-reasons"] == ["areas overlap"]
        assert TicketFacts.model_validate(facts.model_dump()) == facts
        assert TicketFacts.model_validate_json(facts.model_dump_json()) == facts
