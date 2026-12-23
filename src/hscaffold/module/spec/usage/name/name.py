from __future__ import annotations

# Standard library imports
import re
from logging import Logger, getLogger
from typing import ClassVar, List, Optional

# First-party imports
from hscaffold.module.spec.glossary.variant.variant import GlossaryVariant
from hscaffold.module.spec.tree.document.document import SpecDocument
from hscaffold.module.spec.tree.tree import SpecTree


class PageName:
    """The name of a persona or entity page and its comparison key.

    Attributes:
        PUNCTUATION (ClassVar[str]): The pattern of the characters left out of a key.
        WORD (ClassVar[str]): The pattern of a character that makes a word of a title more than an icon.
        ID_CLOSING (ClassVar[str]): The characters that may follow the ID in a title.
        tree (SpecTree): The specifications read.
        variant (GlossaryVariant): The maker of the keys.
        logger (Logger): The logger of the names.
    """

    PUNCTUATION: ClassVar[str] = r"[^\w\s-]"
    WORD: ClassVar[str] = r"\w"
    ID_CLOSING: ClassVar[str] = ":.,"

    def __init__(
        self, tree: SpecTree, variant: Optional[GlossaryVariant] = None, logger: Optional[Logger] = None
    ) -> None:
        """Create the reader of names.

        Args:
            tree (SpecTree): The specifications read.
            variant (Optional[GlossaryVariant]): The maker of the keys, a default one when absent.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.logger = logger if logger else getLogger(__name__)
        self.tree = tree
        self.variant = variant if variant else GlossaryVariant()

    ############################
    # Internal Helpers Methods #
    ############################

    def _without_icons(self, words: List[str]) -> List[str]:
        """Leave out the leading words that hold no letter and no digit.

        Args:
            words (List[str]): The words of a title.

        Returns:
            List[str]: The words from the first one that is no icon or separator.

        Notes:
            - Runs for every event: ``of`` logs the names read.
        """
        first = next((index for index, word in enumerate(words) if re.search(self.WORD, word)), len(words))
        return words[first:]

    ############################
    # Publicly Exposed Methods #
    ############################

    def of(self, document: SpecDocument) -> str:
        """Read the name of a page.

        Args:
            document (SpecDocument): The page.

        Returns:
            str: The title without its leading icon and its ID. When nothing is left, or the page has no title, the
                file name without its ID, hyphens read as spaces.
        """
        spec_id = self.tree.id_of(document)
        words = self._without_icons((document.title() or "").split())
        if words and words[0].rstrip(self.ID_CLOSING) == spec_id:
            words = self._without_icons(words[1:])
        if words:
            self.logger.debug("Read a name of %d words from a title.", len(words))
            return " ".join(words)
        stem = document.path.stem
        if spec_id is not None:
            stem = stem[len(spec_id) :]
        self.logger.debug("Read a name from a file name, for want of a title.")
        return stem.replace("-", " ").strip()

    def key(self, text: str) -> str:
        """Give the key of a name, with case, plural and punctuation set aside.

        Args:
            text (str): The name.

        Returns:
            str: The key.
        """
        return self.variant.key(re.sub(self.PUNCTUATION, "", text))
