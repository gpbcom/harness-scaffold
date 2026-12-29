from __future__ import annotations

# Standard library imports
import json
from typing import Dict

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.model.core.packaging.marketplace.mcp.exception import SEMcpDocumentInvalidServers
from hscaffold.model.core.packaging.marketplace.mcp.mcp import McpDocument
from hscaffold.model.core.packaging.marketplace.server.server import McpServer


class TestMcpDocument:
    SERVER: Dict[str, JsonValue] = {"command": "hscaffold", "args": ["mcp", "serve"]}
    DATA: Dict[str, JsonValue] = {"mcpServers": {"hscaffold": SERVER}}

    def test_defaults(self) -> None:
        assert all(field.is_required() for field in McpDocument.model_fields.values())
        with pytest.raises(ValidationError):
            McpDocument.model_validate({})

    @pytest.mark.parametrize("key", ["mcpServers", "mcp_servers"])
    def test_full_valid_construction(self, key: str) -> None:
        document = McpDocument.model_validate({key: {"hscaffold": self.SERVER}})

        assert list(document.mcp_servers) == ["hscaffold"]
        assert isinstance(document.mcp_servers["hscaffold"], McpServer)
        assert document.mcp_servers["hscaffold"].command == "hscaffold"
        assert document.mcp_servers["hscaffold"].args == ["mcp", "serve"]

    def test_none_becomes_the_default(self) -> None:
        with pytest.raises(SEMcpDocumentInvalidServers):
            McpDocument.model_validate({"mcpServers": None})

    @pytest.mark.parametrize("value", [{}, "hscaffold", 1, True, [], ["hscaffold"]])
    def test_rejects_bad_values(self, value: JsonValue) -> None:
        with pytest.raises(SEMcpDocumentInvalidServers):
            McpDocument.model_validate({"mcpServers": value})

    @pytest.mark.parametrize("name", ["", "Hscaffold", "h_scaffold", "h scaffold", "-h", "h-", "h--s", " hscaffold"])
    def test_a_server_name_that_is_not_kebab_case_is_refused(self, name: str) -> None:
        with pytest.raises(SEMcpDocumentInvalidServers):
            McpDocument.model_validate({"mcpServers": {name: self.SERVER}})

    def test_a_server_with_an_environment_value_is_refused(self) -> None:
        with pytest.raises(ValidationError, match="env"):
            McpDocument.model_validate({"mcpServers": {"hscaffold": {**self.SERVER, "env": {"TOKEN": "value"}}}})

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError, match="colour"):
            McpDocument.model_validate({**self.DATA, "colour": "red"})

    def test_round_trip(self) -> None:
        document = McpDocument.model_validate(self.DATA)

        dumped = json.loads(json.dumps(document.model_dump(by_alias=True)))

        assert dumped == self.DATA
        assert McpDocument.model_validate(dumped) == document

    def test_a_document_cannot_be_changed(self) -> None:
        document = McpDocument.model_validate(self.DATA)

        with pytest.raises(ValidationError):
            document.mcp_servers = {}
