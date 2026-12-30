from __future__ import annotations

from pathlib import Path
from typing import Dict, Iterable, List

import pytest

from hscaffold.core.exception.enums import ExitCode
from hscaffold.engine.managed.drift.folder.folder import ToolFolder
from hscaffold.model.engine.managed.drift.finding.enums import DriftState


class TestToolFolder:
    @staticmethod
    def plant(root: Path, *names: str) -> None:
        for name in names:
            target = root / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text("content", encoding="utf-8")

    @staticmethod
    def snapshot(root: Path) -> Dict[str, str]:
        return {
            path.relative_to(root).as_posix(): (path.read_text(encoding="utf-8") if path.is_file() else "<dir>")
            for path in sorted(root.rglob("*"))
        }

    def test_a_file_planted_by_hand_is_named_and_reported_as_drifted(self, tmp_path: Path) -> None:
        self.plant(tmp_path, ".claude/notes.md")
        folder = ToolFolder(tmp_path, [".claude"], [], [])
        assert folder.unmanaged() == [".claude/notes.md"]
        report = folder.report()
        assert len(report.findings) == 1
        finding = report.findings[0]
        assert finding.path == ".claude/notes.md"
        assert finding.state == DriftState.DRIFTED
        assert finding.detail == ToolFolder.UNMANAGED_DETAIL
        assert report.exit_code == ExitCode.FAILURE

    def test_managed_files_give_no_finding(self, tmp_path: Path) -> None:
        self.plant(tmp_path, ".claude/settings.json", ".claude/agents/a.md")
        folder = ToolFolder(tmp_path, [".claude"], [".claude/settings.json", ".claude/agents/a.md"], [])
        assert folder.unmanaged() == []

    def test_an_exact_file_exception_gives_no_finding(self, tmp_path: Path) -> None:
        self.plant(tmp_path, ".claude/settings.local.json", ".claude/other.json")
        folder = ToolFolder(tmp_path, [".claude"], [], [".claude/settings.local.json"])
        assert folder.unmanaged() == [".claude/other.json"]

    def test_a_folder_exception_covers_every_file_below_it(self, tmp_path: Path) -> None:
        self.plant(tmp_path, ".claude/worktrees/a.txt", ".claude/worktrees/deep/er/b.txt", ".claude/stray.txt")
        folder = ToolFolder(tmp_path, [".claude"], [], [".claude/worktrees/"])
        assert folder.unmanaged() == [".claude/stray.txt"]

    def test_files_outside_the_listed_folders_are_ignored(self, tmp_path: Path) -> None:
        self.plant(tmp_path, "src/main.py", ".hscaffold/overrides/x.yaml", ".codex/y.md")
        folder = ToolFolder(tmp_path, [".claude"], [], [])
        assert folder.unmanaged() == []

    def test_an_absent_folder_gives_no_finding(self, tmp_path: Path) -> None:
        folder = ToolFolder(tmp_path, [".claude", ".codex"], [], [])
        assert folder.unmanaged() == []
        assert folder.report().findings == []

    def test_paths_use_slashes_and_come_out_sorted(self, tmp_path: Path) -> None:
        self.plant(tmp_path, ".codex/z.md", ".claude/b/c.md", ".claude/a.md")
        folder = ToolFolder(tmp_path, [".codex", ".claude"], [], [])
        expected: List[str] = [".claude/a.md", ".claude/b/c.md", ".codex/z.md"]
        assert folder.unmanaged() == expected
        assert [finding.path for finding in folder.report().findings] == expected

    def test_the_check_changes_nothing_on_disk(self, tmp_path: Path) -> None:
        self.plant(tmp_path, ".claude/a.md", ".claude/worktrees/b.md", "src/main.py")
        before = self.snapshot(tmp_path)
        folder = ToolFolder(tmp_path, [".claude"], [], [".claude/worktrees/"])
        folder.unmanaged()
        folder.report()
        assert self.snapshot(tmp_path) == before

    @pytest.mark.parametrize("kind", [list, tuple, set, iter])
    def test_managed_paths_may_be_any_iterable(self, tmp_path: Path, kind: type) -> None:
        self.plant(tmp_path, ".claude/a.md")
        managed: Iterable[str] = kind([".claude/a.md"])
        folder = ToolFolder(tmp_path, [".claude"], managed, [])
        assert folder.unmanaged() == []

    def test_a_team_owned_path_listed_in_managed_is_never_reported(self, tmp_path: Path) -> None:
        self.plant(tmp_path, ".claude/skills/mine/SKILL.md", ".claude/agents/a.md")
        managed = [".claude/agents/a.md", ".claude/skills/mine/SKILL.md"]
        folder = ToolFolder(tmp_path, [".claude"], managed, [])
        (tmp_path / ".claude" / "skills" / "mine" / "SKILL.md").write_text("edited by the team", encoding="utf-8")
        assert folder.unmanaged() == []
        assert folder.report().findings == []

    def test_an_unlisted_file_is_reported_as_neither_managed_team_owned_nor_an_exception(self, tmp_path: Path) -> None:
        self.plant(tmp_path, ".claude/skills/stray/SKILL.md")
        findings = ToolFolder(tmp_path, [".claude"], [], []).report().findings
        assert [(finding.path, finding.state, finding.detail) for finding in findings] == [
            (".claude/skills/stray/SKILL.md", DriftState.DRIFTED, ToolFolder.UNMANAGED_DETAIL)
        ]
        assert ToolFolder.UNMANAGED_DETAIL == "neither managed, team-owned nor an exception"

    @pytest.mark.parametrize("path", [".claude/notes.md", ".codex/skills/x/SKILL.md"])
    def test_the_way_out_names_the_own_command_and_the_overrides_folder(self, tmp_path: Path, path: str) -> None:
        way_out = ToolFolder(tmp_path, [".claude", ".codex"], [], []).fix(path)
        assert way_out == ToolFolder.WAYS_OUT.format(path=path)
        assert f"hscaffold own add {path}" in way_out
        assert ".hscaffold/overrides/" in way_out

    def test_a_clean_folder_gives_a_clean_report(self, tmp_path: Path) -> None:
        self.plant(tmp_path, ".claude/a.md")
        report = ToolFolder(tmp_path, [".claude"], [".claude/a.md"], []).report()
        assert report.is_clean
        assert report.exit_code == ExitCode.SUCCESS
