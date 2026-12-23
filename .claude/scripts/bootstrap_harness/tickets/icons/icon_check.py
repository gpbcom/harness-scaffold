from __future__ import annotations

# Standard library imports
import re
from logging import Logger, getLogger
from typing import ClassVar, Dict, List, Optional

# First-party imports
from bootstrap_harness.tickets.icons.icon_list import IconList
from bootstrap_harness.tickets.icons.page_restyler import PageRestyler


class IconCheck:
    """Check a page against the list of icons, with the rule of the restyler.

    Attributes:
        WHAT (Dict[str, str]): What is wrong, by category of line.
        LEADING (re.Pattern[str]): The start of a line the restyler may put an icon on, and the rest.
        SHOWN_FENCE (re.Pattern[str]): The opening line (tildes and ``text``) and the closing line
            (tildes) that the plan renderer writes around a text it must show whole.
        icons (IconList): The list of icons.
        restyler (PageRestyler): The restyler whose result a page must already be.
        logger (Logger): Logger instance.

    Notes:
        - A line is right when the restyler would leave it as it is: the rule is written once, in the restyler.
    """

    WHAT: ClassVar[Dict[str, str]] = {
        "title": "heading without its icon or with another",
        "heading": "heading without its icon or with another",
        "state": "state without its icon or with another",
        "item": "listed item without its kind icon or with another",
    }

    SHOWN_FENCE: ClassVar[re.Pattern[str]] = re.compile(r"^~{4,}text\n|\n~{4,}$", re.MULTILINE)

    LEADING: ClassVar[re.Pattern[str]] = re.compile(
        r"^(#{1,2} |\*\*(?:Status|Plan|Push):\*\* |\s*- \[|\s*\|\s*\[)(.*)$"
    )

    def __init__(self, icons: IconList, logger: Optional[Logger] = None) -> None:
        """Create the check.

        Args:
            icons (IconList): The list of icons.
            logger (Optional[Logger]): Logger instance.
        """
        self.icons = icons
        self.restyler = PageRestyler(icons)
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _strip_leading(self, line: str) -> str:
        """Remove the icon that opens a heading, a state value or a listed item, whatever it is.

        Args:
            line (str): A line without anchor tags.

        Returns:
            str: The line without its leading icon and the space after it.

        Notes:
            - An old icon that is not in the list goes too, as the restyler replaces it.
        """
        found = self.LEADING.match(line)
        if not found:
            return line
        icon = self.restyler.words.icon(found.group(2))
        return found.group(1) + found.group(2)[len(icon) :].lstrip(" ") if icon else line

    ############################
    # Publicly Exposed Methods #
    ############################

    def problems(self, text: str, kind: str) -> List[str]:
        """List what the page lacks of the list of icons.

        Args:
            text (str): The page.
            kind (str): ``spec`` or ``ticket``.

        Returns:
            List[str]: One ``line <n>: <what>: <line>`` per problem.

        Raises:
            SEIconPageKindUnknown: When the kind is unknown.
        """
        before = text.splitlines()
        after = self.restyler.restyle(text, kind, set()).splitlines()
        found: List[str] = []
        for index, category in self.restyler.scopes(text, kind):
            line = before[index]
            if category in ("title", "heading") and self.restyler.entry_of(line, category) is None:
                words = self.restyler.words.words(line)
                found.append(f"line {index + 1}: no entry of the list for the heading words {words}: {line}")
            elif after[index] != line:
                found.append(f"line {index + 1}: {self.WHAT[category]}: {line}")
        self.logger.debug("Found %d problems.", len(found))
        return found

    def plain(self, text: str) -> str:
        """Return a text without the icons of the list and without anchor tags.

        Args:
            text (str): The text.

        Returns:
            str: The text with each icon and the space after it removed, and each ``<a id>`` tag removed.

        Notes:
            - The icons of a heading, a state value or a listed item go whatever they are, listed or not.
            - The fence lines the plan renderer puts around a text it shows whole go too, and ``&lt;`` reads ``<``, so a
              page it renders again is the same text.
        """
        plain = self.SHOWN_FENCE.sub("", text.replace("&lt;", "<"))
        plain = self.restyler.words.ANCHOR.sub("", plain)
        plain = "\n".join(self._strip_leading(line) for line in plain.split("\n"))
        for icon in sorted(self.icons.every_icon(), key=len, reverse=True):
            plain = plain.replace(icon + " ", "").replace(icon, "")
        return plain

    def same_text(self, before: str, after: str) -> bool:
        """Tell whether two texts differ only by icons and anchor tags.

        Args:
            before (str): The first text.
            after (str): The second text.

        Returns:
            bool: True when their plain texts are equal.
        """
        return self.plain(before) == self.plain(after)
