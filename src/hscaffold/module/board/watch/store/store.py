from __future__ import annotations

# Standard library imports
import json
import os
from logging import Logger, getLogger
from pathlib import Path
from re import ASCII, fullmatch
from typing import ClassVar, List, Optional

# First-party imports
from hscaffold.core.exception.base_exceptions import SEException
from hscaffold.model.module.board.watch.watch import PullRequestWatch
from hscaffold.module.board.watch.exception import SEWatchFileUnreadable, SEWatchFileUnwritable


class PullRequestWatchFile:
    """Read and write the untracked watch files, ``<git-dir>/hscaffold/watch/<number>.json`` (E-F6-04).

    Attributes:
        FOLDER (ClassVar[str]): The folder of the engine, in the Git folder.
        SUBFOLDER (ClassVar[str]): The folder of the watch files, in the folder of the engine.
        SUFFIX (ClassVar[str]): The suffix of a watch file.
        SET_ASIDE_SUFFIX (ClassVar[str]): The suffix added to a file set aside.
        GIT_DIR_PREFIX (ClassVar[str]): The prefix of the line of a ``.git`` file that names the Git folder.
        root (Path): The root of the project.
        logger (Logger): Logger instance.

    Notes:
        - The bytes written are the same on every system: UTF-8 with LF line ends.
        - **The files are never tracked**, since they live in the Git folder (BR-F6-02).
        - **No content is ever logged or quoted in an error**, only the path and the type of the error (REQ-T08-03).
    """

    FOLDER: ClassVar[str] = "hscaffold"
    SUBFOLDER: ClassVar[str] = "watch"
    SUFFIX: ClassVar[str] = ".json"
    SET_ASIDE_SUFFIX: ClassVar[str] = ".set-aside"
    GIT_DIR_PREFIX: ClassVar[str] = "gitdir:"

    def __init__(self, root: Path, logger: Optional[Logger] = None) -> None:
        """Create the file handle.

        Args:
            root (Path): The root of the project.
            logger (Optional[Logger]): Logger to use. A logger named after the module is created when omitted.
        """
        self.root = root
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _git_dir(self) -> Path:
        """Find the Git folder of the project.

        Returns:
            Path: ``root/.git`` when it is a folder, else the folder of its ``gitdir:`` line, resolved against the root.
        """
        dot_git = self.root / ".git"
        if dot_git.is_file():
            try:
                text = dot_git.read_text(encoding="utf-8")
            except OSError as error:
                self.logger.warning("Git file %s cannot be read: %s.", dot_git, type(error).__name__)
                return dot_git
            for line in text.splitlines():
                if line.startswith(self.GIT_DIR_PREFIX):
                    target = Path(line[len(self.GIT_DIR_PREFIX) :].strip())
                    self.logger.debug("Git folder of %s is %s.", self.root, target)
                    return target if target.is_absolute() else self.root / target
        return dot_git

    def _discard(self, temporary: Path) -> None:
        """Delete a temporary file left by a write that failed.

        Args:
            temporary (Path): The temporary file.
        """
        try:
            temporary.unlink(missing_ok=True)
        except OSError as error:
            self.logger.warning("Temporary file %s cannot be deleted: %s.", temporary, type(error).__name__)
        else:
            self.logger.debug("No temporary file left at %s.", temporary)

    ############################
    # Publicly Exposed Methods #
    ############################

    def folder(self) -> Path:
        """Return the folder of the watch files.

        Returns:
            Path: ``<git-dir>/hscaffold/watch``.
        """
        return self._git_dir() / self.FOLDER / self.SUBFOLDER

    def path(self, number: int) -> Path:
        """Return the path of the watch file of a pull request.

        Args:
            number (int): The number of the pull request.

        Returns:
            Path: ``<folder>/<number>.json``.
        """
        return self.folder() / f"{number}{self.SUFFIX}"

    def numbers(self) -> List[int]:
        """List the pull requests that have a watch file.

        Returns:
            List[int]: Their numbers, sorted, empty when the folder is absent.

        Raises:
            SEWatchFileUnreadable: If the folder cannot be listed.
        """
        folder = self.folder()
        try:
            names = [entry.name for entry in folder.iterdir()]
        except FileNotFoundError:
            self.logger.debug("No watch folder at %s.", folder)
            return []
        except OSError as error:
            self.logger.error("Watch folder %s cannot be listed: %s.", folder, type(error).__name__)
            raise SEWatchFileUnreadable(
                f"{folder} cannot be listed: {type(error).__name__}.",
                "Check that the Git folder is readable.",
            ) from error
        pattern = rf"([0-9]+){self.SUFFIX}"
        matches = [fullmatch(pattern, name, ASCII) for name in names]
        numbers = sorted(int(match.group(1)) for match in matches if match)
        self.logger.debug("Found %d watch files in %s.", len(numbers), folder)
        return numbers

    def read(self, number: int) -> Optional[PullRequestWatch]:
        """Read the watch file of a pull request.

        Args:
            number (int): The number of the pull request.

        Returns:
            Optional[PullRequestWatch]: The watch, or None when there is no file.

        Raises:
            SEWatchFileUnreadable: If the file cannot be read, is not JSON or does not validate.
        """
        path = self.path(number)
        try:
            text = path.read_text(encoding="utf-8")
            watch = PullRequestWatch.model_validate(json.loads(text))
        except FileNotFoundError:
            self.logger.debug("No watch file at %s.", path)
            return None
        except (OSError, ValueError, SEException) as error:
            self.logger.error("Watch file %s is invalid: %s.", path, type(error).__name__)
            raise SEWatchFileUnreadable(
                f"{path} cannot be read: {type(error).__name__}.",
                "Set the file aside, or delete it.",
            ) from error
        self.logger.info("Read the watch file %s.", path)
        return watch

    def write(self, watch: PullRequestWatch) -> None:
        """Write the watch file of a pull request, creating its folders.

        Args:
            watch (PullRequestWatch): The watch to write.

        Raises:
            SEWatchFileUnwritable: If the file cannot be written.

        Notes:
            - A temporary file replaces the file, so that a reader never sees a half-written one.
        """
        path = self.path(watch.number)
        temporary = path.with_name(f"{path.name}.{os.getpid()}.tmp")
        data = watch.model_dump(mode="json", by_alias=True)
        text = json.dumps(data, indent=2, ensure_ascii=False, sort_keys=True) + "\n"
        try:
            path.parent.mkdir(parents=True, exist_ok=True)
            with temporary.open("w", encoding="utf-8", newline="\n") as handle:
                handle.write(text)
            temporary.replace(path)
        except OSError as error:
            self._discard(temporary)
            self.logger.error("Watch file %s cannot be changed: %s.", path, type(error).__name__)
            raise SEWatchFileUnwritable(
                f"{path} cannot be changed: {type(error).__name__}.",
                "Check that the Git folder is writable.",
            ) from error
        self.logger.info("Wrote the watch file %s.", path)

    def set_aside(self, number: int) -> Path:
        """Rename the watch file of a pull request, replacing a file set aside before.

        Args:
            number (int): The number of the pull request.

        Returns:
            Path: ``<folder>/<number>.json.set-aside``.

        Raises:
            SEWatchFileUnwritable: If the file cannot be renamed.
        """
        path = self.path(number)
        target = path.with_name(f"{path.name}{self.SET_ASIDE_SUFFIX}")
        try:
            path.replace(target)
        except OSError as error:
            self.logger.error("Watch file %s cannot be changed: %s.", path, type(error).__name__)
            raise SEWatchFileUnwritable(
                f"{path} cannot be changed: {type(error).__name__}.",
                "Check that the Git folder is writable.",
            ) from error
        self.logger.info("Set the watch file %s aside as %s.", path, target.name)
        return target

    def remove(self, number: int) -> bool:
        """Delete the watch file of a pull request.

        Args:
            number (int): The number of the pull request.

        Returns:
            bool: True when a file was deleted, False when there was none.

        Raises:
            SEWatchFileUnwritable: If the file cannot be deleted.
        """
        path = self.path(number)
        try:
            path.unlink()
        except FileNotFoundError:
            self.logger.debug("No watch file to delete at %s.", path)
            return False
        except OSError as error:
            self.logger.error("Watch file %s cannot be changed: %s.", path, type(error).__name__)
            raise SEWatchFileUnwritable(
                f"{path} cannot be changed: {type(error).__name__}.",
                "Check that the Git folder is writable.",
            ) from error
        self.logger.info("Deleted the watch file %s.", path)
        return True
