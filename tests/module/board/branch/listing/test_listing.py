from __future__ import annotations

# Standard library imports
import asyncio
import subprocess
from pathlib import Path
from typing import List

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.module.board.branch.listing.listing import BranchListing
from tests.core.git.sample_repository import SampleRepository


class TestBranchListing:
    @pytest.fixture(autouse=True)
    def plain_terminal(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setenv("NO_COLOR", "1")
        monkeypatch.setenv("TERM", "dumb")
        monkeypatch.setenv("COLUMNS", "200")

    def _git(self, root: Path, *arguments: str) -> str:
        done = subprocess.run(["git", *arguments], cwd=root, check=True, capture_output=True, text=True)
        return done.stdout

    def _commit(self, root: Path, name: str, text: str) -> None:
        target = root / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8")
        self._git(root, "add", "-A")
        self._git(root, "commit", "-q", "-m", f"Add {name}")

    def _repository(self, tmp_path: Path, with_develop: bool = True) -> Path:
        root = SampleRepository().create(tmp_path)
        self._git(root, "branch", "-M", "main")
        (root / "harness.yaml").write_text(
            "project:\n  name: demo\nlanguages: [python]\ngit:\n  host: plain\n"
            "project-management:\n  tool: none\nai-tools:\n  - {id: claude-code, scope: project}\n",
            encoding="utf-8",
        )
        self._git(root, "add", "-A")
        self._git(root, "commit", "-q", "-m", "Add harness.yaml")
        if with_develop:
            self._git(root, "branch", "develop")
        return root

    def _with_four_kinds(self, tmp_path: Path) -> Path:
        root = self._repository(tmp_path)
        self._git(root, "branch", "bugfix/merged-work")
        self._git(root, "checkout", "-q", "-b", "feature/own-work")
        self._commit(root, "own.txt", "own\n")
        self._git(root, "checkout", "-q", "-b", "feature/T9.01")
        self._commit(root, "docs/tickets/T9.01/TICKET.md", "# T9.01\n")
        self._git(root, "checkout", "-q", "main")
        return root

    def _run(self, root: Path) -> ExitCode:
        return asyncio.run(BranchListing(root).branches())

    def test_a_repository_shows_protected_open_merged_and_live_branches(
        self, tmp_path: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        root = self._with_four_kinds(tmp_path)

        code = self._run(root)

        out = capsys.readouterr().out
        assert code == ExitCode.SUCCESS
        assert "keep (protected)" in out
        assert "keep (open)" in out
        assert "merged (ancestor)" in out
        assert "live (own-commits)" in out

    def test_the_notes_come_before_the_table(self, tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
        root = self._repository(tmp_path, with_develop=False)

        self._run(root)

        lines: List[str] = capsys.readouterr().out.splitlines()
        first_row = next(index for index, line in enumerate(lines) if line.strip().startswith("main:"))
        notes = [index for index, line in enumerate(lines) if "against" in line]
        assert notes
        assert max(notes) < first_row

    def test_a_repository_without_develop_is_judged_against_main(
        self, tmp_path: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        root = self._repository(tmp_path, with_develop=False)

        code = self._run(root)

        assert code == ExitCode.SUCCESS
        assert "against main" in capsys.readouterr().out

    def test_the_listing_deletes_nothing_and_writes_no_bundle(self, tmp_path: Path) -> None:
        root = self._with_four_kinds(tmp_path)
        before = self._git(root, "branch", "--all", "--format=%(refname) %(objectname)")

        self._run(root)

        assert self._git(root, "branch", "--all", "--format=%(refname) %(objectname)") == before
        assert not list(root.rglob("*.bundle"))
        assert not (root / ".git" / "hscaffold" / "backups").exists()

    def test_a_second_run_gives_the_same_output(self, tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
        root = self._with_four_kinds(tmp_path)

        self._run(root)
        first = capsys.readouterr().out
        self._run(root)
        second = capsys.readouterr().out

        assert first
        assert second == first
