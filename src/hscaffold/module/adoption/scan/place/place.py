from __future__ import annotations

# Standard library imports
import os
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Set, Tuple

# First-party imports
from hscaffold.model.module.adoption.scan.file.file import FileFinding
from hscaffold.model.module.adoption.scan.language.language import LanguageFinding
from hscaffold.module.adoption.scan.tree.tree import ProjectTree


class PlaceFinder:
    """The finder of the parts of a project that belong to no pack or adapter.

    Attributes:
        HOOK_PLACES (ClassVar[Tuple[str, ...]]): The places of the hooks, relative to the root.
        OWNER_FILE (ClassVar[str]): The name of the code owners file.
        SPECIFICATION_FOLDERS (ClassVar[Tuple[str, ...]]): The usual folders of the specifications.
        PAGE_PLACES (ClassVar[Tuple[str, ...]]): The places of the page of a front end, in its folder.
        tree (ProjectTree): The tree of the project.
        logger (Logger): The logger of the finder.

    Notes:
        - It looks for names only, and reads no content.
        - ``.git/hooks`` is read directly, since the tree skips ``.git``.
    """

    HOOK_PLACES: ClassVar[Tuple[str, ...]] = (".pre-commit-config.yaml", ".githooks", ".husky")
    OWNER_FILE: ClassVar[str] = "CODEOWNERS"
    SPECIFICATION_FOLDERS: ClassVar[Tuple[str, ...]] = (
        "docs/specs",
        "docs/specifications",
        "specs",
        "specifications",
    )
    PAGE_PLACES: ClassVar[Tuple[str, ...]] = ("index.html", "public/index.html", "src/index.html")

    def __init__(self, tree: ProjectTree, logger: Optional[Logger] = None) -> None:
        """Create the finder of a project.

        Args:
            tree (ProjectTree): The tree of the project.
            logger (Optional[Logger]): The logger of the finder.
        """
        self.tree = tree
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _git_hooks(self) -> List[FileFinding]:
        """List the hooks of ``.git/hooks`` that are no sample.

        Returns:
            List[FileFinding]: One finding per file, sorted by name, empty when ``.git`` is no folder.
        """
        folder = self.tree.root / ".git" / "hooks"
        if not (self.tree.root / ".git").is_dir() or folder.is_symlink():
            self.logger.debug("No hooks folder to read in git.")
            return []
        try:
            names = sorted(os.listdir(folder))
        except OSError as error:
            self.logger.warning("The hooks of git cannot be listed: %s.", type(error).__name__)
            return []
        found = [
            FileFinding(path=f".git/hooks/{name}", file_count=1)
            for name in names
            if not name.endswith(".sample") and (folder / name).is_file() and not (folder / name).is_symlink()
        ]
        self.logger.debug("Found %d hooks in git.", len(found))
        return found

    def _hidden_folders(self) -> List[str]:
        """List the hidden top-level folders that hold a file, but ``.git``.

        Returns:
            List[str]: The folder names, sorted.
        """
        names = {
            name.split("/", 1)[0]
            for name in self.tree.files()
            if "/" in name and name.startswith(".") and name.split("/", 1)[0] != ".git"
        }
        self.logger.debug("Found %d hidden folders.", len(names))
        return sorted(names)

    ############################
    # Publicly Exposed Methods #
    ############################

    def hooks(self) -> List[FileFinding]:
        """Find the hooks of the project.

        Returns:
            List[FileFinding]: The places of ``HOOK_PLACES`` that exist, then each hook of ``.git/hooks``.
        """
        found: List[FileFinding] = []
        for place in self.HOOK_PLACES:
            finding = self.tree.finding(self.tree.root / place)
            if finding:
                found.append(finding)
        found.extend(self._git_hooks())
        self.logger.info("Found %d hooks.", len(found))
        return found

    def code_owners(self) -> List[FileFinding]:
        """Find the code owners files of the project.

        Returns:
            List[FileFinding]: The file at the root, in ``docs`` and in each hidden top-level folder but ``.git``.
        """
        places = [self.OWNER_FILE, f"docs/{self.OWNER_FILE}"]
        places.extend(f"{folder}/{self.OWNER_FILE}" for folder in self._hidden_folders())
        found: List[FileFinding] = []
        for place in places:
            finding = self.tree.finding(self.tree.root / place)
            if finding:
                found.append(finding)
        self.logger.info("Found %d code owners files.", len(found))
        return found

    def specifications(self) -> List[str]:
        """Find the folders of the specifications.

        Returns:
            List[str]: The ``SPECIFICATION_FOLDERS`` that hold a file, relative POSIX, with no trailing slash.
        """
        found = [place for place in self.SPECIFICATION_FOLDERS if self.tree.finding(self.tree.root / place)]
        self.logger.info("Found %d specifications folders.", len(found))
        return found

    def front_ends(self, languages: List[LanguageFinding]) -> List[str]:
        """Find the front ends among the recognised folders.

        Args:
            languages (List[LanguageFinding]): The languages found, with their folders.

        Returns:
            List[str]: The recognised folders that hold a page of ``PAGE_PLACES``, sorted, with no duplicate.
        """
        found: Set[str] = set()
        for language in languages:
            for folder in language.folders:
                base = folder.strip("/") or "."
                for page in self.PAGE_PLACES:
                    path: Path = self.tree.root / page if base == "." else self.tree.root / base / page
                    if self.tree.finding(path):
                        found.add(base)
                        break
        self.logger.info("Found %d front ends.", len(found))
        return sorted(found)
