from __future__ import annotations

# Standard library imports
from typing import Dict, List

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.engine.managed.file.exception import SEManagedFileInvalidPath
from hscaffold.model.engine.managed.manifest.entry.enums import ManifestOwner
from hscaffold.model.engine.managed.manifest.entry.exception import (
    SEManifestEntryInvalidHash,
    SEManifestEntryInvalidTeamEntry,
)
from hscaffold.model.engine.managed.manifest.exception import (
    SEInvalidManifestException,
    SEManifestDuplicatePath,
    SEManifestInvalidEngineVersion,
    SEManifestInvalidFiles,
    SEManifestInvalidManifestVersion,
    SEManifestInvalidRoot,
    SEManifestInvalidScope,
)
from hscaffold.model.engine.managed.manifest.manifest import Manifest

HASH = "sha256:" + "a" * 64


def an_entry(path: str = "agents/a.md", file_hash: str = HASH) -> Dict[str, JsonValue]:
    return {"path": path, "tool": "claude-code", "kind": "agent", "template": "agents/a.md.j2", "hash": file_hash}


def a_team_entry(path: str) -> Dict[str, JsonValue]:
    return {"path": path, "tool": "team", "kind": "agent", "template": "none", "hash": HASH, "owner": "team"}


def a_mixed_manifest() -> Manifest:
    files: List[JsonValue] = [
        a_team_entry("agents/own-b.md"),
        an_entry("agents/b.md"),
        a_team_entry("agents/own-a.md"),
        an_entry("agents/a.md"),
    ]
    return Manifest.model_validate(a_manifest(files=files))


def a_manifest(**changes: JsonValue) -> Dict[str, JsonValue]:
    values: Dict[str, JsonValue] = {
        "manifest-version": 1,
        "engine-version": "0.1.0",
        "scope": "project",
        "root": ".claude",
        "files": [an_entry()],
    }
    values.update(changes)
    return values


