from __future__ import annotations

# Standard library imports
from typing import Dict

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.extension.adapter.pm.github.answer.answer import GitHubAnswer
from hscaffold.model.extension.adapter.pm.github.answer.query.issue.exception import (
    SEInvalidIssueAnswerException,
    SEIssueAnswerInvalidNode,
)
from hscaffold.model.extension.adapter.pm.github.answer.query.issue.issue import IssueAnswer
from hscaffold.model.extension.adapter.pm.github.node.issue.issue import IssueNode
from tests.model.extension.adapter.pm.github.helpers import an_issue


class TestIssueAnswer:
    def test_it_answers_the_issue_document(self) -> None:
        assert IssueAnswer.DOCUMENT == "Issue"
        assert issubclass(IssueAnswer, GitHubAnswer)

    def test_defaults(self) -> None:
        assert IssueAnswer.model_validate({}).node is None

    def test_full_valid_construction(self) -> None:
        answer = IssueAnswer.model_validate({"node": an_issue(issue_id="  issue-7  ", placed=True)})

        assert isinstance(answer.node, IssueNode)
        assert answer.node.id == "issue-7"
        assert answer.node.title == "T1.01 First ticket"
        assert answer.node.project_items is not None
        assert [item.id for item in answer.node.project_items.nodes] == ["item-1"]
        assert IssueAnswer(node=answer.node) == answer

    def test_none_becomes_the_default(self) -> None:
        assert IssueAnswer.model_validate({"node": None}).node is None

    def test_a_node_of_another_type_becomes_none(self) -> None:
        assert IssueAnswer.model_validate({"node": {}}).node is None

    @pytest.mark.parametrize("value", [[], [an_issue()], "issue-1", "", 1, True])
    def test_rejects_bad_values(self, value: JsonValue) -> None:
        with pytest.raises(SEIssueAnswerInvalidNode) as raised:
            IssueAnswer.model_validate({"node": value})

        assert isinstance(raised.value, SEInvalidIssueAnswerException)
        assert isinstance(raised.value, SEInvalidModelException)

    @pytest.mark.parametrize(
        "answer",
        [
            {"node": an_issue(), "extra": 1},
            {"node": {**an_issue(), "extra": 1}},
        ],
    )
    def test_rejects_unknown_keys(self, answer: Dict[str, JsonValue]) -> None:
        with pytest.raises(ValidationError):
            IssueAnswer.model_validate(answer)

    @pytest.mark.parametrize("wire", [{"node": an_issue(placed=True)}, {"node": None}])
    def test_round_trip(self, wire: Dict[str, JsonValue]) -> None:
        answer = IssueAnswer.model_validate(wire)

        assert answer.model_dump() == wire
        assert IssueAnswer.model_validate(answer.model_dump()) == answer
        assert IssueAnswer.model_validate_json(answer.model_dump_json()) == answer
