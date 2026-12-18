from __future__ import annotations

# Standard library imports
from datetime import UTC, datetime
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional

# First-party imports
from hscaffold.core.git.exception import SEGitError
from hscaffold.model.module.board.branch.enums import BranchLocation
from hscaffold.model.module.board.branch.verdict.verdict import BranchVerdict
from hscaffold.module.board.branch.exception import SEBranchBackupFailed
from hscaffold.module.board.branch.repository.repository import BranchRepository


class BranchBackup:
    """Write the bundle that holds what a prune is about to delete (BR-F6-04).

    Attributes:
        FOLDER (ClassVar[str]): The backup folder, below the common Git folder.
        REFERENCES (ClassVar[str]): The reserved namespace of the uncommitted work.
        ACTION (ClassVar[str]): The action a failed backup suggests.
        NO_LFS (ClassVar[List[str]]): The options that turn the large-file filter off.
        IDENTITY (ClassVar[Dict[str, str]]): The author and committer of a backup commit.
        repository (BranchRepository): The repository the branches are in.
        git (GitProcess): The Git runner of the repository.
        logger (Logger): The logger of the backup.

    Notes:
        - The folder is never a temporary folder of the system.
        - Uncommitted work is committed on an index of its own: the worktree's index and files never change.
        - **Files ignored by Git are not saved.**
        - Any ``SEGitError`` or ``OSError`` removes a partial bundle and becomes ``SEBranchBackupFailed``.
    """

    FOLDER: ClassVar[str] = "hscaffold/backups"
    REFERENCES: ClassVar[str] = "refs/hscaffold-backup/"
    ACTION: ClassVar[str] = "Fix the cause, then run the command again."
    NO_LFS: ClassVar[List[str]] = [
        "-c",
        "filter.lfs.process=",
        "-c",
        "filter.lfs.clean=",
        "-c",
        "filter.lfs.smudge=",
        "-c",
        "filter.lfs.required=false",
    ]
    IDENTITY: ClassVar[Dict[str, str]] = {
        "GIT_AUTHOR_NAME": "hscaffold",
        "GIT_AUTHOR_EMAIL": "hscaffold@localhost",
        "GIT_COMMITTER_NAME": "hscaffold",
        "GIT_COMMITTER_EMAIL": "hscaffold@localhost",
    }

    def __init__(self, repository: BranchRepository, logger: Optional[Logger] = None) -> None:
        """Create the backup.

        Args:
            repository (BranchRepository): The repository the branches are in.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.repository = repository
        self.git = repository.git
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _names(self, doomed: List[BranchVerdict], remote: Optional[str]) -> List[str]:
        """List the references of the branches, each once.

        Args:
            doomed (List[BranchVerdict]): The branches about to be deleted.
            remote (Optional[str]): The remote whose tracking references are saved, if any.

        Returns:
            List[str]: The full reference names.
        """
        names: List[str] = []
        for verdict in doomed:
            if verdict.location in (BranchLocation.LOCAL, BranchLocation.BOTH):
                names.append(f"{BranchRepository.HEADS}{verdict.branch}")
            if remote and verdict.location in (BranchLocation.REMOTE, BranchLocation.BOTH):
                names.append(f"{BranchRepository.REMOTES}{remote}/{verdict.branch}")
        unique = list(dict.fromkeys(names))
        self.logger.debug("The bundle holds %d branch references.", len(unique))
        return unique

    async def _save(self, worktree: Path, index: Path, stamp: str, number: int) -> Optional[str]:
        """Commit the uncommitted work of a worktree on an index of its own.

        Args:
            worktree (Path): The worktree folder.
            index (Path): The index file, in the backup folder.
            stamp (str): The stamp of the backup.
            number (int): The number of the worktree.

        Returns:
            Optional[str]: The reference that keeps the commit, ``None`` for a clean worktree.
        """
        status = await self.git.call([*self.NO_LFS, "status", "--porcelain"], worktree)
        if not status.strip():
            self.logger.debug("The worktree %s is clean.", worktree)
            return None
        environment = {"GIT_INDEX_FILE": str(index)}
        await self.git.call(["read-tree", "HEAD"], worktree, environment)
        await self.git.call([*self.NO_LFS, "add", "-A", "--", "."], worktree, environment)
        tree = (await self.git.call(["write-tree"], worktree, environment)).strip()
        commit = (
            await self.git.call(
                ["commit-tree", tree, "-p", "HEAD", "-m", f"hscaffold backup of {worktree.name}"],
                worktree,
                {**environment, **self.IDENTITY},
            )
        ).strip()
        reference = f"{self.REFERENCES}{stamp}/{number}"
        await self.git.call(["update-ref", reference, commit], self.repository.root)
        self.logger.info("Saved the uncommitted work of %s under %s.", worktree, reference)
        return reference

    ############################
    # Publicly Exposed Methods #
    ############################

    def restore_command(self, bundle: Path) -> str:
        """Build the command that brings the saved branches back.

        Args:
            bundle (Path): The bundle.

        Returns:
            str: A ``git fetch`` command with double quotes, which bash, PowerShell and cmd accept.
        """
        return f'git fetch "{bundle.as_posix()}" "refs/*:refs/*"'

    async def write(self, doomed: List[BranchVerdict], remote: Optional[str]) -> Path:
        """Write and verify the bundle of the branches and of the uncommitted work.

        Args:
            doomed (List[BranchVerdict]): The branches about to be deleted.
            remote (Optional[str]): The remote whose tracking references are saved, if any.

        Returns:
            Path: The verified bundle.

        Raises:
            SEBranchBackupFailed: If the bundle cannot be written, nothing having been deleted.
        """
        stamp = datetime.now(UTC).strftime("%Y%m%dT%H%M%S%fZ")
        references: List[str] = []
        indexes: List[Path] = []
        bundle: Optional[Path] = None
        try:
            folder = (await self.repository.common_folder()) / self.FOLDER
            folder.mkdir(parents=True, exist_ok=True)
            bundle = folder / f"branches-{stamp}.bundle"
            names = self._names(doomed, remote)
            worktrees = list(dict.fromkeys(v.worktree for v in doomed if v.worktree))
            for number, worktree in enumerate(worktrees):
                index = folder / f"index-{stamp}-{number}"
                indexes.append(index)
                saved = await self._save(worktree, index, stamp, number)
                if saved:
                    references.append(saved)
            await self.git.call(["bundle", "create", str(bundle), *names, *references], self.repository.root)
            await self.git.call(["bundle", "verify", str(bundle)], self.repository.root)
        except (SEGitError, OSError) as error:
            if bundle:
                bundle.unlink(missing_ok=True)
            self.logger.error("The backup failed (%s).", type(error).__name__)
            raise SEBranchBackupFailed(
                f"The backup bundle cannot be written: {error}. "  # noqa: E501
                "Nothing was deleted.",
                self.ACTION,
            ) from error
        finally:
            for reference in references:
                await self.git.probe(["update-ref", "-d", reference], self.repository.root)
            for index in indexes:
                index.unlink(missing_ok=True)
        self.logger.info("Wrote the backup bundle %s.", bundle)
        return bundle
