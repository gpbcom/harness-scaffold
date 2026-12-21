from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.model.module.spec.wording.catalog.catalog import WordingCatalog
from hscaffold.model.module.spec.wording.catalog.exception import (
    SEInvalidWordingCatalogException,
    SEWordingCatalogInvalidEmptyBodies,
    SEWordingCatalogInvalidKinds,
    SEWordingCatalogInvalidLength,
    SEWordingCatalogInvalidScenarioHeadings,
    SEWordingCatalogInvalidStatementHeading,
    SEWordingCatalogInvalidWords,
)

WORD_FIELDS = ("requirement-words", "placeholders", "vague-words", "quality-words")
OPTIONAL_WORD_FIELDS = ("placeholders", "vague-words", "quality-words")
FIELD_EXCEPTIONS = {
    "requirement-kinds": SEWordingCatalogInvalidKinds,
    "statement-heading": SEWordingCatalogInvalidStatementHeading,
    "scenario-headings": SEWordingCatalogInvalidScenarioHeadings,
    "empty-bodies": SEWordingCatalogInvalidEmptyBodies,
    "requirement-words": SEWordingCatalogInvalidWords,
    "placeholders": SEWordingCatalogInvalidWords,
    "vague-words": SEWordingCatalogInvalidWords,
    "quality-words": SEWordingCatalogInvalidWords,
    "statement-length-words": SEWordingCatalogInvalidLength,
}


def valid_data() -> Dict[str, JsonValue]:
    return {
        "requirement-kinds": ["req"],
        "statement-heading": "Statement",
        "scenario-headings": ["Acceptance criteria"],
        "empty-bodies": ["None", "None."],
        "requirement-words": ["SHALL", "MUST"],
        "placeholders": ["TBD"],
        "vague-words": ["quickly", "user-friendly", "etc.", "as appropriate"],
        "quality-words": ["fast", "secure", "reliable"],
        "statement-length-words": 60,
    }


