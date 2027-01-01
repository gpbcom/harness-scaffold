from __future__ import annotations

# Standard library imports
import os
from pathlib import Path

# Standard library imports
from typing import Dict, List

# First-party imports
from hscaffold.engine.managed.override.override import OverrideFolder
from hscaffold.model.core.entry.text.text import TextEntry
from hscaffold.model.engine.managed.override.report import OverrideReport
from tests.engine.managed.override.override.helpers import EXTEND_HEADER, TARGET, snapshot, write_override


class TestOverrideFolderGeneration:
    def texts(self, entries: List[TextEntry]) -> Dict[str, str]:
        return {entry.key: entry.value for entry in entries}

    def test_a_replace_override_replaces_the_rendered_text(
        self, scope_root: Path, override_folder: OverrideFolder
    ) -> None:
        write_override(scope_root, TARGET, b"mine\n")
        report = override_folder.merge_all({TARGET: "plain\n", "other.md": "other\n"})
        assert isinstance(report, OverrideReport)
        assert self.texts(report.merged) == {TARGET: "mine\n", "other.md": "other\n"}
        assert report.applied == [TARGET]
        assert self.texts(report.skipped) == {}
        assert report.orphans == []

    def test_an_extend_override_appends_to_the_rendered_text(
        self, scope_root: Path, override_folder: OverrideFolder
    ) -> None:
        write_override(scope_root, TARGET, f"{EXTEND_HEADER}\nextra line\n".encode())
        report = override_folder.merge_all({TARGET: "plain\n"})
        merged = self.texts(report.merged)[TARGET]
        assert merged.startswith("plain\n")
        assert "extra line" in merged
        assert EXTEND_HEADER not in merged
        assert report.applied == [TARGET]

    def test_a_new_template_is_merged_again_and_overrides_are_never_touched(
        self, scope_root: Path, override_folder: OverrideFolder
    ) -> None:
        write_override(scope_root, TARGET, f"{EXTEND_HEADER}\nextra line\n".encode())
        write_override(scope_root, "notes.txt", b"my notes\n")
        before = snapshot(scope_root)
        override_folder.merge_all({TARGET: "v1\n", "notes.txt": "n1\n"})
        override_folder.merge_all({TARGET: "v1\n", "notes.txt": "n1\n"})
        report = override_folder.merge_all({TARGET: "v2\n", "notes.txt": "n2\n"})
        assert self.texts(report.merged)[TARGET].startswith("v2\n")
        assert "v1" not in self.texts(report.merged)[TARGET]
        assert self.texts(report.merged)["notes.txt"] == "my notes\n"
        assert snapshot(scope_root) == before

    def test_an_invalid_override_is_skipped_and_the_others_are_merged(
        self, scope_root: Path, override_folder: OverrideFolder
    ) -> None:
        write_override(scope_root, "bad.md", b"\xff\xfe bad")
        write_override(scope_root, "bad.json", b"{not json")
        write_override(scope_root, "good.md", b"good\n")
        report = override_folder.merge_all({"bad.md": "a\n", "bad.json": "{}\n", "good.md": "g\n", "plain.md": "p\n"})
        assert sorted(self.texts(report.skipped)) == ["bad.json", "bad.md"]
        assert "bad.md" in self.texts(report.skipped)["bad.md"]
        assert "bad.json" in self.texts(report.skipped)["bad.json"]
        assert "bad.md" not in self.texts(report.merged)
        assert "bad.json" not in self.texts(report.merged)
        assert self.texts(report.merged) == {"good.md": "good\n", "plain.md": "p\n"}
        assert report.applied == ["good.md"]

    def test_an_override_with_no_rendered_target_is_an_orphan_and_stays(
        self, scope_root: Path, override_folder: OverrideFolder
    ) -> None:
        path = write_override(scope_root, "gone/old.md", b"old\n")
        report = override_folder.merge_all({TARGET: "plain\n"})
        assert report.orphans == ["gone/old.md"]
        assert "gone/old.md" not in self.texts(report.merged)
        assert path.read_bytes() == b"old\n"

    def test_orphans_compare_backslash_paths_as_posix(self, scope_root: Path, override_folder: OverrideFolder) -> None:
        write_override(scope_root, TARGET, b"mine\n")
        assert override_folder.orphans([".claude\\agents\\planner.md"]) == []
        assert override_folder.orphans([]) == [TARGET]

    def test_deleting_the_override_gives_the_plain_template_again(
        self, scope_root: Path, override_folder: OverrideFolder
    ) -> None:
        path = write_override(scope_root, TARGET, b"mine\n")
        assert self.texts(override_folder.merge_all({TARGET: "plain\n"}).merged)[TARGET] == "mine\n"
        os.remove(path)
        report = override_folder.merge_all({TARGET: "plain\n"})
        assert self.texts(report.merged)[TARGET] == "plain\n"
        assert TARGET not in report.applied

    def test_a_generation_creates_nothing_under_the_overrides_folder(
        self, scope_root: Path, override_folder: OverrideFolder
    ) -> None:
        write_override(scope_root, "a.md", b"a\n")
        before = snapshot(scope_root)
        override_folder.merge_all({"a.md": "x\n", "b.md": "y\n", "c/d.md": "z\n"})
        assert snapshot(scope_root) == before
        assert not (scope_root / ".hscaffold" / "overrides" / "b.md").exists()

    def test_a_missing_overrides_folder_stays_missing(self, scope_root: Path, override_folder: OverrideFolder) -> None:
        report = override_folder.merge_all({"b.md": "y\n"})
        assert self.texts(report.merged) == {"b.md": "y\n"}
        assert not (scope_root / ".hscaffold").exists()
