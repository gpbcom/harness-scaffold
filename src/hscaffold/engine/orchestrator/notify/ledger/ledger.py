from __future__ import annotations

# Standard library imports
import json
import os
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Optional, Tuple
from uuid import uuid4

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.engine.orchestrator.notify.exception import SENotifyLedgerUnreadableError
from hscaffold.model.engine.orchestrator.notify.ledger.ledger import NotifyLedger


class NotifyLedgerFile:
    """The file of the notifications already dealt with, in the git folder of a checkout.

    Attributes:
        GIT_NAME (ClassVar[str]): The name of the git folder, or of the file that names it.
        GIT_DIR_PREFIX (ClassVar[str]): What opens the line of a git file that names the git folder.
        PARTS (ClassVar[Tuple[str, ...]]): The path of the ledger below the git folder.
        TEMPORARY_SUFFIX (ClassVar[str]): The suffix of a file being written.
        root (Path): The checkout.
        logger (Logger): Logger of the file.

    Notes:
        - A worktree has a ``.git`` file, so its ledger is in the git folder of that worktree.
    """

    GIT_NAME: ClassVar[str] = ".git"
    GIT_DIR_PREFIX: ClassVar[str] = "gitdir:"
    PARTS: ClassVar[Tuple[str, ...]] = ("hscaffold", "notify", "sent.json")
    TEMPORARY_SUFFIX: ClassVar[str] = ".tmp"

    def __init__(self, root: Path, logger: Optional[Logger] = None) -> None:
        """Create the ledger file without touching the disk.

        Args:
            root (Path): The checkout.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.root = root
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _git_folder(self) -> Path:
        """Find the git folder of the checkout.

        Returns:
            Path: The folder a ``.git`` file names, else ``.git`` itself.

        Raises:
            OSError: If the ``.git`` file cannot be read.
            ValueError: If the ``.git`` file is not UTF-8.
        """
        git = self.root / self.GIT_NAME
        if git.is_file():
            for line in git.read_text(encoding="utf-8").splitlines():
                if line.startswith(self.GIT_DIR_PREFIX):
                    self.logger.debug("The git folder of %s is named by its .git file.", self.root)
                    return self.root / line.removeprefix(self.GIT_DIR_PREFIX).strip()
        return git

    ############################
    # Publicly Exposed Methods #
    ############################

    def path(self) -> Path:
        """Give the path of the ledger.

        Returns:
            Path: The path, below the git folder.
        """
        return self._git_folder().joinpath(*self.PARTS)

    def read(self) -> NotifyLedger:
        """Read the ledger.

        Returns:
            NotifyLedger: The ledger, empty when there is no file.

        Raises:
            SENotifyLedgerUnreadableError: If the file cannot be read, is not JSON or is not a valid ledger.
        """
        try:
            path = self.path()
            if not path.exists():
                self.logger.debug("No ledger of notifications yet.")
                return NotifyLedger()
            ledger = NotifyLedger.model_validate(json.loads(path.read_text(encoding="utf-8")))
        except (OSError, ValueError, SEInvalidModelException) as error:
            self.logger.error("Cannot read the ledger of notifications: %s.", type(error).__name__)
            raise SENotifyLedgerUnreadableError(
                f"The ledger of notifications of {self.root} cannot be read or is not valid.",  # noqa: E501
                "Remove the file, or fix its content.",
            ) from error
        self.logger.debug("Read the ledger of notifications %s.", path)
        return ledger

    def write(self, ledger: NotifyLedger) -> None:
        """Write the ledger through a temporary file of the same folder, then replace.

        Args:
            ledger (NotifyLedger): The ledger.

        Notes:
            - An ``OSError`` of the disk is left to the caller.
        """
        path = self.path()
        path.parent.mkdir(parents=True, exist_ok=True)
        temporary = path.with_name(f"{path.name}.{uuid4().hex}{self.TEMPORARY_SUFFIX}")
        try:
            temporary.write_text(json.dumps(ledger.model_dump(mode="json", by_alias=True)), encoding="utf-8")
            os.replace(temporary, path)
        finally:
            temporary.unlink(missing_ok=True)
        self.logger.debug("Wrote the ledger of notifications %s.", path)
