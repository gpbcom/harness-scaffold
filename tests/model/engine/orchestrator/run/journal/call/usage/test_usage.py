from __future__ import annotations

# Standard library imports
from typing import Dict, List, Type, Union

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.core.entry.count.count import CountEntry
from hscaffold.model.engine.orchestrator.run.journal.call.usage.exception import (
    SECallUsageInvalidCost,
    SECallUsageInvalidTokens,
    SEInvalidCallUsageException,
)
from hscaffold.model.engine.orchestrator.run.journal.call.usage.usage import CallUsage


class TestCallUsage:
    def test_defaults(self) -> None:
        usage = CallUsage()

        assert usage.tokens is None
        assert usage.cost is None

    def test_full_valid_construction(self) -> None:
        usage = CallUsage.model_validate({"tokens": {"opus": 1200, "haiku": 0}, "cost": 2})

        assert usage.tokens == [CountEntry(key="opus", count=1200), CountEntry(key="haiku", count=0)]
        assert type(usage.cost) is float
        assert usage.cost == 2.0

    def test_none_becomes_the_default(self) -> None:
        assert CallUsage.model_validate({"tokens": None, "cost": None}) == CallUsage()

    def test_not_known_tokens_are_read_as_none(self) -> None:
        assert CallUsage.model_validate({"tokens": "not-known"}).tokens is None

    def test_the_mapping_of_a_journal_line_is_read_into_entries_in_its_order(self) -> None:
        usage = CallUsage.model_validate_json('{"tokens":{"opus":1200,"haiku":0}}')

        assert usage.tokens == [CountEntry(key="opus", count=1200), CountEntry(key="haiku", count=0)]

    @pytest.mark.parametrize(
        "tokens",
        [
            [CountEntry(key="opus", count=1200), CountEntry(key="haiku", count=0)],
            [{"key": "opus", "count": 1200}, {"key": "haiku", "count": 0}],
            {" opus ": 1200, "haiku": 0},
        ],
    )
    def test_tokens_in_every_shape_are_the_same_entries(self, tokens: Union[JsonValue, List[CountEntry]]) -> None:
        usage = CallUsage.model_validate({"tokens": tokens})

        assert usage.tokens == [CountEntry(key="opus", count=1200), CountEntry(key="haiku", count=0)]

    def test_an_empty_mapping_of_tokens_is_known_and_holds_no_entry(self) -> None:
        usage = CallUsage.model_validate({"tokens": {}})

        assert usage.tokens == []
        assert usage.model_dump()["tokens"] == {}

    def test_the_tokens_are_dumped_as_the_mapping_they_were_read_from(self) -> None:
        usage = CallUsage.model_validate({"tokens": {"opus": 1200, "haiku": 0}, "cost": 0.25})

        for dumped in (usage.model_dump(), usage.model_dump(mode="json", by_alias=True)):
            assert dumped["tokens"] == {"opus": 1200, "haiku": 0}
            assert list(dumped["tokens"]) == ["opus", "haiku"]
        assert usage.model_dump_json() == '{"tokens":{"opus":1200,"haiku":0},"cost":0.25}'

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
        with pytest.raises(SECallUsageInvalidTokens):
            CallUsage.model_validate({"tokens": tokens})

    def test_tokens_that_are_not_known_stay_none(self) -> None:
        usage = CallUsage.model_validate({"tokens": None})

        assert usage.tokens is None
        assert usage.model_dump()["tokens"] is None
        assert usage.model_dump(mode="json", by_alias=True)["tokens"] is None

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("tokens", "many", SECallUsageInvalidTokens),
            ("tokens", 5, SECallUsageInvalidTokens),
            ("tokens", ["opus"], SECallUsageInvalidTokens),
            ("tokens", {"": 1}, SECallUsageInvalidTokens),
            ("tokens", {"opus": -1}, SECallUsageInvalidTokens),
            ("tokens", {"opus": 1.5}, SECallUsageInvalidTokens),
            ("tokens", {"opus": "1"}, SECallUsageInvalidTokens),
            ("tokens", {"opus": True}, SECallUsageInvalidTokens),
            ("tokens", {"opus": None}, SECallUsageInvalidTokens),
            ("cost", -0.01, SECallUsageInvalidCost),
            ("cost", "free", SECallUsageInvalidCost),
            ("cost", True, SECallUsageInvalidCost),
            ("cost", {"opus": 1}, SECallUsageInvalidCost),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        data: Dict[str, JsonValue] = {"tokens": {"opus": 1}, "cost": 0.0}
        data[field] = value

        with pytest.raises(exception):
            CallUsage.model_validate(data)

    @pytest.mark.parametrize("exception", [SECallUsageInvalidCost, SECallUsageInvalidTokens])
    def test_every_exception_is_an_invalid_model_exception(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidCallUsageException)
        assert issubclass(SEInvalidCallUsageException, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            CallUsage.model_validate({"colour": "red"})

    def test_the_model_is_frozen(self) -> None:
        usage = CallUsage()

        with pytest.raises(ValidationError):
            usage.cost = 1.0

    def test_round_trip(self) -> None:
        usage = CallUsage.model_validate({"tokens": {"opus": 7}, "cost": 0.5})

        assert CallUsage.model_validate(usage.model_dump(mode="json")) == usage
