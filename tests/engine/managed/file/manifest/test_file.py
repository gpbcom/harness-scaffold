from __future__ import annotations

# Standard library imports
import json
from pathlib import Path
from typing import Dict, List, Type

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.core.exception import SEException
from hscaffold.engine.managed.exception import (
    SEManifestFileMissing,
    SEManifestFileUnparsable,
    SEManifestFileUnreadable,
    SEManifestFileUnwritable,
)
from hscaffold.engine.managed.file.manifest.manifest import ManifestFile
from hscaffold.model.core.config.harness_section import HarnessSection
from hscaffold.model.engine.managed.file.exception import SEManagedFileInvalidPath
from hscaffold.model.engine.managed.manifest.entry.exception import SEManifestEntryInvalidHash
from hscaffold.model.engine.managed.manifest.exception import (
    SEInvalidManifestException,
    SEManifestDuplicatePath,
    SEManifestInvalidManifestVersion,
)
from hscaffold.model.engine.managed.manifest.manifest import Manifest

HASH_A = "sha256:" + "a" * 64
HASH_B = "sha256:" + "b" * 64


def an_entry(path: str, hash_value: str = HASH_A, override: str = "") -> Dict[str, str]:
    entry = {"path": path, "tool": "claude-code", "kind": "agent", "template": "claude-code/agents/x@0.1.0"}
    entry["hash"] = hash_value
    if override:
        entry["override"] = override
    return entry


def a_team_entry(path: str, hash_value: str = HASH_A) -> Dict[str, str]:
    entry = {"path": path, "tool": "team", "kind": "agent", "template": "none", "owner": "team"}
    entry["hash"] = hash_value
    return entry


def a_manifest_data(files: List[Dict[str, str]]) -> Dict[str, JsonValue]:
    return {
        "manifest-version": 1,
        "engine-version": "0.1.0",
        "scope": "project",
        "root": ".",
        "files": [dict(entry) for entry in files],
    }


def a_manifest(files: List[Dict[str, str]]) -> Manifest:
    return Manifest.model_validate(a_manifest_data(files))


def walk_keys(value: JsonValue) -> List[str]:
    keys: List[str] = []
    if isinstance(value, dict):
        for key, child in value.items():
            keys.append(key)
            keys.extend(walk_keys(child))
    elif isinstance(value, list):
        for child in value:
            keys.extend(walk_keys(child))
    return keys


def sorted_at_every_level(value: JsonValue) -> bool:
    if isinstance(value, dict):
        return list(value) == sorted(value) and all(sorted_at_every_level(child) for child in value.values())
    if isinstance(value, list):
        return all(sorted_at_every_level(child) for child in value)
    return True


