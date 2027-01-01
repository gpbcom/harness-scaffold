from __future__ import annotations

from pathlib import Path
from typing import Dict, List, Optional, Tuple

import pytest

from hscaffold.core.file.text.text import TextFile
from hscaffold.engine.managed.file.manifest.manifest import ManifestFile
from hscaffold.engine.managed.generation.generation import Generation
from hscaffold.engine.managed.override.override import OverrideFolder
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.core.entry.text.text import TextEntry
from hscaffold.model.core.file.enums import ManagedFileKind
from hscaffold.model.engine.managed.file.file import ManagedFile
from hscaffold.model.engine.managed.manifest.entry.entry import ManifestEntry
from hscaffold.model.engine.managed.manifest.manifest import Manifest
from hscaffold.model.engine.managed.override.report import OverrideReport
from hscaffold.model.module.lifecycle.change.enums import ChangeKind
from hscaffold.module.lifecycle.upgrade.diff.diff import UpgradeDiff

PATH = "rules/one.md"


def a_file(path: str, content: bytes) -> Tuple[ManagedFile, bytes]:
    file = ManagedFile.model_validate(
        {"path": path, "tool": "claude", "kind": ManagedFileKind.RULE, "template": f"rule/{path}.j2"}
    )
    return file, content


def generate(root: Path, files: Dict[str, bytes], version: str = "1.0.0") -> Manifest:
    generation = Generation(root, AiToolScope.PROJECT, version)
    return generation.generate([a_file(path, content) for path, content in files.items()])


def with_team(root: Path, manifest: Manifest, path: str, content: bytes) -> Manifest:
    target = root / path
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(content)
    entry = ManifestEntry.model_validate(
        {
            "path": path,
            "tool": "team",
            "kind": ManagedFileKind.RULE,
            "template": "none",
            "hash": TextFile().digest(content),
            "owner": "team",
        }
    )
    return manifest.model_copy(update={"files": [*manifest.files, entry]})


def snapshot(root: Path) -> Dict[str, Tuple[bytes, int]]:
    return {
        p.relative_to(root).as_posix(): (p.read_bytes(), p.stat().st_mtime_ns) for p in root.rglob("*") if p.is_file()
    }


