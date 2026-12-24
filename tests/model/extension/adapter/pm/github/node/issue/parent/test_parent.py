from __future__ import annotations

import pytest
from pydantic import JsonValue, ValidationError

from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.extension.adapter.pm.github.node.issue.parent.exception import (
    SEInvalidParentNodeException,
    SEParentNodeInvalidId,
    SEParentNodeInvalidTitle,
)
from hscaffold.model.extension.adapter.pm.github.node.issue.parent.parent import ParentNode

VALID = {"id": "issue-0", "title": "E1.1 Epic"}


class TestParentNode:
    def test_defaults(self) -> None:
        for missing in VALID:
            data = {key: value for key, value in VALID.items() if key != missing}
            with pytest.raises(ValidationError):
                ParentNode.model_validate(data)

    def test_full_valid_construction(self) -> None:
        parent = ParentNode.model_validate({"id": " issue-0 ", "title": " E1.1 Epic "})
        assert parent.id == "issue-0"
        assert parent.title == "E1.1 Epic"
        assert parent == ParentNode(id="issue-0", title="E1.1 Epic")

    @pytest.mark.parametrize(
        ("field", "exception"),
        [("id", SEParentNodeInvalidId), ("title", SEParentNodeInvalidTitle)],
    )
    def test_none_becomes_the_default(self, field: str, exception: type) -> None:
        with pytest.raises(exception):
            ParentNode.model_validate({**VALID, field: None})

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("id", "", SEParentNodeInvalidId),
            ("id", "   ", SEParentNodeInvalidId),
            ("id", 3, SEParentNodeInvalidId),
            ("title", "", SEParentNodeInvalidTitle),
            ("title", "   ", SEParentNodeInvalidTitle),
            ("title", 3, SEParentNodeInvalidTitle),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: type) -> None:
        with pytest.raises(exception) as raised:
            ParentNode.model_validate({**VALID, field: value})
        assert isinstance(raised.value, SEInvalidParentNodeException)
        assert isinstance(raised.value, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            ParentNode.model_validate({**VALID, "number": 1})

    def test_round_trip(self) -> None:
        parent = ParentNode.model_validate(VALID)
        assert parent.model_dump() == VALID
        assert ParentNode.model_validate(parent.model_dump()) == parent
        assert ParentNode.model_validate_json(parent.model_dump_json()) == parent
