from __future__ import annotations

# Standard library imports
import json
from datetime import UTC, datetime, timedelta, timezone
from typing import Dict, List, Type, Union

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.core.entry.count.count import CountEntry
from hscaffold.model.engine.orchestrator.run.journal.call.call import CallRecord
from hscaffold.model.engine.orchestrator.run.journal.call.enums import CallStatus
from hscaffold.model.engine.orchestrator.run.journal.call.exception import (
    SECallRecordEndedBeforeStarted,
    SECallRecordInvalidAttempts,
    SECallRecordInvalidCall,
    SECallRecordInvalidCommand,
    SECallRecordInvalidCost,
    SECallRecordInvalidEnded,
    SECallRecordInvalidError,
    SECallRecordInvalidKind,
    SECallRecordInvalidModel,
    SECallRecordInvalidProvider,
    SECallRecordInvalidReasoning,
    SECallRecordInvalidStarted,
    SECallRecordInvalidStatus,
    SECallRecordInvalidTask,
    SECallRecordInvalidTicket,
    SECallRecordInvalidTokens,
    SECallRecordInvalidTool,
    SECallRecordInvalidWaitedS,
    SEInvalidCallRecordException,
)
from hscaffold.model.extension.adapter.ai.run.enums import AgentKind
from hscaffold.model.extension.catalog.enums import ReasoningLevel

CALL = "0123456789abcdef0123456789abcdef"
STARTED = datetime(2026, 1, 2, 3, 4, 5, tzinfo=UTC)
ENDED = STARTED + timedelta(minutes=2)
KEYS = {
    "call",
    "kind",
    "task",
    "ticket",
    "command",
    "tool",
    "provider",
    "model",
    "reasoning",
    "started",
    "ended",
    "attempts",
    "waited-s",
    "status",
    "error",
    "tokens",
    "cost",
}


def required_data() -> Dict[str, JsonValue]:
    return {
        "call": CALL,
        "kind": "planner",
        "task": "plan",
        "tool": "claude-code",
        "started": STARTED.isoformat(),
        "ended": ENDED.isoformat(),
        "attempts": 1,
        "waited-s": 0.5,
        "status": "done",
    }


def full_data() -> Dict[str, JsonValue]:
    data = required_data()
    data.update(
        {
            "ticket": "T9.19",
            "command": "ticket-plan",
            "provider": "anthropic",
            "model": "opus",
            "reasoning": "high",
            "error": "TimeoutError",
            "tokens": {"opus": 1200, "haiku": 0},
            "cost": 0.25,
        }
    )
    return data


