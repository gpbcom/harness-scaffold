from __future__ import annotations

import json
from datetime import UTC, datetime, timedelta, timezone
from typing import Dict, List, Type, Union

import pytest
from pydantic import JsonValue, ValidationError

from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.core.entry.count.count import CountEntry
from hscaffold.model.module.ticket.timing.call.call import AgentCall
from hscaffold.model.module.ticket.timing.call.exception import (
    SEAgentCallEndedBeforeStarted,
    SEAgentCallInvalidAgent,
    SEAgentCallInvalidCallId,
    SEAgentCallInvalidEnded,
    SEAgentCallInvalidStarted,
    SEAgentCallInvalidTask,
    SEAgentCallInvalidTokens,
    SEInvalidAgentCallException,
)

Value = Union[
    str,
    int,
    bool,
    datetime,
    Dict[str, Union[int, bool, str]],
    List[JsonValue],
    List[Union[CountEntry, JsonValue]],
    None,
]


class TestAgentCall:
    @pytest.fixture
    def values(self) -> Dict[str, Value]:
        return {
            "call-id": "call-1",
            "task": "K01",
            "agent": "implementer",
            "started": "2026-12-22T10:00:00+00:00",
            "ended": "2026-12-22T10:00:30+00:00",
        }

    def test_defaults(self, values: Dict[str, Value]) -> None:
        call = AgentCall.model_validate(values)
        assert call.tokens is None

    def test_full_valid_construction(self, values: Dict[str, Value]) -> None:
        values["call-id"] = "  call-1 "
        values["task"] = " K01  "
        values["tokens"] = {" opus ": 10, "sonnet": 0}
        call = AgentCall.model_validate(values)
        assert call.call_id == "call-1"
        assert call.task == "K01"
        assert call.agent == "implementer"
        assert call.started == datetime(2026, 12, 22, 10, 0, 0, tzinfo=UTC)
        assert call.ended == datetime(2026, 12, 22, 10, 0, 30, tzinfo=UTC)
        assert call.tokens == [CountEntry(key="opus", count=10), CountEntry(key="sonnet", count=0)]

    def test_none_becomes_the_default(self, values: Dict[str, Value]) -> None:
        values["tokens"] = None
        assert AgentCall.model_validate(values).tokens is None

    @pytest.mark.parametrize("missing", ["call-id", "task", "agent", "started", "ended"])
    def test_a_missing_required_field_is_refused(self, values: Dict[str, Value], missing: str) -> None:
        del values[missing]
        with pytest.raises(ValidationError):
            AgentCall.model_validate(values)

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("call-id", "", SEAgentCallInvalidCallId),
            ("call-id", "   ", SEAgentCallInvalidCallId),
            ("call-id", 7, SEAgentCallInvalidCallId),
            ("call-id", True, SEAgentCallInvalidCallId),
            ("call-id", None, SEAgentCallInvalidCallId),
            ("task", "", SEAgentCallInvalidTask),
            ("task", "   ", SEAgentCallInvalidTask),
            ("task", 7, SEAgentCallInvalidTask),
            ("task", None, SEAgentCallInvalidTask),
            ("agent", "", SEAgentCallInvalidAgent),
            ("agent", "   ", SEAgentCallInvalidAgent),
            ("agent", "two words", SEAgentCallInvalidAgent),
            ("agent", 7, SEAgentCallInvalidAgent),
            ("agent", None, SEAgentCallInvalidAgent),
            ("started", "not a time", SEAgentCallInvalidStarted),
            ("started", "2026-12-22T10:00:00", SEAgentCallInvalidStarted),
            ("started", datetime(2026, 12, 22, 10, 0, 0), SEAgentCallInvalidStarted),
            ("started", 7, SEAgentCallInvalidStarted),
            ("started", None, SEAgentCallInvalidStarted),
            ("ended", "not a time", SEAgentCallInvalidEnded),
            ("ended", "2026-12-22T10:00:30", SEAgentCallInvalidEnded),
            ("ended", datetime(2026, 12, 22, 10, 0, 30), SEAgentCallInvalidEnded),
            ("ended", 7, SEAgentCallInvalidEnded),
            ("ended", None, SEAgentCallInvalidEnded),
            ("tokens", "many", SEAgentCallInvalidTokens),
            ("tokens", 7, SEAgentCallInvalidTokens),
            ("tokens", {"opus": -1}, SEAgentCallInvalidTokens),
            ("tokens", {"opus": True}, SEAgentCallInvalidTokens),
            ("tokens", {"opus": "10"}, SEAgentCallInvalidTokens),
            ("tokens", {"opus": 1.5}, SEAgentCallInvalidTokens),
            ("tokens", {"": 10}, SEAgentCallInvalidTokens),
            ("tokens", {"   ": 10}, SEAgentCallInvalidTokens),
            ("tokens", ["opus"], SEAgentCallInvalidTokens),
            ("tokens", [5], SEAgentCallInvalidTokens),
            ("tokens", [{"key": "", "count": 1}], SEAgentCallInvalidTokens),
            ("tokens", [{"key": "opus", "count": -1}], SEAgentCallInvalidTokens),
            ("tokens", [{"key": "opus", "count": True}], SEAgentCallInvalidTokens),
            ("tokens", [{"key": "opus", "count": 1}, {"key": "opus", "count": 2}], SEAgentCallInvalidTokens),
        ],
    )
    def test_rejects_bad_values(
        self,
        values: Dict[str, Value],
        field: str,
        value: Value,
        exception: Type[SEInvalidAgentCallException],
    ) -> None:
        values[field] = value
        with pytest.raises(exception):
            AgentCall.model_validate(values)

    def test_rejects_unknown_keys(self, values: Dict[str, Value]) -> None:
        values["colour"] = "red"
        with pytest.raises(ValidationError):
            AgentCall.model_validate(values)

    def test_round_trip(self, values: Dict[str, Value]) -> None:
        values["tokens"] = {"opus": 10}
        call = AgentCall.model_validate(values)
        dumped = call.model_dump()
        assert "call-id" in dumped
        assert AgentCall.model_validate(dumped) == call

    def test_a_json_round_trip_keeps_the_call(self, values: Dict[str, Value]) -> None:
        values["tokens"] = {"opus": 10}
        call = AgentCall.model_validate(values)
        assert AgentCall.model_validate_json(call.model_dump_json()) == call

    def test_a_time_with_an_offset_is_converted_to_utc(self, values: Dict[str, Value]) -> None:
        values["started"] = "2026-12-22T12:00:00+02:00"
        values["ended"] = datetime(2026, 12, 22, 13, 0, 0, tzinfo=timezone(timedelta(hours=2)))
        call = AgentCall.model_validate(values)
        assert call.started == datetime(2026, 12, 22, 10, 0, 0, tzinfo=UTC)
        assert call.started.utcoffset() == timedelta(0)
        assert call.ended == datetime(2026, 12, 22, 11, 0, 0, tzinfo=UTC)
        assert call.ended.utcoffset() == timedelta(0)

    def test_an_end_before_the_start_is_refused(self, values: Dict[str, Value]) -> None:
        values["ended"] = "2026-12-22T09:59:59+00:00"
        with pytest.raises(SEAgentCallEndedBeforeStarted):
            AgentCall.model_validate(values)

    def test_an_end_equal_to_the_start_is_kept(self, values: Dict[str, Value]) -> None:
        values["ended"] = values["started"]
        assert AgentCall.model_validate(values).duration_s == 0

    def test_an_empty_tokens_dict_stays_empty(self, values: Dict[str, Value]) -> None:
        values["tokens"] = {}
        call = AgentCall.model_validate(values)
        assert call.tokens == []
        assert call.model_dump()["tokens"] == {}

    def test_the_tokens_are_accepted_as_entries_or_their_mappings(self, values: Dict[str, Value]) -> None:
        tokens: List[Union[CountEntry, JsonValue]] = [CountEntry(key="opus", count=10), {"key": "sonnet", "count": 2}]
        values["tokens"] = tokens
        call = AgentCall.model_validate(values)
        assert call.tokens == [CountEntry(key="opus", count=10), CountEntry(key="sonnet", count=2)]
        assert call.model_dump()["tokens"] == {"opus": 10, "sonnet": 2}

    def test_the_timings_json_of_a_call_is_dumped_back_unchanged(self) -> None:
        data = {
            "call-id": "call-1",
            "task": "K01",
            "agent": "implementer",
            "started": "2026-12-22T10:00:00Z",
            "ended": "2026-12-22T10:00:30Z",
            "tokens": {"sonnet": 7, "opus": 10},
        }
        text = json.dumps(data, separators=(",", ":"))
        call = AgentCall.model_validate_json(text)
        assert [entry.key for entry in call.tokens or []] == ["sonnet", "opus"]
        assert call.model_dump_json() == text
        assert json.dumps(call.model_dump(mode="json", by_alias=True), separators=(",", ":")) == text

    def test_the_duration_is_the_difference_in_seconds(self, values: Dict[str, Value]) -> None:
        values["ended"] = "2026-12-22T10:01:30.500+00:00"
        assert AgentCall.model_validate(values).duration_s == 90.5

    def test_the_model_is_frozen(self, values: Dict[str, Value]) -> None:
        call = AgentCall.model_validate(values)
        with pytest.raises(ValidationError):
            call.task = "K02"

    def test_a_field_name_with_an_underscore_is_refused(self, values: Dict[str, Value]) -> None:
        values["call_id"] = values.pop("call-id")
        with pytest.raises(ValidationError):
            AgentCall.model_validate(values)

    def test_the_model_exception_subclasses_the_invalid_model_root(self) -> None:
        assert issubclass(SEInvalidAgentCallException, SEInvalidModelException)

    @pytest.mark.parametrize(
        "exception",
        [
            SEAgentCallEndedBeforeStarted,
            SEAgentCallInvalidAgent,
            SEAgentCallInvalidCallId,
            SEAgentCallInvalidEnded,
            SEAgentCallInvalidStarted,
            SEAgentCallInvalidTask,
            SEAgentCallInvalidTokens,
        ],
    )
    def test_every_field_exception_is_an_error_of_the_model(self, exception: Type[SEInvalidAgentCallException]) -> None:
        assert isinstance(exception("Invalid field: 'x'.", "Must be valid."), SEInvalidAgentCallException)
