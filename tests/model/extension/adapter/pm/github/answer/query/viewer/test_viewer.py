from __future__ import annotations

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.extension.adapter.pm.github.answer.answer import GitHubAnswer
from hscaffold.model.extension.adapter.pm.github.answer.query.viewer.exception import (
    SEInvalidViewerAnswerException,
    SEViewerAnswerInvalidViewer,
)
from hscaffold.model.extension.adapter.pm.github.answer.query.viewer.viewer import ViewerAnswer
from hscaffold.model.extension.adapter.pm.github.node.user.user import UserNode
from tests.model.extension.adapter.pm.github.helpers import a_user

VALID = {"viewer": a_user()}


class TestViewerAnswer:
    def test_it_is_the_answer_to_the_viewer_document(self) -> None:
        assert ViewerAnswer.DOCUMENT == "Viewer"
        assert issubclass(ViewerAnswer, GitHubAnswer)

    def test_defaults(self) -> None:
        with pytest.raises((SEInvalidViewerAnswerException, ValidationError)):
            ViewerAnswer.model_validate({})

    def test_full_valid_construction(self) -> None:
        by_key = ViewerAnswer.model_validate({"viewer": {**a_user(), "login": " octocat "}})
        by_name = ViewerAnswer(viewer=UserNode.model_validate(a_user()))
        assert by_key == by_name
        assert by_key.viewer.id == "user-1"
        assert by_key.viewer.login == "octocat"
        assert by_key.viewer.name == "The Octocat"

    def test_none_becomes_the_default(self) -> None:
        with pytest.raises(SEViewerAnswerInvalidViewer):
            ViewerAnswer.model_validate({"viewer": None})

    @pytest.mark.parametrize("value", [[], "x", 3, True])
    def test_rejects_bad_values(self, value: JsonValue) -> None:
        with pytest.raises(SEViewerAnswerInvalidViewer) as raised:
            ViewerAnswer.model_validate({"viewer": value})
        assert isinstance(raised.value, SEInvalidViewerAnswerException)
        assert isinstance(raised.value, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            ViewerAnswer.model_validate({**VALID, "colour": "red"})
        with pytest.raises(ValidationError):
            ViewerAnswer.model_validate({"viewer": {**a_user(), "colour": "red"}})

    def test_round_trip(self) -> None:
        answer = ViewerAnswer.model_validate(VALID)
        assert answer.model_dump() == VALID
        assert ViewerAnswer.model_validate(answer.model_dump()) == answer
        assert ViewerAnswer.model_validate_json(answer.model_dump_json()) == answer
