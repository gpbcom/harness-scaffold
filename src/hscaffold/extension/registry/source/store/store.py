from __future__ import annotations

# Standard library imports
import hashlib
import os
import shutil
import uuid
from logging import Logger, getLogger
from pathlib import Path
from typing import Callable, ClassVar, List, Optional, Tuple

# First-party imports
from hscaffold.core.exception import SEException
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
        logger (Logger): The logger of the class.

    Notes:
        - A pack is replaced by moving the old folder aside, then the new one into place, so a failure puts the old
          one back.
        - The hash of a pack's folder is the same on every system. For each file in sorted order, it is fed its POSIX
          path in UTF-8, a zero byte, its size in bytes as ASCII decimal, a zero byte, then its bytes as they are.
        - The content of a file is never logged.
    """

    FOLDER_PARTS: ClassVar[Tuple[str, ...]] = (".hscaffold", "packs")
    IGNORED: ClassVar[Tuple[str, ...]] = (".git",)
    ALGORITHM: ClassVar[str] = "sha256"

    def __init__(self, root: Path, logger: Optional[Logger] = None) -> None:
        """Create the store.

        Args:
            root (Path): The project root.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.root = root
        self.tree = FileTree()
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
        found: List[str] = []
        for path in folder.rglob("*"):
            relative = path.relative_to(folder)
            if any(part in self.IGNORED for part in relative.parts):
                continue
            if path.is_symlink():
                self.logger.error("The pack holds a symbolic link at %s.", relative.as_posix())
                raise SEPackSourceReadError(
                    f"The pack holds a symbolic link, {relative.as_posix()}, in {folder}.",
                    "Remove the link from the pack: a pack holds regular files only.",
                )
            if path.is_file():
                found.append(relative.as_posix())
        self.logger.debug("Listed %d files below %s.", len(found), folder)
        return sorted(found)

    def hash_of(self, folder: Path) -> str:
        """Hash the content of a folder.

        Args:
            folder (Path): The folder to hash.

        Returns:
            str: ``sha256:`` and the hex digest.

        Raises:
            SEPackSourceReadError: If a file cannot be read.
        """
        digest = hashlib.sha256()
        for name in self.files(folder):
            try:
                content = (folder / name).read_bytes()
            except OSError as error:
                self.logger.error("Cannot read %s: %s.", folder / name, type(error).__name__)
                raise SEPackSourceReadError(
                    f"Cannot read the pack file {name} in {folder}.",
                    "Check that you may read every file of the pack.",
                ) from error
            digest.update(name.encode("utf-8") + b"\0" + str(len(content)).encode("ascii") + b"\0" + content)
        self.logger.debug("Hashed the folder %s.", folder)
        return f"{self.ALGORITHM}:{digest.hexdigest()}"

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
