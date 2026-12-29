from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar, List


class HandProse:
    """The rule of the prose typed by hand: no em dash and no number (REQ-T11-10).

    Attributes:
        NUMBER (ClassVar[str]): The pattern of a number that is no part of a name.
        EM_DASH (ClassVar[str]): The em dash.
        FENCE (ClassVar[str]): The pattern of a fenced code block, closed or running to the end.
        COMMENT (ClassVar[str]): The pattern of an HTML comment.
        CODE_SPAN (ClassVar[str]): The pattern of an inline code span, within one paragraph.
        LINK_TARGET (ClassVar[str]): The pattern of the target of a link.
    """

    NUMBER: ClassVar[str] = r"(?<![\w.\-/#])\d+(?:[.,:]\d+)*%?(?![\w\-/])"
    EM_DASH: ClassVar[str] = "\u2014"
    FENCE: ClassVar[str] = r"(?ms:^[ \t]*(?P<fence>`{3,}|~{3,})[^\n]*(?:\n.*?(?:^[ \t]*(?P=fence)[^\n]*$|\Z)|\Z))"
    COMMENT: ClassVar[str] = r"(?s:<!--.*?(?:-->|\Z))"
    CODE_SPAN: ClassVar[str] = r"(?P<tick>`+)(?:(?!\n[ \t]*\n)(?s:.))+?(?P=tick)"
    LINK_TARGET: ClassVar[str] = r"(?<=\])\([^)\n]*\)"

    ############################
    # Internal Helpers Methods #
    ############################

    def _prose(self, text: str) -> str:
        """Blank the parts of a text that are no prose.

        Args:
            text (str): The text.

        Returns:
            str: The prose, with as many lines as the text.
        """
        skipped = "|".join((self.FENCE, self.COMMENT, self.CODE_SPAN, self.LINK_TARGET))
        return re.sub(skipped, lambda match: " " + "\n" * match.group(0).count("\n"), text)

    ############################
    # Publicly Exposed Methods #
    ############################

    def slips(self, text: str) -> List[str]:
        """List the em dashes and numbers of the prose of a text.

        Args:
            text (str): The text.

        Returns:
            List[str]: ``line <n>: em dash`` and ``line <n>: number <token>``, in line order.
        """
        problems: List[str] = []
        for number, line in enumerate(self._prose(text).split("\n"), start=1):
            if self.EM_DASH in line:
                problems.append(f"line {number}: em dash")
            problems.extend(f"line {number}: number {token}" for token in re.findall(self.NUMBER, line))
        return problems
