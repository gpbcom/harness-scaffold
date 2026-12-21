from __future__ import annotations

# Standard library imports
import html as html_text
import os
import re
import tempfile
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Optional

# First-party imports
from hscaffold.module.spec.mockup.exception import SESpecMockupUnwritable


class MockupFile:
    """A mock-up file: its stamped meta tags, and its whole-or-nothing write.

    Attributes:
        SOURCES_META (ClassVar[str]): The name of the meta tag holding the fingerprint of the sources.
        GENERATED_BY_META (ClassVar[str]): The name of the meta tag holding what generated the file.
        SKELETON_META (ClassVar[str]): The name of the meta tag that marks a skeleton.
        STAGING_SUFFIX (ClassVar[str]): The end of the name of a staging file.
        STAMP_PATTERN (ClassVar[str]): The pattern of any meta tag the class writes.
        HEAD_PATTERN (ClassVar[str]): The pattern of an opening ``head`` tag.
        HTML_PATTERN (ClassVar[str]): The pattern of an opening ``html`` tag.
        logger (Logger): The logger of the class.
    """

    SOURCES_META: ClassVar[str] = "hscaffold-sources"
    GENERATED_BY_META: ClassVar[str] = "hscaffold-generated-by"
    SKELETON_META: ClassVar[str] = "hscaffold-skeleton"
    STAGING_SUFFIX: ClassVar[str] = ".staging.html"
    STAMP_PATTERN: ClassVar[str] = r'<meta name="hscaffold-[a-z-]+" content="[^"]*">'
    HEAD_PATTERN: ClassVar[str] = r"<head(?:\s[^>]*)?>"
    HTML_PATTERN: ClassVar[str] = r"<html(?:\s[^>]*)?>"

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the handler of mock-up files.

        Args:
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _meta(self, name: str, value: str) -> str:
        """Build one meta tag.

        Args:
            name (str): The name of the tag.
            value (str): The content, escaped here.

        Returns:
            str: The tag.
        """
        return f'<meta name="{name}" content="{html_text.escape(value, quote=True)}">'

    def _content(self, path: Path, name: str) -> Optional[str]:
        """Read the content of a meta tag of an existing file.

        Args:
            path (Path): The file.
            name (str): The name of the tag.

        Returns:
            Optional[str]: The unescaped content, or None when the file or the tag is missing or the file is not UTF-8.
        """
        try:
            text = path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            self.logger.debug("The file %s has no readable text.", path)
            return None
        found = re.search(rf'<meta name="{re.escape(name)}" content="([^"]*)">', text)
        return html_text.unescape(found.group(1)) if found else None

    ############################
    # Publicly Exposed Methods #
    ############################

    def sources(self, path: Path) -> Optional[str]:
        """Read the fingerprint of the sources stamped in a mock-up.

        Args:
            path (Path): The mock-up.

        Returns:
            Optional[str]: The fingerprint, or None when there is none.
        """
        return self._content(path, self.SOURCES_META)

    def is_skeleton(self, path: Path) -> bool:
        """Tell whether a mock-up is a skeleton.

        Args:
            path (Path): The mock-up.

        Returns:
            bool: True when the file exists and carries the skeleton tag.
        """
        return self._content(path, self.SKELETON_META) == "true"

    def stamp(self, html: str, sources: str, generated_by: str, skeleton: bool = False) -> str:
        """Stamp the meta tags of a mock-up.

        Args:
            html (str): The page.
            sources (str): The fingerprint of the sources.
            generated_by (str): What generated the page.
            skeleton (bool): Whether the page is a skeleton.

        Returns:
            str: The page with its tags right after the opening ``head`` tag, which is added when missing.

        Notes:
            - Stamping a stamped page with the same values returns it unchanged.
        """
        tags = self._meta(self.SOURCES_META, sources) + self._meta(self.GENERATED_BY_META, generated_by)
        if skeleton:
            tags += self._meta(self.SKELETON_META, "true")
        clean = re.sub(self.STAMP_PATTERN, "", html)
        head = re.search(self.HEAD_PATTERN, clean, re.IGNORECASE)
        if head:
            return clean[: head.end()] + tags + clean[head.end() :]
        self.logger.debug("The page has no head, one is added.")
        wrapped = f"<head>{tags}</head>"
        root = re.search(self.HTML_PATTERN, clean, re.IGNORECASE)
        at = root.end() if root else 0
        return clean[:at] + wrapped + clean[at:]

    def staging_path(self, path: Path) -> Path:
        """Give the hidden staging file of a mock-up.

        Args:
            path (Path): The mock-up.

        Returns:
            Path: The staging file, beside the mock-up.
        """
        return path.parent / ("." + path.stem + self.STAGING_SUFFIX)

    def write(self, path: Path, html: str) -> None:
        """Write a mock-up whole or not at all.

        Args:
            path (Path): The mock-up.
            html (str): The page.

        Raises:
            SESpecMockupUnwritable: When the file cannot be written.

        Notes:
            - A file that already holds these bytes is left untouched.
        """
        data = html.replace("\r\n", "\n").replace("\r", "\n").encode("utf-8")
        if path.is_file() and path.read_bytes() == data:
            self.logger.debug("The mock-up %s is unchanged.", path)
            return
        temporary: Optional[str] = None
        try:
            path.parent.mkdir(parents=True, exist_ok=True)
            handle, temporary = tempfile.mkstemp(dir=path.parent, prefix=".", suffix=".tmp")
            with os.fdopen(handle, "wb") as stream:
                stream.write(data)
            os.replace(temporary, path)
        except OSError as error:
            if temporary is not None:
                Path(temporary).unlink(missing_ok=True)
            self.logger.error("The mock-up %s cannot be written: %s", path, type(error).__name__)
            raise SESpecMockupUnwritable(
                f"{path} cannot be written.",
                "Check that the folder exists and is writable.",
            ) from error
        self.logger.info("Wrote the mock-up %s.", path)

    def remove(self, path: Path) -> None:
        """Remove a file when it exists.

        Args:
            path (Path): The file.
        """
        if path.exists():
            path.unlink()
            self.logger.info("Removed %s.", path)
