from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import Dict, List

# Third-party imports
import pytest

# First-party imports
from hscaffold.engine.managed.override.merge.folder import MergeBaseFolder
from hscaffold.engine.managed.override.override import OverrideFolder
from hscaffold.model.engine.managed.merge.merge import FileMerge
from hscaffold.model.module.lifecycle.root.roots import ScopeRoots
from hscaffold.module.lifecycle.upgrade.upgrade import Upgrade


class TestMerge:
    HEADER_MD = "<!-- hscaffold-override: three-way -->\n"
    HEADER_HASH = "# hscaffold-override: three-way\n"
    HEADER_JSON = "// hscaffold-override: three-way\n"

    def _override(self, root: Path, target: str, text: str) -> Path:
        file = root / ".hscaffold" / "overrides" / target
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_bytes(text.encode("utf-8"))
        return file

    def _base(self, root: Path, target: str, text: str) -> Path:
        file = root / MergeBaseFolder.DEFAULT_FOLDER / target
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_bytes(text.encode("utf-8"))
        return file

    def _upgrade(self, root: Path) -> Upgrade:
        return Upgrade(ScopeRoots(project=root, home=root / "home"), "1.0.0")

    def _merges(self, root: Path, raw: Dict[str, str]) -> List[FileMerge]:
        return self._upgrade(root).merges(root, OverrideFolder(root), raw)

    def _save(self, root: Path, raw: Dict[str, str]) -> List[str]:
        return self._upgrade(root).save_missing_bases(root, OverrideFolder(root), raw)

    def _snapshot(self, root: Path) -> Dict[str, bytes]:
        return {str(file.relative_to(root)): file.read_bytes() for file in sorted(root.rglob("*")) if file.is_file()}

    def test_no_override_gives_no_merge(self, tmp_path: Path) -> None:
        assert self._merges(tmp_path, {"CLAUDE.md": "a\n"}) == []

    @pytest.mark.parametrize(
        "header",
        ["<!-- hscaffold-override: replace -->\n", "<!-- hscaffold-override: extend -->\n", ""],
    )
    def test_a_replace_or_extend_override_gives_no_merge(self, tmp_path: Path, header: str) -> None:
        self._override(tmp_path, "CLAUDE.md", header + "mine\n")
        self._base(tmp_path, "CLAUDE.md", "old\n")
        assert self._merges(tmp_path, {"CLAUDE.md": "new\n"}) == []

    def test_a_three_way_override_with_no_base_gives_no_merge(self, tmp_path: Path) -> None:
        self._override(tmp_path, "CLAUDE.md", self.HEADER_MD + "mine\n")
        assert self._merges(tmp_path, {"CLAUDE.md": "new\n"}) == []

    def test_a_base_equal_to_the_raw_render_gives_no_merge(self, tmp_path: Path) -> None:
        self._override(tmp_path, "CLAUDE.md", self.HEADER_MD + "mine\n")
        self._base(tmp_path, "CLAUDE.md", "same\n")
        assert self._merges(tmp_path, {"CLAUDE.md": "same\n"}) == []

    def test_a_base_equal_to_the_raw_render_but_for_its_line_ends_gives_no_merge(self, tmp_path: Path) -> None:
        self._override(tmp_path, "CLAUDE.md", self.HEADER_MD + "mine\n")
        self._base(tmp_path, "CLAUDE.md", "one\r\ntwo\r\n")
        assert self._merges(tmp_path, {"CLAUDE.md": "one\ntwo\n"}) == []

    def test_an_older_base_gives_one_merge_of_the_override_and_the_raw_render(self, tmp_path: Path) -> None:
        self._override(tmp_path, "CLAUDE.md", self.HEADER_MD + "team\n")
        self._base(tmp_path, "CLAUDE.md", "old\n")
        merges = self._merges(tmp_path, {"CLAUDE.md": "new\n"})
        assert len(merges) == 1
        merge = merges[0]
        assert isinstance(merge, FileMerge)
        assert merge.path == "CLAUDE.md"
        assert merge.base_text == "old\n"
        assert merge.team_text == "team\n"
        assert merge.engine_text == "new\n"

    def test_the_merges_come_in_path_order(self, tmp_path: Path) -> None:
        for target in ["zeta.md", "alpha.md", "mid/beta.md"]:
            self._override(tmp_path, target, self.HEADER_MD + "team\n")
            self._base(tmp_path, target, "old\n")
        raw = {"zeta.md": "new\n", "alpha.md": "new\n", "mid/beta.md": "new\n"}
        assert [merge.path for merge in self._merges(tmp_path, raw)] == ["alpha.md", "mid/beta.md", "zeta.md"]

    def test_an_override_that_leaves_the_folder_is_skipped(self, tmp_path: Path) -> None:
        self._override(tmp_path, "ok.md", self.HEADER_MD + "team\n")
        self._base(tmp_path, "ok.md", "old\n")
        raw = {"../escape.md": "new\n", "ok.md": "new\n"}
        assert [merge.path for merge in self._merges(tmp_path, raw)] == ["ok.md"]

    def test_an_override_of_invalid_json_is_skipped(self, tmp_path: Path) -> None:
        self._override(tmp_path, "settings.json", self.HEADER_JSON + "{not json")
        self._base(tmp_path, "settings.json", "{}\n")
        assert self._merges(tmp_path, {"settings.json": '{"a": 1}\n'}) == []

    def test_an_unreadable_base_is_skipped(self, tmp_path: Path) -> None:
        self._override(tmp_path, "CLAUDE.md", self.HEADER_MD + "team\n")
        file = self._base(tmp_path, "CLAUDE.md", "")
        file.write_bytes(b"\xff\xfe\x00bad")
        assert self._merges(tmp_path, {"CLAUDE.md": "new\n"}) == []

    def test_merges_writes_nothing(self, tmp_path: Path) -> None:
        self._override(tmp_path, "CLAUDE.md", self.HEADER_MD + "team\n")
        self._base(tmp_path, "CLAUDE.md", "old\n")
        before = self._snapshot(tmp_path)
        self._merges(tmp_path, {"CLAUDE.md": "new\n"})
        assert self._snapshot(tmp_path) == before

    def test_the_missing_bases_are_saved_for_three_way_overrides_only(self, tmp_path: Path) -> None:
        self._override(tmp_path, "b.md", self.HEADER_MD + "team\n")
        self._override(tmp_path, "a.sh", self.HEADER_HASH + "team\n")
        self._override(tmp_path, "replace.md", "<!-- hscaffold-override: replace -->\nmine\n")
        raw = {"b.md": "raw b\n", "a.sh": "raw a\n", "replace.md": "raw r\n", "none.md": "raw n\n"}
        saved = self._save(tmp_path, raw)
        assert saved == ["a.sh", "b.md"]
        bases = MergeBaseFolder(tmp_path)
        assert bases.read("a.sh") == "raw a\n"
        assert bases.read("b.md") == "raw b\n"
        assert bases.read("replace.md") is None
        assert bases.read("none.md") is None

    def test_an_existing_base_is_never_rewritten(self, tmp_path: Path) -> None:
        self._override(tmp_path, "CLAUDE.md", self.HEADER_MD + "team\n")
        file = self._base(tmp_path, "CLAUDE.md", "old\n")
        assert self._save(tmp_path, {"CLAUDE.md": "new\n"}) == []
        assert file.read_bytes() == b"old\n"

    def test_saving_the_missing_bases_never_changes_the_overrides_folder(self, tmp_path: Path) -> None:
        self._override(tmp_path, "CLAUDE.md", self.HEADER_MD + "team\r\nline\n")
        folder = tmp_path / ".hscaffold" / "overrides"
        before = self._snapshot(folder)
        self._save(tmp_path, {"CLAUDE.md": "new\n"})
        assert self._snapshot(folder) == before
