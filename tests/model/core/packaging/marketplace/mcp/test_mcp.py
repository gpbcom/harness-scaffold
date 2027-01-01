from __future__ import annotations

# Standard library imports
import json
from typing import Dict, Type, Union

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.model.core.packaging.marketplace.mcp.entry.entry import McpServerEntry
from hscaffold.model.core.packaging.marketplace.mcp.entry.exception import (
    SEInvalidMcpServerEntryException,
    SEMcpServerEntryInvalidName,
    SEMcpServerEntryInvalidServer,
)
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

        assert [entry.name for entry in document.mcp_servers] == ["hscaffold"]
        assert isinstance(document.mcp_servers[0].server, McpServer)
        assert document.mcp_servers[0].server.command == "hscaffold"
        assert document.mcp_servers[0].server.args == ["mcp", "serve"]

    def test_none_becomes_the_default(self) -> None:
        with pytest.raises(SEMcpDocumentInvalidServers):
            McpDocument.model_validate({"mcpServers": None})

    @pytest.mark.parametrize("value", [{}, "hscaffold", 1, True, [], ["hscaffold"], [5]])
    def test_rejects_bad_values(self, value: JsonValue) -> None:
        with pytest.raises(SEMcpDocumentInvalidServers):
            McpDocument.model_validate({"mcpServers": value})

    @pytest.mark.parametrize("name", ["", "Hscaffold", "h_scaffold", "h scaffold", "-h", "h-", "h--s", " hscaffold"])
    def test_a_server_name_that_is_not_kebab_case_is_refused(self, name: str) -> None:
        with pytest.raises(SEMcpDocumentInvalidServers):
            McpDocument.model_validate({"mcpServers": {name: self.SERVER}})

    def test_a_server_name_given_twice_is_refused(self) -> None:
        entry = McpServerEntry(name="hscaffold", server=McpServer.model_validate(self.SERVER))

        with pytest.raises(SEMcpDocumentInvalidServers):
            McpDocument.model_validate({"mcpServers": [entry, entry]})

    def test_servers_are_read_from_entries(self) -> None:
        entry = McpServerEntry(name="hscaffold", server=McpServer.model_validate(self.SERVER))

        from_models = McpDocument.model_validate({"mcpServers": [entry]})
        from_mappings = McpDocument.model_validate({"mcpServers": [{"name": "hscaffold", "server": self.SERVER}]})

        assert from_models.mcp_servers == [entry]
        assert from_mappings.mcp_servers == [entry]

    def test_the_mcp_file_of_today_is_read_and_dumped_back(self) -> None:
        data: Dict[str, JsonValue] = {"mcpServers": {"zeta": self.SERVER, "alpha": {"command": "other", "args": []}}}

        document = McpDocument.model_validate(data)

        assert json.dumps(document.model_dump(by_alias=True)) == json.dumps(data)
        assert json.dumps(document.model_dump(mode="json", by_alias=True)) == json.dumps(data)
        assert document.model_dump_json(by_alias=True) == json.dumps(data, separators=(",", ":"))
        assert document.model_dump() == {"mcp_servers": data["mcpServers"]}

    def test_a_server_entry_has_no_default(self) -> None:
        assert all(field.is_required() for field in McpServerEntry.model_fields.values())
        with pytest.raises(ValidationError):
            McpServerEntry.model_validate({})

    @pytest.mark.parametrize("server", [SERVER, McpServer(command="hscaffold", args=["mcp", "serve"])])
    def test_a_server_entry_is_built_from_valid_values(self, server: Union[JsonValue, McpServer]) -> None:
        entry = McpServerEntry.model_validate({"name": "hscaffold", "server": server})

        assert entry.name == "hscaffold"
        assert entry.server == McpServer.model_validate(self.SERVER)

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("name", None, SEMcpServerEntryInvalidName),
            ("name", "", SEMcpServerEntryInvalidName),
            ("name", "Hscaffold", SEMcpServerEntryInvalidName),
            ("name", "h_scaffold", SEMcpServerEntryInvalidName),
            ("name", "h scaffold", SEMcpServerEntryInvalidName),
            ("name", 1, SEMcpServerEntryInvalidName),
            ("name", True, SEMcpServerEntryInvalidName),
            ("server", None, SEMcpServerEntryInvalidServer),
            ("server", "hscaffold", SEMcpServerEntryInvalidServer),
            ("server", 1, SEMcpServerEntryInvalidServer),
            ("server", ["hscaffold"], SEMcpServerEntryInvalidServer),
        ],
    )
    def test_a_server_entry_refuses_bad_values(
        self, field: str, value: JsonValue, exception: Type[SEInvalidMcpServerEntryException]
    ) -> None:
        with pytest.raises(exception) as raised:
            McpServerEntry.model_validate({"name": "hscaffold", "server": self.SERVER, field: value})

        assert isinstance(raised.value, SEInvalidMcpServerEntryException)

    def test_a_server_entry_refuses_unknown_keys(self) -> None:
        with pytest.raises(ValidationError, match="colour"):
            McpServerEntry.model_validate({"name": "hscaffold", "server": self.SERVER, "colour": "red"})

    def test_a_server_entry_round_trips(self) -> None:
        entry = McpServerEntry(name="hscaffold", server=McpServer.model_validate(self.SERVER))

        assert McpServerEntry.model_validate(entry.model_dump()) == entry
        assert McpServerEntry.model_validate_json(entry.model_dump_json()) == entry

    def test_a_server_with_an_environment_value_is_refused(self) -> None:
        refusals = (ValidationError, SEMcpDocumentInvalidServers, SEMcpServerEntryInvalidServer)
        with pytest.raises(refusals, match="env"):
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
            document.mcp_servers = []
