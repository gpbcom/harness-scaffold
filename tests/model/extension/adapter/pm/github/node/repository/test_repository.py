from __future__ import annotations

from typing import Dict

import pytest
from pydantic import JsonValue, ValidationError

from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.extension.adapter.pm.github.node.repository.exception import (
    SEInvalidRepositoryNodeException,
    SERepositoryNodeInvalidId,
    SERepositoryNodeInvalidLabels,
    SERepositoryNodeInvalidOwner,
)
from hscaffold.model.extension.adapter.pm.github.node.repository.repository import RepositoryNode
from tests.model.extension.adapter.pm.github.helpers import a_label, a_page, a_reference


def valid() -> Dict[str, JsonValue]:
    return {"id": "repository-1", "owner": a_reference("owner-1"), "labels": a_page([a_label()])}


class TestRepositoryNode:
    def test_defaults(self) -> None:
        for missing in ("id", "owner", "labels"):
            data = {key: value for key, value in valid().items() if key != missing}
            with pytest.raises(ValidationError):
                RepositoryNode.model_validate(data)

    def test_full_valid_construction(self) -> None:
        by_key = RepositoryNode.model_validate({**valid(), "id": " repository-1 "})
        by_name = RepositoryNode(id="repository-1", owner=by_key.owner, labels=by_key.labels)
        assert by_key == by_name
        assert by_key.id == "repository-1"
        assert by_key.owner.id == "owner-1"
        assert by_key.labels.page_info.has_next_page is False
        assert [label.name for label in by_key.labels.nodes] == ["bug"]

    @pytest.mark.parametrize(
        ("field", "exception"),
        [
            ("id", SERepositoryNodeInvalidId),
            ("owner", SERepositoryNodeInvalidOwner),
            ("labels", SERepositoryNodeInvalidLabels),
        ],
    )
    def test_none_becomes_the_default(self, field: str, exception: type) -> None:
        with pytest.raises(exception):
            RepositoryNode.model_validate({**valid(), field: None})

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("id", "", SERepositoryNodeInvalidId),
            ("id", "   ", SERepositoryNodeInvalidId),
            ("id", 3, SERepositoryNodeInvalidId),
            ("id", True, SERepositoryNodeInvalidId),
            ("id", [], SERepositoryNodeInvalidId),
            ("id", None, SERepositoryNodeInvalidId),
            ("owner", None, SERepositoryNodeInvalidOwner),
            ("owner", "x", SERepositoryNodeInvalidOwner),
            ("owner", 3, SERepositoryNodeInvalidOwner),
            ("owner", True, SERepositoryNodeInvalidOwner),
            ("owner", [], SERepositoryNodeInvalidOwner),
            ("labels", None, SERepositoryNodeInvalidLabels),
            ("labels", "x", SERepositoryNodeInvalidLabels),
            ("labels", 3, SERepositoryNodeInvalidLabels),
            ("labels", True, SERepositoryNodeInvalidLabels),
            ("labels", [], SERepositoryNodeInvalidLabels),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: type) -> None:
        with pytest.raises(exception) as raised:
            RepositoryNode.model_validate({**valid(), field: value})
        assert isinstance(raised.value, SEInvalidRepositoryNodeException)
        assert isinstance(raised.value, SEInvalidModelException)

    @pytest.mark.parametrize(
        ("field", "value"),
        [
            ("colour", "red"),
            ("owner", {**a_reference(), "colour": "red"}),
            ("labels", {**a_page([a_label()]), "colour": "red"}),
            ("labels", a_page([{**a_label(), "colour": "red"}])),
        ],
    )
    def test_rejects_unknown_keys(self, field: str, value: JsonValue) -> None:
        with pytest.raises(ValidationError):
            RepositoryNode.model_validate({**valid(), field: value})

    def test_round_trip(self) -> None:
        model = RepositoryNode.model_validate(valid())
        assert model.model_dump() == valid()
        assert RepositoryNode.model_validate(model.model_dump()) == model
        assert RepositoryNode.model_validate_json(model.model_dump_json()) == model
