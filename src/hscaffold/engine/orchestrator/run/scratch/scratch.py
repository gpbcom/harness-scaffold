from __future__ import annotations

# Standard library imports
import errno
import os
import shutil
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, Optional, Tuple

# First-party imports
from hscaffold.engine.orchestrator.run.scratch.exception import SEScratchFolderError


class ScratchFolder:
    """The folder that keeps the temporary files of a run, beside its tree or worktree.

    Attributes:
        SUFFIX (ClassVar[str]): What the name of the folder adds to the name of the one it is beside.
        VARIABLES (ClassVar[Tuple[str, ...]]): The environment variables that name the temporary folder.
        shared (Path): The folder beside the tree, which the runs of one worktree share.
        folder (Path): The scratch folder, exposed as ``path``: ``shared``, or the folder of one run in it.
        made_shared (bool): Whether ``create()`` made the shared folder of a run.
        made_folder (bool): Whether ``create()`` made the scratch folder.
        logger (Logger): Logger instance.

    Notes:
        - **Only a folder that ``create()`` made is ever removed**, so a folder of the person is never deleted.
        - A run never deletes the folder of another run, and the shared folder only once it is empty.
    """

    SUFFIX: ClassVar[str] = ".tmp"
    VARIABLES: ClassVar[Tuple[str, ...]] = ("TEMP", "TMP", "TMPDIR")

    def __init__(self, beside: Path, run: Optional[str] = None, logger: Optional[Logger] = None) -> None:
        """Name the scratch folder, without touching the disk.

        Args:
            beside (Path): The tree or worktree of the run, whose sibling the scratch folder is.
            run (Optional[str]): The name of one run, which then has its own folder inside the sibling.
                The sibling itself is the scratch folder when omitted.
            logger (Optional[Logger]): Logger to use. A logger named after the module is created when omitted.
        """
        self.shared = beside.parent / f"{beside.name}{self.SUFFIX}"
        self.folder = self.shared if run is None else self.shared / run
        self.made_shared = False
        self.made_folder = False
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _make_folder(self, folder: Path, parents: bool) -> bool:
        """Make one folder, telling whether it was missing.

        Args:
            folder (Path): The folder to make.
            parents (bool): Whether to make its missing parents too.

        Returns:
            bool: ``True`` when this call made the folder, ``False`` when it already existed.

        Raises:
            FileExistsError: When something other than a folder holds the name.
        """
        try:
            folder.mkdir(parents=parents)
        except FileExistsError:
            if folder.is_dir():
                self.logger.debug("The folder %s already exists.", folder)
                return False
            self.logger.error("Cannot make the folder %s: a file holds its name.", folder)
            raise
        self.logger.info("Made the folder %s.", folder)
        return True

    def _make(self) -> None:
        """Make the shared folder of a run, then the scratch folder, recording what was made.

        Notes:
            The folder of a run is made without its parents: a shared folder that a sibling run removed in between
            is then reported, and never made again without being recorded.
        """
        own_run = self.folder != self.shared
        if own_run:
            self.made_shared = self._make_folder(self.shared, parents=True) or self.made_shared
        self.made_folder = self._make_folder(self.folder, parents=not own_run) or self.made_folder
        self.logger.debug("The scratch folder %s is ready.", self.folder)

    def _remove_folder(self) -> None:
        """Remove the scratch folder and its content, never raising."""
        try:
            shutil.rmtree(self.folder)
        except FileNotFoundError:
            self.logger.debug("No scratch folder %s to remove.", self.folder)
        except OSError as error:
            self.logger.warning("Cannot remove the scratch folder %s: %s.", self.folder, type(error).__name__)
            return
        else:
            self.logger.info("Removed the scratch folder %s.", self.folder)
        self.made_folder = False

    def _remove_shared(self) -> None:
        """Remove the shared folder of a run when it is empty, never raising."""
        try:
            os.rmdir(self.shared)
        except FileNotFoundError:
            self.logger.debug("No shared scratch folder %s to remove.", self.shared)
        except OSError as error:
            if error.errno == errno.ENOTEMPTY:
                self.logger.debug("Kept the shared scratch folder %s, which is not empty.", self.shared)
            else:
                self.logger.warning("Cannot remove the folder %s: %s.", self.shared, type(error).__name__)
            return
        else:
            self.logger.info("Removed the shared scratch folder %s.", self.shared)
        self.made_shared = False

    ############################
    # Publicly Exposed Methods #
    ############################

    @property
    def path(self) -> Path:
        """Return the scratch folder.

        Returns:
            Path: The folder, which may not exist yet.
        """
        return self.folder

    def create(self) -> Path:
        """Make the scratch folder and its missing parents.

        Returns:
            Path: The scratch folder.

        Raises:
            SEScratchFolderError: When the folder cannot be made.

        Notes:
            A parent that a sibling run removes at the same moment is made again, once.
        """
        try:
            try:
                self._make()
            except FileNotFoundError:
                self.logger.debug("A parent of %s was removed, trying once more.", self.folder)
                self._make()
        except OSError as error:
            cause = f"Cannot make the scratch folder {self.folder}: {type(error).__name__}."
            self.logger.error("Cannot make the scratch folder: %s", cause)
            raise SEScratchFolderError(cause, "Check that its parent is a folder you may write to.") from error
        return self.folder

    def apply(self, environment: Dict[str, str]) -> None:
        """Point every temporary folder variable of an environment at the scratch folder.

        Args:
            environment (Dict[str, str]): The environment to change, its inherited values overridden.
        """
        for variable in self.VARIABLES:
            environment[variable] = str(self.folder)
        self.logger.debug("Set the temporary folder variables to %s.", self.folder)

    def remove(self) -> None:
        """Remove what ``create()`` made, never raising.

        Notes:
            The scratch folder goes with its content, and the shared folder of a run only when it is empty.
            A folder that cannot be removed is reported at ``WARNING``.
        """
        self.logger.debug("Removing what was made for %s.", self.folder)
        if self.made_folder:
            self._remove_folder()
        if self.made_shared:
            self._remove_shared()
