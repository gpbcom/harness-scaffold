from __future__ import annotations

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.extension.adapter.pm.linear.answer.project.create.create import LinearProjectCreateAnswer
from hscaffold.model.extension.adapter.pm.linear.answer.project.create.exception import (
    SEInvalidLinearProjectCreateAnswerException,
    SELinearProjectCreateAnswerInvalidProjectCreate,
)
from hscaffold.model.extension.adapter.pm.linear.payload.project.project import LinearProjectPayload

VALID = {"projectCreate": {"success": True, "project": {"id": "p1", "name": "P7", "state": "planned"}}}


class TestLinearProjectCreateAnswer:
    def test_defaults(self) -> None:
        with pytest.raises((SEInvalidLinearProjectCreateAnswerException, ValidationError)):
            LinearProjectCreateAnswer.model_validate({})

    def test_full_valid_construction(self) -> None:
        answer = LinearProjectCreateAnswer.model_validate(VALID)
        assert answer.project_create.success is True
        assert answer.project_create.project is not None
        assert answer.project_create.project.id == "p1"
        assert answer.project_create.project.name == "P7"
        assert answer.project_create.project.state == "planned"
        payload = LinearProjectPayload.model_validate(VALID["projectCreate"])
        assert LinearProjectCreateAnswer(project_create=payload) == answer
        assert LinearProjectCreateAnswer(project_create=answer.project_create) == answer

    def test_none_becomes_the_default(self) -> None:
        with pytest.raises(SELinearProjectCreateAnswerInvalidProjectCreate):
            LinearProjectCreateAnswer.model_validate({"projectCreate": None})

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("projectCreate", "", SELinearProjectCreateAnswerInvalidProjectCreate),
            ("projectCreate", "text", SELinearProjectCreateAnswerInvalidProjectCreate),
            ("projectCreate", 3, SELinearProjectCreateAnswerInvalidProjectCreate),
            ("projectCreate", True, SELinearProjectCreateAnswerInvalidProjectCreate),
            ("projectCreate", [], SELinearProjectCreateAnswerInvalidProjectCreate),
            ("projectCreate", None, SELinearProjectCreateAnswerInvalidProjectCreate),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: type) -> None:
        with pytest.raises(exception) as raised:
            LinearProjectCreateAnswer.model_validate({**VALID, field: value})
        assert isinstance(raised.value, SEInvalidLinearProjectCreateAnswerException)
        assert isinstance(raised.value, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises((SEInvalidLinearProjectCreateAnswerException, ValidationError)):
            LinearProjectCreateAnswer.model_validate({**VALID, "colour": "red"})

    def test_round_trip(self) -> None:
        answer = LinearProjectCreateAnswer.model_validate(VALID)
        assert set(answer.model_dump()) == {"projectCreate"}
        assert LinearProjectCreateAnswer.model_validate(answer.model_dump()) == answer
        assert LinearProjectCreateAnswer.model_validate_json(answer.model_dump_json()) == answer

    def test_the_model_is_frozen(self) -> None:
        answer = LinearProjectCreateAnswer.model_validate(VALID)
        with pytest.raises(ValidationError):
            answer.project_create = answer.project_create
