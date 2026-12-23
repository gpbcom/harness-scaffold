from __future__ import annotations

import asyncio
import shlex
import subprocess
import sys
from pathlib import Path
from typing import Dict, List, Optional

import pytest

from hscaffold.model.extension.pack.merge.enums import MergeKind
from hscaffold.model.extension.pack.merge.file.file import MergeableFile
from hscaffold.module.ticket.finish.exception import (
    SETicketFinishConflict,
    SETicketFinishNoChange,
    SETicketFinishRegenerationFailed,
)
from hscaffold.module.ticket.finish.rebuild.rebuild import FinishRebuild
from tests.module.ticket.finish.rebuild.stand_in_mergeable import StandInMergeable

TICKET = "T1.01"
BRANCH = "feature/T1.01"
LIST_FILE = MergeableFile(pattern="list.txt", kind=MergeKind.LIST)
GENERATED_SCRIPT = "gen.py"
INITIAL: Dict[str, str] = {
    "tracked.txt": "base\n",
    "list.txt": "a\nb\nc\n",
    "generated.txt": "old\n",
    "plain.txt": "one\n",
    "gone.txt": "bye\n",
    GENERATED_SCRIPT: "from pathlib import Path\nPath('generated.txt').write_text('regenerated\\n')\n",
}


class TestFinishRebuild:
    def _git(self, folder: Path, *arguments: str) -> str:
        result = subprocess.run(
            ["git", *arguments], cwd=folder, check=True, capture_output=True, text=True, encoding="utf-8"
        )
        return result.stdout.strip()

    def _configure(self, folder: Path) -> None:
        self._git(folder, "config", "user.name", "Tester")
        self._git(folder, "config", "user.email", "tester@example.com")
        self._git(folder, "config", "commit.gpgsign", "false")

    def _write(self, folder: Path, files: Dict[str, str]) -> None:
        for name, text in files.items():
            (folder / name).parent.mkdir(parents=True, exist_ok=True)
            (folder / name).write_text(text, encoding="utf-8")

    def _generated(self, command: Optional[str] = None) -> MergeableFile:
        text = command if command else shlex.join([sys.executable, GENERATED_SCRIPT])
        return MergeableFile(pattern="generated.txt", kind=MergeKind.GENERATED, command=text)

    def _second_clone(self, checkout: Path, files: Dict[str, str], message: str) -> None:
        other = checkout.parent / "second"
        if not other.exists():
            self._git(checkout.parent, "clone", "-q", str(checkout.parent / "origin.git"), str(other))
            self._configure(other)
        self._write(other, files)
        self._git(other, "add", "-A")
        self._git(other, "commit", "-q", "-m", message)
        self._git(other, "push", "-q", "origin", "develop")

    def _rebuild(self, checkout: Path, entries: Optional[List[MergeableFile]] = None) -> FinishRebuild:
        mergeable = StandInMergeable(entries if entries is not None else [LIST_FILE, self._generated()])
        return FinishRebuild(checkout, TICKET, BRANCH, "develop", mergeable)

    @pytest.fixture
    def checkout(self, tmp_path: Path) -> Path:
        origin = tmp_path / "origin.git"
        self._git(tmp_path, "init", "-q", "--bare", "-b", "develop", str(origin))
        seed = tmp_path / "seed"
        self._git(tmp_path, "clone", "-q", str(origin), str(seed))
        self._configure(seed)
        self._git(seed, "checkout", "-q", "-b", "develop")
        self._write(seed, INITIAL)
        self._git(seed, "add", "-A")
        self._git(seed, "commit", "-q", "-m", "Initial")
        self._git(seed, "push", "-q", "origin", "develop")
        root = tmp_path / "checkout"
        self._git(tmp_path, "clone", "-q", str(origin), str(root))
        self._configure(root)
        self._git(root, "checkout", "-q", "-b", "feature/tickets")
        return root

    def test_the_base_is_the_remote_development_branch_after_a_fetch(self, checkout: Path) -> None:
        self._second_clone(checkout, {"other.txt": "x\n"}, "Moved")
        base = asyncio.run(self._rebuild(checkout).base())
        assert base == "origin/develop"
        assert self._git(checkout, "rev-parse", base) == self._git(checkout.parent / "second", "rev-parse", "HEAD")

    def test_the_base_is_the_local_development_branch_without_a_remote(self, tmp_path: Path) -> None:
        root = tmp_path / "alone"
        self._git(tmp_path, "init", "-q", "-b", "develop", str(root))
        self._configure(root)
        self._write(root, {"a.txt": "a\n"})
        self._git(root, "add", "-A")
        self._git(root, "commit", "-q", "-m", "Initial")
        assert asyncio.run(self._rebuild(root).base()) == "develop"

    def test_the_folder_sits_beside_the_checkout(self, checkout: Path) -> None:
        assert self._rebuild(checkout).folder() == checkout.parent / "checkout-finish" / TICKET

    def test_one_commit_on_the_base_holds_exactly_the_files_given(self, checkout: Path) -> None:
        self._write(checkout, {"tracked.txt": "changed\n", "new.txt": "new\n", "plain.txt": "one\n"})
        (checkout / "gone.txt").unlink()
        rebuild = self._rebuild(checkout)
        base = asyncio.run(rebuild.base())
        commit = asyncio.run(rebuild.build(base, ["tracked.txt", "new.txt", "gone.txt"], "T1.01: Title"))
        assert self._git(checkout, "rev-parse", BRANCH) == commit
        assert self._git(checkout, "rev-parse", f"{commit}^") == self._git(checkout, "rev-parse", base)
        assert self._git(checkout, "rev-list", "--count", f"{base}..{BRANCH}") == "1"
        assert self._git(checkout, "log", "-1", "--format=%s", BRANCH) == "T1.01: Title"
        names = self._git(checkout, "diff", "--name-only", base, BRANCH).splitlines()
        assert sorted(names) == ["gone.txt", "new.txt", "tracked.txt"]

    def test_the_checkout_and_the_folder_are_left_as_they_were(self, checkout: Path) -> None:
        self._write(checkout, {"tracked.txt": "changed\n", "new.txt": "new\n"})
        self._git(checkout, "add", "new.txt")
        before = (
            self._git(checkout, "rev-parse", "HEAD"),
            self._git(checkout, "status", "--porcelain"),
            self._git(checkout, "diff", "--cached"),
            (checkout / "tracked.txt").read_text(encoding="utf-8"),
        )
        rebuild = self._rebuild(checkout)
        asyncio.run(rebuild.build(asyncio.run(rebuild.base()), ["tracked.txt", "new.txt"], "T1.01: Title"))
        after = (
            self._git(checkout, "rev-parse", "HEAD"),
            self._git(checkout, "status", "--porcelain"),
            self._git(checkout, "diff", "--cached"),
            (checkout / "tracked.txt").read_text(encoding="utf-8"),
        )
        assert after == before
        assert not rebuild.folder().exists()
        assert self._git(checkout, "branch", "--show-current") == "feature/tickets"

    def test_the_commit_sits_on_a_development_branch_that_moved(self, checkout: Path) -> None:
        self._write(checkout, {"tracked.txt": "changed\n"})
        self._second_clone(checkout, {"other.txt": "x\n"}, "Moved")
        rebuild = self._rebuild(checkout)
        base = asyncio.run(rebuild.base())
        asyncio.run(rebuild.build(base, ["tracked.txt"], "T1.01: Title"))
        assert self._git(checkout, "rev-parse", f"{BRANCH}^") == self._git(
            checkout.parent / "second", "rev-parse", "HEAD"
        )
        assert self._git(checkout, "diff", "--name-only", base, BRANCH).splitlines() == ["tracked.txt"]
        assert self._git(checkout, "show", f"{BRANCH}:other.txt") == "x"

    def test_a_list_file_changed_on_both_sides_keeps_the_lines_both_added(self, checkout: Path) -> None:
        self._write(checkout, {"list.txt": "a\nb\ntick\nc\n"})
        self._second_clone(checkout, {"list.txt": "a\ndev\nb\nc\n"}, "Moved")
        rebuild = self._rebuild(checkout)
        asyncio.run(rebuild.build(asyncio.run(rebuild.base()), ["list.txt"], "T1.01: Title"))
        assert self._git(checkout, "show", f"{BRANCH}:list.txt") == "a\ndev\nb\ntick\nc"

    def test_a_generated_file_is_written_again_by_its_command(self, checkout: Path) -> None:
        self._write(checkout, {"generated.txt": "local\n"})
        rebuild = self._rebuild(checkout)
        asyncio.run(rebuild.build(asyncio.run(rebuild.base()), ["generated.txt"], "T1.01: Title"))
        assert self._git(checkout, "show", f"{BRANCH}:generated.txt") == "regenerated"
        assert (checkout / "generated.txt").read_text(encoding="utf-8") == "local\n"

    def test_a_failing_command_is_refused(self, checkout: Path) -> None:
        failing = self._generated(shlex.join([sys.executable, "-c", "import sys; sys.exit(3)"]))
        self._write(checkout, {"generated.txt": "local\n"})
        rebuild = self._rebuild(checkout, [failing])
        base = asyncio.run(rebuild.base())
        with pytest.raises(SETicketFinishRegenerationFailed):
            asyncio.run(rebuild.build(base, ["generated.txt"], "T1.01: Title"))
        assert not rebuild.folder().exists()

    def test_a_file_changed_differently_on_both_sides_is_a_conflict(self, checkout: Path) -> None:
        self._write(checkout, {"plain.txt": "tick\n"})
        self._second_clone(checkout, {"plain.txt": "dev\n"}, "Moved")
        rebuild = self._rebuild(checkout)
        base = asyncio.run(rebuild.base())
        with pytest.raises(SETicketFinishConflict) as raised:
            asyncio.run(rebuild.build(base, ["plain.txt"], "T1.01: Title"))
        assert "plain.txt" in str(raised.value)
        assert self._git(checkout, "branch", "--list", BRANCH) == ""
        assert not rebuild.folder().exists()

    def test_an_empty_file_list_is_refused(self, checkout: Path) -> None:
        rebuild = self._rebuild(checkout)
        base = asyncio.run(rebuild.base())
        with pytest.raises(SETicketFinishNoChange):
            asyncio.run(rebuild.build(base, [], "T1.01: Title"))
        assert self._git(checkout, "branch", "--list", BRANCH) == ""

    def test_the_existing_commit_is_found_after_the_build(self, checkout: Path) -> None:
        self._write(checkout, {"tracked.txt": "changed\n"})
        rebuild = self._rebuild(checkout)
        base = asyncio.run(rebuild.base())
        commit = asyncio.run(rebuild.build(base, ["tracked.txt"], "T1.01: Title"))
        assert asyncio.run(rebuild.existing(base)) == commit

    def test_there_is_no_existing_commit_without_the_branch(self, checkout: Path) -> None:
        rebuild = self._rebuild(checkout)
        assert asyncio.run(rebuild.existing(asyncio.run(rebuild.base()))) is None

    def test_a_branch_tip_that_belongs_to_the_development_branch_is_not_existing(self, checkout: Path) -> None:
        self._second_clone(checkout, {"other.txt": "x\n"}, "T1.01: Title")
        rebuild = self._rebuild(checkout)
        base = asyncio.run(rebuild.base())
        self._git(checkout, "branch", BRANCH, base)
        assert asyncio.run(rebuild.existing(base)) is None

    def test_a_left_over_folder_is_removed(self, checkout: Path) -> None:
        rebuild = self._rebuild(checkout)
        self._git(checkout, "worktree", "add", "-q", "--detach", str(rebuild.folder()))
        asyncio.run(rebuild.remove())
        assert not rebuild.folder().exists()
        assert self._git(checkout, "worktree", "list", "--porcelain").count("worktree ") == 1

    def test_a_plain_left_over_folder_is_removed(self, checkout: Path) -> None:
        rebuild = self._rebuild(checkout)
        rebuild.folder().mkdir(parents=True)
        (rebuild.folder() / "x.txt").write_text("x", encoding="utf-8")
        asyncio.run(rebuild.remove())
        assert not rebuild.folder().exists()

    def test_removing_without_a_folder_does_nothing(self, checkout: Path) -> None:
        rebuild = self._rebuild(checkout)
        asyncio.run(rebuild.remove())
        assert not rebuild.folder().exists()
