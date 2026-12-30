from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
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

        assert usage.tokens == {"opus": 1200, "haiku": 0}
        assert type(usage.cost) is float
        assert usage.cost == 2.0

    def test_none_becomes_the_default(self) -> None:
        assert CallUsage.model_validate({"tokens": None, "cost": None}) == CallUsage()

    def test_not_known_tokens_are_read_as_none(self) -> None:
        assert CallUsage.model_validate({"tokens": "not-known"}).tokens is None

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
