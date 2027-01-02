from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar, Tuple


class SecretText:
    """Checker that tells whether a text holds something that looks like a credential.

    Attributes:
        KEY_PREFIXES (ClassVar[Tuple[str, ...]]): The prefixes of the API keys of AI providers, whose hyphens cut
            them into runs too short to look like a secret.
        TOKEN_PREFIXES (ClassVar[Tuple[str, ...]]): The prefixes of the access tokens of the usual hosts.
        WORD_LENGTH_MIN (ClassVar[int]): The length from which a run of letters and digits looks like a secret.
        WORD_SEPARATORS (ClassVar[str]): The pattern of the characters that end a word.
    """

    KEY_PREFIXES: ClassVar[Tuple[str, ...]] = ("sk-",)
    TOKEN_PREFIXES: ClassVar[Tuple[str, ...]] = (
        "ghp_",
        "gho_",
        "ghu_",
        "ghs_",
        "ghr_",
        "github_pat_",
        "glpat-",
        "xoxb-",
        "xoxp-",
        "ATATT",
    )
    WORD_LENGTH_MIN: ClassVar[int] = 32
    WORD_SEPARATORS: ClassVar[str] = r"[\s\"'`()\[\]{},;:=<>]+"

    ############################
    # Publicly Exposed Methods #
    ############################

    def holds_secret(self, text: str) -> bool:
        """Tell whether a text holds a token, an API key or a long mixed run of letters and digits.

        Args:
            text (str): The text to check.

        Returns:
            bool: True when a word starts with a token prefix followed by at least one character, when a word of
                ``WORD_LENGTH_MIN`` characters or more starts with a key prefix and holds a digit, or when a run of
                letters and digits of ``WORD_LENGTH_MIN`` characters or more mixes both.
        """
        for word in re.split(self.WORD_SEPARATORS, text):
            if any(word.startswith(prefix) and len(word) > len(prefix) for prefix in self.TOKEN_PREFIXES):
                return True
            is_long_key = len(word) >= self.WORD_LENGTH_MIN and word.startswith(self.KEY_PREFIXES)
            if is_long_key and any(char.isdigit() for char in word):
                return True
        for run in re.findall(f"[A-Za-z0-9]{{{self.WORD_LENGTH_MIN},}}", text):
            if any(char.isdigit() for char in run) and any(char.isalpha() for char in run):
                return True
        return False
