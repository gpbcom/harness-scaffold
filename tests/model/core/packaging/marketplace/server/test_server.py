from __future__ import annotations

# Standard library imports
import json
from typing import Dict

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.model.core.packaging.marketplace.server.exception import (
    SEMcpServerInvalidArgs,
    SEMcpServerInvalidCommand,
)
from hscaffold.model.core.packaging.marketplace.server.server import McpServer


class TestMcpServer:
    DATA: Dict[str, JsonValue] = {"command": "hscaffold", "args": ["mcp", "serve"]}

    def test_defaults(self) -> None:
        server = McpServer.model_validate({"command": "hscaffold"})

        assert server.args == []
        with pytest.raises(ValidationError):
            McpServer.model_validate({})

    def test_full_valid_construction(self) -> None:
        server = McpServer.model_validate({"command": "  hscaffold\n", "args": [" mcp", "serve\n"]})

        assert server.command == "hscaffold"
        assert server.args == ["mcp", "serve"]

    def test_none_becomes_the_default(self) -> None:
        server = McpServer.model_validate({**self.DATA, "args": None})

        assert server.args == []

    @pytest.mark.parametrize("value", [None, "", "   ", "hscaffold mcp", "h\tscaffold", 1, True, ["hscaffold"]])
    def test_rejects_bad_values(self, value: JsonValue) -> None:
        with pytest.raises(SEMcpServerInvalidCommand):
            McpServer.model_validate({**self.DATA, "command": value})

    @pytest.mark.parametrize(
        "value",
        ["serve", True, 1, {"mcp": "serve"}, ["mcp", ""], ["   "], ["mcp", 1], ["mcp", None]],
    )
    def test_args_other_than_a_list_of_words_are_refused(self, value: JsonValue) -> None:
        with pytest.raises(SEMcpServerInvalidArgs):
            McpServer.model_validate({**self.DATA, "args": value})

    @pytest.mark.parametrize("key", ["env", "colour"])
    def test_rejects_unknown_keys(self, key: str) -> None:
        with pytest.raises(ValidationError, match=key):
            McpServer.model_validate({**self.DATA, key: {"TOKEN": "value"}})

    def test_round_trip(self) -> None:
        server = McpServer.model_validate(self.DATA)

        dumped = json.loads(json.dumps(server.model_dump()))

        assert dumped == self.DATA
        assert McpServer.model_validate(dumped) == server

    def test_a_server_cannot_be_changed(self) -> None:
        server = McpServer.model_validate(self.DATA)

        with pytest.raises(ValidationError):
            server.command = "other"
