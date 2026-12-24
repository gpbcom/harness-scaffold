from __future__ import annotations

from typing import Type

import pytest
from pydantic import JsonValue, ValidationError

from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.extension.adapter.pm.github.node.connection.connection import NodeConnection
from hscaffold.model.extension.adapter.pm.github.node.connection.exception import (
    SEInvalidNodeConnectionException,
    SENodeConnectionInvalidNodes,
)
from hscaffold.model.extension.adapter.pm.github.node.reference.exception import SEReferenceNodeInvalidId
from hscaffold.model.extension.adapter.pm.github.node.reference.reference import ReferenceNode
from hscaffold.model.extension.adapter.pm.github.node.user.user import UserNode
from tests.model.extension.adapter.pm.github.helpers import a_reference, a_user


class TestNodeConnection:
    def test_defaults(self) -> None:
        assert NodeConnection[ReferenceNode].model_validate({}).nodes == []

    def test_full_valid_construction(self) -> None:
        connection = NodeConnection[ReferenceNode].model_validate(
            {"nodes": [a_reference(" node-1 "), a_reference("node-2")]}
        )
        assert connection.nodes == [ReferenceNode(id="node-1"), ReferenceNode(id="node-2")]
        assert NodeConnection[ReferenceNode](nodes=connection.nodes) == connection

    def test_a_connection_of_users_builds_user_nodes(self) -> None:
        connection = NodeConnection[UserNode].model_validate({"nodes": [a_user()]})
        assert isinstance(connection.nodes[0], UserNode)
        assert connection.nodes[0].login == "octocat"

    def test_none_becomes_the_default(self) -> None:
        assert NodeConnection[ReferenceNode].model_validate({"nodes": None}).nodes == []

    def test_a_bad_entry_is_refused_by_the_node_itself(self) -> None:
        with pytest.raises(SEReferenceNodeInvalidId):
            NodeConnection[ReferenceNode].model_validate({"nodes": [{"id": ""}]})

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("nodes", 1, SENodeConnectionInvalidNodes),
            ("nodes", True, SENodeConnectionInvalidNodes),
            ("nodes", "node-1", SENodeConnectionInvalidNodes),
            ("nodes", {}, SENodeConnectionInvalidNodes),
            ("nodes", ["node-1"], SENodeConnectionInvalidNodes),
            ("nodes", [1], SENodeConnectionInvalidNodes),
            ("nodes", [None], SENodeConnectionInvalidNodes),
            ("nodes", [[]], SENodeConnectionInvalidNodes),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        with pytest.raises(exception) as raised:
            NodeConnection[ReferenceNode].model_validate({**{"nodes": []}, field: value})
        assert isinstance(raised.value, SEInvalidNodeConnectionException)
        assert isinstance(raised.value, SEInvalidModelException)

    @pytest.mark.parametrize(
        "data",
        [
            {"nodes": [], "totalCount": 1},
            {"nodes": [{"id": "node-1", "title": "M1"}]},
        ],
    )
    def test_rejects_unknown_keys(self, data: JsonValue) -> None:
        with pytest.raises(ValidationError):
            NodeConnection[ReferenceNode].model_validate(data)

    def test_round_trip(self) -> None:
        wire = {"nodes": [a_reference()]}
        connection = NodeConnection[ReferenceNode].model_validate(wire)
        assert connection.model_dump() == wire
        assert NodeConnection[ReferenceNode].model_validate(connection.model_dump()) == connection
        assert NodeConnection[ReferenceNode].model_validate_json(connection.model_dump_json()) == connection
