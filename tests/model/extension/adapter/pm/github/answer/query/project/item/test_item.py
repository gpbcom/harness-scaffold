from __future__ import annotations

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.extension.adapter.pm.github.answer.answer import GitHubAnswer
from hscaffold.model.extension.adapter.pm.github.answer.query.project.item.exception import (
    SEInvalidProjectItemsAnswerException,
    SEProjectItemsAnswerInvalidNode,
)
from hscaffold.model.extension.adapter.pm.github.answer.query.project.item.item import ProjectItemsAnswer
from hscaffold.model.extension.adapter.pm.github.node.project.board.board import BoardNode
from tests.model.extension.adapter.pm.github.helpers import a_page, a_project_item, an_issue

VALID = {"node": {"items": a_page([a_project_item()])}}


class TestProjectItemsAnswer:
    def test_it_is_the_answer_to_the_project_items_document(self) -> None:
        assert ProjectItemsAnswer.DOCUMENT == "ProjectItems"
        assert issubclass(ProjectItemsAnswer, GitHubAnswer)

    def test_defaults(self) -> None:
        assert ProjectItemsAnswer().node is None
        assert ProjectItemsAnswer.model_validate({}).node is None

    def test_full_valid_construction(self) -> None:
        by_key = ProjectItemsAnswer.model_validate(VALID)
        by_name = ProjectItemsAnswer(node=BoardNode.model_validate(VALID["node"]))
        assert by_key == by_name
        assert by_key.node is not None
        page = by_key.node.items
        assert page.page_info.has_next_page is False
        assert page.page_info.end_cursor == "1"
        assert [item.id for item in page.nodes] == ["item-1"]
        assert page.nodes[0].field_value_by_name is not None
        assert page.nodes[0].field_value_by_name.name == "Ready"
        assert page.nodes[0].content is not None
        assert page.nodes[0].content.id == "issue-1"
        assert page.nodes[0].content.project_items is None

    def test_none_becomes_the_default(self) -> None:
        assert ProjectItemsAnswer.model_validate({"node": None}).node is None

    def test_an_empty_object_becomes_none(self) -> None:
        assert ProjectItemsAnswer.model_validate({"node": {}}).node is None

    @pytest.mark.parametrize("value", [[], "x", 3, True])
    def test_rejects_bad_values(self, value: JsonValue) -> None:
        with pytest.raises(SEProjectItemsAnswerInvalidNode) as raised:
            ProjectItemsAnswer.model_validate({"node": value})
        assert isinstance(raised.value, SEInvalidProjectItemsAnswerException)
        assert isinstance(raised.value, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            ProjectItemsAnswer.model_validate({**VALID, "colour": "red"})
        with pytest.raises(ValidationError):
            ProjectItemsAnswer.model_validate({"node": {**VALID["node"], "colour": "red"}})
        with pytest.raises(ValidationError):
            ProjectItemsAnswer.model_validate({"node": {"items": a_page([{**a_project_item(), "colour": "red"}])}})

    def test_round_trip(self) -> None:
        item = a_project_item()
        item["content"] = {**an_issue(), "projectItems": None}
        answer = ProjectItemsAnswer.model_validate(VALID)
        assert answer.model_dump() == {"node": {"items": a_page([item])}}
        assert ProjectItemsAnswer.model_validate(answer.model_dump()) == answer
        assert ProjectItemsAnswer.model_validate_json(answer.model_dump_json()) == answer
        empty = ProjectItemsAnswer()
        assert empty.model_dump() == {"node": None}
        assert ProjectItemsAnswer.model_validate(empty.model_dump()) == empty
