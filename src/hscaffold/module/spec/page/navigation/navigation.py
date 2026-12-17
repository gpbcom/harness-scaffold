from __future__ import annotations

# Standard library imports
import os
import re
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Tuple

# First-party imports
from hscaffold.module.spec.exception import SESpecNavigationUnparsable


class SpecPageNavigation:
    """The breadcrumb, the footer and the next link of the previous page.

    Attributes:
        SEPARATOR (ClassVar[str]): The separator of the parts of a breadcrumb.
        FOOTER_SEPARATOR (ClassVar[str]): The separator of the parts of a footer.
        PREVIOUS (ClassVar[str]): The icon of the previous link.
        UP (ClassVar[str]): The up link.
        NEXT (ClassVar[str]): The icon of the next link.
        RULE (ClassVar[str]): The line that starts a footer.
        HEADING (ClassVar[str]): The pattern of a heading with an icon and a text.
        logger (Logger): The logger of the navigation.
    """

    SEPARATOR: ClassVar[str] = " › "
    FOOTER_SEPARATOR: ClassVar[str] = " · "
    PREVIOUS: ClassVar[str] = "⬅️"
    UP: ClassVar[str] = "⬆️ [Up](README.md)"
    NEXT: ClassVar[str] = "➡️"
    RULE: ClassVar[str] = "---"
    HEADING: ClassVar[str] = r"^# (\S+) (.+?)\s*$"

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the navigation.

        Args:
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _heading(self, path: Path) -> Tuple[str, str]:
        """Read the icon and the text of the first ``# `` line of a page.

        Args:
            path (Path): The page.

        Returns:
            Tuple[str, str]: The icon and the text.

        Raises:
            SESpecNavigationUnparsable: When the page is missing or has no heading with an icon and a text.
        """
        try:
            lines = path.read_text(encoding="utf-8").splitlines()
        except OSError as error:
            self.logger.error("Cannot read %s: %s.", path, type(error).__name__)
            raise SESpecNavigationUnparsable(
                f"Cannot read {path}: {type(error).__name__}.",
                "Create the file with a heading such as '# <icon> Title'.",
            ) from error
        for number, line in enumerate(lines, start=1):
            if line.startswith("# "):
                found = re.match(self.HEADING, line)
                if found:
                    return found.group(1), found.group(2)
                self.logger.error("The heading of %s line %d has no icon and text.", path, number)
                raise SESpecNavigationUnparsable(
                    f"The heading of {path} at line {number} has no icon and text.",
                    "Write the heading as '# <icon> <text>'.",
                )
        self.logger.error("The page %s has no heading.", path)
        raise SESpecNavigationUnparsable(
            f"The page {path} has no '# ' heading.",
            "Add a first line such as '# <icon> Title'.",
        )

    ############################
    # Publicly Exposed Methods #
    ############################

    def breadcrumb(self, specs_root: Path, folder: Path, last: str) -> str:
        """Build the breadcrumb of a new page.

        Args:
            specs_root (Path): The specifications folder.
            folder (Path): The folder of the page.
            last (str): The last part, the page itself.

        Returns:
            str: One linked part per README from ``specs_root`` down to ``folder``, then ``last``.

        Raises:
            SESpecNavigationUnparsable: When a README is missing or has no usable heading.
        """
        chain = [folder]
        while chain[0] != specs_root and specs_root in chain[0].parents:
            chain.insert(0, chain[0].parent)
        parts: List[str] = []
        for directory in chain:
            readme = directory / "README.md"
            icon, text = self._heading(readme)
            link = Path(os.path.relpath(readme, folder)).as_posix()
            parts.append(f"{icon} [{text}]({link})")
        parts.append(last)
        self.logger.debug("Built a breadcrumb of %d parts.", len(parts))
        return self.SEPARATOR.join(parts)

    def link(self, path: Path) -> str:
        """Build the link to a page.

        Args:
            path (Path): The page.

        Returns:
            str: ``[<heading without its icon>](<file name>)``.

        Raises:
            SESpecNavigationUnparsable: When the page has no usable heading.
        """
        _, text = self._heading(path)
        self.logger.debug("Linked the page %s.", path.name)
        return f"[{text}]({path.name})"

    def footer(self, previous_link: Optional[str]) -> str:
        """Build the footer line of a new page.

        Args:
            previous_link (Optional[str]): The link to the previous page, ``None`` for the first page.

        Returns:
            str: The footer line.
        """
        if previous_link is None:
            self.logger.debug("The first page has only the up link.")
            return self.UP
        self.logger.debug("The footer links the previous page.")
        return f"{self.PREVIOUS} {previous_link}{self.FOOTER_SEPARATOR}{self.UP}"

    def linked(self, text: str, path: Path, next_link: str) -> str:
        """Add the next link to the footer of the previous page.

        Args:
            text (str): The text of the previous page.
            path (Path): The previous page, for messages.
            next_link (str): The link to the new page.

        Returns:
            str: The text with the next link as the last part of its footer line.

        Raises:
            SESpecNavigationUnparsable: When the page has no footer line.
        """
        lines = text.splitlines(keepends=True)
        rules = [index for index, line in enumerate(lines) if line.strip() == self.RULE]
        footer_index = -1
        if rules:
            for index in range(len(lines) - 1, rules[-1], -1):
                if lines[index].strip():
                    footer_index = index
                    break
        if footer_index < 0 or "⬆️" not in lines[footer_index]:
            number = (rules[-1] + 1) if rules else 1
            self.logger.error("The page %s has no footer after line %d.", path, number)
            raise SESpecNavigationUnparsable(
                f"The page {path} has no footer at line {number}.",
                "End the page with a rule and a footer line that holds the up link.",
            )
        line = lines[footer_index]
        content = line.rstrip("\r\n")
        ending = line[len(content) :]
        position = content.find(self.NEXT)
        if position >= 0:
            content = content[:position].rstrip(" ·")
        lines[footer_index] = f"{content}{self.FOOTER_SEPARATOR}{self.NEXT} {next_link}{ending}"
        self.logger.debug("Linked the next page in %s.", path)
        return "".join(lines)
