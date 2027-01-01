from __future__ import annotations

# Standard library imports
import json
from typing import Dict, List, Type, Union

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.config.app.file import AppConfigFile
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.core.entry.listing.listing import ListEntry
from hscaffold.model.module.spec.contradiction.vocabulary.exception import (
    SEContradictionVocabularyInvalidLimits,
    SEContradictionVocabularyInvalidModals,
    SEContradictionVocabularyInvalidUnits,
    SEInvalidContradictionVocabularyException,
)
from hscaffold.model.module.spec.contradiction.vocabulary.vocabulary import ContradictionVocabulary

VALID: Dict[str, JsonValue] = {
    "units": {"second": ["s", "sec", "second", "seconds"], "minute": ["min", "minutes"]},
    "limits": {"at-most": ["at most", "under"], "at-least": ["at least"]},
    "modals": {"must-not": ["must not", "never"], "must": ["must", "always"]},
}

FIELDS = {
    "units": SEContradictionVocabularyInvalidUnits,
    "limits": SEContradictionVocabularyInvalidLimits,
    "modals": SEContradictionVocabularyInvalidModals,
}

Change = Union[JsonValue, List[Union[ListEntry, JsonValue]]]


def a_vocabulary(**changes: Change) -> ContradictionVocabulary:
    data: Dict[str, Change] = dict(VALID)
    data.update(changes)
    return ContradictionVocabulary.model_validate(data)


class TestContradictionVocabulary:
    @pytest.mark.parametrize("field", ["units", "limits", "modals"])
    def test_defaults(self, field: str) -> None:
        values = {key: value for key, value in VALID.items() if key != field}
        with pytest.raises(ValidationError):
            ContradictionVocabulary.model_validate(values)

    def test_full_valid_construction(self) -> None:
        vocabulary = ContradictionVocabulary(
            units=[ListEntry(key="second", values=["s"])],
            limits=[ListEntry(key="at-most", values=["under"])],
            modals=[ListEntry(key="must", values=["must"])],
        )
        assert vocabulary.units == [ListEntry(key="second", values=["s"])]
        assert vocabulary.limits == [ListEntry(key="at-most", values=["under"])]
        assert vocabulary.modals == [ListEntry(key="must", values=["must"])]

    @pytest.mark.parametrize("field", ["units", "limits", "modals"])
    def test_none_becomes_the_default(self, field: str) -> None:
        """A field with no default refuses ``None``."""
        with pytest.raises(FIELDS[field]):
            a_vocabulary(**{field: None})

    @pytest.mark.parametrize("field", ["units", "limits", "modals"])
    @pytest.mark.parametrize(
        "bad",
        [
            {},
            [],
            "second",
            3,
            {"second": []},
            {"second": "s"},
            {"second": [""]},
            {"second": ["   "]},
            {"second": [3]},
            {"second": ["a\nb"]},
            {"Second": ["s"]},
            {"two--words": ["s"]},
            {"snake_case": ["s"]},
            {"": ["s"]},
            {"-second": ["s"]},
            {"second": ["s"], "minute": ["s"]},
            {"second": ["S"], "minute": ["s"]},
            ["second"],
            [5],
            [{"key": "Second", "values": ["s"]}],
            [{"key": "second", "values": []}],
            [{"key": "second", "values": [""]}],
            [{"key": "second", "values": ["s"]}, {"key": "second", "values": ["sec"]}],
            [{"key": "second", "values": ["s"]}, {"key": "minute", "values": ["S"]}],
        ],
    )
    def test_rejects_bad_values(self, field: str, bad: JsonValue) -> None:
        exception: Type[SEInvalidModelException] = FIELDS[field]
        with pytest.raises(exception):
            a_vocabulary(**{field: bad})

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            a_vocabulary(colour="red")

    @pytest.mark.parametrize("field", ["units", "limits", "modals"])
    def test_a_spelling_listed_under_two_keys_of_one_mapping_is_refused(self, field: str) -> None:
        mapping: Dict[str, JsonValue] = {field: {"first-key": ["same"], "second-key": ["other", "same"]}}
        with pytest.raises(FIELDS[field]):
            a_vocabulary(**mapping)

    def test_a_spelling_may_be_listed_in_two_different_mappings(self) -> None:
        vocabulary = a_vocabulary(units={"second": ["s"]}, limits={"at-most": ["s"]})
        assert vocabulary.units == [ListEntry(key="second", values=["s"])]
        assert vocabulary.limits == [ListEntry(key="at-most", values=["s"])]

    def test_the_spellings_are_stripped_and_lower_cased(self) -> None:
        vocabulary = a_vocabulary(modals={"must-not": ["  Must Not ", "NEVER"]})
        assert vocabulary.modals == [ListEntry(key="must-not", values=["must not", "never"])]

    def test_entries_and_their_mappings_are_accepted(self) -> None:
        entry = ListEntry(key="second", values=["s"])

        units: List[Union[ListEntry, JsonValue]] = [entry, {"key": "minute", "values": [" MIN "]}]

        vocabulary = a_vocabulary(units=units)

        assert vocabulary.units == [entry, ListEntry(key="minute", values=["min"])]
        assert vocabulary.model_dump()["units"] == {"second": ["s"], "minute": ["min"]}

    def test_the_packaged_catalogue_is_read_and_dumped_back_unchanged(self) -> None:
        section = AppConfigFile().section("spec-contradiction")

        vocabulary = ContradictionVocabulary.model_validate(section)
        text = json.dumps(section, separators=(",", ":"), ensure_ascii=False)

        assert isinstance(section, dict)
        units = section["units"]
        assert isinstance(units, dict)
        assert [entry.key for entry in vocabulary.units] == list(units)
        assert vocabulary.model_dump_json() == text
        assert json.dumps(vocabulary.model_dump(), separators=(",", ":"), ensure_ascii=False) == text

    def test_a_non_kebab_key_is_refused(self) -> None:
        with pytest.raises(SEContradictionVocabularyInvalidUnits):
            a_vocabulary(units={"Not Kebab": ["s"]})

    def test_the_model_is_frozen(self) -> None:
        with pytest.raises(ValidationError):
            a_vocabulary().units = [ListEntry(key="second", values=["s"])]

    def test_each_exception_derives_from_the_model_base(self) -> None:
        for exception in FIELDS.values():
            assert issubclass(exception, SEInvalidContradictionVocabularyException)
        assert issubclass(SEInvalidContradictionVocabularyException, SEInvalidModelException)

    def test_round_trip(self) -> None:
        vocabulary = a_vocabulary()
        assert ContradictionVocabulary.model_validate(vocabulary.model_dump(by_alias=True)) == vocabulary
        assert ContradictionVocabulary.model_validate_json(vocabulary.model_dump_json(by_alias=True)) == vocabulary
