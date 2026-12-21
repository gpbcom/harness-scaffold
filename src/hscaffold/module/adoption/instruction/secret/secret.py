from __future__ import annotations

# Standard library imports
import re
from logging import Logger, getLogger
from typing import ClassVar, Match, Optional, Pattern, Tuple

# First-party imports
from hscaffold.model.module.adoption.rule.secret.secret import SecretText


class SecretRemoval:
    """Remover of what looks like a secret in the text of an instruction.

    Attributes:
        REPLACEMENT (ClassVar[str]): The text that takes the place of a secret.
        KEY_WORDS (ClassVar[Tuple[str, ...]]): The words that announce a secret value.
        VALUE_TAIL (ClassVar[str]): The characters that may follow a value and stay.
        pattern (Pattern[str]): The pattern of a key word and its value.
        checker (SecretText): Tells whether a word looks like a credential.
        logger (Logger): The logger of the remover.
    """

    REPLACEMENT: ClassVar[str] = "[removed]"
    KEY_WORDS: ClassVar[Tuple[str, ...]] = (
        "api-key",
        "api_key",
        "apikey",
        "passwd",
        "password",
        "pwd",
        "secret",
        "token",
    )
    VALUE_TAIL: ClassVar[str] = ".,;)"

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the remover.

        Args:
            logger (Optional[Logger]): The logger of the remover.
        """
        words = "|".join(re.escape(word) for word in self.KEY_WORDS)
        self.pattern: Pattern[str] = re.compile(
            rf"(?<![\w-])(?P<head>(?:{words})[ \t]*(?::|=|\bis\b)[ \t]*)(?P<value>\S+)",
            re.IGNORECASE,
        )
        self.checker = SecretText()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _value(self, found: Match[str]) -> str:
        """Replace the value of one key word and keep its trailing punctuation.

        Args:
            found (Match[str]): The key word with its value.

        Returns:
            str: The key word, the replacement and the trailing punctuation.
        """
        value = found.group("value")
        stripped = value.rstrip(self.VALUE_TAIL)
        tail = value[len(stripped) :]
        self.logger.debug("Removed the value of a key word.")
        return found.group("head") + self.REPLACEMENT + tail

    def _word(self, found: Match[str]) -> str:
        """Replace one word when it looks like a credential.

        Args:
            found (Match[str]): One whitespace-separated word.

        Returns:
            str: The replacement, or the word itself.
        """
        word = found.group(0)
        looks_secret = self.checker.holds_secret(word)
        if looks_secret:
            self.logger.debug("Removed a word that looks like a credential.")
        return self.REPLACEMENT if looks_secret else word

    ############################
    # Publicly Exposed Methods #
    ############################

    def remove(self, text: str) -> str:
        """Remove what looks like a secret from a text.

        Args:
            text (str): The text of an instruction.

        Returns:
            str: The text with the values of key words and the credential-like words replaced.

        Notes:
            - The text is never logged.
        """
        result = re.sub(r"\S+", self._word, self.pattern.sub(self._value, text))
        if result != text:
            self.logger.info("Removed a secret from a text of %d characters.", len(text))
        return result
