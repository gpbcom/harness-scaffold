from __future__ import annotations

# Standard library imports
from typing import Dict

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.model.extension.registry.source.server.entry.entry import PackServerEntry
from hscaffold.model.extension.registry.source.server.exception import (
    SEInvalidPackServersException,
    SEPackServersDuplicateName,
    SEPackServersInvalidServers,
)
from hscaffold.model.extension.registry.source.server.server import PackServers


class TestPackServers:
    @pytest.fixture
    def entry(self) -> Dict[str, JsonValue]:
        return {"name": "sentry", "command": "sentry-mcp", "env": ["SENTRY_TOKEN"]}

    def test_defaults(self) -> None:
        assert PackServers.FILE_NAME == "servers.yaml"
        with pytest.raises(ValidationError):
            PackServers.model_validate({})

    def test_full_valid_construction(self, entry: Dict[str, JsonValue]) -> None:
        other: Dict[str, JsonValue] = {"name": "docs", "url": "https://example.org/mcp"}

        servers = PackServers.model_validate({"servers": [entry, other]})

        assert [server.name for server in servers.servers] == ["sentry", "docs"]
        assert [server.remote for server in servers.servers] == [False, True]

    def test_none_becomes_the_default(self) -> None:
        """The field has no default, so None is refused."""
        with pytest.raises(SEPackServersInvalidServers):
            PackServers.model_validate({"servers": None})

    @pytest.mark.parametrize("value", [[], "sentry", 3, {}])
    def test_rejects_bad_values(self, value: JsonValue) -> None:
        with pytest.raises(SEPackServersInvalidServers):
            PackServers.model_validate({"servers": value})

    def test_rejects_unknown_keys(self, entry: Dict[str, JsonValue]) -> None:
        with pytest.raises(ValidationError):
            PackServers.model_validate({"servers": [entry], "shape": "standard"})

    def test_round_trip(self, entry: Dict[str, JsonValue]) -> None:
        servers = PackServers.model_validate({"servers": [entry]})

        assert PackServers.model_validate(servers.model_dump(mode="json", by_alias=True)) == servers

    def test_two_servers_with_one_name_are_refused(self, entry: Dict[str, JsonValue]) -> None:
        with pytest.raises(SEPackServersDuplicateName) as refusal:
            PackServers.model_validate({"servers": [entry, {**entry, "command": "other-mcp"}]})

        assert isinstance(refusal.value, SEInvalidPackServersException)

    def test_a_server_is_found_by_its_name(self, entry: Dict[str, JsonValue]) -> None:
        servers = PackServers.model_validate({"servers": [entry, {**entry, "name": "docs"}]})

        assert servers.find("docs") == PackServerEntry.model_validate({**entry, "name": "docs"})

    def test_an_unknown_server_name_finds_nothing(self, entry: Dict[str, JsonValue]) -> None:
        assert PackServers.model_validate({"servers": [entry]}).find("docs") is None