class TestCallRecord:
    def test_defaults(self) -> None:
        record = CallRecord.model_validate(required_data())

        assert record.ticket is None
        assert record.command is None
        assert record.provider is None
        assert record.model is None
        assert record.reasoning is None
        assert record.error is None
        assert record.tokens is None
        assert record.cost is None

    def test_full_valid_construction(self) -> None:
        data = full_data()
        data.update(
            {
                "task": "  plan ",
                "tool": " claude-code ",
                "ticket": " T9.19 ",
                "command": " ticket-plan ",
                "provider": " anthropic ",
                "model": " opus ",
                "waited-s": 3,
                "cost": 2,
            }
        )

        record = CallRecord.model_validate(data)

        assert record.call == CALL
        assert record.kind is AgentKind.PLANNER
        assert record.task == "plan"
        assert record.ticket == "T9.19"
        assert record.command == "ticket-plan"
        assert record.tool == "claude-code"
        assert record.provider == "anthropic"
        assert record.model == "opus"
        assert record.reasoning is ReasoningLevel.HIGH
        assert record.started == STARTED
        assert record.ended == ENDED
        assert record.attempts == 1
        assert type(record.waited_s) is float
        assert record.waited_s == 3.0
        assert record.status is CallStatus.DONE
        assert record.error == "TimeoutError"
        assert record.tokens == [CountEntry(key="opus", count=1200), CountEntry(key="haiku", count=0)]
        assert type(record.cost) is float
        assert record.cost == 2.0

    def test_the_fields_can_be_given_by_their_python_names(self) -> None:
        record = CallRecord(
            call=CALL,
            kind=AgentKind.REVIEWER,
            task="review",
            tool="claude-code",
            reasoning=ReasoningLevel.LOW,
            started=STARTED,
            ended=ENDED,
            attempts=0,
            waited_s=0.0,
            status=CallStatus.REFUSED,
        )

        assert record.waited_s == 0.0
        assert record.attempts == 0
        assert record.status is CallStatus.REFUSED
        assert record.reasoning is ReasoningLevel.LOW

    def test_none_becomes_the_default(self) -> None:
        data = required_data()
        data.update(dict.fromkeys(["ticket", "command", "provider", "model", "reasoning", "error", "tokens", "cost"]))

        assert CallRecord.model_validate(data) == CallRecord.model_validate(required_data())

    @pytest.mark.parametrize(
        ("key", "value", "exception"),
        [
            ("call", "", SECallRecordInvalidCall),
            ("call", CALL[:-1], SECallRecordInvalidCall),
            ("call", CALL + "0", SECallRecordInvalidCall),
            ("call", CALL.upper(), SECallRecordInvalidCall),
            ("call", "g" * 32, SECallRecordInvalidCall),
            ("call", 5, SECallRecordInvalidCall),
            ("call", None, SECallRecordInvalidCall),
            ("kind", "nobody", SECallRecordInvalidKind),
            ("kind", 1, SECallRecordInvalidKind),
            ("kind", None, SECallRecordInvalidKind),
            ("task", "", SECallRecordInvalidTask),
            ("task", "   ", SECallRecordInvalidTask),
            ("task", 5, SECallRecordInvalidTask),
            ("task", None, SECallRecordInvalidTask),
            ("tool", "", SECallRecordInvalidTool),
            ("tool", "   ", SECallRecordInvalidTool),
            ("tool", 5, SECallRecordInvalidTool),
            ("tool", None, SECallRecordInvalidTool),
            ("ticket", "  ", SECallRecordInvalidTicket),
            ("ticket", 5, SECallRecordInvalidTicket),
            ("command", "", SECallRecordInvalidCommand),
            ("command", 5, SECallRecordInvalidCommand),
            ("provider", "", SECallRecordInvalidProvider),
            ("provider", 5, SECallRecordInvalidProvider),
            ("model", "", SECallRecordInvalidModel),
            ("model", 5, SECallRecordInvalidModel),
            ("reasoning", "extreme", SECallRecordInvalidReasoning),
            ("reasoning", 1, SECallRecordInvalidReasoning),
            ("started", "yesterday", SECallRecordInvalidStarted),
            ("started", True, SECallRecordInvalidStarted),
            ("started", 5, SECallRecordInvalidStarted),
            ("started", None, SECallRecordInvalidStarted),
            ("ended", "yesterday", SECallRecordInvalidEnded),
            ("ended", False, SECallRecordInvalidEnded),
            ("ended", 5, SECallRecordInvalidEnded),
            ("ended", None, SECallRecordInvalidEnded),
            ("attempts", -1, SECallRecordInvalidAttempts),
            ("attempts", 1.5, SECallRecordInvalidAttempts),
            ("attempts", "1", SECallRecordInvalidAttempts),
            ("attempts", True, SECallRecordInvalidAttempts),
            ("attempts", None, SECallRecordInvalidAttempts),
            ("waited-s", -0.5, SECallRecordInvalidWaitedS),
            ("waited-s", "1", SECallRecordInvalidWaitedS),
            ("waited-s", True, SECallRecordInvalidWaitedS),
            ("waited-s", None, SECallRecordInvalidWaitedS),
            ("status", "running", SECallRecordInvalidStatus),
            ("status", 1, SECallRecordInvalidStatus),
            ("status", None, SECallRecordInvalidStatus),
            ("tokens", "many", SECallRecordInvalidTokens),
            ("tokens", 5, SECallRecordInvalidTokens),
            ("tokens", ["opus"], SECallRecordInvalidTokens),
            ("tokens", {"": 1}, SECallRecordInvalidTokens),
            ("tokens", {"opus": -1}, SECallRecordInvalidTokens),
            ("tokens", {"opus": 1.5}, SECallRecordInvalidTokens),
            ("tokens", {"opus": "1"}, SECallRecordInvalidTokens),
            ("tokens", {"opus": True}, SECallRecordInvalidTokens),
            ("tokens", {"opus": None}, SECallRecordInvalidTokens),
            ("cost", -0.01, SECallRecordInvalidCost),
            ("cost", "free", SECallRecordInvalidCost),
            ("cost", True, SECallRecordInvalidCost),
            ("cost", {"opus": 1}, SECallRecordInvalidCost),
        ],
    )
    def test_rejects_bad_values(self, key: str, value: JsonValue, exception: Type[Exception]) -> None:
        data = full_data()
        data[key] = value

        with pytest.raises(exception):
            CallRecord.model_validate(data)

    @pytest.mark.parametrize(
        "error",
        [
            "",
            "ValueError: the token is refused",
            "the call failed",
            "builtins.ValueError",
            "sk-ant-secret",
            "1Error",
            5,
        ],
    )
    def test_an_error_holding_more_than_a_type_name_is_refused(self, error: JsonValue) -> None:
        data = full_data()
        data["error"] = error

        with pytest.raises(SECallRecordInvalidError):
            CallRecord.model_validate(data)

    @pytest.mark.parametrize(
        ("field", "exception"),
        [("started", SECallRecordInvalidStarted), ("ended", SECallRecordInvalidEnded)],
    )
    @pytest.mark.parametrize("value", [datetime(2026, 1, 2, 3, 5, 0), "2026-01-02T03:05:00"])
    def test_a_naive_datetime_is_refused(self, field: str, exception: Type[Exception], value: JsonValue) -> None:
        data = full_data()
        data[field] = value

        with pytest.raises(exception):
            CallRecord.model_validate(data)

    def test_an_aware_datetime_is_turned_to_utc(self) -> None:
        paris = timezone(timedelta(hours=1))
        aware = {"started": STARTED.astimezone(paris), "ended": ENDED.astimezone(paris).isoformat()}

        record = CallRecord.model_validate({**full_data(), **aware})

        assert record.started == STARTED
        assert record.ended == ENDED
        assert record.started.utcoffset() == timedelta(0)
        assert record.ended.utcoffset() == timedelta(0)

    def test_an_equal_start_and_end_are_accepted(self) -> None:
        data = required_data()
        data["ended"] = data["started"]

        assert CallRecord.model_validate(data).ended == STARTED

    def test_an_end_before_the_start_is_refused(self) -> None:
        data = required_data()
        data["ended"] = (STARTED - timedelta(seconds=1)).isoformat()

        with pytest.raises(SECallRecordEndedBeforeStarted):
            CallRecord.model_validate(data)

    def test_the_mapping_of_a_journal_line_is_read_into_entries_in_its_order(self) -> None:
        line = json.dumps(full_data())

        record = CallRecord.model_validate_json(line)

        assert record.tokens == [CountEntry(key="opus", count=1200), CountEntry(key="haiku", count=0)]

    @pytest.mark.parametrize(
        "tokens",
        [
            [CountEntry(key="opus", count=1200), CountEntry(key="haiku", count=0)],
            [{"key": "opus", "count": 1200}, {"key": "haiku", "count": 0}],
            {" opus ": 1200, "haiku": 0},
        ],
    )
    def test_tokens_in_every_shape_are_the_same_entries(self, tokens: Union[JsonValue, List[CountEntry]]) -> None:
        data = full_data()

        record = CallRecord.model_validate({**data, "tokens": tokens})

        assert record == CallRecord.model_validate(data)
        assert record.tokens == [CountEntry(key="opus", count=1200), CountEntry(key="haiku", count=0)]

    def test_an_empty_mapping_of_tokens_is_known_and_holds_no_entry(self) -> None:
        record = CallRecord.model_validate({**full_data(), "tokens": {}})

        assert record.tokens == []
        assert record.model_dump()["tokens"] == {}

    def test_the_tokens_are_dumped_as_the_mapping_they_were_read_from(self) -> None:
        record = CallRecord.model_validate(full_data())

        for dumped in (record.model_dump(), record.model_dump(mode="json", by_alias=True)):
            assert dumped["tokens"] == {"opus": 1200, "haiku": 0}
            assert list(dumped["tokens"]) == ["opus", "haiku"]

    def test_the_journal_line_is_unchanged(self) -> None:
        line = (
            f'{{"call":"{CALL}","kind":"planner","task":"plan","ticket":"T9.19","command":"ticket-plan",'
            '"tool":"claude-code","provider":"anthropic","model":"opus","reasoning":"high",'
            '"started":"2026-01-02T03:04:05Z","ended":"2026-01-02T03:06:05Z","attempts":1,"waited-s":0.5,'
            '"status":"done","error":"TimeoutError","tokens":{"opus":1200,"haiku":0},"cost":0.25}'
        )

        assert CallRecord.model_validate_json(line).line() == line

    @pytest.mark.parametrize(
        "tokens",
        [
            {"opus": 1, " opus ": 2},
            [CountEntry(key="opus", count=1), CountEntry(key="opus", count=2)],
            [{"key": "opus", "count": 1}, {"key": "opus", "count": 2}],
            {"": 1},
            {"   ": 1},
            [{"key": "", "count": 1}],
            {"opus": True},
            [{"key": "opus", "count": True}],
            {"opus": -1},
            [{"key": "opus", "count": -1}],
        ],
    )
    def test_tokens_that_break_a_rule_are_refused_with_the_field_s_exception(
        self, tokens: Union[JsonValue, List[CountEntry]]
    ) -> None:
        with pytest.raises(SECallRecordInvalidTokens):
            CallRecord.model_validate({**full_data(), "tokens": tokens})

    def test_tokens_that_are_not_known_stay_none(self) -> None:
        record = CallRecord.model_validate({**full_data(), "tokens": None})

        assert record.tokens is None
        assert CallRecord.model_validate_json(record.line()).tokens is None

    def test_the_line_has_exactly_the_keys_of_the_journal_in_kebab_case(self) -> None:
        written = json.loads(CallRecord.model_validate(full_data()).line())

        assert set(written) == KEYS
        assert written["waited-s"] == 0.5

    def test_unknown_tokens_and_cost_are_written_as_not_known(self) -> None:
        record = CallRecord.model_validate(required_data())

        written = json.loads(record.line())

        assert set(written) == KEYS
        assert written["tokens"] == "not-known"
        assert written["cost"] == "not-known"

    def test_not_known_tokens_and_cost_are_read_back_as_none(self) -> None:
        data = required_data()
        data["tokens"] = "not-known"
        data["cost"] = "not-known"

        record = CallRecord.model_validate(data)

        assert record.tokens is None
        assert record.cost is None

    @pytest.mark.parametrize("data", [required_data(), full_data()])
    def test_the_line_is_one_line_that_reads_back_equal(self, data: Dict[str, JsonValue]) -> None:
        data["task"] = "plan\nthe ticket"
        record = CallRecord.model_validate(data)

        line = record.line()

        assert "\n" not in line
        assert CallRecord.model_validate_json(line) == record

    @pytest.mark.parametrize(
        "exception",
        [
            SECallRecordEndedBeforeStarted,
            SECallRecordInvalidAttempts,
            SECallRecordInvalidCall,
            SECallRecordInvalidCommand,
            SECallRecordInvalidCost,
            SECallRecordInvalidEnded,
            SECallRecordInvalidError,
            SECallRecordInvalidKind,
            SECallRecordInvalidModel,
            SECallRecordInvalidProvider,
            SECallRecordInvalidReasoning,
            SECallRecordInvalidStarted,
            SECallRecordInvalidStatus,
            SECallRecordInvalidTask,
            SECallRecordInvalidTicket,
            SECallRecordInvalidTokens,
            SECallRecordInvalidTool,
            SECallRecordInvalidWaitedS,
        ],
    )
    def test_every_exception_is_an_invalid_model_exception(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidCallRecordException)
        assert issubclass(SEInvalidCallRecordException, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        data = required_data()
        data["prompt"] = "Plan the ticket."

        with pytest.raises(ValidationError):
            CallRecord.model_validate(data)

    def test_the_model_is_frozen(self) -> None:
        record = CallRecord.model_validate(required_data())

        with pytest.raises(ValidationError):
            record.task = "other"

    def test_round_trip(self) -> None:
        record = CallRecord.model_validate(full_data())

        assert CallRecord.model_validate(record.model_dump(mode="json")) == record
