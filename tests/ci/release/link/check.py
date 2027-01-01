from __future__ import annotations

# Standard library imports
import re
from logging import getLogger
from pathlib import Path
from typing import ClassVar, List

# First-party imports
from tests.ci.release.probe.probe import UrlProbe


class PublishedLinks:
    """The links of the README's header and Documentation section that a release publishes, and whether they answer.

    Attributes:
        SITE (ClassVar[str]): The address of the published site.
        RELEASES (ClassVar[str]): The address of the published releases.
        SECTION (ClassVar[str]): The name of the section whose links are read besides the header's.
        FENCE (ClassVar[re.Pattern[str]]): The line that opens or closes a fenced code block.
        PREFIX (ClassVar[re.Pattern[str]]): The emoji and spaces before the name of a heading.
        TARGET (ClassVar[re.Pattern[str]]): The target of a Markdown or HTML link.
        readme (Path): The README file.
        logger (Logger): The logger of the check.
    """

    SITE: ClassVar[str] = "https://gpbcom.github.io/harness-scaffold/"
    RELEASES: ClassVar[str] = "https://github.com/gpbcom/harness-scaffold/releases/"
    SECTION: ClassVar[str] = "Documentation"
    FENCE: ClassVar[re.Pattern[str]] = re.compile(r"\s*(?:(`{3,})([^`]*)|(~{3,})(.*))")
    PREFIX: ClassVar[re.Pattern[str]] = re.compile(r"^[\W\d_]+")
    TARGET: ClassVar[re.Pattern[str]] = re.compile(r'\]\(\s*([^)\s]+)|\b(?:src|href)="([^"]*)"')

    def __init__(self, readme: Path) -> None:
        """Set the README to check.

        Args:
            readme (Path): The README file.
        """
        self.readme = readme
        self.logger = getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _outside(self) -> List[str]:
        """Read the lines of the README that are outside fenced code blocks.

        Returns:
            List[str]: The lines, in order, without the fences and what they hold.

        Notes:
            - A block closes on a fence of its own character, at least as long, with nothing after it.
        """
        outside: List[str] = []
        opening = ""
        for line in self.readme.read_text(encoding="utf-8").splitlines():
            match = self.FENCE.fullmatch(line)
            marker = (match.group(1) or match.group(3)) if match else ""
            info = (match.group(2) or match.group(4) or "").strip() if match else ""
            if not opening and marker:
                opening = marker
            elif not opening:
                outside.append(line)
            elif marker.startswith(opening) and not info:
                opening = ""
        self.logger.debug("Read %d lines outside fences from %s.", len(outside), self.readme)
        return outside

    def _published(self) -> List[str]:
        """Keep the lines of the header and of the Documentation section.

        Returns:
            List[str]: The lines of both, in the order of the README.

        Raises:
            ValueError: When the README has no Documentation section.
        """
        kept: List[str] = []
        reading = True
        found = False
        for line in self._outside():
            if line.startswith("## "):
                reading = not found and self.PREFIX.sub("", line[3:]).strip() == self.SECTION
                found = found or reading
            if reading:
                kept.append(line)
        if not found:
            self.logger.error("No %s section in %s.", self.SECTION, self.readme)
            raise ValueError(
                f"Invalid README: {str(self.readme)!r}. "  # noqa: E501
                f"Must have a {self.SECTION} section."
            )
        self.logger.debug("Kept %d lines of the header and the %s section.", len(kept), self.SECTION)
        return kept

    ############################
    # Publicly Exposed Methods #
    ############################

    def links(self) -> List[str]:
        """List the links to the site or to a release in the header and the Documentation section.

        Returns:
            List[str]: The absolute link targets, once each, in first-seen order.

        Raises:
            ValueError: When the README has no Documentation section.
        """
        targets = [first or second for line in self._published() for first, second in self.TARGET.findall(line)]
        links = list(dict.fromkeys(target for target in targets if target.startswith((self.SITE, self.RELEASES))))
        self.logger.info("Found %d published links in %s.", len(links), self.readme)
        return links

    def failures(self, probe: UrlProbe) -> List[str]:
        """Name each published link that does not answer with a success status.

        Args:
            probe (UrlProbe): What asks each address.

        Returns:
            List[str]: One failure for each silent link, in the order of the links, empty when every link answers.

        Raises:
            ValueError: When the README has no Documentation section.
        """
        failures = [
            f"link: {url} did not answer with a success status after {probe.tries} tries."
            for url in probe.silent(self.links())
        ]
        self.logger.info("Checked the published links, %d of them failed.", len(failures))
        return failures
