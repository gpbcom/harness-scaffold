from __future__ import annotations

# Standard library imports
from typing import Dict

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.extension.adapter.pm.github.answer.answer import GitHubAnswer
from hscaffold.model.extension.adapter.pm.github.answer.query.repository.exception import (
    SEInvalidRepositoryAnswerException,
    SERepositoryAnswerInvalidRepository,
)
from hscaffold.model.extension.adapter.pm.github.answer.query.repository.repository import RepositoryAnswer
from hscaffold.model.extension.adapter.pm.github.node.repository.repository import RepositoryNode
from tests.model.extension.adapter.pm.github.helpers import a_label, a_page, a_reference


class TestRepositoryAnswer:
    def test_it_answers_the_repository_document(self) -> None:
        assert RepositoryAnswer.DOCUMENT == "Repository"
        assert issubclass(RepositoryAnswer, GitHubAnswer)

    def test_defaults(self) -> None:
        with pytest.raises(ValidationError):
            RepositoryAnswer.model_validate({})

    def test_full_valid_construction(self) -> None:
        answer = RepositoryAnswer.model_validate(
            {"repository": {"id": "  repository-1  ", "owner": a_reference("owner-1"), "labels": a_page([a_label()])}}
        )

        assert isinstance(answer.repository, RepositoryNode)
        assert answer.repository.id == "repository-1"
        assert answer.repository.owner.id == "owner-1"
        assert [label.name for label in answer.repository.labels.nodes] == ["bug"]
        assert answer.repository.labels.page_info.end_cursor == "1"
        assert RepositoryAnswer(repository=answer.repository) == answer

    def test_none_becomes_the_default(self) -> None:
        with pytest.raises(SERepositoryAnswerInvalidRepository):
            RepositoryAnswer.model_validate({"repository": None})

    @pytest.mark.parametrize("value", [None, [], [{"id": "repository-1"}], "repository-1", "", 1, True])
    def test_rejects_bad_values(self, value: JsonValue) -> None:
        with pytest.raises(SERepositoryAnswerInvalidRepository) as raised:
            RepositoryAnswer.model_validate({"repository": value})

        assert isinstance(raised.value, SEInvalidRepositoryAnswerException)
        assert isinstance(raised.value, SEInvalidModelException)

    @pytest.mark.parametrize(
        "answer",
        [
            {"repository": {"id": "r", "owner": a_reference(), "labels": a_page([])}, "extra": 1},
            {"repository": {"id": "r", "owner": a_reference(), "labels": a_page([]), "extra": 1}},
            {"repository": {"id": "r", "owner": {**a_reference(), "extra": 1}, "labels": a_page([])}},
            {"repository": {"id": "r", "owner": a_reference(), "labels": a_page([{**a_label(), "extra": 1}])}},
        ],
    )
    def test_rejects_unknown_keys(self, answer: Dict[str, JsonValue]) -> None:
        with pytest.raises(ValidationError):
            RepositoryAnswer.model_validate(answer)

    def test_round_trip(self) -> None:
        wire = {"repository": {"id": "repository-1", "owner": a_reference("owner-1"), "labels": a_page([a_label()])}}

        answer = RepositoryAnswer.model_validate(wire)

        assert answer.model_dump() == wire
        assert RepositoryAnswer.model_validate(answer.model_dump()) == answer
        assert RepositoryAnswer.model_validate_json(answer.model_dump_json()) == answer
