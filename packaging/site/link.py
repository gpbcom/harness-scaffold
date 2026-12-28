from __future__ import annotations

# Standard library imports
import logging
import os
import re
import sys
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Tuple
from urllib.parse import unquote, urlsplit

# First-party imports
from broken import BrokenLink
from parser import LinkParser


class SiteLinkCheck:
    """Check of the internal links of the built documentation site.

    Attributes:
        EXTERNAL (Tuple[str, ...]): Beginnings of the links that leave the site.
        FOLDER_VARIABLE (str): Environment variable naming the folder of the built site.
        FOLDER (str): Default folder of the built site, relative to the working folder.
        SITEMAP (str): File of the built site that lists the public address of each page.
        LOCATION (re.Pattern[str]): Pattern of one address of the sitemap.
        site (Path): Folder of the built site.
        logger (Logger): Logger of the check.

    Notes:
        - ``docs-site.yml`` runs this file by path with ``uv run --no-project python``, so it uses the standard
          library only and is never imported as a package.
        - Running it by path puts its own folder first on ``sys.path``, where its neighbours are found.
        - External links are never fetched: only the files of the built site are checked.
    """

    EXTERNAL: ClassVar[Tuple[str, ...]] = ("http:", "https:", "mailto:", "data:", "javascript:", "tel:", "//")
    FOLDER_VARIABLE: ClassVar[str] = "HSCAFFOLD_SITE_FOLDER"
    FOLDER: ClassVar[str] = "site"
    SITEMAP: ClassVar[str] = "sitemap.xml"
    LOCATION: ClassVar[re.Pattern[str]] = re.compile(r"<loc>\s*(https?://[^<\s]+)\s*</loc>")

    def __init__(self, site: Path, logger: Optional[Logger] = None) -> None:
        """Create the check of one site.

        Args:
            site (Path): Folder of the built site.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.site = site
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _public_path(self) -> str:
        """Give the path under which the site is published.

        Returns:
            str: The path of the shortest address of the sitemap, ``/`` when the sitemap names none.

        Notes:
            - With a ``site_url``, MkDocs writes the links of ``404.html`` from the root of the host, below this path.
        """
        sitemap = self.site / self.SITEMAP
        text = sitemap.read_text(encoding="utf-8") if sitemap.is_file() else ""
        paths = [urlsplit(address).path for address in self.LOCATION.findall(text)]
        public = min(paths, key=len, default="").rstrip("/") + "/"
        self.logger.debug("The site %s is published under %s.", self.site, public)
        return public

    ############################
    # Publicly Exposed Methods #
    ############################

    def pages(self) -> List[Path]:
        """List the HTML pages of the site.

        Returns:
            List[Path]: Every ``*.html`` file below the site folder, sorted.

        Raises:
            FileNotFoundError: When the site is not a folder.
        """
        if not self.site.is_dir():
            self.logger.error("The folder %s does not exist.", self.site)
            raise FileNotFoundError(f"The folder {self.site} does not exist.")
        pages = sorted(path for path in self.site.rglob("*.html") if path.is_file())
        self.logger.debug("Found %d pages below %s.", len(pages), self.site)
        return pages

    def internal(self, target: str) -> bool:
        """Tell whether a link names a file of the site.

        Args:
            target (str): The link as written in the page.

        Returns:
            bool: ``False`` for an empty link, a fragment of the page or a link starting with one of ``EXTERNAL``.
        """
        return bool(target) and not target.startswith("#") and not target.lower().startswith(self.EXTERNAL)

    def resolve(self, page: Path, target: str) -> Path:
        """Give the file a link names.

        Args:
            page (Path): Path of the page holding the link.
            target (str): The link as written in the page.

        Returns:
            Path: The file, which may not exist. A folder gives its ``index.html``.

        Notes:
            - A link holding only a query names its own page.
            - A link from the root of the host loses the public path of the site, when it starts with it.
        """
        path = unquote(target.partition("#")[0].partition("?")[0])
        if not path:
            return page
        base = page.parent
        if path.startswith("/"):
            base = self.site
            public = self._public_path()
            if path.startswith(public):
                path = path[len(public) - 1 :]
        named = Path(os.path.normpath(base / path.lstrip("/")))
        if path.endswith("/") or named.is_dir():
            named = named / "index.html"
        self.logger.debug("The link %s of %s names %s.", target, page, named)
        return named

    def broken(self) -> List[BrokenLink]:
        """Find the internal links that lead to no file of the site.

        Returns:
            List[BrokenLink]: The broken links, by page then order of appearance.

        Raises:
            FileNotFoundError: When the site is not a folder.
        """
        pages = self.pages()
        root = self.site.resolve()
        found: List[BrokenLink] = []
        for page in pages:
            parser = LinkParser()
            parser.feed(page.read_text(encoding="utf-8"))
            parser.close()
            for target in filter(self.internal, parser.links):
                named = self.resolve(page, target)
                if not named.is_file() or not named.resolve().is_relative_to(root):
                    found.append(BrokenLink(page.relative_to(self.site).as_posix(), target))
        self.logger.info("Checked %d pages and found %d broken links.", len(pages), len(found))
        return found

    @staticmethod
    def main() -> int:
        """Check the site named by the environment and write each broken link.

        Returns:
            int: 0 when no link is broken, 1 when one is, 2 when the folder does not exist.

        Notes:
            - The logs go to the standard error, so the standard output holds the answer alone.
        """
        logging.basicConfig(stream=sys.stderr, level=logging.WARNING)
        check = SiteLinkCheck(Path(os.environ.get(SiteLinkCheck.FOLDER_VARIABLE) or SiteLinkCheck.FOLDER))
        try:
            broken = check.broken()
        except FileNotFoundError as error:
            sys.stdout.write(f"{error}\n")
            return 2
        for link in broken:
            sys.stdout.write(link.line() + "\n")
        sys.stdout.write(f"The check of {check.site} found {len(broken)} broken links.\n")
        check.logger.info("Wrote the answer of the link check of %s.", check.site)
        return 1 if broken else 0


if __name__ == "__main__":
    sys.exit(SiteLinkCheck.main())
