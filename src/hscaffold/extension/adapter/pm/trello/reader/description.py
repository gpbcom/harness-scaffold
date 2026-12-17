from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, List, Optional, Tuple


class CardDescription:
    """Reads and writes the block the engine keeps at the end of a Trello card's description.

    Attributes:
        SEPARATOR (ClassVar[str]): The line that starts the block.
        KIND_KEY (ClassVar[str]): The key of the item's kind.
        PARENT_KEY (ClassVar[str]): The key of the parent links.
        BLOCKED_BY_KEY (ClassVar[str]): The key of the blocked-by links.
        FINGERPRINT_KEY (ClassVar[str]): The key of a filed issue's fingerprint.
        ISSUE_KIND_KEY (ClassVar[str]): The key of a filed issue's kind.
        logger (Logger): The logger of the class.

    Notes:
        - The block is ``<body>``, a blank line, the separator, then one ``<key>: <value>`` line per value.
        - Keys are sorted by name, and the values of a key keep their order.
    """

    SEPARATOR: ClassVar[str] = "--- hscaffold ---"
    KIND_KEY: ClassVar[str] = "hscaffold-kind"
    PARENT_KEY: ClassVar[str] = "hscaffold-parent"
    BLOCKED_BY_KEY: ClassVar[str] = "hscaffold-blocked-by"
    FINGERPRINT_KEY: ClassVar[str] = "hscaffold-fingerprint"
    ISSUE_KIND_KEY: ClassVar[str] = "hscaffold-issue-kind"

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the reader and writer.

        Args:
            logger (Optional[Logger]): The logger to use.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _split(self, text: str) -> Tuple[str, List[Tuple[str, str]]]:
        """Split a text into its body and the pairs of its block.

        Args:
            text (str): The card's description.

        Returns:
            Tuple[str, List[Tuple[str, str]]]: The body and the ``(key, value)`` pairs in order.
        """
        lines = text.split("\n")
        index = -1
        for position, line in enumerate(lines):
            if line.strip() == self.SEPARATOR:
                index = position
        if index < 0:
            self.logger.debug("No separator in a text of %d lines.", len(lines))
            return text.rstrip(), []
        pairs: List[Tuple[str, str]] = []
        for line in lines[index + 1 :]:
            key, colon, value = line.partition(":")
            if colon and key.strip() and value.strip():
                pairs.append((key.strip(), value.strip()))
        self.logger.debug("Found %d pairs after line %d.", len(pairs), index)
        return "\n".join(lines[:index]).rstrip(), pairs

    def _render(self, body: str, pairs: List[Tuple[str, str]]) -> str:
        """Write a body and pairs as a text.

        Args:
            body (str): The body.
            pairs (List[Tuple[str, str]]): The ``(key, value)`` pairs.

        Returns:
            str: The text, the body alone when there is no pair.
        """
        if not pairs:
            return body
        ordered = sorted(pairs, key=lambda pair: pair[0])
        block = "\n".join(f"{key}: {value}" for key, value in ordered)
        self.logger.debug("Rendering %d pairs.", len(ordered))
        if not body:
            return f"{self.SEPARATOR}\n{block}"
        return f"{body}\n\n{self.SEPARATOR}\n{block}"

    ############################
    # Publicly Exposed Methods #
    ############################

    def body_of(self, text: str) -> str:
        """Return the text before the separator.

        Args:
            text (str): The card's description.

        Returns:
            str: The body, trailing whitespace stripped.
        """
        return self._split(text)[0]

    def values_of(self, text: str, key: str) -> List[str]:
        """Return the values of a key in the block.

        Args:
            text (str): The card's description.
            key (str): The key to read.

        Returns:
            List[str]: The values in order, empty when the key is absent.
        """
        values = [value for name, value in self._split(text)[1] if name == key]
        self.logger.debug("Read %d values of %s.", len(values), key)
        return values

    def with_body(self, text: str, body: str) -> str:
        """Replace the body of a text and keep its block.

        Args:
            text (str): The card's description.
            body (str): The new body.

        Returns:
            str: The new text.
        """
        pairs = self._split(text)[1]
        self.logger.debug("Replacing the body, keeping %d pairs.", len(pairs))
        return self._render(body.rstrip(), pairs)

    def with_values(self, text: str, key: str, values: List[str]) -> str:
        """Replace every line of a key by one line per value.

        Args:
            text (str): The card's description.
            key (str): The key to write.
            values (List[str]): The values, duplicates dropped with the first kept.

        Returns:
            str: The new text, with the key removed when there is no value.
        """
        body, pairs = self._split(text)
        kept = [pair for pair in pairs if pair[0] != key]
        kept.extend((key, value) for value in dict.fromkeys(values))
        self.logger.debug("Writing %d values of %s.", len(values), key)
        return self._render(body, kept)