class TestWordingCatalog:
    def test_defaults(self) -> None:
        for name in WordingCatalog.model_fields:
            assert WordingCatalog.model_fields[name].is_required(), name

    def test_a_missing_key_is_refused(self) -> None:
        data = valid_data()
        del data["vague-words"]

        with pytest.raises(ValidationError):
            WordingCatalog.model_validate(data)

    def test_full_valid_construction(self) -> None:
        catalog = WordingCatalog(
            requirement_kinds=[" req ", "nfr"],
            statement_heading=" Statement ",
            scenario_headings=[" Acceptance criteria ", "Scenarios"],
            empty_bodies=[" None "],
            requirement_words=[" SHALL ", "MUST"],
            placeholders=[" TBD "],
            vague_words=[" quickly ", "etc."],
            quality_words=[" fast ", "secure"],
            statement_length_words=60,
        )

        assert catalog.requirement_kinds == ["req", "nfr"]
        assert catalog.statement_heading == "Statement"
        assert catalog.scenario_headings == ["Acceptance criteria", "Scenarios"]
        assert catalog.empty_bodies == ["None"]
        assert catalog.requirement_words == ["SHALL", "MUST"]
        assert catalog.placeholders == ["TBD"]
        assert catalog.vague_words == ["quickly", "etc."]
        assert catalog.quality_words == ["fast", "secure"]
        assert catalog.statement_length_words == 60

    @pytest.mark.parametrize("field", sorted(FIELD_EXCEPTIONS))
    def test_none_becomes_the_default(self, field: str) -> None:
        data = valid_data()
        data[field] = None

        with pytest.raises(FIELD_EXCEPTIONS[field]):
            WordingCatalog.model_validate(data)

    @pytest.mark.parametrize("field", WORD_FIELDS)
    @pytest.mark.parametrize(
        "value",
        ["quickly", [""], ["  "], ["a\nb"], ["Quickly", "quickly"], ["a", "a"], [1], ["a", 2]],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue) -> None:
        data = valid_data()
        data[field] = value

        with pytest.raises(SEWordingCatalogInvalidWords):
            WordingCatalog.model_validate(data)

    def test_rejects_an_empty_requirement_words_list(self) -> None:
        data = valid_data()
        data["requirement-words"] = []

        with pytest.raises(SEWordingCatalogInvalidWords):
            WordingCatalog.model_validate(data)

    @pytest.mark.parametrize("field", OPTIONAL_WORD_FIELDS)
    def test_the_other_word_lists_may_be_empty(self, field: str) -> None:
        data = valid_data()
        data[field] = []

        assert WordingCatalog.model_validate(data).model_dump()[field] == []

    def test_the_empty_bodies_may_be_empty(self) -> None:
        data = valid_data()
        data["empty-bodies"] = []

        assert WordingCatalog.model_validate(data).empty_bodies == []

    @pytest.mark.parametrize(
        "value",
        [[], "req", [""], ["  "], ["req", "req"], [1], ["Req"], ["REQ"], ["req1"], ["r-q"], ["r q"], ["req\nnfr"]],
    )
    def test_rejects_bad_kinds(self, value: JsonValue) -> None:
        data = valid_data()
        data["requirement-kinds"] = value

        with pytest.raises(SEWordingCatalogInvalidKinds):
            WordingCatalog.model_validate(data)

    @pytest.mark.parametrize("value", ["", "  ", "a\nb", 1, True, ["Statement"]])
    def test_rejects_bad_statement_headings(self, value: JsonValue) -> None:
        data = valid_data()
        data["statement-heading"] = value

        with pytest.raises(SEWordingCatalogInvalidStatementHeading):
            WordingCatalog.model_validate(data)

    @pytest.mark.parametrize("value", [[], "Scenarios", [""], ["  "], ["a\nb"], ["a", "a"], [1]])
    def test_rejects_bad_scenario_headings(self, value: JsonValue) -> None:
        data = valid_data()
        data["scenario-headings"] = value

        with pytest.raises(SEWordingCatalogInvalidScenarioHeadings):
            WordingCatalog.model_validate(data)

    @pytest.mark.parametrize("value", ["None", [""], ["  "], ["a\nb"], ["None", "None"], [1]])
    def test_rejects_bad_empty_bodies(self, value: JsonValue) -> None:
        data = valid_data()
        data["empty-bodies"] = value

        with pytest.raises(SEWordingCatalogInvalidEmptyBodies):
            WordingCatalog.model_validate(data)

    @pytest.mark.parametrize("value", [0, -1, True, False, "sixty", "60", 1.5, [60]])
    def test_rejects_bad_lengths(self, value: JsonValue) -> None:
        data = valid_data()
        data["statement-length-words"] = value

        with pytest.raises(SEWordingCatalogInvalidLength):
            WordingCatalog.model_validate(data)

    def test_the_smallest_length_is_accepted(self) -> None:
        data = valid_data()
        data["statement-length-words"] = WordingCatalog.STATEMENT_LENGTH_WORDS_MIN

        assert WordingCatalog.model_validate(data).statement_length_words == 1

    def test_rejects_unknown_keys(self) -> None:
        data = valid_data()
        data["colour"] = "red"

        with pytest.raises(ValidationError):
            WordingCatalog.model_validate(data)

    def test_round_trip(self) -> None:
        catalog = WordingCatalog.model_validate(valid_data())

        assert WordingCatalog.model_validate(catalog.model_dump()) == catalog
        assert WordingCatalog.model_validate_json(catalog.model_dump_json()) == catalog

    def test_the_dump_writes_kebab_case_keys(self) -> None:
        dumped = WordingCatalog.model_validate(valid_data()).model_dump()

        assert sorted(dumped) == sorted(valid_data())

    def test_both_the_kebab_and_the_snake_case_keys_are_accepted(self) -> None:
        kebab = WordingCatalog.model_validate(valid_data())
        data = {key.replace("-", "_"): value for key, value in valid_data().items()}

        assert WordingCatalog.model_validate(data) == kebab

    def test_the_model_is_frozen(self) -> None:
        catalog = WordingCatalog.model_validate(valid_data())

        with pytest.raises(ValidationError):
            catalog.statement_heading = "Other"

    @pytest.mark.parametrize("exception", sorted(set(FIELD_EXCEPTIONS.values()), key=str))
    def test_every_field_exception_is_an_invalid_wording_catalog_exception(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidWordingCatalogException)
