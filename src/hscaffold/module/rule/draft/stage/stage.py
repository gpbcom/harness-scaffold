from __future__ import annotations

# Standard library imports
import os
import shutil
import tempfile
from logging import Logger, getLogger
from pathlib import Path, PurePosixPath
from typing import ClassVar, List, Mapping, Optional, Tuple

# First-party imports
from hscaffold.core.file.tree.tree import FileTree
from hscaffold.module.rule.draft.exception import SERuleDraftStageError


class RuleDraftStage:
    """A temporary folder that shows the project with a draft written in it, so that nothing touches the project.

    Attributes:
        SKIPPED (ClassVar[Tuple[str, ...]]): The top-level entries never shown in the stage.
        PREFIX (ClassVar[str]): The prefix of the temporary folder.
        root (Path): The project folder.
        folder (Optional[Path]): The temporary folder, ``None`` until it is built.
        logger (Logger): The logger of the class.

    Notes:
        - **Every entry the stage shows is a symbolic link to the project, so ``discard`` unlinks them all before it
          removes any folder, and a project file is never deleted nor has its mode changed.**
        - Where the system refuses symbolic links, the entry is copied instead.
    """

    SKIPPED: ClassVar[Tuple[str, ...]] = (".git",)
    PREFIX: ClassVar[str] = "hscaffold-rule-"

    def __init__(self, root: Path, logger: Optional[Logger] = None) -> None:
        """Create the stage.

        Args:
            root (Path): The project folder.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.root = root
        self.folder: Optional[Path] = None
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _link(self, source: Path, target: Path) -> None:
        """Make a target a symbolic link to a source.

        Args:
            source (Path): The project entry.
            target (Path): The link to make.
        """
        os.symlink(source, target, target_is_directory=source.is_dir())

    def _copy(self, source: Path, target: Path) -> None:
        """Copy a project entry, its own links kept as links.

        Args:
            source (Path): The project entry.
            target (Path): The copy to make.
        """
        if source.is_dir():
            shutil.copytree(source, target, symlinks=True)
        else:
            shutil.copy2(source, target, follow_symlinks=False)

    def _show(self, source: Path, target: Path) -> None:
        """Show a project entry in the stage, by a link or, if the system refuses it, by a copy.

        Args:
            source (Path): The project entry.
            target (Path): The entry of the stage.
        """
        try:
            self._link(source, target)
        except OSError as error:
            self.logger.warning("Copying %s, as no link can be made: %s.", source.name, type(error).__name__)
            self._copy(source, target)

    def _populate(self, source: Path, target: Path, paths: List[Tuple[str, ...]], top: bool) -> None:
        """Show every entry of a project folder, the folders on the way to a given file made real.

        Args:
            source (Path): The project folder.
            target (Path): The real folder of the stage.
            paths (List[Tuple[str, ...]]): The given files, relative to the folder, split into their parts.
            top (bool): Whether the folder is the project's own.
        """
        if not source.is_dir():
            return
        for entry in sorted(source.iterdir()):
            name = entry.name
            if top and name in self.SKIPPED:
                continue
            below = [path[1:] for path in paths if path[0] == name]
            if not below:
                self._show(entry, target / name)
            elif all(below) and entry.is_dir():
                (target / name).mkdir()
                self._populate(entry, target / name, below, False)
            else:
                self.logger.debug("Leaving %s out of the stage, as a draft file takes its place.", name)

    def _split(self, files: Mapping[str, str]) -> List[Tuple[str, ...]]:
        """Split the project-relative paths of the given files into their parts.

        Args:
            files (Mapping[str, str]): The texts by project-relative POSIX path.

        Returns:
            List[Tuple[str, ...]]: The parts of each path.

        Raises:
            SERuleDraftStageError: If a path is empty, absolute or leaves the project.
        """
        paths: List[Tuple[str, ...]] = []
        for name in files:
            path = PurePosixPath(name)
            if not path.parts or path.is_absolute() or ".." in path.parts or "\\" in name:
                self.logger.error("Cannot stage the path %r.", name)
                raise SERuleDraftStageError(f"Invalid draft path: {name!r}.", "Use a path inside the project.")
            paths.append(path.parts)
        return paths

    def _unlink(self, folder: Path) -> None:
        """Remove every link below a folder, without following any.

        Args:
            folder (Path): The folder.
        """
        for parent, folders, files in os.walk(folder, followlinks=False):
            for name in folders + files:
                path = Path(parent) / name
                if path.is_symlink():
                    path.unlink()
                    self.logger.debug("Unlinked %s.", path)

    ############################
    # Publicly Exposed Methods #
    ############################

    def build(self, files: Mapping[str, str]) -> Path:
        """Build the temporary folder with the project and the given files in it.

        Args:
            files (Mapping[str, str]): The texts by project-relative POSIX path.

        Returns:
            Path: The temporary folder.

        Raises:
            SERuleDraftStageError: If the folder cannot be built, after removing what was made.
        """
        paths = self._split(files)
        self.discard()
        try:
            folder = Path(tempfile.mkdtemp(prefix=self.PREFIX))
            self.folder = folder
            self._populate(self.root, folder, paths, True)
            for name, text in files.items():
                target = folder.joinpath(*PurePosixPath(name).parts)
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_text(text, encoding="utf-8", newline="")
        except OSError as error:
            self.logger.error("Cannot build the stage: %s.", type(error).__name__)
            self.discard()
            raise SERuleDraftStageError(
                f"Cannot build the draft stage: {type(error).__name__}.", "Check the temporary folder."
            ) from error
        self.logger.info("Built the stage %s.", folder)
        return folder

    def discard(self) -> None:
        """Remove the links of the stage first, then its folder, and never follow a link."""
        folder = self.folder
        self.folder = None
        if folder is None or not folder.is_dir():
            return
        self._unlink(folder)
        FileTree().discard(folder)
        self.logger.info("Discarded the stage %s.", folder)
