from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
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


def a_vocabulary(**changes: JsonValue) -> ContradictionVocabulary:
    data: Dict[str, JsonValue] = dict(VALID)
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
            units={"second": ["s"]},
            limits={"at-most": ["under"]},
            modals={"must": ["must"]},
        )
        assert vocabulary.units == {"second": ["s"]}
        assert vocabulary.limits == {"at-most": ["under"]}
        assert vocabulary.modals == {"must": ["must"]}

    @pytest.mark.parametrize("field", ["units", "limits", "modals"])
    def test_none_is_refused_as_there_is_no_default(self, field: str) -> None:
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
        assert vocabulary.units == {"second": ["s"]}
        assert vocabulary.limits == {"at-most": ["s"]}

    def test_the_spellings_are_stripped_and_lower_cased(self) -> None:
        vocabulary = a_vocabulary(modals={"must-not": ["  Must Not ", "NEVER"]})
        assert vocabulary.modals == {"must-not": ["must not", "never"]}

    def test_a_non_kebab_key_is_refused(self) -> None:
        with pytest.raises(SEContradictionVocabularyInvalidUnits):
            a_vocabulary(units={"Not Kebab": ["s"]})

    def test_the_model_is_frozen(self) -> None:
        with pytest.raises(ValidationError):
            a_vocabulary().units = {"second": ["s"]}

    def test_each_exception_derives_from_the_model_base(self) -> None:
        for exception in FIELDS.values():
            assert issubclass(exception, SEInvalidContradictionVocabularyException)
        assert issubclass(SEInvalidContradictionVocabularyException, SEInvalidModelException)

    def test_round_trip(self) -> None:
        vocabulary = a_vocabulary()
        assert ContradictionVocabulary.model_validate(vocabulary.model_dump(by_alias=True)) == vocabulary
        assert ContradictionVocabulary.model_validate_json(vocabulary.model_dump_json(by_alias=True)) == vocabulary
