from __future__ import annotations

# Standard library imports
import asyncio
import shlex
import subprocess
from pathlib import Path
from typing import Callable, List

# First-party imports
from hscaffold.model.module.board.branch.enums import BranchLocation
from hscaffold.model.module.board.branch.verdict.verdict import BranchVerdict
from hscaffold.module.board.branch.backup.backup import BranchBackup


class TestBundle:
    def test_the_bundle_is_written_below_the_common_git_folder(
        self,
        repository: Path,
        backup: BranchBackup,
        common_folder: Path,
        branches: List[str],
        verdict: Callable[..., BranchVerdict],
    ) -> None:
        bundle = asyncio.run(backup.write([verdict(branches[0])], None))
        assert bundle.parent == common_folder / "hscaffold" / "backups"
        assert bundle.is_file()

    def test_the_bundle_name_holds_no_colon(
        self, repository: Path, backup: BranchBackup, branches: List[str], verdict: Callable[..., BranchVerdict]
    ) -> None:
        bundle = asyncio.run(backup.write([verdict(branches[0])], None))
        assert ":" not in bundle.name

    def test_two_bundles_in_a_row_have_two_names(
        self, repository: Path, backup: BranchBackup, branches: List[str], verdict: Callable[..., BranchVerdict]
    ) -> None:
        first = asyncio.run(backup.write([verdict(branches[0])], None))
        second = asyncio.run(backup.write([verdict(branches[0])], None))
        assert first != second
        assert first.is_file()
        assert second.is_file()

    def test_a_local_branch_is_listed_under_refs_heads(
        self,
        repository: Path,
        backup: BranchBackup,
        branches: List[str],
        verdict: Callable[..., BranchVerdict],
        git: Callable[..., str],
    ) -> None:
        bundle = asyncio.run(backup.write([verdict(branches[0])], None))
        heads = git(repository, "bundle", "list-heads", str(bundle))
        assert f"refs/heads/{branches[0]}" in heads
        assert "refs/remotes/" not in heads

    def test_a_remote_branch_is_listed_under_refs_remotes(
        self,
        repository: Path,
        backup: BranchBackup,
        branches: List[str],
        verdict: Callable[..., BranchVerdict],
        git: Callable[..., str],
        tmp_path: Path,
    ) -> None:
        origin = tmp_path / "origin.git"
        git(tmp_path, "init", "-q", "--bare", str(origin))
        git(repository, "remote", "add", "origin", str(origin))
        git(repository, "push", "-q", "origin", branches[0])
        git(repository, "fetch", "-q", "origin")
        git(repository, "branch", "-D", branches[0])
        bundle = asyncio.run(backup.write([verdict(branches[0], BranchLocation.REMOTE)], "origin"))
        heads = git(repository, "bundle", "list-heads", str(bundle))
        assert f"refs/remotes/origin/{branches[0]}" in heads
        assert f"refs/heads/{branches[0]}" not in heads

    def test_a_branch_in_both_places_is_listed_twice(
        self,
        repository: Path,
        backup: BranchBackup,
        branches: List[str],
        verdict: Callable[..., BranchVerdict],
        git: Callable[..., str],
        tmp_path: Path,
    ) -> None:
        origin = tmp_path / "origin.git"
        git(tmp_path, "init", "-q", "--bare", str(origin))
        git(repository, "remote", "add", "origin", str(origin))
        git(repository, "push", "-q", "origin", branches[0])
        git(repository, "fetch", "-q", "origin")
        bundle = asyncio.run(backup.write([verdict(branches[0], BranchLocation.BOTH)], "origin"))
        heads = git(repository, "bundle", "list-heads", str(bundle))
        assert f"refs/heads/{branches[0]}" in heads
        assert f"refs/remotes/origin/{branches[0]}" in heads

    def test_the_restore_command_brings_a_deleted_branch_back(
        self,
        repository: Path,
        backup: BranchBackup,
        branches: List[str],
        verdict: Callable[..., BranchVerdict],
        git: Callable[..., str],
    ) -> None:
        before = git(repository, "rev-parse", branches[0]).strip()
        bundle = asyncio.run(backup.write([verdict(branches[0])], None))
        git(repository, "branch", "-D", branches[0])
        command = shlex.split(backup.restore_command(bundle))
        subprocess.run(command, cwd=repository, check=True, capture_output=True)
        assert git(repository, "rev-parse", branches[0]).strip() == before

    def test_the_restore_command_writes_the_path_with_forward_slashes(
        self, backup: BranchBackup, tmp_path: Path
    ) -> None:
        command = backup.restore_command(tmp_path / "a" / "b.bundle")
        assert "\\" not in command
        assert command.startswith("git fetch")
        assert "refs/*:refs/*" in command
