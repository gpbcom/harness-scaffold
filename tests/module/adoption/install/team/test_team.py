from __future__ import annotations

from pathlib import Path
from typing import ClassVar, Dict, List

import pytest

from hscaffold.model.module.lifecycle.change.enums import ChangeKind
from hscaffold.module.adoption.install.team.team import OwnedFileSearch


class TestOwnedFileSearch:
    DEPLOY: ClassVar[str] = ".claude/skills/deploy/SKILL.md"
    LINT: ClassVar[str] = ".claude/hooks/lint.py"
    STYLE: ClassVar[str] = ".claude/rules/style.md"
    BOARD: ClassVar[str] = ".claude/skills/board/SKILL.md"
    GENERATED: ClassVar[str] = ".claude/rules/tickets.md"
    PERSONAL: ClassVar[str] = ".claude/settings.local.json"
    CODEX: ClassVar[str] = ".codex/agents/dba.toml"

    def _project(self, root: Path) -> Dict[str, bytes]:
        paths = [self.DEPLOY, self.LINT, self.STYLE, self.BOARD, self.GENERATED, self.PERSONAL, self.CODEX]
        files = {path: f"content of {path}\r\n".encode() for path in [*paths, "src/main.py"]}
        for path, content in files.items():
            target = root / path
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(content)
        return files

    def _find(self, root: Path, folders: List[str]) -> List[str]:
        return OwnedFileSearch(root).find(folders, [self.PERSONAL], [self.GENERATED], [self.BOARD])

    def test_the_reason_says_the_file_is_kept_and_team_owned(self) -> None:
        assert OwnedFileSearch.TEAM_REASON == "kept, team-owned"

    def test_the_team_files_of_the_chosen_tool_are_found_sorted(self, tmp_path: Path) -> None:
        self._project(tmp_path)
        assert self._find(tmp_path, [".claude"]) == [self.LINT, self.STYLE, self.DEPLOY]

    @pytest.mark.parametrize("path", [GENERATED, PERSONAL, BOARD, CODEX, "src/main.py"])
    def test_a_file_that_is_not_the_team_s_to_keep_is_not_found(self, tmp_path: Path, path: str) -> None:
        self._project(tmp_path)
        found = self._find(tmp_path, [".claude"])
        assert self.DEPLOY in found
        assert path not in found

    def test_the_files_of_a_second_chosen_tool_are_found_too(self, tmp_path: Path) -> None:
        self._project(tmp_path)
        assert self._find(tmp_path, [".claude", ".codex"]) == [self.LINT, self.STYLE, self.DEPLOY, self.CODEX]

    def test_a_tool_folder_the_project_does_not_have_gives_nothing(self, tmp_path: Path) -> None:
        assert self._find(tmp_path, [".claude"]) == []

    def test_a_new_file_is_found_when_adoption_runs_again(self, tmp_path: Path) -> None:
        self._project(tmp_path)
        first = self._find(tmp_path, [".claude"])
        (tmp_path / ".claude" / "agents").mkdir()
        (tmp_path / ".claude" / "agents" / "new.md").write_bytes(b"new\n")
        assert self._find(tmp_path, [".claude"]) == sorted([*first, ".claude/agents/new.md"])

    def test_the_search_only_reads(self, tmp_path: Path) -> None:
        files = self._project(tmp_path)
        self._find(tmp_path, [".claude", ".codex"])
        after = {
            path.relative_to(tmp_path).as_posix(): path.read_bytes() for path in tmp_path.rglob("*.*") if path.is_file()
        }
        assert after == files

    def test_each_path_becomes_a_kept_change_in_order(self, tmp_path: Path) -> None:
        changes = OwnedFileSearch(tmp_path).changes([self.STYLE, self.DEPLOY])
        assert [(change.path, change.kind, change.reason) for change in changes] == [
            (self.STYLE, ChangeKind.KEPT, OwnedFileSearch.TEAM_REASON),
            (self.DEPLOY, ChangeKind.KEPT, OwnedFileSearch.TEAM_REASON),
        ]

    def test_no_path_gives_no_change(self, tmp_path: Path) -> None:
        assert OwnedFileSearch(tmp_path).changes([]) == []
