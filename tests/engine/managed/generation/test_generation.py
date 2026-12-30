from __future__ import annotations

import json
import logging
from pathlib import Path
from typing import Dict, List, Tuple, Type

import pytest
from pydantic import JsonValue

from hscaffold.core.exception.base_exceptions import SEException
from hscaffold.core.file.text.text import TextFile
from hscaffold.engine.managed.exception import SEGenerationFileUnwritable
from hscaffold.engine.managed.file.manifest.manifest import ManifestFile
from hscaffold.engine.managed.generation.generation import Generation
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.core.file.enums import ManagedFileKind
from hscaffold.model.engine.managed.file.exception import SEManagedFileInvalidPath
from hscaffold.model.engine.managed.file.file import ManagedFile
from hscaffold.model.engine.managed.manifest.entry.exception import SEManifestEntryInvalidHash
from hscaffold.model.engine.managed.manifest.exception import SEManifestDuplicatePath, SEManifestInvalidManifestVersion

VERSION = "1.2.3"
KINDS = {"a/one.md": "rule", "b.md": "agent", "c.md": "skill", "z/deep/d.md": "hook"}


def a_file(path: str, content: bytes) -> Tuple[ManagedFile, bytes]:
    kind = KINDS.get(path, "rule")
    return (
        ManagedFile.model_validate(
            {"path": path, "tool": "claude", "kind": ManagedFileKind(kind), "template": f"{kind}/{path}.j2"}
        ),
        content,
    )


def three_files() -> List[Tuple[ManagedFile, bytes]]:
    return [a_file("z/deep/d.md", b"deep\n"), a_file("b.md", b"bee\n"), a_file("a/one.md", b"one\n")]


def stats(root: Path, paths: List[str]) -> Dict[str, Tuple[bytes, int]]:
    return {p: ((root / p).read_bytes(), (root / p).stat().st_mtime_ns) for p in paths}


def manifest_json(root: Path) -> Dict[str, JsonValue]:
    return json.loads((root / ".hscaffold" / "manifest.json").read_text(encoding="utf-8"))


def manifest_files(root: Path) -> List[Dict[str, str]]:
    files = manifest_json(root)["files"]
    assert isinstance(files, list)
    entries: List[Dict[str, str]] = []
    for item in files:
        assert isinstance(item, dict)
        entries.append({key: str(value) for key, value in item.items()})
    return entries


def entry_dict(path: str, digest: str) -> Dict[str, str]:
    return {"path": path, "tool": "claude", "kind": "rule", "template": "rule/x.j2", "hash": digest}


GOOD_HASH = TextFile().digest(b"x")


def team_entry(path: str, content: bytes) -> Dict[str, str]:
    digest = TextFile().digest(content)
    return {"path": path, "tool": "team", "kind": "agent", "template": "none", "hash": digest, "owner": "team"}


def write_manifest(root: Path, entries: List[Dict[str, str]]) -> None:
    data = {"manifest-version": 1, "engine-version": VERSION, "scope": "project", "root": ".", "files": entries}
    path = root / ".hscaffold" / "manifest.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, sort_keys=True, indent=2) + "\n", encoding="utf-8")


