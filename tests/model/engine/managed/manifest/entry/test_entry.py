from __future__ import annotations

from typing import Dict, Type, Union

import pytest
from pydantic import ValidationError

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
    SEManifestEntryInvalidOwner,
    SEManifestEntryInvalidTeamEntry,
)

Values = Dict[str, Union[str, int, bool, None]]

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

    def test_defaults(self, values: Values) -> None:
        entry = ManifestEntry.model_validate(values)
        assert entry.override is None
        assert entry.owner is ManifestOwner.ENGINE
        assert entry.is_team_owned is False
        assert ManifestEntry.model_fields["hash"].is_required()
        assert ManifestEntry.TEAM_TOOL == "team"
        assert ManifestEntry.TEAM_TEMPLATE == "none"

    def test_full_valid_construction(self, values: Values) -> None:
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

    def test_none_becomes_the_default(self, values: Values) -> None:
        values["override"] = None
        values["owner"] = None
        entry = ManifestEntry.model_validate(values)
        assert entry.override is None
        assert entry.owner is ManifestOwner.ENGINE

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
        ],
    )
    def test_rejects_bad_values(
        self,
        values: Values,
        field: str,
        value: Union[str, int, bool],
        exception: Type[SEInvalidManagedFileException],
    ) -> None:
        values[field] = value
        with pytest.raises(exception):
            ManifestEntry.model_validate(values)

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

    def test_round_trip(self, values: Values) -> None:
        values["override"] = "custom/planner.md"
        entry = ManifestEntry.model_validate(values)
        assert ManifestEntry.model_validate(entry.model_dump(mode="json")) == entry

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
