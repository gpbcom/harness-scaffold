from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.qa.scenario.ambiguity.ambiguity import ScenarioAmbiguity
from hscaffold.model.module.qa.scenario.ambiguity.exception import (
    SEInvalidScenarioAmbiguityException,
    SEScenarioAmbiguityInvalidOptions,
    SEScenarioAmbiguityInvalidQuestion,
    SEScenarioAmbiguityInvalidSpecRefs,
)


def an_ambiguity_data() -> Dict[str, JsonValue]:
    return {
        "question": "Is a closed order refused for every user?",
        "spec-refs": ["UC-A1-04"],
        "options": ["Refused for every user", "Refused but for a manager"],
    }


def an_ambiguity(**changes: JsonValue) -> ScenarioAmbiguity:
    data = an_ambiguity_data()
    data.update(changes)
    return ScenarioAmbiguity.model_validate(data)


class TestScenarioAmbiguity:
    def test_defaults(self) -> None:
        with pytest.raises(ValidationError):
            ScenarioAmbiguity.model_validate({})

    @pytest.mark.parametrize("key", ["question", "spec-refs", "options"])
    def test_a_missing_key_is_located_at_its_kebab_case_key(self, key: str) -> None:
        data = an_ambiguity_data()
        del data[key]
        with pytest.raises(ValidationError) as caught:
            ScenarioAmbiguity.model_validate(data)
        assert caught.value.errors()[0]["loc"] == (key,)

    def test_full_valid_construction(self) -> None:
        ambiguity = ScenarioAmbiguity(
            question="Is a closed order refused?",
            spec_refs=["UC-A1-04", "BR-F8-03"],
            options=["Yes", "No"],
        )
        assert ambiguity.question == "Is a closed order refused?"
        assert ambiguity.spec_refs == ["UC-A1-04", "BR-F8-03"]
        assert ambiguity.options == ["Yes", "No"]

    def test_keys_are_read_in_kebab_case_and_by_field_name(self) -> None:
        by_key = an_ambiguity()
        by_name = ScenarioAmbiguity.model_validate(
            {"question": by_key.question, "spec_refs": by_key.spec_refs, "options": by_key.options}
        )
        assert by_key == by_name

    @pytest.mark.parametrize(
        ("field", "exception"),
        [
            ("question", SEScenarioAmbiguityInvalidQuestion),
            ("spec-refs", SEScenarioAmbiguityInvalidSpecRefs),
            ("options", SEScenarioAmbiguityInvalidOptions),
        ],
    )
    def test_none_becomes_the_default(self, field: str, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            an_ambiguity(**{field: None})

    @pytest.mark.parametrize(
        ("field", "bad", "exception"),
        [
            ("question", "", SEScenarioAmbiguityInvalidQuestion),
            ("question", "   ", SEScenarioAmbiguityInvalidQuestion),
            ("question", 3, SEScenarioAmbiguityInvalidQuestion),
            ("spec-refs", [], SEScenarioAmbiguityInvalidSpecRefs),
            ("spec-refs", "UC-A1-04", SEScenarioAmbiguityInvalidSpecRefs),
            ("spec-refs", ["not an id"], SEScenarioAmbiguityInvalidSpecRefs),
            ("spec-refs", [3], SEScenarioAmbiguityInvalidSpecRefs),
            ("options", [], SEScenarioAmbiguityInvalidOptions),
            ("options", "Yes", SEScenarioAmbiguityInvalidOptions),
            ("options", [""], SEScenarioAmbiguityInvalidOptions),
            ("options", [3], SEScenarioAmbiguityInvalidOptions),
        ],
    )
    def test_rejects_bad_values(self, field: str, bad: JsonValue, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            an_ambiguity(**{field: bad})

    def test_the_message_of_an_exception_names_the_kebab_case_key(self) -> None:
        with pytest.raises(SEScenarioAmbiguityInvalidSpecRefs, match="spec-refs"):
            an_ambiguity(**{"spec-refs": []})

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            an_ambiguity(colour="red")

    def test_the_model_is_frozen(self) -> None:
        with pytest.raises(ValidationError):
            an_ambiguity().question = "Another?"

    @pytest.mark.parametrize(
        "exception",
        [
            SEScenarioAmbiguityInvalidOptions,
            SEScenarioAmbiguityInvalidQuestion,
            SEScenarioAmbiguityInvalidSpecRefs,
        ],
    )
    def test_each_exception_derives_from_the_model_base(self, exception: type) -> None:
        assert issubclass(exception, SEInvalidScenarioAmbiguityException)
        assert issubclass(SEInvalidScenarioAmbiguityException, SEInvalidModelException)

    def test_round_trip(self) -> None:
        ambiguity = an_ambiguity()
        dumped = ambiguity.model_dump(by_alias=True)
        assert "spec-refs" in dumped
        assert ScenarioAmbiguity.model_validate(dumped) == ambiguity
        assert ScenarioAmbiguity.model_validate_json(ambiguity.model_dump_json(by_alias=True)) == ambiguity
