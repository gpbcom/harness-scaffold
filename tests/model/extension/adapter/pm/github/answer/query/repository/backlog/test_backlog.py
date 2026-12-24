from __future__ import annotations

# Standard library imports
from typing import Dict

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.extension.adapter.pm.github.answer.answer import GitHubAnswer
from hscaffold.model.extension.adapter.pm.github.answer.query.repository.backlog.backlog import RepositoryIssuesAnswer
from hscaffold.model.extension.adapter.pm.github.answer.query.repository.backlog.exception import (
    SEInvalidRepositoryIssuesAnswerException,
    SERepositoryIssuesAnswerInvalidRepository,
)
from hscaffold.model.extension.adapter.pm.github.node.repository.backlog.backlog import BacklogNode
from tests.model.extension.adapter.pm.github.helpers import a_page, an_issue


class TestRepositoryIssuesAnswer:
    def test_it_answers_the_repository_issues_document(self) -> None:
        assert RepositoryIssuesAnswer.DOCUMENT == "RepositoryIssues"
        assert issubclass(RepositoryIssuesAnswer, GitHubAnswer)

    def test_defaults(self) -> None:
        with pytest.raises(ValidationError):
            RepositoryIssuesAnswer.model_validate({})

    def test_full_valid_construction(self) -> None:
        answer = RepositoryIssuesAnswer.model_validate(
            {"repository": {"issues": a_page([an_issue("issue-1"), an_issue("issue-2")])}}
        )

        assert isinstance(answer.repository, BacklogNode)
        assert [issue.id for issue in answer.repository.issues.nodes] == ["issue-1", "issue-2"]
        assert answer.repository.issues.page_info.has_next_page is False
        assert answer.repository.issues.page_info.end_cursor == "1"
        assert RepositoryIssuesAnswer(repository=answer.repository) == answer

    def test_none_becomes_the_default(self) -> None:
        with pytest.raises(SERepositoryIssuesAnswerInvalidRepository):
            RepositoryIssuesAnswer.model_validate({"repository": None})

    @pytest.mark.parametrize("value", [None, [], [{"issues": a_page([])}], "repository-1", "", 1, True])
    def test_rejects_bad_values(self, value: JsonValue) -> None:
        with pytest.raises(SERepositoryIssuesAnswerInvalidRepository) as raised:
            RepositoryIssuesAnswer.model_validate({"repository": value})

        assert isinstance(raised.value, SEInvalidRepositoryIssuesAnswerException)
        assert isinstance(raised.value, SEInvalidModelException)

    @pytest.mark.parametrize(
        "answer",
        [
            {"repository": {"issues": a_page([])}, "extra": 1},
            {"repository": {"issues": a_page([]), "extra": 1}},
            {"repository": {"issues": a_page([{**an_issue(), "extra": 1}])}},
        ],
    )
    def test_rejects_unknown_keys(self, answer: Dict[str, JsonValue]) -> None:
        with pytest.raises(ValidationError):
            RepositoryIssuesAnswer.model_validate(answer)

    def test_round_trip(self) -> None:
        wire = {"repository": {"issues": a_page([{**an_issue(), "projectItems": None}])}}

        answer = RepositoryIssuesAnswer.model_validate(wire)

        assert answer.model_dump() == wire
        assert RepositoryIssuesAnswer.model_validate(answer.model_dump()) == answer
        assert RepositoryIssuesAnswer.model_validate_json(answer.model_dump_json()) == answer
