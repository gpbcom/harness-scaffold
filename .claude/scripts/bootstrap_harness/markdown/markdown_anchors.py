from __future__ import annotations

# Standard library imports
import re
from pathlib import Path
from typing import ClassVar, Dict, List


class MarkdownAnchors:
    """The anchors a link may target in a Markdown page, as GitHub renders it.

    Attributes:
        HEADING (re.Pattern[str]): A heading line of any level, with its text.
        ID_ANCHOR (re.Pattern[str]): An ``id`` attribute written in the page, such as ``<a id="tkt-5"></a>``.
        TAG (re.Pattern[str]): An HTML tag inside a heading.
        PUNCTUATION (re.Pattern[str]): What GitHub drops from a heading to make its anchor.

    Notes:
        - A heading that repeats an earlier one gets ``-1``, ``-2``... after its anchor, as on GitHub.
        - The class is silent, because it runs for every link of every page.
    """

    HEADING: ClassVar[re.Pattern[str]] = re.compile(r"^#{1,6} (.+?)\s*#*\s*$", re.MULTILINE)
    ID_ANCHOR: ClassVar[re.Pattern[str]] = re.compile(r'id="([^"]+)"')
    TAG: ClassVar[re.Pattern[str]] = re.compile(r"<[^>]+>")
    PUNCTUATION: ClassVar[re.Pattern[str]] = re.compile(r"[^\w\- ]")

    ############################
    # Publicly Exposed Methods #
    ############################

    def slug(self, heading: str) -> str:
        """Return the anchor GitHub gives a heading: lower case, punctuation and emoji dropped, spaces as hyphens.

        Args:
            heading (str): The text of the heading.

        Returns:
            str: Its anchor.

        Notes:
            - Runs for every event: its outcome is logged by the check that reads the page.
        """
        text = self.TAG.sub("", heading).strip().lower()
        return self.PUNCTUATION.sub("", text).replace(" ", "-")

    def anchors_of(self, page: Path) -> List[str]:
        """Return the anchors of a Markdown page: its ``id`` anchors, then its heading anchors.

        Args:
            page (Path): The page.

        Returns:
            List[str]: Every anchor of the page.

        Notes:
            - Runs for every event: its outcome is logged by the check that reads the page.
        """
        text = page.read_text(encoding="utf-8")
        anchors = self.ID_ANCHOR.findall(text)
        seen: Dict[str, int] = {}
        for heading in self.HEADING.findall(text):
            base = self.slug(heading)
            anchors.append(f"{base}-{seen[base]}" if base in seen else base)
            seen[base] = seen.get(base, 0) + 1
        return anchors
