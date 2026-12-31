from __future__ import annotations

# Standard library imports
from typing import Dict, List, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.ticket.run.integrator.exception import (
    SEIntegratorAnswerInvalidAssumptions,
    SEIntegratorAnswerInvalidBlockedBy,
    SEIntegratorAnswerInvalidProblem,
    SEInvalidIntegratorAnswerException,
)
from hscaffold.model.module.ticket.run.integrator.integrator import IntegratorAnswer


def valid_data() -> Dict[str, JsonValue]:
    return {
        "blocked-by": ["src/a.py: add the missing method"],
        "assumptions": ["The patch of K02 is kept."],
        "problem": "The patch does not apply.",
    }


class TestIntegratorAnswer:
    def test_defaults(self) -> None:
        answer = IntegratorAnswer.model_validate({})

        assert answer.blocked_by == []
        assert answer.assumptions == []
        assert answer.problem is None

    def test_full_valid_construction(self) -> None:
        answer = IntegratorAnswer.model_validate(
            {
                "blocked-by": [" src/a.py: add the method ", "src/b.py: rename it"],
                "assumptions": [" One assumption. "],
                "problem": " The patch does not apply. ",
            }
        )

        assert answer.blocked_by == ["src/a.py: add the method", "src/b.py: rename it"]
        assert answer.assumptions == ["One assumption."]
        assert answer.problem == "The patch does not apply."

    @pytest.mark.parametrize("problem", ["", "   "])
    def test_a_blank_problem_becomes_none(self, problem: str) -> None:
        assert IntegratorAnswer.model_validate({"problem": problem}).problem is None

    @pytest.mark.parametrize(
        ("key", "field", "default"),
        [("blocked-by", "blocked_by", []), ("assumptions", "assumptions", []), ("problem", "problem", None)],
    )
    def test_none_becomes_the_default(self, key: str, field: str, default: List[str]) -> None:
        data = valid_data()
        data[key] = None

        assert getattr(IntegratorAnswer.model_validate(data), field) == default

    @pytest.mark.parametrize(
        ("key", "value", "exception"),
        [
            ("blocked-by", "src/a.py: add it", SEIntegratorAnswerInvalidBlockedBy),
            ("blocked-by", 5, SEIntegratorAnswerInvalidBlockedBy),
            ("blocked-by", {"src/a.py": "add it"}, SEIntegratorAnswerInvalidBlockedBy),
            ("blocked-by", [5], SEIntegratorAnswerInvalidBlockedBy),
            ("blocked-by", [None], SEIntegratorAnswerInvalidBlockedBy),
            ("blocked-by", [""], SEIntegratorAnswerInvalidBlockedBy),
            ("blocked-by", ["src/a.py: add it", "  "], SEIntegratorAnswerInvalidBlockedBy),
            ("assumptions", "One assumption.", SEIntegratorAnswerInvalidAssumptions),
            ("assumptions", True, SEIntegratorAnswerInvalidAssumptions),
            ("assumptions", [5], SEIntegratorAnswerInvalidAssumptions),
            ("assumptions", [None], SEIntegratorAnswerInvalidAssumptions),
            ("assumptions", [""], SEIntegratorAnswerInvalidAssumptions),
            ("assumptions", ["One assumption.", "  "], SEIntegratorAnswerInvalidAssumptions),
            ("problem", 5, SEIntegratorAnswerInvalidProblem),
            ("problem", False, SEIntegratorAnswerInvalidProblem),
            ("problem", ["It failed."], SEIntegratorAnswerInvalidProblem),
        ],
    )
    def test_rejects_bad_values(self, key: str, value: JsonValue, exception: Type[Exception]) -> None:
        data = valid_data()
        data[key] = value

        with pytest.raises(exception):
            IntegratorAnswer.model_validate(data)

    @pytest.mark.parametrize("key", ["status", "blocked_by", "colour"])
    def test_rejects_unknown_keys(self, key: str) -> None:
        data = valid_data()
        data[key] = "done"

        with pytest.raises(ValidationError):
            IntegratorAnswer.model_validate(data)

    def test_round_trip(self) -> None:
        answer = IntegratorAnswer.model_validate(valid_data())

        assert answer.model_dump(by_alias=True) == valid_data()
        assert IntegratorAnswer.model_validate(answer.model_dump(by_alias=True)) == answer
        assert IntegratorAnswer.model_validate_json(answer.model_dump_json(by_alias=True)) == answer

    @pytest.mark.parametrize(
        "exception",
        [
            SEIntegratorAnswerInvalidAssumptions,
            SEIntegratorAnswerInvalidBlockedBy,
            SEIntegratorAnswerInvalidProblem,
        ],
    )
    def test_every_field_exception_is_an_invalid_model_exception(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidIntegratorAnswerException)
        assert issubclass(SEInvalidIntegratorAnswerException, SEInvalidModelException)

    def test_the_model_is_frozen(self) -> None:
        answer = IntegratorAnswer.model_validate(valid_data())

        with pytest.raises(ValidationError):
            answer.problem = "Another."
