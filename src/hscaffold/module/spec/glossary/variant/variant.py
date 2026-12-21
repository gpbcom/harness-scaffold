from __future__ import annotations

# Standard library imports
import re
from logging import Logger, getLogger
from typing import ClassVar, List, Optional


class GlossaryVariant:
    """The spellings of a glossary term: its normal form, its key and the patterns that find it.

    Attributes:
        STEM_LETTERS (ClassVar[int]): The letters a word keeps in a pattern that tolerates other endings.
        SEPARATOR (ClassVar[str]): The pattern between two words of a term in a text.
        PLURAL (ClassVar[str]): The pattern of an optional plural ending.
        BEFORE (ClassVar[str]): The pattern of what must not come before a match.
        AFTER (ClassVar[str]): The pattern of what must not come after a match.
        ES_AFTER (ClassVar[List[str]]): The endings after which a plural is written ``es``.
        S_KEPT (ClassVar[List[str]]): The endings of a word that keeps its final ``s``.
        ES_STEMS (ClassVar[List[str]]): The stems ending in ``as`` whose plural is written ``es``.
        logger (Logger): The logger of the variant.
    """

    STEM_LETTERS: ClassVar[int] = 5
    SEPARATOR: ClassVar[str] = r"[\s-]+"
    PLURAL: ClassVar[str] = "(?:e?s)?"
    BEFORE: ClassVar[str] = "(?<![A-Za-z0-9])"
    AFTER: ClassVar[str] = "(?![A-Za-z0-9])"
    ES_AFTER: ClassVar[List[str]] = ["s", "x", "z", "ch", "sh"]
    S_KEPT: ClassVar[List[str]] = ["ss", "us", "is", "as"]
    ES_STEMS: ClassVar[List[str]] = ["alias", "bias", "atlas", "canvas", "gas"]

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the variant maker.

        Args:
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _singular(self, word: str) -> str:
        """Remove the plural ending of a word.

        Args:
            word (str): The lower-case word.

        Returns:
            str: The word without its plural ending, as is when it has none.

        Notes:
            - Runs for every event: the check logs the counts.
        """
        if len(word) > 4 and word.endswith("ies"):
            return word[:-3] + "y"
        if len(word) > 4 and word.endswith("ses"):
            stem = word[:-2]
            if stem.endswith(("ss", "us", "is")) or stem.endswith(tuple(self.ES_STEMS)):
                return stem
            return word[:-1]
        if len(word) > 4 and word.endswith("zes"):
            return word[:-2] if word[:-2].endswith("zz") else word[:-1]
        if len(word) > 2 and word.endswith("es") and word[:-2].endswith(tuple(self.ES_AFTER)):
            return word[:-2]
        if len(word) > 3 and word.endswith("s") and not word.endswith(tuple(self.S_KEPT)):
            return word[:-1]
        return word

    def _join(self, parts: List[str]) -> str:
        """Join the patterns of the words of a term.

        Args:
            parts (List[str]): The pattern of each word.

        Returns:
            str: A case-insensitive pattern with no letter or digit just before or after.
        """
        return "(?i)" + self.BEFORE + self.SEPARATOR.join(parts) + self.AFTER

    ############################
    # Publicly Exposed Methods #
    ############################

    def normalised(self, text: str) -> str:
        """Give the normal form of a text.

        Args:
            text (str): The text.

        Returns:
            str: The text in lower case, ``-`` and ``_`` as spaces, one space between words, each word without its
                plural ending.

        Notes:
            - Runs for every event: the check logs the counts.
        """
        words = text.lower().replace("-", " ").replace("_", " ").split()
        return " ".join(self._singular(word) for word in words)

    def key(self, text: str) -> str:
        """Give the key of a text, the same for its spellings with or without a hyphen or a space.

        Args:
            text (str): The text.

        Returns:
            str: The normal form without its spaces.
        """
        return self.normalised(text).replace(" ", "")

    def exact(self, text: str) -> str:
        """Build the pattern of a text and its plural forms.

        Args:
            text (str): The text.

        Returns:
            str: A case-insensitive regular expression of the words of the normal form, each with an optional plural,
                joined by spaces or hyphens.

        Notes:
            - Runs for every event: the check logs the counts.
        """
        parts = [re.escape(word) + self.PLURAL for word in self.normalised(text).split()]
        return self._join(parts)

    def pattern(self, text: str) -> str:
        """Build the pattern of a text and the words that share the stem of each of its long words.

        Args:
            text (str): The text.

        Returns:
            str: Like ``exact``, but a word longer than ``STEM_LETTERS`` letters is its first letters then any
                letters or digits.

        Notes:
            - Runs for every event: the check logs the counts.
            - A word of exactly ``STEM_LETTERS`` letters stays whole, so that ``scope`` does not match ``scoped``.
        """
        parts: List[str] = []
        for word in self.normalised(text).split():
            if len(word) > self.STEM_LETTERS:
                parts.append(re.escape(word[: self.STEM_LETTERS]) + "[a-z0-9]*")
            else:
                parts.append(re.escape(word) + self.PLURAL)
        return self._join(parts)
