from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar, Dict, List, Optional

# First-party imports
from bootstrap_harness.markdown.models.markdown_sections import MarkdownSections


class MarkdownSectionParser:
    """Cut a Markdown page into its ``## `` sections.

    Attributes:
        COMMENT (re.Pattern[str]): An HTML comment, over one line or several.
        SECTION_PREFIX (str): What starts the heading line of a section.

    Notes:
        - **Comments are removed before anything is read**, so that a heading or a link written inside a comment, as
          the templates' instructions are, never counts.
        - Only ``## `` headings start a section; deeper headings stay in the body of theirs.
        - The parser is silent, because it runs for every page of every check.
    """

    COMMENT: ClassVar[re.Pattern[str]] = re.compile(r"<!--.*?-->", re.DOTALL)
    SECTION_PREFIX: ClassVar[str] = "## "

    ############################
    # Publicly Exposed Methods #
    ############################

    def without_comments(self, text: str) -> str:
        """Return a page with its HTML comments removed.

        Args:
            text (str): The page.

        Returns:
            str: The page without its comments.
        """
        return self.COMMENT.sub("", text)

    def parse(self, text: str) -> MarkdownSections:
        """Return the sections of a page.

        Args:
            text (str): The page.

        Returns:
            MarkdownSections: The headings in order, and the body of each.

        Notes:
            - Runs for every event: its outcome is logged by the check that reads the page.
        """
        headings: List[str] = []
        bodies: Dict[str, str] = {}
        current: Optional[str] = None
        for line in self.without_comments(text).splitlines():
            if line.startswith(self.SECTION_PREFIX):
                current = line[len(self.SECTION_PREFIX) :].strip()
                headings.append(current)
                bodies[current] = ""
            elif current is not None:
                bodies[current] += line + "\n"
        return MarkdownSections(headings=headings, bodies=bodies)
