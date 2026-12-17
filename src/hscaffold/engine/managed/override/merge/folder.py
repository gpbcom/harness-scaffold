from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path, PurePosixPath, PureWindowsPath
from typing import ClassVar, Optional

# First-party imports
from hscaffold.engine.managed.override.merge.exception import SEMergeBaseUnreadable, SEMergeBaseUnwritable


class MergeBaseFolder:
    """The bases folder of a scope: the engine's previous render of each overridden file.

    Attributes:
        DEFAULT_FOLDER (ClassVar[str]): The bases folder, relative to the scope root.
        BOM (ClassVar[str]): The byte order mark stripped from a base on read.
        root (Path): The root of the scope.
        path (Path): The bases folder.
        logger (Logger): The logger of the folder.

    Notes:
        - **It never touches the overrides folder.**
        - **The content of a base is never logged**, only paths and type names.
    """

    DEFAULT_FOLDER: ClassVar[str] = ".hscaffold/bases"
    BOM: ClassVar[str] = "﻿"

    def __init__(self, root: Path, folder: Optional[str] = None, logger: Optional[Logger] = None) -> None:
        """Create the bases folder of a scope.

        Args:
            root (Path): The root of the scope.
            folder (Optional[str]): The bases folder relative to the root, the default one when empty.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.root = root
        self.path = root / (folder or self.DEFAULT_FOLDER)
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _leaves(self, target: str) -> bool:
        """Tell whether a target is absolute or holds a ``..`` segment.

        Args:
            target (str): The target path, with ``/`` separators.

        Returns:
            bool: Whether the target cannot stay inside the folder.
        """
        posix = PurePosixPath(target)
        windows = PureWindowsPath(target)
        self.logger.debug("Checking the base target %s.", target)
        return posix.is_absolute() or bool(windows.drive) or bool(windows.root) or ".." in posix.parts

    def _outside(self, file: Path) -> bool:
        """Tell whether a file resolves outside the folder.

        Args:
            file (Path): The path of the base file.

        Returns:
            bool: Whether the resolved file is outside the folder.

        Raises:
            OSError: If the path cannot be resolved.
        """
        return not file.resolve().is_relative_to(self.path.resolve())

    def _readable(self, target: str) -> Path:
        """Return the file of a base, checked to stay inside the folder.

        Args:
            target (str): The target path, with ``/`` separators.

        Returns:
            Path: The path of the base file, which may not exist.

        Raises:
            SEMergeBaseUnreadable: If the target leaves the folder.
        """
        file = self.path / target
        try:
            leaves = self._leaves(target) or self._outside(file)
        except (OSError, RuntimeError) as error:
            self.logger.error("Cannot resolve the base of %s: %s.", target, type(error).__name__)
            raise SEMergeBaseUnreadable(
                f"The base of {target} cannot be read.",
                "Check that the path of the base is a file that you may read.",
            ) from error
        if leaves:
            self.logger.error("The base of %s leaves the bases folder.", target)
            raise SEMergeBaseUnreadable(
                f"The base of {target} leaves the bases folder.",
                "Use a path inside the bases folder, with no '..' segment.",
            )
        return file

    def _writable(self, target: str) -> Path:
        """Return the file of a base to write, checked to stay inside the folder.

        Args:
            target (str): The target path, with ``/`` separators.

        Returns:
            Path: The path of the base file.

        Raises:
            SEMergeBaseUnwritable: If the target leaves the folder.
        """
        file = self.path / target
        try:
            leaves = self._leaves(target) or self._outside(file)
        except (OSError, RuntimeError) as error:
            self.logger.error("Cannot resolve the base of %s: %s.", target, type(error).__name__)
            raise SEMergeBaseUnwritable(
                f"The base of {target} cannot be written.",
                "Check that the bases folder is a folder that you may write.",
            ) from error
        if leaves:
            self.logger.error("The base of %s leaves the bases folder.", target)
            raise SEMergeBaseUnwritable(
                f"The base of {target} leaves the bases folder.",
                "Use a path inside the bases folder, with no '..' segment.",
            )
        return file

    ############################
    # Publicly Exposed Methods #
    ############################

    def read(self, target: str) -> Optional[str]:
        """Read the base of a managed file.

        Args:
            target (str): The managed file's path relative to the scope root, a backslash read as ``/``.

        Returns:
            Optional[str]: The base text without its leading byte order mark, or None when no base exists.

        Raises:
            SEMergeBaseUnreadable: If the target leaves the folder, or the file cannot be read or is not UTF-8.
        """
        target = target.replace("\\", "/")
        file = self._readable(target)
        if not file.exists():
            self.logger.debug("No base for %s.", target)
            return None
        try:
            text = file.read_bytes().decode("utf-8")
        except UnicodeDecodeError as error:
            self.logger.error("The base of %s is not valid UTF-8.", target)
            raise SEMergeBaseUnreadable(
                f"The base of {target} is not valid UTF-8.",
                "Delete the base, so that the next generation writes it again.",
            ) from error
        except OSError as error:
            self.logger.error("Cannot read the base of %s: %s.", target, type(error).__name__)
            raise SEMergeBaseUnreadable(
                f"The base of {target} cannot be read.",
                "Check that the path of the base is a file that you may read.",
            ) from error
        self.logger.debug("Read the base of %s.", target)
        return text.removeprefix(self.BOM)

    def save(self, target: str, text: str) -> None:
        """Write the base of a managed file, with its parent folders.

        Args:
            target (str): The managed file's path relative to the scope root, a backslash read as ``/``.
            text (str): The text to keep, written as UTF-8 with its line ends as given.

        Raises:
            SEMergeBaseUnwritable: If the target leaves the folder or the file cannot be written.
        """
        target = target.replace("\\", "/")
        file = self._writable(target)
        try:
            file.parent.mkdir(parents=True, exist_ok=True)
            file.write_bytes(text.encode("utf-8"))
        except OSError as error:
            self.logger.error("Cannot write the base of %s: %s.", target, type(error).__name__)
            raise SEMergeBaseUnwritable(
                f"The base of {target} cannot be written.",
                "Check that the bases folder is a folder that you may write.",
            ) from error
        self.logger.info("Saved the base of %s.", target)
