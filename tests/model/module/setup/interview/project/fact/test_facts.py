from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.setup.interview.project.fact.exception import (
    SEInvalidProjectFactsException,
    SEProjectFactsInvalidExisting,
    SEProjectFactsInvalidGui,
    SEProjectFactsInvalidLanguages,
    SEProjectFactsInvalidModules,
    SEProjectFactsInvalidOpeningAnswers,
)
from hscaffold.model.module.setup.interview.project.fact.facts import ProjectFacts


class TestProjectFacts:
    def test_defaults(self) -> None:
        facts = ProjectFacts()

        assert facts.gui is False
        assert facts.existing is False
        assert facts.modules == []
        assert facts.languages == []
        assert facts.opening_answers == []

    def test_full_valid_construction(self) -> None:
        facts = ProjectFacts(
            gui=True,
            existing=True,
            modules=["board", "qa"],
            languages=["python", "type-script"],
            opening_answers=["FT-01", "TT-12"],
        )

        assert facts.gui is True
        assert facts.existing is True
        assert facts.modules == ["board", "qa"]
        assert facts.languages == ["python", "type-script"]
        assert facts.opening_answers == ["FT-01", "TT-12"]

    @pytest.mark.parametrize(
        ("field", "default"),
        [("gui", False), ("existing", False), ("modules", []), ("languages", []), ("opening_answers", [])],
    )
    def test_none_becomes_the_default(self, field: str, default: JsonValue) -> None:
        facts = ProjectFacts.model_validate({field: None})

        assert getattr(facts, field) == default

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("gui", "yes", SEProjectFactsInvalidGui),
            ("gui", 1, SEProjectFactsInvalidGui),
            ("existing", "yes", SEProjectFactsInvalidExisting),
            ("existing", 1, SEProjectFactsInvalidExisting),
            ("modules", ["unknown"], SEProjectFactsInvalidModules),
            ("modules", ["board", "board"], SEProjectFactsInvalidModules),
            ("modules", "board", SEProjectFactsInvalidModules),
            ("languages", ["Python"], SEProjectFactsInvalidLanguages),
            ("languages", ["python", "python"], SEProjectFactsInvalidLanguages),
            ("languages", "python", SEProjectFactsInvalidLanguages),
            ("opening_answers", ["TT-1"], SEProjectFactsInvalidOpeningAnswers),
            ("opening_answers", ["TT-12", "TT-12"], SEProjectFactsInvalidOpeningAnswers),
            ("opening_answers", "TT-12", SEProjectFactsInvalidOpeningAnswers),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        data: Dict[str, JsonValue] = {field: value}

        with pytest.raises(exception):
            ProjectFacts.model_validate(data)

    @pytest.mark.parametrize(
        "exception",
        [
            SEProjectFactsInvalidExisting,
            SEProjectFactsInvalidGui,
            SEProjectFactsInvalidLanguages,
            SEProjectFactsInvalidModules,
            SEProjectFactsInvalidOpeningAnswers,
        ],
    )
    def test_every_field_exception_is_an_invalid_model_exception(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidProjectFactsException)
        assert issubclass(SEInvalidProjectFactsException, SEInvalidModelException)

    def test_opening_answers_is_read_from_its_kebab_case_key(self) -> None:
        facts = ProjectFacts.model_validate({"opening-answers": ["FT-01"]})

        assert facts.opening_answers == ["FT-01"]
        assert "opening-answers" in facts.model_dump(by_alias=True)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            ProjectFacts.model_validate({"gui": True, "colour": "red"})

    def test_round_trip(self) -> None:
        facts = ProjectFacts(gui=True, modules=["specs"], languages=["python"], opening_answers=["TT-02"])

        assert ProjectFacts.model_validate(facts.model_dump()) == facts
        assert ProjectFacts.model_validate_json(facts.model_dump_json()) == facts
