from __future__ import annotations

# Standard library imports
import json
import os
import time
from pathlib import Path
from typing import Dict

# Third-party imports
import pytest

# First-party imports
from bootstrap_harness.reports.progress.report.sections.worktrees_section import WorktreesSection
from tests.harness.progress.report.helpers import a_repository
from tests.harness.tickets.helpers import git

CACHES = [
    "__pycache__/a.cpython-313.pyc",
    ".ruff_cache/0.1/x",
    ".pytest_cache/v/x",
    ".venv/lib/x.py",
    "node_modules/x/y.js",
]
PROBE = {"number": 7, "title": "Harness: probe", "labels": [{"name": "automerge"}], "baseRefName": "develop"}


class TestWorktreesSection:
    def test_caches_are_no_edit(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        main = a_repository(tmp_path, monkeypatch)
        side = tmp_path / "side"
        git(main, "worktree", "add", "-q", "-b", "feature/harness-side", str(side), "develop")
        edited = side / "a.py"
        edited.write_text("A = 1\n", encoding="utf-8")
        moment = time.time() - 600
        os.utime(edited, (moment, moment))
        for name in CACHES:
            (side / name).parent.mkdir(parents=True, exist_ok=True)
            (side / name).write_text("cache\n", encoding="utf-8")
        lines = WorktreesSection().lines(main)
        line = next(line for line in lines if "feature/harness-side" in line)
        assert "✏️ 1 uncommitted" in line
        assert f"🕘 last edit: a.py at {time.strftime('%H:%M:%S', time.localtime(moment))}" in line
        assert not [line for line in lines if any(name.split("/")[0] in line for name in CACHES)]

    def test_only_the_repository_s_own_clean_trees_and_task_worktrees_are_hidden(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        main = a_repository(tmp_path, monkeypatch)
        trees = {
            "feature/harness-elsewhere": tmp_path / ".x-erp-checks" / "erp-checks-1-pytest" / "side",
            "feature/harness-clean": main.parent / f".{main.name}-erp-checks" / "erp-checks-1-abcd",
            "feature/harness-task": main / ".claude" / "worktrees" / "agent-1",
        }
        for branch, path in trees.items():
            git(main, "worktree", "add", "-q", "-b", branch, str(path), "develop")
        shown = "\n".join(WorktreesSection().lines(main))
        assert "🤖 feature/harness-elsewhere · 📂 side" in shown
        assert "feature/harness-clean" not in shown
        assert "feature/harness-task" not in shown
        assert "🌳 worktrees besides the main checkout: 3" in shown

    def test_the_pull_requests_and_their_checks_are_listed(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        lines = WorktreesSection().lines(a_repository(tmp_path, monkeypatch))
        assert "- 🔀 #7 Harness: probe · 🏷️ automerge · CI: pass 2 · pending 1" in lines
        assert "✏️ uncommitted files in the main checkout (develop): 1" in lines

    @pytest.mark.parametrize(
        "states",
        [
            {"mergeable": "CONFLICTING", "mergeStateStatus": "DIRTY"},
            {"mergeable": "CONFLICTING", "mergeStateStatus": "UNKNOWN"},
            {"mergeable": "UNKNOWN", "mergeStateStatus": "DIRTY"},
        ],
    )
    def test_a_pull_request_that_conflicts_with_develop_says_so_and_needs_the_person(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, states: Dict[str, str]
    ) -> None:
        main = a_repository(tmp_path, monkeypatch)
        (tmp_path / "bin" / "pulls.json").write_text(json.dumps([{**PROBE, **states}]), encoding="utf-8")
        lines = WorktreesSection().lines(main)
        expected = "- 🙋 #7 Harness: probe · 🏷️ automerge · CI: pass 2 · pending 1 · ⚠️ conflicts with develop"
        assert expected in lines

    @pytest.mark.parametrize(
        "states",
        [
            {"mergeable": "MERGEABLE", "mergeStateStatus": "CLEAN"},
            {"mergeable": "UNKNOWN", "mergeStateStatus": "UNKNOWN"},
            {},
        ],
    )
    def test_a_pull_request_that_can_merge_or_is_not_known_yet_shows_no_conflict(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, states: Dict[str, str]
    ) -> None:
        main = a_repository(tmp_path, monkeypatch)
        (tmp_path / "bin" / "pulls.json").write_text(json.dumps([{**PROBE, **states}]), encoding="utf-8")
        lines = WorktreesSection().lines(main)
        assert "- 🔀 #7 Harness: probe · 🏷️ automerge · CI: pass 2 · pending 1" in lines