class TestGeneration:
    def generation(self, root: Path, scope: AiToolScope = AiToolScope.PROJECT) -> Generation:
        return Generation(root, scope, VERSION)

    def failing_batch(self) -> List[Tuple[ManagedFile, bytes]]:
        return [a_file("a/one.md", b"one\n"), a_file("b.md", b"new bee\n"), a_file("c.md", b"cee\n")]

    def test_files_are_written_with_exactly_the_given_bytes(self, tmp_path: Path) -> None:
        self.generation(tmp_path).generate(three_files())
        assert (tmp_path / "a" / "one.md").read_bytes() == b"one\n"
        assert (tmp_path / "b.md").read_bytes() == b"bee\n"
        assert (tmp_path / "z" / "deep" / "d.md").read_bytes() == b"deep\n"

    def test_the_manifest_lists_each_file_sorted_by_path(self, tmp_path: Path) -> None:
        self.generation(tmp_path).generate(three_files())
        files = manifest_files(tmp_path)
        assert [f["path"] for f in files] == ["a/one.md", "b.md", "z/deep/d.md"]
        assert files[1]["tool"] == "claude"
        assert files[1]["kind"] == "agent"
        assert files[1]["template"] == "agent/b.md.j2"
        assert files[1]["hash"] == TextFile().digest(b"bee\n")
        assert files[0]["hash"] == TextFile().digest(b"one\n")

    def test_the_manifest_header_holds_version_scope_and_root(self, tmp_path: Path) -> None:
        self.generation(tmp_path).generate(three_files())
        data = manifest_json(tmp_path)
        assert data["manifest-version"] == 1
        assert data["engine-version"] == VERSION
        assert data["scope"] == "project"
        assert data["root"] == "."

    def test_the_returned_manifest_is_the_one_on_disk(self, tmp_path: Path) -> None:
        manifest = self.generation(tmp_path).generate(three_files())
        assert manifest == ManifestFile().read(tmp_path)

    def test_the_global_scope_is_written_in_its_own_root(self, tmp_path: Path) -> None:
        home = tmp_path / "home"
        home.mkdir()
        manifest = self.generation(home, AiToolScope.GLOBAL).generate(three_files())
        assert manifest_json(home)["scope"] == "global"
        assert manifest.scope == AiToolScope.GLOBAL
        assert (home / "b.md").read_bytes() == b"bee\n"

    def test_a_second_run_leaves_every_file_and_the_manifest_untouched(self, tmp_path: Path) -> None:
        paths = ["a/one.md", "b.md", "z/deep/d.md", ".hscaffold/manifest.json"]
        self.generation(tmp_path).generate(three_files())
        before = stats(tmp_path, paths)
        self.generation(tmp_path).generate(three_files())
        assert stats(tmp_path, paths) == before

    def test_a_third_run_with_one_changed_file_rewrites_only_that_file(self, tmp_path: Path) -> None:
        self.generation(tmp_path).generate(three_files())
        others = ["a/one.md", "z/deep/d.md"]
        before = stats(tmp_path, others)
        changed = [a_file("z/deep/d.md", b"deep\n"), a_file("b.md", b"new bee\n"), a_file("a/one.md", b"one\n")]
        manifest = self.generation(tmp_path).generate(changed)
        assert stats(tmp_path, others) == before
        assert (tmp_path / "b.md").read_bytes() == b"new bee\n"
        changed_entry = manifest.entry("b.md")
        kept_entry = manifest.entry("a/one.md")
        assert changed_entry is not None
        assert kept_entry is not None
        assert changed_entry.hash == TextFile().digest(b"new bee\n")
        assert kept_entry.hash == TextFile().digest(b"one\n")

    def test_a_file_the_team_wrote_is_left_alone_and_not_managed(self, tmp_path: Path) -> None:
        mine = tmp_path / "notes" / "mine.md"
        mine.parent.mkdir()
        mine.write_bytes(b"mine\n")
        before = stats(tmp_path, ["notes/mine.md"])
        manifest = self.generation(tmp_path).generate(three_files())
        assert stats(tmp_path, ["notes/mine.md"]) == before
        assert manifest.is_managed("notes/mine.md") is False
        assert manifest.is_managed("b.md") is True

    def test_earlier_entries_outside_the_batch_are_kept_and_same_paths_replaced(self, tmp_path: Path) -> None:
        first = self.generation(tmp_path).generate(three_files())
        old_one = first.entry("a/one.md")
        old_deep = first.entry("z/deep/d.md")
        manifest = self.generation(tmp_path).generate([a_file("b.md", b"changed\n"), a_file("c.md", b"cee\n")])
        replaced = manifest.entry("b.md")
        assert [e.path for e in manifest.files] == ["a/one.md", "b.md", "c.md", "z/deep/d.md"]
        assert manifest.entry("a/one.md") == old_one
        assert manifest.entry("z/deep/d.md") == old_deep
        assert replaced is not None
        assert replaced.hash == TextFile().digest(b"changed\n")

    @pytest.mark.parametrize(
        ("changes", "error", "field"),
        [
            pytest.param({"manifest-version": 2}, SEManifestInvalidManifestVersion, "manifest-version", id="version"),
            pytest.param({"files": [entry_dict("../x.md", GOOD_HASH)]}, SEManagedFileInvalidPath, "path", id="path"),
            pytest.param(
                {"files": [entry_dict("x.md", GOOD_HASH), entry_dict("x.md", GOOD_HASH)]},
                SEManifestDuplicatePath,
                "files[].path",
                id="duplicate",
            ),
            pytest.param({"files": [entry_dict("x.md", "sha256:bad")]}, SEManifestEntryInvalidHash, "hash", id="hash"),
        ],
    )
    def test_a_bad_manifest_in_place_is_refused_and_nothing_is_written(
        self, tmp_path: Path, changes: Dict[str, JsonValue], error: Type[SEException], field: str
    ) -> None:
        data: Dict[str, JsonValue] = {
            "manifest-version": 1,
            "engine-version": "0.1.0",
            "scope": "project",
            "root": ".",
            "files": [],
        }
        data.update(changes)
        manifest_path = tmp_path / ".hscaffold" / "manifest.json"
        manifest_path.parent.mkdir()
        manifest_path.write_text(json.dumps(data), encoding="utf-8")
        before = manifest_path.read_bytes()
        with pytest.raises(error) as raised:
            self.generation(tmp_path).generate(three_files())
        assert str(raised.value.cause).startswith(str(manifest_path))
        assert field in str(raised.value.cause)
        assert not (tmp_path / "b.md").exists()
        assert not (tmp_path / "a").exists()
        assert manifest_path.read_bytes() == before

    def test_a_batch_with_two_files_of_one_path_is_refused_and_nothing_is_written(self, tmp_path: Path) -> None:
        batch = [a_file("b.md", b"one\n"), a_file("b.md", b"two\n")]
        with pytest.raises(SEManifestDuplicatePath):
            self.generation(tmp_path).generate(batch)
        assert not (tmp_path / "b.md").exists()
        assert not (tmp_path / ".hscaffold").exists()

    def test_a_failure_halfway_removes_what_was_created_and_no_manifest(self, tmp_path: Path) -> None:
        (tmp_path / "c.md").mkdir()
        with pytest.raises(SEGenerationFileUnwritable):
            self.generation(tmp_path).generate(self.failing_batch())
        assert not (tmp_path / "a").exists()
        assert not (tmp_path / "b.md").exists()
        assert (tmp_path / "c.md").is_dir()
        assert not (tmp_path / ".hscaffold" / "manifest.json").exists()

    def test_a_failure_halfway_keeps_a_manifest_that_matches_the_disk(self, tmp_path: Path) -> None:
        self.generation(tmp_path).generate([a_file("b.md", b"old bee\n")])
        (tmp_path / "c.md").mkdir()
        with pytest.raises(SEGenerationFileUnwritable):
            self.generation(tmp_path).generate(self.failing_batch())
        assert not (tmp_path / "a").exists()
        assert (tmp_path / "b.md").read_bytes() == b"new bee\n"
        manifest = ManifestFile().read(tmp_path)
        assert manifest is not None
        assert [e.path for e in manifest.files] == ["b.md"]
        for entry in manifest.files:
            assert entry.hash == TextFile().digest((tmp_path / entry.path).read_bytes())

    @pytest.mark.parametrize(
        "on_disk",
        [pytest.param(b"team bee\n", id="as-listed"), pytest.param(b"edited by the team\n", id="edited")],
    )
    def test_a_team_owned_file_in_the_batch_keeps_its_bytes_and_entry(self, tmp_path: Path, on_disk: bytes) -> None:
        entry = team_entry("b.md", b"team bee\n")
        write_manifest(tmp_path, [entry])
        (tmp_path / "b.md").write_bytes(on_disk)
        before = stats(tmp_path, ["b.md"])
        self.generation(tmp_path).generate([a_file("b.md", b"engine bee\n"), a_file("c.md", b"cee\n")])
        assert stats(tmp_path, ["b.md"]) == before
        assert [f for f in manifest_files(tmp_path) if f["path"] == "b.md"] == [entry]
        assert (tmp_path / "c.md").read_bytes() == b"cee\n"

    def test_a_missing_team_owned_file_of_the_batch_is_not_created(self, tmp_path: Path) -> None:
        entry = team_entry("b.md", b"team bee\n")
        write_manifest(tmp_path, [entry])
        self.generation(tmp_path).generate([a_file("b.md", b"engine bee\n")])
        assert not (tmp_path / "b.md").exists()
        assert manifest_files(tmp_path) == [entry]

    def test_a_skipped_team_owned_file_is_logged_as_a_warning(
        self, tmp_path: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        write_manifest(tmp_path, [team_entry("b.md", b"team bee\n")])
        (tmp_path / "b.md").write_bytes(b"team bee\n")
        with caplog.at_level(logging.WARNING):
            self.generation(tmp_path).generate([a_file("b.md", b"engine bee\n")])
        warnings = [r.getMessage() for r in caplog.records if r.levelno == logging.WARNING]
        assert any("b.md" in message for message in warnings)

    def test_team_owned_entries_outside_the_batch_are_kept(self, tmp_path: Path) -> None:
        entry = team_entry("notes/mine.md", b"mine\n")
        write_manifest(tmp_path, [entry])
        (tmp_path / "notes").mkdir()
        (tmp_path / "notes" / "mine.md").write_bytes(b"mine\n")
        before = stats(tmp_path, ["notes/mine.md"])
        manifest = self.generation(tmp_path).generate(three_files())
        assert stats(tmp_path, ["notes/mine.md"]) == before
        assert [f for f in manifest_files(tmp_path) if f["path"] == "notes/mine.md"] == [entry]
        assert [e.path for e in manifest.files] == ["a/one.md", "b.md", "notes/mine.md", "z/deep/d.md"]
