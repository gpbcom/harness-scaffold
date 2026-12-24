from __future__ import annotations

# Third-party imports
import pytest
from pydantic import ValidationError

# First-party imports
from hscaffold.model.extension.adapter.pm.github.answer.answer import GitHubAnswer
from hscaffold.model.extension.adapter.pm.github.model import GitHubGraphqlModel


class TestGitHubAnswer:
    def test_it_names_no_document(self) -> None:
        assert GitHubAnswer.DOCUMENT == ""

    def test_it_is_a_github_graphql_model(self) -> None:
        assert issubclass(GitHubAnswer, GitHubGraphqlModel)

    def test_an_empty_answer_builds_with_no_field(self) -> None:
        assert GitHubAnswer.model_validate({}).model_dump() == {}

    def test_an_unknown_key_is_refused(self) -> None:
        with pytest.raises(ValidationError):
            GitHubAnswer.model_validate({"x": 1})
