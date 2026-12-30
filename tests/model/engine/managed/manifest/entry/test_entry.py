from __future__ import annotations

from typing import Dict, List, Type, Union

import pytest
from pydantic import JsonValue, ValidationError

from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.core.file.enums import ManagedFileKind
from hscaffold.model.engine.managed.file.exception import (
    SEInvalidManagedFileException,
    SEManagedFileInvalidKind,
    SEManagedFileInvalidOverride,
    SEManagedFileInvalidPath,
)
from hscaffold.model.engine.managed.manifest.entry.entry import ManifestEntry
from hscaffold.model.engine.managed.manifest.entry.enums import ManifestOwner
from hscaffold.model.engine.managed.manifest.entry.exception import (
    SEInvalidManifestEntryException,
    SEManifestEntryInvalidHash,
    SEManifestEntryInvalidKeys,
    SEManifestEntryInvalidOwner,
    SEManifestEntryInvalidTeamEntry,
)
from hscaffold.model.engine.managed.manifest.key.key import ManagedKey

Values = Dict[str, JsonValue]

HEX_16 = "0123456789abcdef"
GOOD_HASH = "sha256:" + HEX_16 * 4


class TestManifestEntry:
    @pytest.fixture
    def values(self) -> Values:
        return {
            "path": ".claude/agents/planner.md",
            "tool": "claude-code",
            "kind": "agent",
            "template": "agents/planner.md.j2",
            "hash": GOOD_HASH,
        }

    @pytest.fixture
    def team_values(self, values: Values) -> Values:
        values.update({"owner": "team", "tool": "team", "template": "none"})
        return values

    @pytest.fixture
    def keys(self) -> List[JsonValue]:
        return [{"key": "mcpServers.harness.command", "hash": GOOD_HASH}, {"key": "sandbox_mode", "hash": GOOD_HASH}]

    def test_defaults(self, values: Values) -> None:
        entry = ManifestEntry.model_validate(values)
        assert entry.override is None
        assert entry.owner is ManifestOwner.ENGINE
        assert entry.is_team_owned is False
        assert entry.keys is None
        assert ManifestEntry.model_fields["hash"].is_required()
        assert ManifestEntry.TEAM_TOOL == "team"
        assert ManifestEntry.TEAM_TEMPLATE == "none"

    def test_full_valid_construction(self, values: Values, keys: List[JsonValue]) -> None:
        values["keys"] = keys
        values["override"] = "custom/planner.md"
        values["owner"] = "engine"
        entry = ManifestEntry.model_validate(values)
        assert entry.owner is ManifestOwner.ENGINE
        assert entry.path == ".claude/agents/planner.md"
        assert entry.tool == "claude-code"
        assert entry.kind is ManagedFileKind.AGENT
        assert entry.template == "agents/planner.md.j2"
        assert entry.hash == GOOD_HASH
        assert entry.override == "custom/planner.md"
        assert entry.keys is not None
        assert [managed.key for managed in entry.keys] == ["mcpServers.harness.command", "sandbox_mode"]
        assert all(isinstance(managed, ManagedKey) for managed in entry.keys)

    def test_none_becomes_the_default(self, values: Values) -> None:
        values["override"] = None
        values["owner"] = None
        values["keys"] = None
        entry = ManifestEntry.model_validate(values)
        assert entry.override is None
        assert entry.owner is ManifestOwner.ENGINE
        assert entry.keys is None

    def test_a_missing_hash_is_refused(self, values: Values) -> None:
        del values["hash"]
        with pytest.raises(ValidationError):
            ManifestEntry.model_validate(values)

    def test_none_for_the_hash_is_refused(self, values: Values) -> None:
        values["hash"] = None
        with pytest.raises(SEManifestEntryInvalidHash):
            ManifestEntry.model_validate(values)

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("hash", HEX_16 * 4, SEManifestEntryInvalidHash),
            ("hash", "md5:" + HEX_16 * 4, SEManifestEntryInvalidHash),
            ("hash", "sha256:" + HEX_16 * 3 + "0123456789abcde", SEManifestEntryInvalidHash),
            ("hash", "sha256:" + HEX_16 * 4 + "0", SEManifestEntryInvalidHash),
            ("hash", "sha256:" + HEX_16.upper() * 4, SEManifestEntryInvalidHash),
            ("hash", "sha256:" + "g" * 64, SEManifestEntryInvalidHash),
            ("hash", "", SEManifestEntryInvalidHash),
            ("hash", "   ", SEManifestEntryInvalidHash),
            ("hash", True, SEManifestEntryInvalidHash),
            ("hash", 7, SEManifestEntryInvalidHash),
            ("path", "../x", SEManagedFileInvalidPath),
            ("path", "/etc/x", SEManagedFileInvalidPath),
            ("kind", "storage", SEManagedFileInvalidKind),
            ("owner", "bot", SEManifestEntryInvalidOwner),
            ("owner", "TEAM", SEManifestEntryInvalidOwner),
            ("owner", "", SEManifestEntryInvalidOwner),
            ("owner", 1, SEManifestEntryInvalidOwner),
            ("owner", True, SEManifestEntryInvalidOwner),
            ("owner", False, SEManifestEntryInvalidOwner),
            ("keys", "sandbox_mode", SEManifestEntryInvalidKeys),
            ("keys", 7, SEManifestEntryInvalidKeys),
            ("keys", True, SEManifestEntryInvalidKeys),
            ("keys", {"key": "sandbox_mode", "hash": GOOD_HASH}, SEManifestEntryInvalidKeys),
            ("keys", [7], SEManifestEntryInvalidKeys),
            ("keys", ["sandbox_mode"], SEManifestEntryInvalidKeys),
            ("keys", [None], SEManifestEntryInvalidKeys),
        ],
    )
    def test_rejects_bad_values(
        self,
        values: Values,
        field: str,
        value: JsonValue,
        exception: Type[SEInvalidManagedFileException],
    ) -> None:
        values[field] = value
        with pytest.raises(exception):
            ManifestEntry.model_validate(values)

    @pytest.mark.parametrize(
        "item",
        [{"key": "", "hash": GOOD_HASH}, {"key": "sandbox_mode", "hash": "md5:abc"}],
    )
    def test_a_key_that_is_not_a_managed_key_is_refused(self, values: Values, item: Values) -> None:
        values["keys"] = [item]
        with pytest.raises(SEInvalidModelException):
            ManifestEntry.model_validate(values)

    def test_the_keys_are_read_from_managed_keys(self, values: Values) -> None:
        managed = ManagedKey.model_validate({"key": "sandbox_mode", "hash": GOOD_HASH})
        entry = ManifestEntry.model_validate({**values, "keys": [managed]})
        assert entry.keys == [managed]

    def test_an_entry_written_without_keys_still_reads(self, values: Values) -> None:
        assert "keys" not in values
        assert ManifestEntry.model_validate(values).keys is None

    def test_an_empty_list_of_keys_stays_a_key_managed_entry(self, values: Values) -> None:
        values["keys"] = []
        entry = ManifestEntry.model_validate(values)
        assert entry.keys == []
        assert entry.model_dump(exclude_none=True)["keys"] == []

    def test_the_keys_exception_is_a_manifest_entry_exception(self) -> None:
        assert issubclass(SEManifestEntryInvalidKeys, SEInvalidManifestEntryException)

    def test_the_hash_error_names_the_field_and_the_value(self, values: Values) -> None:
        values["hash"] = "md5:abc"
        with pytest.raises(SEManifestEntryInvalidHash) as caught:
            ManifestEntry.model_validate(values)
        assert caught.value.cause == "Invalid hash: 'md5:abc'."
        assert caught.value.action.startswith("Must be")

    def test_the_hash_is_stripped(self, values: Values) -> None:
        values["hash"] = f"  {GOOD_HASH} "
        assert ManifestEntry.model_validate(values).hash == GOOD_HASH

    def test_the_hash_exception_is_a_manifest_entry_and_a_managed_file_exception(self) -> None:
        assert issubclass(SEManifestEntryInvalidHash, SEInvalidManifestEntryException)
        assert issubclass(SEInvalidManifestEntryException, SEInvalidManagedFileException)

    def test_rejects_unknown_keys(self, values: Values) -> None:
        values["colour"] = "red"
        with pytest.raises(ValidationError):
            ManifestEntry.model_validate(values)

    def test_round_trip(self, values: Values, keys: List[JsonValue]) -> None:
        values["override"] = "custom/planner.md"
        values["keys"] = keys
        entry = ManifestEntry.model_validate(values)
        dumped = entry.model_dump(mode="json")
        assert dumped["keys"] == keys
        assert ManifestEntry.model_validate(dumped) == entry

    def test_a_team_owned_entry_with_the_team_tool_and_no_template_is_valid(self, team_values: Values) -> None:
        entry = ManifestEntry.model_validate(team_values)
        assert entry.owner is ManifestOwner.TEAM
        assert entry.is_team_owned is True

    def test_a_team_owned_entry_survives_a_round_trip(self, team_values: Values) -> None:
        entry = ManifestEntry.model_validate(team_values)
        dumped = entry.model_dump(mode="json")
        assert dumped["owner"] == "team"
        assert ManifestEntry.model_validate(dumped) == entry

    @pytest.mark.parametrize("owner", [ManifestOwner.TEAM, "  team "])
    def test_the_owner_is_read_from_a_member_or_a_padded_value(
        self, team_values: Values, owner: Union[ManifestOwner, str]
    ) -> None:
        team_values["owner"] = owner
        assert ManifestEntry.model_validate(team_values).owner is ManifestOwner.TEAM

    @pytest.mark.parametrize(
        ("field", "value"),
        [
            ("tool", "claude-code"),
            ("template", "agents/planner.md.j2"),
            ("override", "custom/planner.md"),
        ],
    )
    def test_a_team_owned_entry_holding_engine_content_is_refused(
        self, team_values: Values, field: str, value: str
    ) -> None:
        team_values[field] = value
        with pytest.raises(SEManifestEntryInvalidTeamEntry):
            ManifestEntry.model_validate(team_values)

    def test_a_team_owned_entry_with_an_override_outside_the_root_is_refused(self, team_values: Values) -> None:
        team_values["override"] = "../x"
        with pytest.raises(SEManagedFileInvalidOverride):
            ManifestEntry.model_validate(team_values)

    def test_the_owner_error_names_the_field_and_the_value(self, values: Values) -> None:
        values["owner"] = "bot"
        with pytest.raises(SEManifestEntryInvalidOwner) as caught:
            ManifestEntry.model_validate(values)
        assert caught.value.cause == "Invalid owner: 'bot'."
        assert caught.value.action == "Must be one of engine, team."

    @pytest.mark.parametrize("exception", [SEManifestEntryInvalidOwner, SEManifestEntryInvalidTeamEntry])
    def test_the_owner_exceptions_are_manifest_entry_exceptions(
        self, exception: Type[SEInvalidManagedFileException]
    ) -> None:
        assert issubclass(exception, SEInvalidManifestEntryException)
