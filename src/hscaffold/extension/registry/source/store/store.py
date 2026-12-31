from __future__ import annotations

# Standard library imports
import os
import shutil
import uuid
from logging import Logger, getLogger
from pathlib import Path
from typing import Callable, ClassVar, List, Optional, Tuple, Union

# First-party imports
from hscaffold.core.exception import SEException
from hscaffold.core.file.digest.digest import FolderDigest
from hscaffold.core.file.digest.exception import SEFolderDigestLinkError, SEFolderDigestReadError
from hscaffold.core.file.tree.tree import FileTree
from hscaffold.extension.registry.source.exception import SEPackSourceReadError, SEPackSourceWriteError
from hscaffold.model.extension.registry.source.enums import PackKind


class PackStore:
    """The pack store, ``<root>/.hscaffold/packs/<kind>/<name>/``, one version per pack.

    Attributes:
        FOLDER_PARTS (ClassVar[Tuple[str, ...]]): The folders of the store, below the project root.
        IGNORED (ClassVar[Tuple[str, ...]]): The folder names left out of a pack, at any depth.
        ALGORITHM (ClassVar[str]): The name of the hash algorithm, which starts every hash.
        root (Path): The project root.
        tree (FileTree): What removes a pack's folder, read-only files included.
        digest (FolderDigest): What lists and hashes the files of a folder.
        logger (Logger): The logger of the class.

    Notes:
        - A pack is replaced by moving the old folder aside, then the new one into place, so a failure puts the old
          one back.
        - The files and the hash of a folder are those of ``FolderDigest``, so the store and the company level hash a
          folder with one algorithm.
        - The content of a file is never logged.
    """

    FOLDER_PARTS: ClassVar[Tuple[str, ...]] = (".hscaffold", "packs")
    IGNORED: ClassVar[Tuple[str, ...]] = FolderDigest.IGNORED
    ALGORITHM: ClassVar[str] = FolderDigest.ALGORITHM

    def __init__(self, root: Path, logger: Optional[Logger] = None) -> None:
        """Create the store.

        Args:
            root (Path): The project root.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.root = root
        self.tree = FileTree()
        self.digest = FolderDigest()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _copy(self, checkout: Path, target: Path) -> None:
        """Copy the files of a checkout, never its ``.git`` folder, into a new folder.

        Args:
            checkout (Path): The folder to copy from.
            target (Path): The new folder.
        """
        target.mkdir()
        for name in self.files(checkout):
            destination = target / name
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(checkout / name, destination)
        self.logger.debug("Copied the checkout into %s.", target)

    def _rollback(self, folder: Path, fresh: Path, aside: Path, installed: bool) -> None:
        """Remove the new copy and put the old folder back, as far as it can.

        Args:
            folder (Path): The pack's folder.
            fresh (Path): The new copy, if it is still beside the pack.
            aside (Path): The old folder, if it was moved aside.
            installed (bool): Whether the new copy had been moved into the pack's folder.
        """
        self.tree.discard(fresh)
        if installed:
            self.tree.discard(folder)
        if aside.exists():
            try:
                os.replace(aside, folder)
            except OSError as error:
                self.logger.error("Cannot put back %s: %s.", folder, type(error).__name__)
                return
        self.logger.warning("Rolled back the pack folder %s.", folder)

    def _refusal(
        self, folder: Path, error: Union[SEFolderDigestLinkError, SEFolderDigestReadError]
    ) -> SEPackSourceReadError:
        """Turn a refusal of the folder digest into the store's own, which speaks of the pack.

        Args:
            folder (Path): The folder that was listed or hashed.
            error (Union[SEFolderDigestLinkError, SEFolderDigestReadError]): The refusal of the folder digest.

        Returns:
            SEPackSourceReadError: The error to raise from ``error``.

        Notes:
            - The name of the link or of the file is read from the cause of ``error``, its only holder.
        """
        if isinstance(error, SEFolderDigestLinkError):
            name = error.cause.removeprefix(f"The folder {folder} holds a symbolic link, ").removesuffix(".")
            self.logger.debug("The refusal of %s names the link %s.", folder, name)
            return SEPackSourceReadError(
                f"The pack holds a symbolic link, {name}, in {folder}.",
                "Remove the link from the pack: a pack holds regular files only.",
            )
        name = error.cause.removeprefix("Cannot read the file ").removesuffix(f" in {folder}.")
        self.logger.debug("The refusal of %s names the file %s.", folder, name)
        return SEPackSourceReadError(
            f"Cannot read the pack file {name} in {folder}.",
            "Check that you may read every file of the pack.",
        )

    ############################
    # Publicly Exposed Methods #
    ############################

    def folder(self, kind: PackKind, name: str) -> Path:
        """Give the folder of a pack.

        Args:
            kind (PackKind): The kind of the pack.
            name (str): The name of the pack.

        Returns:
            Path: The folder of the pack in the store.
        """
        return self.root.joinpath(*self.FOLDER_PARTS) / kind.value / name

    def holds(self, kind: PackKind, name: str) -> bool:
        """Tell whether the store holds a pack.

        Args:
            kind (PackKind): The kind of the pack.
            name (str): The name of the pack.

        Returns:
            bool: ``True`` when the folder of the pack is a directory.
        """
        return self.folder(kind, name).is_dir()

    def files(self, folder: Path) -> List[str]:
        """List the regular files below a folder.

        Args:
            folder (Path): The folder to list.

        Returns:
            List[str]: The POSIX paths relative to the folder, sorted, with no path that has an ignored part.

        Raises:
            SEPackSourceReadError: If the folder holds a symbolic link, which could reach a file outside it.
        """
        try:
            found = self.digest.files(folder)
        except (SEFolderDigestLinkError, SEFolderDigestReadError) as error:
            self.logger.error("The pack folder %s is refused: %s.", folder, type(error).__name__)
            raise self._refusal(folder, error) from error
        self.logger.debug("Listed %d pack files below %s.", len(found), folder)
        return found

    def hash_of(self, folder: Path) -> str:
        """Hash the content of a folder.

        Args:
            folder (Path): The folder to hash.

        Returns:
            str: ``sha256:`` and the hex digest.

        Raises:
            SEPackSourceReadError: If the folder holds a symbolic link, or a file cannot be read.
        """
        try:
            value = self.digest.hash_of(folder)
        except (SEFolderDigestLinkError, SEFolderDigestReadError) as error:
            self.logger.error("The pack folder %s is refused: %s.", folder, type(error).__name__)
            raise self._refusal(folder, error) from error
        self.logger.debug("Hashed the pack folder %s.", folder)
        return value

    def place(self, kind: PackKind, name: str, checkout: Path, then: Callable[[], None]) -> Path:
        """Put a checkout in the store in place of the pack's folder, then call ``then``.

        Args:
            kind (PackKind): The kind of the pack.
            name (str): The name of the pack.
            checkout (Path): The folder to copy, whose ``.git`` folder is left out.
            then (Callable[[], None]): Called once the new folder is in place, where the caller writes the lock.

        Returns:
            Path: The folder of the pack.

        Raises:
            SEPackSourceWriteError: If a copy or a move fails, naming the file or folder.
            SEException: The error of ``then``, unchanged, once the old folder is back.
        """
        folder = self.folder(kind, name)
        token = uuid.uuid4().hex[:8]
        fresh = folder.parent / f".{name}.new-{token}"
        aside = folder.parent / f".{name}.old-{token}"
        installed = False
        try:
            folder.parent.mkdir(parents=True, exist_ok=True)
            self._copy(checkout, fresh)
            if folder.exists():
                os.replace(folder, aside)
            os.replace(fresh, folder)
            installed = True
            then()
        except OSError as error:
            self._rollback(folder, fresh, aside, installed)
            failed = error.filename if error.filename else folder
            self.logger.error("Cannot place the pack in %s: %s.", folder, type(error).__name__)
            raise SEPackSourceWriteError(
                f"Cannot write {failed} while placing the pack in {folder}.",
                "Check that you may write to the store, then install the pack again.",
            ) from error
        except SEException:
            self._rollback(folder, fresh, aside, installed)
            self.logger.error("The step after placing the pack in %s failed.", folder)
            raise
        self.tree.discard(aside)
        self.logger.info("Placed the pack in %s.", folder)
        return folder

    def delete(self, kind: PackKind, name: str) -> None:
        """Remove the folder of a pack, if there is one.

        Args:
            kind (PackKind): The kind of the pack.
            name (str): The name of the pack.

        Raises:
            SEPackSourceWriteError: If the folder cannot be removed.
        """
        folder = self.folder(kind, name)
        if not folder.exists():
            self.logger.debug("No pack folder %s to delete.", folder)
            return
        try:
            self.tree.remove(folder)
        except OSError as error:
            self.logger.error("Cannot remove %s: %s.", folder, type(error).__name__)
            raise SEPackSourceWriteError(
                f"Cannot remove the folder {folder}.",
                "Check that you may write to it, then try again.",
            ) from error
        self.logger.info("Removed the pack folder %s.", folder)
