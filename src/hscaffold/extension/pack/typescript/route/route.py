from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import PurePosixPath
from typing import ClassVar, List, Optional, Sequence, Tuple

# First-party imports
from hscaffold.extension.pack.scanner import CodeItemScanner
from hscaffold.model.extension.pack.code.item.item import CodeItem
from hscaffold.model.extension.pack.enums import CodeItemKind


class TypeScriptRouteScanner(CodeItemScanner):
    """Find the file-system routes of the ``pages/`` and ``app/`` folders from a file's path.

    Attributes:
        KINDS (ClassVar[Tuple[CodeItemKind, ...]]): The kinds of item the scanner finds, routes and screens.
        EXTENSIONS (ClassVar[Tuple[str, ...]]): The file extensions of a page, lower case.
        PAGES_FOLDER (ClassVar[str]): The folder of the Next.js pages router and of Nuxt.
        APP_FOLDER (ClassVar[str]): The folder of the Next.js app router.
        PAGE_FILE (ClassVar[str]): The stem of a page file of the app router.
        INDEX_FILE (ClassVar[str]): The stem that stands for its folder in the pages router.
        SKIPPED (ClassVar[Tuple[str, ...]]): The names below ``pages/`` that are no page.
        logger (Logger): The logger of the scanner.

    Notes:
        - The source is never read: the route comes from the path alone.
        - A file below a ``pages`` folder follows the rules of that folder only, even below an ``app`` folder.
    """

    KINDS: ClassVar[Tuple[CodeItemKind, ...]] = (CodeItemKind.ROUTE, CodeItemKind.SCREEN)
    EXTENSIONS: ClassVar[Tuple[str, ...]] = (".tsx", ".jsx", ".ts", ".js", ".vue")
    PAGES_FOLDER: ClassVar[str] = "pages"
    APP_FOLDER: ClassVar[str] = "app"
    PAGE_FILE: ClassVar[str] = "page"
    INDEX_FILE: ClassVar[str] = "index"
    SKIPPED: ClassVar[Tuple[str, ...]] = ("_app", "_document", "_error", "api")

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Store the logger.

        Args:
            logger (Optional[Logger]): The logger to use, or ``None`` for the module's own.
        """
        super().__init__()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _pages_route(self, segments: Sequence[str]) -> Optional[str]:
        """Give the route of a file of the pages router.

        Args:
            segments (Sequence[str]): The folders after ``pages/``, then the file's stem.

        Returns:
            Optional[str]: The route, or ``None`` if the file is no page.
        """
        if any(segment in self.SKIPPED or segment.startswith("_") for segment in segments):
            self.logger.debug("Skipped %s below a pages folder, which is no page.", "/".join(segments))
            return None
        kept = segments[:-1] if segments[-1] == self.INDEX_FILE else segments
        self.logger.debug("Read a route of %d segments from a pages folder.", len(kept))
        return "/" + "/".join(kept)

    def _app_route(self, segments: Sequence[str]) -> str:
        """Give the route of a page of the app router.

        Args:
            segments (Sequence[str]): The folders between ``app/`` and the page file.

        Returns:
            str: The route, its route groups ``(name)`` left out.
        """
        kept = [segment for segment in segments if not (segment.startswith("(") and segment.endswith(")"))]
        self.logger.debug("Read a route of %d segments from an app folder.", len(kept))
        return "/" + "/".join(kept)

    def _route_of(self, path: str) -> Optional[str]:
        """Give the route a file serves.

        Args:
            path (str): The POSIX path of the file.

        Returns:
            Optional[str]: The route, or ``None`` if the file is no page.
        """
        file = PurePosixPath(path)
        folders = file.parts[:-1]
        if file.suffix.lower() not in self.EXTENSIONS:
            self.logger.debug("%s has no extension of a page.", path)
            return None
        if self.PAGES_FOLDER in folders:
            below = folders[folders.index(self.PAGES_FOLDER) + 1 :]
            return self._pages_route((*below, file.stem))
        if file.stem == self.PAGE_FILE and self.APP_FOLDER in folders:
            return self._app_route(folders[folders.index(self.APP_FOLDER) + 1 :])
        self.logger.debug("%s is in no folder of file-system routes.", path)
        return None

    ############################
    # Publicly Exposed Methods #
    ############################

    def items_of(self, path: str, source: str) -> List[CodeItem]:
        """List the route and the screen of a page file.

        Args:
            path (str): The POSIX path of the file.
            source (str): The text of the file, never read.

        Returns:
            List[CodeItem]: The route then the screen, or nothing if the file is no page.
        """
        route = self._route_of(path)
        if route is None:
            return []
        self.logger.info("Found the route %s in %s.", route, path)
        return [CodeItem(kind=kind, name=route, file=path, line=1) for kind in self.KINDS]
