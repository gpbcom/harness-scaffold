"""VS Code never watches the task worktrees (TKT-27).

``.claude/worktrees/`` once held 142 worktrees, 124 GB and 14 million files inside the repository folder, all
watched and indexed by VS Code. The workspace settings keep its watcher, its search and its Python analysis off them;
the rest of ``.vscode/`` stays local to each person.
"""

from __future__ import annotations

import json
import subprocess
from pathlib import Path

import pytest

WORKTREES = "**/.claude/worktrees/**"


class TestVscodeSettings:
    ROOT = Path(__file__).resolve().parents[3]

    def is_ignored(self, path: str) -> bool:
        result = subprocess.run(
            ["git", "check-ignore", "-q", "--no-index", path],
            cwd=self.ROOT,
            capture_output=True,
            check=False,
        )
        return result.returncode == 0

    def test_the_workspace_settings_are_tracked_and_the_rest_of_vscode_stays_local(self) -> None:
        assert (self.ROOT / ".vscode" / "settings.json").is_file()
        assert not self.is_ignored(".vscode/settings.json")
        assert self.is_ignored(".vscode/launch.json")

    @pytest.mark.parametrize("key", ["files.watcherExclude", "search.exclude"])
    def test_vs_code_neither_watches_nor_searches_the_task_worktrees(self, key: str) -> None:
        settings = json.loads((self.ROOT / ".vscode" / "settings.json").read_text(encoding="utf-8"))
        assert settings[key][WORKTREES] is True
        assert "files.exclude" not in settings
