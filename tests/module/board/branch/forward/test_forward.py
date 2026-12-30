from __future__ import annotations

import asyncio
import os
import subprocess
from pathlib import Path
from typing import List, Tuple

import pytest

from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.module.board.branch.forward.forward import BranchForward
from hscaffold.module.board.branch.repository.repository import BranchRepository
from tests.core.git.sample_repository import SampleRepository
from tests.module.lifecycle.tty import TtyProbe


class TestBranchForward:
    """``feature/tickets`` is checked out on ``main``, one commit behind ``develop``, beside a bare origin."""

    BRANCH = "feature/tickets"
    PROTECTED = ["main", "develop"]

    @pytest.fixture(autouse=True)
    def private_environment(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
        monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")

    @pytest.fixture
    def root(self, tmp_path: Path) -> Path:
        root = SampleRepository().create(tmp_path)
        remote = tmp_path / "remote.git"
        self._git(root, "config", "commit.gpgsign", "false")
        self._git(root, "branch", "-M", "main")
        self._git(root, "switch", "-q", "-c", "develop")
        (root / "README.md").write_text("# Sample\nFrom develop.\n", encoding="utf-8")
        self._commit(root, "develop.txt")
        self._git(tmp_path, "init", "-q", "--bare", str(remote))
        self._git(root, "remote", "add", "origin", str(remote))
        self._git(root, "push", "-q", "origin", "main", "develop")
        self._git(root, "fetch", "-q", "origin")
        self._git(root, "switch", "-q", "-c", self.BRANCH, "main")
        return root

    @pytest.fixture
    def probe(self) -> TtyProbe:
        return TtyProbe(interactive=False)

    def _git(self, cwd: Path, *arguments: str) -> str:
        done = subprocess.run(
            ["git", *arguments], cwd=cwd, check=True, capture_output=True, text=True, encoding="utf-8"
        )
        return done.stdout.strip()

    def _commit(self, root: Path, name: str) -> None:
        (root / name).write_text(name + "\n", encoding="utf-8")
        self._git(root, "add", "-A")
        self._git(root, "commit", "-q", "-m", f"Add {name}")

    def _refs(self, root: Path) -> Tuple[str, str]:
        listed = self._git(root, "for-each-ref", "--format=%(refname) %(objectname)")
        return listed, self._git(root, "rev-parse", "HEAD")

    def _forward(self, root: Path, probe: TtyProbe, protected: List[str]) -> bool:
        forward = BranchForward(BranchRepository(root), TerminalConsole(probe=probe))
        return asyncio.run(forward.forward(protected, "develop", "origin/develop"))

    def _printed(self, probe: TtyProbe, template: str) -> bool:
        line = template.format(branch=self.BRANCH, base="develop")
        return " ".join(line.split()) in " ".join(probe.output.getvalue().split())

    def test_a_branch_behind_develop_with_no_commit_of_its_own_is_fast_forwarded(
        self, root: Path, probe: TtyProbe
    ) -> None:
        develop = self._git(root, "rev-parse", "develop")

        forwarded = self._forward(root, probe, self.PROTECTED)

        assert forwarded is True
        assert self._git(root, "rev-parse", "HEAD") == develop
        assert self._git(root, "branch", "--show-current") == self.BRANCH
        assert (root / "develop.txt").is_file()
        assert self._printed(probe, BranchForward.FORWARDED)

    def test_a_branch_with_a_commit_of_its_own_keeps_its_tip(self, root: Path, probe: TtyProbe) -> None:
        self._commit(root, "own.txt")
        before = self._refs(root)

        forwarded = self._forward(root, probe, self.PROTECTED)

        assert forwarded is True
        assert self._refs(root) == before
        assert self._printed(probe, BranchForward.OWN_COMMITS)

    @pytest.mark.parametrize(
        "switch", [["main"], ["develop"], ["--detach", "main"]], ids=["on-main", "on-develop", "detached"]
    )
    def test_a_protected_branch_or_a_detached_head_is_never_moved(
        self, root: Path, probe: TtyProbe, switch: List[str]
    ) -> None:
        self._git(root, "switch", "-q", *switch)
        before = self._refs(root)

        forwarded = self._forward(root, probe, self.PROTECTED)

        assert forwarded is True
        assert self._refs(root) == before

    def test_a_branch_that_already_holds_develop_is_said_to_be_current(self, root: Path, probe: TtyProbe) -> None:
        self._git(root, "merge", "-q", "--ff-only", "develop")
        before = self._refs(root)

        forwarded = self._forward(root, probe, self.PROTECTED)

        assert forwarded is True
        assert self._refs(root) == before
        assert self._printed(probe, BranchForward.CURRENT)

    @pytest.mark.parametrize("name", ["README.md", "develop.txt"], ids=["modified-file", "untracked-file"])
    def test_uncommitted_work_the_fast_forward_would_touch_is_kept_byte_for_byte(
        self, root: Path, probe: TtyProbe, name: str
    ) -> None:
        self._git(root, "config", "merge.autoStash", "true")
        work = b"my own work\r\nnot committed"
        (root / name).write_bytes(work)
        before = self._refs(root)

        forwarded = self._forward(root, probe, self.PROTECTED)

        assert forwarded is True
        assert self._refs(root) == before
        assert (root / name).read_bytes() == work
        assert self._printed(probe, BranchForward.REFUSED)

    def test_uncommitted_work_the_fast_forward_does_not_touch_survives_it(self, root: Path, probe: TtyProbe) -> None:
        develop = self._git(root, "rev-parse", "develop")
        work = b"print('mine')\r\n"
        (root / "src" / "app.py").write_bytes(work)

        forwarded = self._forward(root, probe, self.PROTECTED)

        assert forwarded is True
        assert self._git(root, "rev-parse", "HEAD") == develop
        assert (root / "src" / "app.py").read_bytes() == work
        assert self._git(root, "status", "--porcelain") == "M src/app.py"

    def test_a_second_run_changes_no_ref(self, root: Path, probe: TtyProbe) -> None:
        self._forward(root, probe, self.PROTECTED)
        after_first = self._refs(root)

        forwarded = self._forward(root, probe, self.PROTECTED)

        assert forwarded is True
        assert self._refs(root) == after_first
        assert self._printed(probe, BranchForward.CURRENT)
