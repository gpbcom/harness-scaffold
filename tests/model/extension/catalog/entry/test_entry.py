from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.extension.catalog.entry.entry import ModelEntry
from hscaffold.model.extension.catalog.entry.exception import (
    SEInvalidModelEntryException,
    SEModelEntryInvalidContextTokens,
    SEModelEntryInvalidName,
    SEModelEntryInvalidPrice,
    SEModelEntryInvalidTurnLimit,
)

FIGURES = ["turn_limit", "context_tokens", "input_usd_per_token", "output_usd_per_token"]


def an_entry(**changes: JsonValue) -> ModelEntry:
    data: Dict[str, JsonValue] = {"name": "opus"}
    data.update(changes)
    return ModelEntry.model_validate(data)


class TestModelEntry:
    def test_defaults(self) -> None:
        entry = an_entry()
        assert entry.name == "opus"
        assert entry.turn_limit is None
        assert entry.context_tokens is None
        assert entry.input_usd_per_token is None
        assert entry.output_usd_per_token is None

    def test_full_valid_construction(self) -> None:
        entry = ModelEntry.model_validate(
            {
                "name": " opus ",
                "turn-limit": 50,
                "context-tokens": 200000,
                "input-usd-per-token": 0.000015,
                "output-usd-per-token": 1,
            }
        )
        assert entry.name == "opus"
        assert entry.turn_limit == 50
        assert entry.context_tokens == 200000
        assert entry.input_usd_per_token == 0.000015
        assert entry.output_usd_per_token == 1.0
        assert isinstance(entry.output_usd_per_token, float)

    @pytest.mark.parametrize("field", FIGURES)
    def test_none_becomes_the_default(self, field: str) -> None:
        assert getattr(an_entry(**{field: None}), field) is None

    @pytest.mark.parametrize("field", FIGURES)
    def test_not_known_becomes_none(self, field: str) -> None:
        assert getattr(an_entry(**{field: "not-known"}), field) is None

    def test_the_not_known_word_is_not_known(self) -> None:
        assert ModelEntry.NOT_KNOWN == "not-known"

    def test_the_bounds_are_one_one_and_zero(self) -> None:
        assert ModelEntry.TURN_LIMIT_MIN == 1
        assert ModelEntry.CONTEXT_TOKENS_MIN == 1
        assert ModelEntry.PRICE_MIN == 0.0

    def test_kebab_case_keys_and_field_names_are_both_accepted(self) -> None:
        by_key = ModelEntry.model_validate(
            {
                "name": "opus",
                "turn-limit": 5,
                "context-tokens": 10,
                "input-usd-per-token": 0.5,
                "output-usd-per-token": 1.5,
            }
        )
        by_name = ModelEntry.model_validate(
            {
                "name": "opus",
                "turn_limit": 5,
                "context_tokens": 10,
                "input_usd_per_token": 0.5,
                "output_usd_per_token": 1.5,
            }
        )
        assert by_key == by_name

    @pytest.mark.parametrize(
        ("field", "bad", "exception"),
        [
            ("name", None, SEModelEntryInvalidName),
            ("name", "", SEModelEntryInvalidName),
            ("name", "   ", SEModelEntryInvalidName),
            ("name", 5, SEModelEntryInvalidName),
            ("name", True, SEModelEntryInvalidName),
            ("turn_limit", True, SEModelEntryInvalidTurnLimit),
            ("turn_limit", 0, SEModelEntryInvalidTurnLimit),
            ("turn_limit", -3, SEModelEntryInvalidTurnLimit),
            ("turn_limit", 1.5, SEModelEntryInvalidTurnLimit),
            ("turn_limit", "many", SEModelEntryInvalidTurnLimit),
            ("context_tokens", False, SEModelEntryInvalidContextTokens),
            ("context_tokens", 0, SEModelEntryInvalidContextTokens),
            ("context_tokens", -1, SEModelEntryInvalidContextTokens),
            ("context_tokens", "big", SEModelEntryInvalidContextTokens),
            ("input_usd_per_token", True, SEModelEntryInvalidPrice),
            ("input_usd_per_token", -0.1, SEModelEntryInvalidPrice),
            ("input_usd_per_token", "cheap", SEModelEntryInvalidPrice),
            ("output_usd_per_token", False, SEModelEntryInvalidPrice),
            ("output_usd_per_token", -1, SEModelEntryInvalidPrice),
            ("output_usd_per_token", ["1"], SEModelEntryInvalidPrice),
        ],
    )
    def test_rejects_bad_values(self, field: str, bad: JsonValue, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            an_entry(**{field: bad})

    @pytest.mark.parametrize(
        "exception",
        [
            SEModelEntryInvalidContextTokens,
            SEModelEntryInvalidName,
            SEModelEntryInvalidPrice,
            SEModelEntryInvalidTurnLimit,
        ],
    )
    def test_every_exception_is_a_model_entry_exception(self, exception: Type[SEInvalidModelException]) -> None:
        assert issubclass(exception, SEInvalidModelEntryException)
        assert issubclass(SEInvalidModelEntryException, SEInvalidModelException)

    def test_a_price_of_zero_is_accepted(self) -> None:
        assert an_entry(input_usd_per_token=0).input_usd_per_token == 0.0

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValueError, match="extra"):
            an_entry(speed="fast")

    def test_the_model_is_frozen(self) -> None:
        entry = an_entry()
        with pytest.raises(ValidationError):
            entry.name = "sonnet"

    def test_round_trip(self) -> None:
        entry = an_entry(turn_limit=7, input_usd_per_token=0.25)
        assert ModelEntry.model_validate(entry.model_dump()) == entry
        assert ModelEntry.model_validate(entry.model_dump(by_alias=True)) == entry
