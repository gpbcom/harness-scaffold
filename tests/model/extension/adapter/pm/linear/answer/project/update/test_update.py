from __future__ import annotations

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.extension.adapter.pm.linear.answer.project.update.exception import (
    SEInvalidLinearProjectUpdateAnswerException,
    SELinearProjectUpdateAnswerInvalidProjectUpdate,
)
from hscaffold.model.extension.adapter.pm.linear.answer.project.update.update import LinearProjectUpdateAnswer
from hscaffold.model.extension.adapter.pm.linear.payload.project.project import LinearProjectPayload

VALID = {"projectUpdate": {"success": True, "project": {"id": "p1", "name": "P7", "state": "planned"}}}


class TestLinearProjectUpdateAnswer:
    def test_defaults(self) -> None:
        with pytest.raises((SEInvalidLinearProjectUpdateAnswerException, ValidationError)):
            LinearProjectUpdateAnswer.model_validate({})

    def test_full_valid_construction(self) -> None:
        answer = LinearProjectUpdateAnswer.model_validate(VALID)
        assert answer.project_update.success is True
        assert answer.project_update.project is not None
        assert answer.project_update.project.id == "p1"
        assert answer.project_update.project.name == "P7"
        assert answer.project_update.project.state == "planned"
        payload = LinearProjectPayload.model_validate(VALID["projectUpdate"])
        assert LinearProjectUpdateAnswer(project_update=payload) == answer
        assert LinearProjectUpdateAnswer(project_update=answer.project_update) == answer

    def test_none_becomes_the_default(self) -> None:
        with pytest.raises(SELinearProjectUpdateAnswerInvalidProjectUpdate):
            LinearProjectUpdateAnswer.model_validate({"projectUpdate": None})

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("projectUpdate", "", SELinearProjectUpdateAnswerInvalidProjectUpdate),
            ("projectUpdate", "text", SELinearProjectUpdateAnswerInvalidProjectUpdate),
            ("projectUpdate", 3, SELinearProjectUpdateAnswerInvalidProjectUpdate),
            ("projectUpdate", True, SELinearProjectUpdateAnswerInvalidProjectUpdate),
            ("projectUpdate", [], SELinearProjectUpdateAnswerInvalidProjectUpdate),
            ("projectUpdate", None, SELinearProjectUpdateAnswerInvalidProjectUpdate),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: type) -> None:
        with pytest.raises(exception) as raised:
            LinearProjectUpdateAnswer.model_validate({**VALID, field: value})
        assert isinstance(raised.value, SEInvalidLinearProjectUpdateAnswerException)
        assert isinstance(raised.value, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises((SEInvalidLinearProjectUpdateAnswerException, ValidationError)):
            LinearProjectUpdateAnswer.model_validate({**VALID, "colour": "red"})

    def test_round_trip(self) -> None:
        answer = LinearProjectUpdateAnswer.model_validate(VALID)
        assert set(answer.model_dump()) == {"projectUpdate"}
        assert LinearProjectUpdateAnswer.model_validate(answer.model_dump()) == answer
        assert LinearProjectUpdateAnswer.model_validate_json(answer.model_dump_json()) == answer

    def test_the_model_is_frozen(self) -> None:
        answer = LinearProjectUpdateAnswer.model_validate(VALID)
        with pytest.raises(ValidationError):
            answer.project_update = answer.project_update
