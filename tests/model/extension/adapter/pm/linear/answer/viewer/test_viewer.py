from __future__ import annotations

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.extension.adapter.pm.linear.answer.viewer.exception import (
    SEInvalidLinearViewerAnswerException,
    SELinearViewerAnswerInvalidViewer,
)
from hscaffold.model.extension.adapter.pm.linear.answer.viewer.viewer import LinearViewerAnswer

VALID = {"viewer": {"id": "u1", "name": "Ada Lovelace", "displayName": "ada", "email": "ada@example.com"}}


class TestLinearViewerAnswer:
    def test_defaults(self) -> None:
        with pytest.raises((SEInvalidLinearViewerAnswerException, ValidationError)):
            LinearViewerAnswer.model_validate({})

    def test_full_valid_construction(self) -> None:
        answer = LinearViewerAnswer.model_validate(VALID)
        assert answer.viewer.id == "u1"
        assert answer.viewer.name == "Ada Lovelace"
        assert answer.viewer.display_name == "ada"
        assert answer.viewer.email == "ada@example.com"
        by_name = LinearViewerAnswer.model_validate(
            {"viewer": {"id": "u1", "name": "Ada Lovelace", "display_name": "ada", "email": "ada@example.com"}}
        )
        assert by_name == answer
        assert LinearViewerAnswer(viewer=answer.viewer) == answer

    def test_none_becomes_the_default(self) -> None:
        with pytest.raises(SELinearViewerAnswerInvalidViewer):
            LinearViewerAnswer.model_validate({"viewer": None})

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("viewer", None, SELinearViewerAnswerInvalidViewer),
            ("viewer", 3, SELinearViewerAnswerInvalidViewer),
            ("viewer", True, SELinearViewerAnswerInvalidViewer),
            ("viewer", "ada", SELinearViewerAnswerInvalidViewer),
            ("viewer", ["ada"], SELinearViewerAnswerInvalidViewer),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: type) -> None:
        with pytest.raises(exception) as raised:
            LinearViewerAnswer.model_validate({**VALID, field: value})
        assert isinstance(raised.value, SEInvalidLinearViewerAnswerException)
        assert isinstance(raised.value, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises((SEInvalidLinearViewerAnswerException, ValidationError)):
            LinearViewerAnswer.model_validate({**VALID, "colour": "red"})

    def test_round_trip(self) -> None:
        answer = LinearViewerAnswer.model_validate(VALID)
        dumped = answer.model_dump()
        assert set(dumped) == {"viewer"}
        assert LinearViewerAnswer.model_validate(dumped) == answer
        assert LinearViewerAnswer.model_validate_json(answer.model_dump_json()) == answer

    def test_the_model_is_frozen(self) -> None:
        answer = LinearViewerAnswer.model_validate(VALID)
        with pytest.raises(ValidationError):
            answer.viewer = answer.viewer

    def test_the_nested_keys_are_dumped_in_camel_case(self) -> None:
        assert LinearViewerAnswer.model_validate(VALID).model_dump() == VALID
