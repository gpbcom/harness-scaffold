from __future__ import annotations

# Standard library imports
import os
from logging import Logger, getLogger
from pathlib import Path, PurePosixPath
from typing import ClassVar, Dict, List, Optional, Sequence, Tuple

# First-party imports
from hscaffold.extension.pack.pack import LanguagePack
from hscaffold.model.core.config.interface.config import InterfaceConfig
from hscaffold.model.extension.pack.code.item.item import CodeItem
from hscaffold.model.extension.pack.enums import CodeItemKind
from hscaffold.model.module.adoption.screen.enums import ScreenOrigin
from hscaffold.model.module.adoption.screen.found.found import FoundScreen


class ScreenRouteFinder:
    """Finds the screens of an existing application from the routes of its source files (UC-F10-06 step 3).

    Attributes:
        SKIPPED_FOLDERS (ClassVar[Tuple[str, ...]]): The folder names left out wherever they are.
        root (Path): The root folder of the project, which is only read.
        packs (Sequence[Tuple[str, LanguagePack]]): The pairs of pack id and pack.
        skipped (Tuple[str, ...]): More folders left out, relative to the root, with forward slashes.
        logger (Logger): Logger of the finder.
    """

    SKIPPED_FOLDERS: ClassVar[Tuple[str, ...]] = (".git", "node_modules", ".venv", "__pycache__", "dist", "build")

    def __init__(
        self,
        root: Path,
        packs: Sequence[Tuple[str, LanguagePack]],
        skipped: Sequence[str] = (),
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the finder.

        Args:
            root (Path): The root folder of the project.
            packs (Sequence[Tuple[str, LanguagePack]]): The pairs of pack id and pack.
            skipped (Sequence[str]): More folders to leave out, relative to the root, with forward slashes.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.root = root
        self.packs = packs
        self.skipped = tuple(PurePosixPath(folder).as_posix() for folder in skipped)
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _scanners(self) -> List[Tuple[str, LanguagePack]]:
        """List the packs whose scanner finds screens.

        Returns:
            List[Tuple[str, LanguagePack]]: The pairs of pack id and pack.
        """
        scanners = [(name, pack) for name, pack in self.packs if CodeItemKind.SCREEN in pack.scanned_kinds()]
        self.logger.debug("%d of %d packs scan screens.", len(scanners), len(self.packs))
        return scanners

    def _files(self) -> List[str]:
        """List the files below the root, leaving out the hidden and skipped folders.

        Returns:
            List[str]: The relative POSIX paths, sorted.
        """
        files: List[str] = []
        for folder, folders, names in os.walk(self.root):
            parent = Path(folder).relative_to(self.root)
            folders[:] = [
                name
                for name in folders
                if not name.startswith(".")
                and name not in self.SKIPPED_FOLDERS
                and (parent / name).as_posix() not in self.skipped
            ]
            files.extend((parent / name).as_posix() for name in names if (Path(folder) / name).is_file())
        self.logger.debug("Listed %d files to scan.", len(files))
        return sorted(files)

    def _source(self, relative: str) -> Optional[str]:
        """Read one file as UTF-8.

        Args:
            relative (str): The relative POSIX path of the file.

        Returns:
            Optional[str]: The text, or ``None`` when the file cannot be read.
        """
        try:
            source = (self.root / relative).read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as error:
            self.logger.warning("Skipped the unreadable file %s: %s.", relative, type(error).__name__)
            return None
        self.logger.debug("Read %s.", relative)
        return source

    def _pairs(self, items: Sequence[CodeItem]) -> List[Tuple[str, int]]:
        """Pair each screen item with the route item of the same file and line.

        Args:
            items (Sequence[CodeItem]): The items a pack found in one file.

        Returns:
            List[Tuple[str, int]]: The route and line of each pair whose route starts with ``/``.
        """
        routes: Dict[Tuple[str, int], str] = {}
        for item in items:
            if item.kind is CodeItemKind.ROUTE:
                routes.setdefault((item.file, item.line), item.name.split(" ")[-1])
        pairs = [
            (routes[(item.file, item.line)], item.line)
            for item in items
            if item.kind is CodeItemKind.SCREEN and routes.get((item.file, item.line), "").startswith("/")
        ]
        self.logger.debug("Paired %d screens with a route.", len(pairs))
        return pairs

    ############################
    # Publicly Exposed Methods #
    ############################

    def has_scanner(self) -> bool:
        """Tell whether a pack can find screens.

        Returns:
            bool: ``True`` when the scanned kinds of one of the packs hold ``CodeItemKind.SCREEN``.
        """
        return bool(self._scanners())

    def find(self, interface: InterfaceConfig) -> List[FoundScreen]:
        """Find the screens of one interface from the routes of the project, reading only.

        Args:
            interface (InterfaceConfig): The interface the screens belong to.

        Returns:
            List[FoundScreen]: One screen per route, the first by file and line, sorted by route.
        """
        scanners = self._scanners()
        files = self._files() if scanners else []
        screens: List[FoundScreen] = []
        for relative in files:
            source = self._source(relative)
            if source is None:
                continue
            for pack_id, pack in scanners:
                screens.extend(
                    FoundScreen(
                        interface=interface.name,
                        kind=interface.kind,
                        route=route,
                        origin=ScreenOrigin.ROUTE,
                        file=relative,
                        line=line,
                        pack=pack_id,
                    )
                    for route, line in self._pairs(pack.scan(relative, source))
                )
        first: Dict[str, FoundScreen] = {}
        for screen in sorted(screens, key=lambda found: (found.file or "", found.line or 0)):
            first.setdefault(screen.route, screen)
        self.logger.info("Found %d screens in %d files.", len(first), len(files))
        return [first[route] for route in sorted(first)]