class TestUpgradeDiff:
    @pytest.mark.parametrize(
        ("entry_content", "disk", "new", "applied", "kind", "reason"),
        [
            (b"old\n", b"new\n", b"new\n", False, ChangeKind.UNCHANGED, None),
            (None, b"new\n", b"new\n", False, ChangeKind.UNCHANGED, None),
            (None, None, b"new\n", False, ChangeKind.ADDED, UpgradeDiff.NEW_FILE),
            (None, b"mine\n", b"new\n", False, ChangeKind.DRIFTED, UpgradeDiff.NOT_MANAGED),
            (b"old\n", None, b"new\n", False, ChangeKind.CHANGED, UpgradeDiff.MISSING),
            (b"old\n", b"hand\n", b"new\n", False, ChangeKind.DRIFTED, UpgradeDiff.EDITED_BY_HAND),
            (b"old\n", b"old\n", b"new\n", False, ChangeKind.CHANGED, UpgradeDiff.TEMPLATE_CHANGED),
            (b"old\n", b"old\n", b"new\n", True, ChangeKind.CHANGED, UpgradeDiff.OVERRIDE_APPLIED),
        ],
    )
    def test_each_rendered_file_gets_the_change_of_its_row(
        self,
        tmp_path: Path,
        entry_content: Optional[bytes],
        disk: Optional[bytes],
        new: bytes,
        applied: bool,
        kind: ChangeKind,
        reason: Optional[str],
    ) -> None:
        manifest = generate(tmp_path, {PATH: entry_content}) if entry_content is not None else None
        target = tmp_path / PATH
        if disk is None:
            target.unlink(missing_ok=True)
        else:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(disk)
        overrides = (
            OverrideReport(merged=[TextEntry(key=PATH, value="new\n")], applied=[PATH]) if applied else OverrideReport()
        )
        preview = UpgradeDiff(tmp_path).compare(AiToolScope.PROJECT, [a_file(PATH, new)], overrides, manifest, "2.0.0")
        assert [(change.path, change.kind, change.reason) for change in preview.changes] == [(PATH, kind, reason)]

    @pytest.mark.parametrize(
        ("disk", "kind", "reason"),
        [
            (b"gone\n", ChangeKind.REMOVED, UpgradeDiff.NO_LONGER_GENERATED),
            (None, ChangeKind.REMOVED, UpgradeDiff.NO_LONGER_GENERATED),
            (b"hand\n", ChangeKind.DRIFTED, UpgradeDiff.EDITED_BY_HAND),
        ],
    )
    def test_a_manifest_entry_that_is_not_rendered_is_removed_or_drifted(
        self, tmp_path: Path, disk: Optional[bytes], kind: ChangeKind, reason: str
    ) -> None:
        manifest = generate(tmp_path, {"gone.md": b"gone\n", PATH: b"new\n"})
        if disk is None:
            (tmp_path / "gone.md").unlink()
        else:
            (tmp_path / "gone.md").write_bytes(disk)
        preview = UpgradeDiff(tmp_path).compare(
            AiToolScope.PROJECT, [a_file(PATH, b"new\n")], OverrideReport(), manifest, "2.0.0"
        )
        changes = {change.path: change for change in preview.changes}
        assert (changes["gone.md"].kind, changes["gone.md"].reason) == (kind, reason)
        assert changes[PATH].kind == ChangeKind.UNCHANGED

    @pytest.mark.parametrize("disk", [b"mine\n", b"edited\n", None])
    def test_a_team_owned_entry_that_is_not_rendered_is_kept(self, tmp_path: Path, disk: Optional[bytes]) -> None:
        manifest = with_team(tmp_path, generate(tmp_path, {PATH: b"new\n"}), "rules/own.md", b"mine\n")
        if disk is None:
            (tmp_path / "rules/own.md").unlink()
        else:
            (tmp_path / "rules/own.md").write_bytes(disk)
        preview = UpgradeDiff(tmp_path).compare(
            AiToolScope.PROJECT, [a_file(PATH, b"new\n")], OverrideReport(), manifest, "2.0.0"
        )
        changes = {change.path: change for change in preview.changes}
        assert (changes["rules/own.md"].kind, changes["rules/own.md"].reason) == (
            ChangeKind.KEPT,
            UpgradeDiff.TEAM_OWNED,
        )
        assert preview.drifted == []

    @pytest.mark.parametrize("disk", [b"mine\n", b"edited since\n"])
    def test_a_rendered_path_that_is_team_owned_with_other_bytes_is_kept_as_a_clash(
        self, tmp_path: Path, disk: bytes
    ) -> None:
        manifest = with_team(tmp_path, generate(tmp_path, {}), PATH, b"mine\n")
        (tmp_path / PATH).write_bytes(disk)
        preview = UpgradeDiff(tmp_path).compare(
            AiToolScope.PROJECT, [a_file(PATH, b"new\n")], OverrideReport(), manifest, "2.0.0"
        )
        assert [(change.path, change.kind, change.reason) for change in preview.changes] == [
            (PATH, ChangeKind.KEPT, UpgradeDiff.TEAM_CLASH)
        ]

    def test_a_team_owned_file_identical_to_the_render_is_unchanged(self, tmp_path: Path) -> None:
        manifest = with_team(tmp_path, generate(tmp_path, {}), PATH, b"new\n")
        preview = UpgradeDiff(tmp_path).compare(
            AiToolScope.PROJECT, [a_file(PATH, b"new\n")], OverrideReport(), manifest, "2.0.0"
        )
        assert [(change.path, change.kind) for change in preview.changes] == [(PATH, ChangeKind.UNCHANGED)]

    def test_an_orphan_override_is_listed_under_the_overrides_folder(self, tmp_path: Path) -> None:
        preview = UpgradeDiff(tmp_path).compare(
            AiToolScope.PROJECT, [], OverrideReport(orphans=["rules/lost.md"]), None, "2.0.0"
        )
        expected = f"{OverrideFolder.DEFAULT_FOLDER}/rules/lost.md"
        assert [(change.path, change.kind, change.reason) for change in preview.changes] == [
            (expected, ChangeKind.ORPHAN, UpgradeDiff.NO_MANAGED_FILE)
        ]

    def test_the_preview_carries_the_scope_manifest_engines_and_overrides_kept(self, tmp_path: Path) -> None:
        manifest = generate(tmp_path, {PATH: b"old\n"}, version="1.0.0")
        overrides = OverrideReport(merged=[TextEntry(key=PATH, value="new\n")], applied=[PATH])
        preview = UpgradeDiff(tmp_path).compare(
            AiToolScope.PROJECT, [a_file(PATH, b"new\n")], overrides, manifest, "2.0.0"
        )
        assert preview.scope == AiToolScope.PROJECT
        assert preview.manifest == f"{ManifestFile.FOLDER_NAME}/{ManifestFile.FILE_NAME}"
        assert (preview.engine_from, preview.engine_to) == ("1.0.0", "2.0.0")
        assert preview.overrides_kept == 1

    def test_without_a_manifest_there_is_no_engine_to_upgrade_from(self, tmp_path: Path) -> None:
        preview = UpgradeDiff(tmp_path).compare(
            AiToolScope.PROJECT, [a_file(PATH, b"new\n")], OverrideReport(), None, "2.0.0"
        )
        assert preview.engine_from is None

    def test_changes_are_sorted_by_path(self, tmp_path: Path) -> None:
        files: List[Tuple[ManagedFile, bytes]] = [a_file("z.md", b"z\n"), a_file("a.md", b"a\n")]
        preview = UpgradeDiff(tmp_path).compare(AiToolScope.PROJECT, files, OverrideReport(), None, "2.0.0")
        assert [change.path for change in preview.changes] == ["a.md", "z.md"]

    def test_compare_writes_nothing(self, tmp_path: Path) -> None:
        manifest = generate(tmp_path, {PATH: b"old\n", "gone.md": b"gone\n"})
        (tmp_path / PATH).write_bytes(b"hand\n")
        before = snapshot(tmp_path)
        UpgradeDiff(tmp_path).compare(
            AiToolScope.PROJECT,
            [a_file(PATH, b"new\n"), a_file("added.md", b"x\n")],
            OverrideReport(orphans=["lost.md"]),
            manifest,
            "2.0.0",
        )
        assert snapshot(tmp_path) == before
