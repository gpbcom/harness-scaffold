from __future__ import annotations

from typing import Dict, Type, Union

import pytest
from pydantic import ValidationError

from hscaffold.models.managed.enums import ManagedFileKind
from hscaffold.models.managed.managed_files.exceptions import (
    SEInvalidManagedFileException,
    SEManagedFileInvalidKind,
    SEManagedFileInvalidPath,
)
from hscaffold.models.managed.manifests.entries.exceptions import (
    SEInvalidManifestEntryException,
    SEManifestEntryInvalidHash,
)
from hscaffold.models.managed.manifests.entries.manifest_entry import ManifestEntry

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

    def test_defaults(self, values: Values) -> None:
        entry = ManifestEntry.model_validate(values)
        assert entry.override is None
        assert ManifestEntry.model_fields["hash"].is_required()

    def test_full_valid_construction(self, values: Values) -> None:
        values["override"] = "custom/planner.md"
        entry = ManifestEntry.model_validate(values)
        assert entry.path == ".claude/agents/planner.md"
        assert entry.tool == "claude-code"
        assert entry.kind is ManagedFileKind.AGENT
        assert entry.template == "agents/planner.md.j2"
        assert entry.hash == GOOD_HASH
        assert entry.override == "custom/planner.md"

    def test_none_becomes_the_default(self, values: Values) -> None:
        values["override"] = None
        assert ManifestEntry.model_validate(values).override is None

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
