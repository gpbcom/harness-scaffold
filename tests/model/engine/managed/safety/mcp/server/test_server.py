from __future__ import annotations

# Standard library imports
from typing import Dict, List, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.core.entry.text.text import TextEntry
from hscaffold.model.engine.managed.safety.mcp.enums import McpServerOwner
from hscaffold.model.engine.managed.safety.mcp.server.exception import (
    SEInvalidMcpServerException,
    SEMcpServerInvalidArgs,
    SEMcpServerInvalidCommand,
    SEMcpServerInvalidEnabledTools,
    SEMcpServerInvalidEnv,
    SEMcpServerInvalidFetchesExternal,
    SEMcpServerInvalidHeaders,
    SEMcpServerInvalidName,
    SEMcpServerInvalidOwner,
    SEMcpServerInvalidPath,
    SEMcpServerInvalidUrl,
    SEMcpServerNoTarget,
)
from hscaffold.model.engine.managed.safety.mcp.server.server import McpServer


def valid_data() -> Dict[str, JsonValue]:
    return {"name": "files", "path": ".mcp.json", "command": "npx"}


class TestMcpServer:
    def test_defaults(self) -> None:
        server = McpServer.model_validate(valid_data())

        assert server.name == "files"
        assert server.path == ".mcp.json"
        assert server.owner is McpServerOwner.HARNESS
        assert server.command == "npx"
        assert server.args == []
        assert server.env == []
        assert server.url is None
        assert server.headers == []
        assert server.enabled_tools == []
        assert server.fetches_external is False

    def test_full_valid_construction(self) -> None:
        server = McpServer(
            name="  docs ",
            path=" .codex/config.toml ",
            owner=McpServerOwner.TEAM,
            url=" https://example.com/mcp ",
            args=["--verbose"],
            env=[TextEntry(key="MODE", value="read")],
            headers=[TextEntry(key="Accept", value="text/plain")],
            enabled_tools=["search", "fetch"],
            fetches_external=True,
        )

        assert server.name == "docs"
        assert server.path == ".codex/config.toml"
        assert server.owner is McpServerOwner.TEAM
        assert server.command is None
        assert server.url == "https://example.com/mcp"
        assert server.args == ["--verbose"]
        assert server.env == [TextEntry(key="MODE", value="read")]
        assert server.headers == [TextEntry(key="Accept", value="text/plain")]
        assert server.enabled_tools == ["search", "fetch"]
        assert server.fetches_external is True

    @pytest.mark.parametrize(
        ("field", "default"),
        [
            ("owner", McpServerOwner.HARNESS),
            ("args", []),
            ("env", []),
            ("url", None),
            ("headers", []),
            ("enabled_tools", []),
            ("fetches_external", False),
        ],
    )
    def test_none_becomes_the_default(self, field: str, default: JsonValue) -> None:
        data = valid_data()
        data[field] = None

        assert getattr(McpServer.model_validate(data), field) == default

    @pytest.mark.parametrize("field", ["env", "headers"])
    def test_a_mapping_is_read_into_entries_in_its_order_and_written_back(self, field: str) -> None:
        mapping = {"ZULU": "1", "ALPHA": "2"}

        server = McpServer.model_validate({**valid_data(), field: mapping})

        assert getattr(server, field) == [TextEntry(key="ZULU", value="1"), TextEntry(key="ALPHA", value="2")]
        assert list(server.model_dump(mode="json")[field].items()) == list(mapping.items())
        assert server.model_dump()[field] == mapping

    @pytest.mark.parametrize("field", ["env", "headers"])
    def test_the_keys_and_values_of_a_mapping_are_stripped(self, field: str) -> None:
        server = McpServer.model_validate({**valid_data(), field: {" MODE ": " read "}})

        assert getattr(server, field) == [TextEntry(key="MODE", value="read")]

    @pytest.mark.parametrize("field", ["env", "headers"])
    @pytest.mark.parametrize(
        "entries",
        [[TextEntry(key="MODE", value="read")], [{"key": "MODE", "value": "read"}]],
        ids=["entries", "mappings"],
    )
    def test_a_list_of_entries_is_accepted(self, field: str, entries: List[JsonValue]) -> None:
        server = McpServer.model_validate({**valid_data(), field: entries})

        assert getattr(server, field) == [TextEntry(key="MODE", value="read")]

    @pytest.mark.parametrize(
        ("field", "exception"),
        [
            ("env", SEMcpServerInvalidEnv),
            ("headers", SEMcpServerInvalidHeaders),
        ],
    )
    def test_a_key_given_twice_is_refused_without_quoting_the_values(
        self, field: str, exception: Type[Exception]
    ) -> None:
        entries = [{"key": "A", "value": "first-secret"}, {"key": "A", "value": "second-secret"}]

        with pytest.raises(exception) as raised:
            McpServer.model_validate({**valid_data(), field: entries})

        assert "secret" not in str(raised.value)

    def test_a_command_given_as_none_beside_an_address_stays_none(self) -> None:
        server = McpServer.model_validate(
            {"name": "docs", "path": ".mcp.json", "command": None, "url": "https://example.com/mcp"}
        )

        assert server.command is None

    @pytest.mark.parametrize(
        ("field", "exception"),
        [
            ("name", SEMcpServerInvalidName),
            ("path", SEMcpServerInvalidPath),
        ],
    )
    def test_none_for_a_required_field_is_refused(self, field: str, exception: Type[Exception]) -> None:
        data = valid_data()
        data[field] = None

        with pytest.raises(exception):
            McpServer.model_validate(data)

    def test_a_backslash_in_the_path_is_read_as_a_slash(self) -> None:
        data = valid_data()
        data["path"] = ".codex\\config.toml"

        assert McpServer.model_validate(data).path == ".codex/config.toml"

    @pytest.mark.parametrize(
        ("target", "shown"),
        [
            ({"command": "npx"}, "npx"),
            ({"command": "npx", "args": ["-y", "server-files@1.2.3"]}, "npx -y server-files@1.2.3"),
            ({"url": "https://example.com/mcp"}, "https://example.com/mcp"),
        ],
    )
    def test_the_shown_target_is_the_exact_command_or_the_address(
        self, target: Dict[str, JsonValue], shown: str
    ) -> None:
        server = McpServer.model_validate({"name": "files", "path": ".mcp.json", **target})

        assert server.shown == shown

    @pytest.mark.parametrize(
        "target",
        [
            {},
            {"command": None, "url": None},
            {"command": "npx", "url": "https://example.com/mcp"},
        ],
    )
    def test_exactly_one_of_a_command_and_an_address_is_required(self, target: Dict[str, JsonValue]) -> None:
        with pytest.raises(SEMcpServerNoTarget):
            McpServer.model_validate({"name": "files", "path": ".mcp.json", **target})

    @pytest.mark.parametrize(
        ("field", "exception"),
        [
            ("name", SEMcpServerInvalidName),
            ("path", SEMcpServerInvalidPath),
        ],
    )
    def test_a_missing_required_field_is_refused(self, field: str, exception: Type[Exception]) -> None:
        data = valid_data()
        del data[field]

        with pytest.raises((ValidationError, exception)):
            McpServer.model_validate(data)

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("name", "", SEMcpServerInvalidName),
            ("name", "   ", SEMcpServerInvalidName),
            ("name", 5, SEMcpServerInvalidName),
            ("name", True, SEMcpServerInvalidName),
            ("name", ["a"], SEMcpServerInvalidName),
            ("path", "", SEMcpServerInvalidPath),
            ("path", "   ", SEMcpServerInvalidPath),
            ("path", 5, SEMcpServerInvalidPath),
            ("path", True, SEMcpServerInvalidPath),
            ("path", ["a"], SEMcpServerInvalidPath),
            ("path", "/etc/mcp.json", SEMcpServerInvalidPath),
            ("command", "", SEMcpServerInvalidCommand),
            ("command", "   ", SEMcpServerInvalidCommand),
            ("command", 5, SEMcpServerInvalidCommand),
            ("command", True, SEMcpServerInvalidCommand),
            ("command", ["a"], SEMcpServerInvalidCommand),
            ("url", "", SEMcpServerInvalidUrl),
            ("url", "   ", SEMcpServerInvalidUrl),
            ("url", 5, SEMcpServerInvalidUrl),
            ("url", True, SEMcpServerInvalidUrl),
            ("url", ["a"], SEMcpServerInvalidUrl),
            ("owner", "company", SEMcpServerInvalidOwner),
            ("owner", "", SEMcpServerInvalidOwner),
            ("owner", 5, SEMcpServerInvalidOwner),
            ("owner", True, SEMcpServerInvalidOwner),
            ("args", "-y", SEMcpServerInvalidArgs),
            ("args", True, SEMcpServerInvalidArgs),
            ("args", 5, SEMcpServerInvalidArgs),
            ("args", {"a": "b"}, SEMcpServerInvalidArgs),
            ("args", [5], SEMcpServerInvalidArgs),
            ("enabled_tools", "-y", SEMcpServerInvalidEnabledTools),
            ("enabled_tools", True, SEMcpServerInvalidEnabledTools),
            ("enabled_tools", 5, SEMcpServerInvalidEnabledTools),
            ("enabled_tools", {"a": "b"}, SEMcpServerInvalidEnabledTools),
            ("enabled_tools", [5], SEMcpServerInvalidEnabledTools),
            ("env", "A=b", SEMcpServerInvalidEnv),
            ("env", True, SEMcpServerInvalidEnv),
            ("env", 5, SEMcpServerInvalidEnv),
            ("env", ["A"], SEMcpServerInvalidEnv),
            ("env", {"A": 5}, SEMcpServerInvalidEnv),
            ("env", {"A": " "}, SEMcpServerInvalidEnv),
            ("env", {" ": "b"}, SEMcpServerInvalidEnv),
            ("env", [{"key": "A"}], SEMcpServerInvalidEnv),
            ("headers", "A=b", SEMcpServerInvalidHeaders),
            ("headers", True, SEMcpServerInvalidHeaders),
            ("headers", 5, SEMcpServerInvalidHeaders),
            ("headers", ["A"], SEMcpServerInvalidHeaders),
            ("headers", {"A": 5}, SEMcpServerInvalidHeaders),
            ("headers", {"A": " "}, SEMcpServerInvalidHeaders),
            ("headers", {" ": "b"}, SEMcpServerInvalidHeaders),
            ("headers", [{"key": "A"}], SEMcpServerInvalidHeaders),
            ("fetches_external", "true", SEMcpServerInvalidFetchesExternal),
            ("fetches_external", 1, SEMcpServerInvalidFetchesExternal),
            ("fetches_external", 0, SEMcpServerInvalidFetchesExternal),
            ("fetches_external", "yes", SEMcpServerInvalidFetchesExternal),
            ("fetches_external", [], SEMcpServerInvalidFetchesExternal),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        data = valid_data()
        data[field] = value

        with pytest.raises(exception):
            McpServer.model_validate(data)

    @pytest.mark.parametrize(
        "exception",
        [
            SEMcpServerInvalidArgs,
            SEMcpServerInvalidCommand,
            SEMcpServerInvalidEnabledTools,
            SEMcpServerInvalidEnv,
            SEMcpServerInvalidFetchesExternal,
            SEMcpServerInvalidHeaders,
            SEMcpServerInvalidName,
            SEMcpServerInvalidOwner,
            SEMcpServerInvalidPath,
            SEMcpServerInvalidUrl,
            SEMcpServerNoTarget,
        ],
    )
    def test_every_exception_is_an_invalid_model_exception(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidMcpServerException)
        assert issubclass(SEInvalidMcpServerException, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        data = valid_data()
        data["colour"] = "red"

        with pytest.raises(ValidationError):
            McpServer.model_validate(data)

    def test_round_trip(self) -> None:
        server = McpServer.model_validate(
            {**valid_data(), "args": ["-y"], "env": {"MODE": "read"}, "headers": {"Accept": "text/plain"}}
        )

        assert McpServer.model_validate(server.model_dump()) == server
        assert McpServer.model_validate(server.model_dump(mode="json")) == server
        assert server.model_dump(mode="json")["owner"] == "harness"
