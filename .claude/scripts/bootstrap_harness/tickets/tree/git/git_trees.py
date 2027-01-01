from __future__ import annotations

# Standard library imports
import shutil
import subprocess
import tempfile
from logging import Logger, getLogger
from pathlib import Path
from typing import List, Optional

# First-party imports
from bootstrap_harness.tickets.tree.git.ticket_git import TicketGit


class GitTrees:
    """The git trees, patches and blobs the ticket tree carries the uncommitted work with, never a commit (TKT-5).

    Attributes:
        git (TicketGit): Runs git.
        logger (Logger): Logger instance.

    Notes:
        A tree is written on a temporary copy of the index, so that ``git add -A`` changes nothing the person or the
        agent sees, and it never appears in the history.
    """

    def __init__(self, git: Optional[TicketGit] = None, logger: Optional[Logger] = None) -> None:
        """Create the access to the trees.

        Args:
            git (Optional[TicketGit]): Runs git. Defaults to a new one.
            logger (Optional[Logger]): Logger instance.
        """
        self.git = git if git else TicketGit()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def snapshot(self, top: Path) -> str:
        """Return the tree of every file of the checkout, tracked or not, ignored files excepted, without committing.

        Args:
            top (Path): The checkout.

        Returns:
            str: The tree.

        Notes:
            The real index is copied to a temporary one, so ``git add -A`` changes nothing the person or the agent sees.
        """
        real_index = Path(self.git.command(top, "rev-parse", "--git-path", "index")[1])
        real_index = real_index if real_index.is_absolute() else top / real_index
        with tempfile.TemporaryDirectory() as folder:
            index = Path(folder) / "index"
            if real_index.is_file():
                shutil.copy2(real_index, index)
            self.git.command(top, "add", "-A", index=index)
            tree = self.git.command(top, "write-tree", index=index)[1]
        self.logger.debug("The tree of %s is %s.", top, tree)
        return tree

    def write_patch(self, top: Path, base: str, tree: str, path: Path, left_out: Optional[List[str]] = None) -> None:
        """Write the binary patch from one tree to another.

        Args:
            top (Path): A checkout of the repository.
            base (str): The tree or commit the patch starts from.
            tree (str): The tree it ends at.
            path (Path): The patch file.
            left_out (Optional[List[str]]): The files the patch leaves as they are in ``base``. Defaults to none.

        Notes:
            A patch that leaves files out names each moved file by both its paths (``--no-renames``), so that leaving
            out one side never leaves half a move.
        """
        path.parent.mkdir(parents=True, exist_ok=True)
        limits: List[str] = []
        if left_out:
            limits = ["--no-renames", base, tree, "--", ".", *[f":(exclude,literal){name}" for name in left_out]]
        else:
            limits = [base, tree]
        self.git.command(top, "diff", "--binary", "--full-index", "--no-color", f"--output={path}", *limits)
        self.logger.debug("Wrote the patch %s, %d files left out.", path, len(left_out or []))

    def changed_names(self, top: Path, base: str, tree: str) -> List[str]:
        """Return the paths that differ between two trees, both paths of a file moved.

        Args:
            top (Path): A checkout of the repository.
            base (str): The first tree or commit.
            tree (str): The second.

        Returns:
            List[str]: The paths, relative to the repository.

        Notes:
            **``--no-renames``**: with rename detection, ``git diff --name-only`` names a moved file by its new path
            only. ``follow-develop`` then never removed the old path of a file ``develop`` moved (out of ``api/http/``
            in #942), which stayed in the main checkout as an untracked leftover (TKT-16).
        """
        self.logger.debug("Changed names: top %s, tree %s.", top, tree)
        names = self.git.command(top, "diff", "--no-renames", "--name-only", base, tree)[1]
        return [line for line in names.splitlines() if line]

    def rejects(self, top: Path) -> List[str]:
        """Return the ``.rej`` files a conflicting patch left.

        Args:
            top (Path): The checkout.

        Returns:
            List[str]: The files, relative to the checkout.
        """
        self.logger.debug("Rejects: top %s.", top)
        others = self.git.command(top, "ls-files", "--others", "--exclude-standard")[1].splitlines()
        return [name for name in others if name.endswith(".rej")]

    def blob(self, home: Path, commit: str, name: str) -> Optional[bytes]:
        """Return a file's content at a commit.

        Args:
            home (Path): A checkout of the repository.
            commit (str): The commit.
            name (str): The file, relative to the repository.

        Returns:
            Optional[bytes]: The content, or ``None`` when the commit does not hold the file.
        """
        self.logger.debug("Blob: home %s, commit %s.", home, commit)
        result = subprocess.run(["git", "-C", str(home), "show", f"{commit}:{name}"], capture_output=True, check=False)
        return result.stdout if result.returncode == 0 else None

    def three_way(self, base: bytes, ours: bytes, theirs: bytes) -> Optional[bytes]:
        """Return the three-way merge of two versions of a file.

        Args:
            base (bytes): The version both started from.
            ours (bytes): The version of the checkout.
            theirs (bytes): The version of the branch followed.

        Returns:
            Optional[bytes]: The merged content, or ``None`` when the versions conflict.
        """
        with tempfile.TemporaryDirectory(prefix="erp-follow-") as folder:
            paths = [Path(folder) / name for name in ("ours", "base", "theirs")]
            for path, content in zip(paths, (ours, base, theirs), strict=True):
                path.write_bytes(content)
            result = subprocess.run(["git", "merge-file", "-p", *map(str, paths)], capture_output=True, check=False)
        self.logger.debug("git merge-file exited with %d.", result.returncode)
        return result.stdout if result.returncode == 0 else None