class TestManifestFile:
    def test_the_location_is_the_hscaffold_folder_of_the_scope_root(self, tmp_path: Path) -> None:
        assert ManifestFile().location(tmp_path) == tmp_path / ".hscaffold" / "manifest.json"

    def test_read_returns_none_when_the_file_is_absent(self, tmp_path: Path) -> None:
        assert ManifestFile().read(tmp_path) is None

    def test_read_returns_the_saved_manifest(self, tmp_path: Path) -> None:
        manifest = a_manifest([an_entry("a.md")])
        manifest_file = ManifestFile()
        manifest_file.save(manifest, manifest_file.location(tmp_path))
        assert manifest_file.read(tmp_path) == manifest

    def test_the_keys_are_sorted_at_every_level(self) -> None:
        text = ManifestFile().to_json(a_manifest([an_entry("a.md", override="o.md")]))
        assert sorted_at_every_level(json.loads(text))

    def test_the_entries_are_sorted_by_path_even_when_given_unsorted(self) -> None:
        text = ManifestFile().to_json(a_manifest([an_entry("z.md"), an_entry("a.md", HASH_B), an_entry("m.md")]))
        assert [entry["path"] for entry in json.loads(text)["files"]] == ["a.md", "m.md", "z.md"]

    def test_override_is_left_out_when_none(self) -> None:
        text = ManifestFile().to_json(a_manifest([an_entry("a.md")]))
        assert "override" not in json.loads(text)["files"][0]

    def test_the_text_ends_with_one_newline_and_holds_no_carriage_return(self) -> None:
        text = ManifestFile().to_json(a_manifest([an_entry("a.md")]))
        assert text.endswith("}\n")
        assert not text.endswith("\n\n")
        assert "\r" not in text

    def test_a_saved_manifest_parses_back_equal(self, tmp_path: Path) -> None:
        manifest = a_manifest([an_entry("a.md", HASH_B, "o.md"), an_entry("b.md")])
        path = tmp_path / ".hscaffold" / "manifest.json"
        manifest_file = ManifestFile()
        manifest_file.save(manifest, path)
        assert manifest_file.parse(path) == manifest

    def test_the_bytes_on_disk_are_utf_8_without_a_byte_order_mark_or_carriage_return(self, tmp_path: Path) -> None:
        path = tmp_path / ".hscaffold" / "manifest.json"
        ManifestFile().save(a_manifest([an_entry("é.md")]), path)
        data = path.read_bytes()
        assert not data.startswith(b"\xef\xbb\xbf")
        assert b"\r" not in data
        assert data.decode("utf-8").endswith("\n")

    def test_save_creates_the_hscaffold_folder(self, tmp_path: Path) -> None:
        path = ManifestFile().location(tmp_path)
        ManifestFile().save(a_manifest([]), path)
        assert path.is_file()

    def test_save_returns_true_then_false_and_changes_nothing_on_a_second_write(self, tmp_path: Path) -> None:
        path = ManifestFile().location(tmp_path)
        manifest_file = ManifestFile()
        assert manifest_file.save(a_manifest([an_entry("a.md")]), path) is True
        before_bytes = path.read_bytes()
        before_mtime = path.stat().st_mtime_ns
        assert manifest_file.save(a_manifest([an_entry("a.md")]), path) is False
        assert path.read_bytes() == before_bytes
        assert path.stat().st_mtime_ns == before_mtime

    def test_a_missing_file_is_refused(self, tmp_path: Path) -> None:
        with pytest.raises(SEManifestFileMissing):
            ManifestFile().parse(tmp_path / "manifest.json")
        assert list(tmp_path.iterdir()) == []

    def test_a_folder_at_the_path_is_unreadable(self, tmp_path: Path) -> None:
        path = tmp_path / "manifest.json"
        path.mkdir()
        with pytest.raises(SEManifestFileUnreadable):
            ManifestFile().parse(path)
        assert list(tmp_path.iterdir()) == [path]

    def test_bytes_that_are_not_utf_8_are_unreadable(self, tmp_path: Path) -> None:
        path = tmp_path / "manifest.json"
        path.write_bytes(b"\xff\xfe\x00{")
        with pytest.raises(SEManifestFileUnreadable):
            ManifestFile().parse(path)
        assert path.read_bytes() == b"\xff\xfe\x00{"
        assert list(tmp_path.iterdir()) == [path]

    def test_text_that_is_not_json_is_unparsable(self, tmp_path: Path) -> None:
        path = tmp_path / "manifest.json"
        path.write_text("not json", encoding="utf-8")
        with pytest.raises(SEManifestFileUnparsable):
            ManifestFile().parse(path)
        assert path.read_bytes() == b"not json"
        assert list(tmp_path.iterdir()) == [path]

    @pytest.mark.parametrize(
        ("mutation", "error_class", "field"),
        [
            ({"manifest-version": 2}, SEManifestInvalidManifestVersion, "manifest-version"),
            ({"files": [an_entry("../outside.md")]}, SEManagedFileInvalidPath, "path"),
            ({"files": [an_entry("a.md"), an_entry("a.md")]}, SEManifestDuplicatePath, "files[].path"),
            ({"files": [an_entry("a.md", "sha256:xyz")]}, SEManifestEntryInvalidHash, "hash"),
            ({"engine-version": None}, SEInvalidManifestException, "engine-version"),
        ],
    )
    def test_an_invalid_manifest_is_refused_naming_the_file_and_the_field(
        self, tmp_path: Path, mutation: Dict[str, JsonValue], error_class: Type[SEException], field: str
    ) -> None:
        data = a_manifest_data([an_entry("a.md")])
        data.update(mutation)
        if data["engine-version"] is None:
            del data["engine-version"]
        path = tmp_path / "manifest.json"
        text = json.dumps(data)
        path.write_text(text, encoding="utf-8")
        with pytest.raises(error_class) as raised:
            ManifestFile().parse(path)
        assert type(raised.value) is error_class
        assert raised.value.cause.startswith(str(path))
        assert field in raised.value.cause
        assert path.read_text(encoding="utf-8") == text
        assert list(tmp_path.iterdir()) == [path]

    def test_no_key_of_a_full_manifest_is_a_credential(self) -> None:
        text = ManifestFile().to_json(a_manifest([an_entry("a.md", override="o.md")]))
        keys = walk_keys(json.loads(text))
        assert "override" in keys
        assert [key for key in keys if HarnessSection.is_credential(key)] == []

    def test_saving_under_a_parent_that_is_a_file_is_unwritable(self, tmp_path: Path) -> None:
        parent = tmp_path / ".hscaffold"
        parent.write_text("a file", encoding="utf-8")
        with pytest.raises(SEManifestFileUnwritable):
            ManifestFile().save(a_manifest([]), parent / "manifest.json")

    def test_an_engine_entry_is_written_without_an_owner(self) -> None:
        text = ManifestFile().to_json(a_manifest([an_entry("a.md"), an_entry("b.md", override="o.md")]))
        assert [entry for entry in json.loads(text)["files"] if "owner" in entry] == []

    def test_a_team_entry_is_written_with_its_owner(self) -> None:
        text = ManifestFile().to_json(a_manifest([an_entry("a.md"), a_team_entry("t.md")]))
        entries = {entry["path"]: entry for entry in json.loads(text)["files"]}
        assert entries["t.md"]["owner"] == "team"
        assert "owner" not in entries["a.md"]

    def test_a_manifest_without_owners_parses_and_saves_as_the_same_bytes(self, tmp_path: Path) -> None:
        path = tmp_path / "manifest.json"
        data = a_manifest_data([an_entry("a.md"), an_entry("b.md", HASH_B, "o.md")])
        path.write_text(json.dumps(data, sort_keys=True, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        before = path.read_bytes()
        manifest_file = ManifestFile()
        assert manifest_file.save(manifest_file.parse(path), path) is False
        assert path.read_bytes() == before

    def test_a_team_entry_round_trips(self, tmp_path: Path) -> None:
        manifest = a_manifest([an_entry("a.md"), a_team_entry("t.md", HASH_B)])
        path = tmp_path / "manifest.json"
        manifest_file = ManifestFile()
        manifest_file.save(manifest, path)
        parsed = manifest_file.parse(path)
        assert parsed == manifest
        assert parsed.is_team_owned("t.md") is True
        assert parsed.is_team_owned("a.md") is False
        assert manifest_file.save(parsed, path) is False