class TestManifest:
    def test_defaults(self) -> None:
        assert all(field.is_required() for field in Manifest.model_fields.values())
        assert Manifest.CURRENT_VERSION == 1
        assert Manifest.SUPPORTED_VERSIONS == (1,)

    def test_full_valid_construction(self) -> None:
        manifest = Manifest.model_validate(a_manifest(**{"engine-version": " 0.1.0 "}))
        assert manifest.manifest_version == 1
        assert manifest.engine_version == "0.1.0"
        assert manifest.scope is AiToolScope.PROJECT
        assert manifest.root == ".claude"
        assert [entry.path for entry in manifest.files] == ["agents/a.md"]

    @pytest.mark.parametrize(
        ("field", "exception"),
        [
            ("manifest-version", SEManifestInvalidManifestVersion),
            ("engine-version", SEManifestInvalidEngineVersion),
            ("scope", SEManifestInvalidScope),
            ("root", SEManifestInvalidRoot),
            ("files", SEManifestInvalidFiles),
        ],
    )
    def test_none_becomes_the_default(self, field: str, exception: type) -> None:
        with pytest.raises(exception):
            Manifest.model_validate(a_manifest(**{field: None}))

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("manifest-version", 2, SEManifestInvalidManifestVersion),
            ("manifest-version", 0, SEManifestInvalidManifestVersion),
            ("manifest-version", True, SEManifestInvalidManifestVersion),
            ("manifest-version", "1", SEManifestInvalidManifestVersion),
            ("engine-version", "", SEManifestInvalidEngineVersion),
            ("engine-version", "   ", SEManifestInvalidEngineVersion),
            ("scope", "user", SEManifestInvalidScope),
            ("root", "", SEManifestInvalidRoot),
            ("root", ".claude\\agents", SEManifestInvalidRoot),
            ("files", "agents/a.md", SEManifestInvalidFiles),
            ("files", {"path": "a"}, SEManifestInvalidFiles),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: type) -> None:
        with pytest.raises(exception):
            Manifest.model_validate(a_manifest(**{field: value}))

    def test_every_field_exception_is_an_invalid_manifest_exception(self) -> None:
        with pytest.raises(SEInvalidManifestException):
            Manifest.model_validate(a_manifest(scope="user"))

    def test_a_refused_manifest_version_names_the_field_and_the_value(self) -> None:
        with pytest.raises(SEManifestInvalidManifestVersion) as error:
            Manifest.model_validate(a_manifest(**{"manifest-version": 2}))
        assert error.value.cause == "Invalid manifest-version: 2."
        assert error.value.action.startswith("Must be")

    @pytest.mark.parametrize("scope", ["project", "global"])
    def test_both_scopes_are_accepted(self, scope: str) -> None:
        assert Manifest.model_validate(a_manifest(scope=scope)).scope is AiToolScope(scope)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            Manifest.model_validate(a_manifest(token="secret"))

    def test_snake_case_keys_are_not_read(self) -> None:
        values = a_manifest()
        values["manifest_version"] = values.pop("manifest-version")
        with pytest.raises(ValidationError):
            Manifest.model_validate(values)

    def test_round_trip(self) -> None:
        manifest = Manifest.model_validate(a_manifest())
        dumped = manifest.model_dump(mode="json", by_alias=True)
        assert set(dumped) == {"manifest-version", "engine-version", "scope", "root", "files"}
        assert Manifest.model_validate(dumped) == manifest

    def test_two_entries_with_one_path_are_refused(self) -> None:
        files: List[JsonValue] = [an_entry("agents/a.md"), an_entry("agents/b.md"), an_entry("agents/a.md")]
        with pytest.raises(SEManifestDuplicatePath) as error:
            Manifest.model_validate(a_manifest(files=files))
        assert "files[].path" in error.value.cause
        assert "agents/a.md" in error.value.cause

    def test_an_entry_outside_the_root_is_refused_unwrapped(self) -> None:
        with pytest.raises(SEManagedFileInvalidPath):
            Manifest.model_validate(a_manifest(files=[an_entry("../x")]))

    def test_an_entry_with_a_malformed_hash_is_refused_unwrapped(self) -> None:
        with pytest.raises(SEManifestEntryInvalidHash):
            Manifest.model_validate(a_manifest(files=[an_entry(file_hash="sha256:XYZ")]))

    def test_a_listed_path_is_managed(self) -> None:
        assert Manifest.model_validate(a_manifest()).is_managed("agents/a.md") is True

    @pytest.mark.parametrize("path", ["agents/b.md", "agents", "agents/a.m", "agents/a.md/x", "./agents/a.md", ""])
    def test_a_path_not_listed_is_not_managed(self, path: str) -> None:
        assert Manifest.model_validate(a_manifest()).is_managed(path) is False

    def test_entry_returns_the_listed_entry_or_none(self) -> None:
        manifest = Manifest.model_validate(a_manifest())
        found = manifest.entry("agents/a.md")
        assert found is not None
        assert found.hash == HASH
        assert manifest.entry("agents/b.md") is None

    def test_files_keep_their_order(self) -> None:
        files: List[JsonValue] = [an_entry("agents/b.md"), an_entry("agents/a.md")]
        manifest = Manifest.model_validate(a_manifest(files=files))
        assert [entry.path for entry in manifest.files] == ["agents/b.md", "agents/a.md"]

    def test_a_manifest_written_without_owners_reads_as_the_engine_s(self) -> None:
        files: List[JsonValue] = [an_entry("agents/a.md"), an_entry("agents/b.md")]
        manifest = Manifest.model_validate(a_manifest(files=files))
        assert manifest.manifest_version == 1
        assert [entry.owner for entry in manifest.files] == [ManifestOwner.ENGINE, ManifestOwner.ENGINE]
        assert manifest.engine_files == manifest.files
        assert manifest.team_files == []
        assert manifest.is_team_owned("agents/a.md") is False

    def test_engine_files_are_the_engine_s_entries_in_manifest_order(self) -> None:
        assert [entry.path for entry in a_mixed_manifest().engine_files] == ["agents/b.md", "agents/a.md"]

    def test_team_files_are_the_team_s_entries_in_manifest_order(self) -> None:
        assert [entry.path for entry in a_mixed_manifest().team_files] == ["agents/own-b.md", "agents/own-a.md"]

    def test_a_team_owned_path_is_team_owned_and_managed(self) -> None:
        manifest = a_mixed_manifest()
        assert manifest.is_team_owned("agents/own-a.md") is True
        assert manifest.is_managed("agents/own-a.md") is True

    @pytest.mark.parametrize(
        "path", ["agents/a.md", "agents/c.md", "agents", "agents/own-a.m", "./agents/own-a.md", ""]
    )
    def test_any_other_path_is_not_team_owned(self, path: str) -> None:
        assert a_mixed_manifest().is_team_owned(path) is False

    def test_the_owners_survive_a_round_trip(self) -> None:
        manifest = a_mixed_manifest()
        assert Manifest.model_validate(manifest.model_dump(mode="json", by_alias=True)) == manifest

    def test_a_team_entry_with_an_engine_template_is_refused_unwrapped(self) -> None:
        entry = a_team_entry("agents/own-a.md")
        entry["template"] = "agents/a.md.j2"
        with pytest.raises(SEManifestEntryInvalidTeamEntry):
            Manifest.model_validate(a_manifest(files=[entry]))
