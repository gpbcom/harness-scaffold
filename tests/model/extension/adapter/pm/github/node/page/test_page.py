from __future__ import annotations

from typing import Type

import pytest
from pydantic import JsonValue, ValidationError

from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.extension.adapter.pm.github.node.label.label import LabelNode
from hscaffold.model.extension.adapter.pm.github.node.page.exception import (
    SEInvalidNodePageException,
    SENodePageInvalidNodes,
    SENodePageInvalidPageInfo,
)
from hscaffold.model.extension.adapter.pm.github.node.page.info.exception import SEPageInfoInvalidHasNextPage
from hscaffold.model.extension.adapter.pm.github.node.page.info.info import PageInfo
from hscaffold.model.extension.adapter.pm.github.node.page.page import NodePage
from hscaffold.model.extension.adapter.pm.github.node.reference.reference import ReferenceNode
from tests.model.extension.adapter.pm.github.helpers import a_label, a_page, a_page_info, a_reference


class TestNodePage:
    def test_defaults(self) -> None:
        assert NodePage[ReferenceNode].model_validate({"pageInfo": a_page_info()}).nodes == []
        with pytest.raises(ValidationError):
            NodePage[ReferenceNode].model_validate({"nodes": []})

    def test_full_valid_construction(self) -> None:
        page = NodePage[ReferenceNode].model_validate(a_page([a_reference()]))
        assert page.page_info == PageInfo(has_next_page=False, end_cursor="1")
        assert page.nodes == [ReferenceNode(id="node-1")]
        assert NodePage[ReferenceNode](page_info=page.page_info, nodes=page.nodes) == page

    def test_a_page_of_labels_builds_label_nodes(self) -> None:
        page = NodePage[LabelNode].model_validate(a_page([a_label()]))
        assert isinstance(page.nodes[0], LabelNode)
        assert page.nodes[0].name == "bug"

    def test_none_becomes_the_default(self) -> None:
        assert NodePage[ReferenceNode].model_validate({**a_page([]), "nodes": None}).nodes == []
        with pytest.raises(SENodePageInvalidPageInfo):
            NodePage[ReferenceNode].model_validate({**a_page([]), "pageInfo": None})

    def test_a_bad_page_info_is_refused_by_the_page_info_itself(self) -> None:
        with pytest.raises(SEPageInfoInvalidHasNextPage):
            NodePage[ReferenceNode].model_validate({**a_page([]), "pageInfo": {"hasNextPage": 1}})

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("pageInfo", 1, SENodePageInvalidPageInfo),
            ("pageInfo", True, SENodePageInvalidPageInfo),
            ("pageInfo", "next", SENodePageInvalidPageInfo),
            ("pageInfo", [], SENodePageInvalidPageInfo),
            ("nodes", 1, SENodePageInvalidNodes),
            ("nodes", True, SENodePageInvalidNodes),
            ("nodes", "node-1", SENodePageInvalidNodes),
            ("nodes", {}, SENodePageInvalidNodes),
            ("nodes", ["node-1"], SENodePageInvalidNodes),
            ("nodes", [None], SENodePageInvalidNodes),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        with pytest.raises(exception) as raised:
            NodePage[ReferenceNode].model_validate({**a_page([]), field: value})
        assert isinstance(raised.value, SEInvalidNodePageException)
        assert isinstance(raised.value, SEInvalidModelException)

    @pytest.mark.parametrize(
        "data",
        [
            {**a_page([]), "totalCount": 1},
            {**a_page([]), "pageInfo": {**a_page_info(), "startCursor": "0"}},
            a_page([{"id": "node-1", "title": "M1"}]),
        ],
    )
    def test_rejects_unknown_keys(self, data: JsonValue) -> None:
        with pytest.raises(ValidationError):
            NodePage[ReferenceNode].model_validate(data)

    def test_round_trip(self) -> None:
        wire = a_page([a_reference()])
        page = NodePage[ReferenceNode].model_validate(wire)
        assert page.model_dump() == wire
        assert NodePage[ReferenceNode].model_validate(page.model_dump()) == page
        assert NodePage[ReferenceNode].model_validate_json(page.model_dump_json()) == page
