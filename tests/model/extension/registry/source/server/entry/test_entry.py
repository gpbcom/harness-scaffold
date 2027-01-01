from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.model.extension.registry.source.server.entry.entry import PackServerEntry
from hscaffold.model.extension.registry.source.server.entry.exception import (
    SEInvalidPackServerEntryException,
    SEPackServerEntryInvalidArgs,
    SEPackServerEntryInvalidCommand,
    SEPackServerEntryInvalidEnv,
    SEPackServerEntryInvalidName,
    SEPackServerEntryInvalidTools,
    SEPackServerEntryInvalidUrl,
    SEPackServerEntryNoTarget,
)


class TestPackServerEntry:
    @pytest.fixture
    def local(self) -> Dict[str, JsonValue]:
        return {"name": "sentry", "command": "sentry-mcp"}

    def test_defaults(self, local: Dict[str, JsonValue]) -> None:
        entry = PackServerEntry.model_validate(local)

        assert entry.url is None
        assert (entry.args, entry.env, entry.tools) == ([], [], [])
        assert PackServerEntry.NAME_PATTERN == r"^[a-z0-9]+(-[a-z0-9]+)*$"
        assert PackServerEntry.ENV_PATTERN == r"^[A-Za-z_][A-Za-z0-9_]*$"
        assert PackServerEntry.SCHEMES == ("https", "http")

    def test_full_valid_construction(self) -> None:
        entry = PackServerEntry.model_validate(
            {
                "name": "sentry",
                "command": "  npx  ",
                "args": ["-y", "@sentry/mcp-server@0.17.0"],
                "env": ["SENTRY_TOKEN", "_region2"],
                "tools": [" search-issues ", "get-event"],
            }
        )

        assert entry.command == "npx"
        assert entry.args == ["-y", "@sentry/mcp-server@0.17.0"]
        assert entry.env == ["SENTRY_TOKEN", "_region2"]
        assert entry.tools == ["search-issues", "get-event"]

    def test_none_becomes_the_default(self, local: Dict[str, JsonValue]) -> None:
        entry = PackServerEntry.model_validate({**local, "args": None, "url": None, "env": None, "tools": None})

        assert entry == PackServerEntry.model_validate(local)
        remote = PackServerEntry.model_validate({"name": "docs", "url": "https://example.org/mcp", "command": None})
        assert remote.command is None

    @pytest.mark.parametrize(
        ("key", "value", "error"),
        [
            ("name", None, SEPackServerEntryInvalidName),
            ("name", "Sentry", SEPackServerEntryInvalidName),
            ("name", "my_server", SEPackServerEntryInvalidName),
            ("name", 3, SEPackServerEntryInvalidName),
            ("command", "   ", SEPackServerEntryInvalidCommand),
            ("command", 3, SEPackServerEntryInvalidCommand),
            ("args", "-y", SEPackServerEntryInvalidArgs),
            ("args", [1], SEPackServerEntryInvalidArgs),
            ("env", "SENTRY_TOKEN", SEPackServerEntryInvalidEnv),
            ("env", ["SENTRY_TOKEN=abc123"], SEPackServerEntryInvalidEnv),
            ("env", ["sk-live-abc123"], SEPackServerEntryInvalidEnv),
            ("env", ["${SENTRY_TOKEN}"], SEPackServerEntryInvalidEnv),
            ("env", ["2FA"], SEPackServerEntryInvalidEnv),
            ("env", [""], SEPackServerEntryInvalidEnv),
            ("env", [1], SEPackServerEntryInvalidEnv),
            ("env", ["TOKEN", "TOKEN"], SEPackServerEntryInvalidEnv),
            ("tools", "search", SEPackServerEntryInvalidTools),
            ("tools", ["  "], SEPackServerEntryInvalidTools),
            ("tools", [1], SEPackServerEntryInvalidTools),
            ("tools", ["search", " search "], SEPackServerEntryInvalidTools),
        ],
    )
    def test_rejects_bad_values(
        self,
        local: Dict[str, JsonValue],
        key: str,
        value: JsonValue,
        error: Type[SEInvalidPackServerEntryException],
    ) -> None:
        with pytest.raises(error):
            PackServerEntry.model_validate({**local, key: value})

    @pytest.mark.parametrize(
        "url",
        [
            "",
            "example.org/mcp",
            "ftp://example.org/mcp",
            "file:///tmp/mcp",
            "https://",
            "https://user@example.org/mcp",
            "https://user:secret@example.org/mcp",
            3,
        ],
    )
    def test_a_url_without_a_web_scheme_or_a_host_or_with_a_credential_is_refused(self, url: JsonValue) -> None:
        with pytest.raises(SEPackServerEntryInvalidUrl):
            PackServerEntry.model_validate({"name": "docs", "url": url})

    def test_rejects_unknown_keys(self, local: Dict[str, JsonValue]) -> None:
        with pytest.raises(ValidationError):
            PackServerEntry.model_validate({**local, "headers": {}})

    def test_round_trip(self, local: Dict[str, JsonValue]) -> None:
        entry = PackServerEntry.model_validate({**local, "args": ["serve"], "env": ["TOKEN"], "tools": ["search"]})

        assert PackServerEntry.model_validate(entry.model_dump(mode="json", by_alias=True)) == entry

    @pytest.mark.parametrize(
        "target",
        [{}, {"command": "sentry-mcp", "url": "https://example.org/mcp"}],
    )
    def test_a_server_needs_exactly_one_of_a_command_and_a_url(self, target: Dict[str, JsonValue]) -> None:
        with pytest.raises(SEPackServerEntryNoTarget):
            PackServerEntry.model_validate({"name": "sentry", **target})

    def test_arguments_without_a_command_are_refused(self) -> None:
        with pytest.raises(SEPackServerEntryInvalidArgs):
            PackServerEntry.model_validate({"name": "docs", "url": "https://example.org/mcp", "args": ["-y"]})

    @pytest.mark.parametrize(
        ("target", "remote"),
        [
            ({"command": "sentry-mcp"}, False),
            ({"url": "https://example.org/mcp"}, True),
            ({"url": "http://localhost:8080/mcp"}, True),
        ],
    )
    def test_a_server_with_a_url_is_remote(self, target: Dict[str, JsonValue], remote: bool) -> None:
        assert PackServerEntry.model_validate({"name": "sentry", **target}).remote is remote
