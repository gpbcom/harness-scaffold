from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Optional

# First-party imports
from hscaffold.core.git.process.process import GitProcess


class DevelopmentDrift:
    """Tells whether the development branch changed a file since the ticket started (BR-F5-15).

    Attributes:
        REMOTE (ClassVar[str]): The remote whose development branch wins over the local one.
        root (Path): The ticket's checkout.
        development_branch (str): The name of the development branch.
        git (GitProcess): The runner of Git.
        logger (Logger): The logger of the class.

    Notes:
        - **A missing branch is no change, never a failure** (TKT-24).
    """

    REMOTE: ClassVar[str] = "origin"

    def __init__(self, root: Path, development_branch: str, logger: Optional[Logger] = None) -> None:
        """Create the drift of a checkout.

        Args:
            root (Path): The ticket's checkout.
            development_branch (str): The name of the development branch.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.logger = logger if logger else getLogger(__name__)
        self.root = root
        self.development_branch = development_branch
        self.git = GitProcess()

    ############################
    # Publicly Exposed Methods #
    ############################

    async def reference(self) -> Optional[str]:
        """Find the reference of the development branch, the remote one first.

        Returns:
            Optional[str]: The full reference name, ``None`` when neither resolves.

        Raises:
            SEGitError: If Git is missing, cannot start or times out.
        """
        for reference in (
            f"refs/remotes/{self.REMOTE}/{self.development_branch}",
            f"refs/heads/{self.development_branch}",
        ):
            code, _ = await self.git.probe(["rev-parse", "--verify", "--quiet", f"{reference}^{{commit}}"], self.root)
            if code == 0:
                self.logger.debug("The development reference is %s.", reference)
                return reference
        self.logger.debug("The development branch %s does not resolve.", self.development_branch)
        return None

    async def changed(self, path: str) -> bool:
        """Tell whether the development branch changed a file since the checkout left it.

        Args:
            path (str): The relative POSIX path of the file.

        Returns:
            bool: True when it did, False when it did not or when there is no reference or no merge base.

        Raises:
            SEGitError: If Git is missing, times out or fails to compare the commits.

        Notes:
            - Renames are not detected, so that a file moved away counts as changed.
        """
        reference = await self.reference()
        if reference is None:
            self.logger.warning("No development branch %s, so %s is unchanged.", self.development_branch, path)
            return False
        arguments = ["merge-base", "HEAD", reference]
        code, _ = await self.git.probe(arguments, self.root)
        if code != 0:
            self.logger.warning("No merge base with %s, so %s is unchanged.", reference, path)
            return False
        base = (await self.git.call(arguments, self.root)).strip()
        listed = await self.git.call(
            ["diff", "--name-only", "--no-renames", "-z", base, reference, "--", f":(literal){path}"], self.root
        )
        changed = path in listed.split("\0")
        self.logger.info("The development branch changed %s: %s.", path, changed)
        return changed
