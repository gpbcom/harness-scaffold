from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, Optional, Tuple


class TokenCheck:
    """Tell whether a value typed as a project setting looks like a credential (BR-F1-06).

    Attributes:
        TOKEN_PREFIXES (ClassVar[Tuple[str, ...]]): The prefixes of the known access tokens.
        TOKEN_CHARS_MIN (ClassVar[int]): The shortest word taken for a token without a known prefix.
        logger (Logger): The logger of the check.

    Notes:
        - **The value is never logged**, as it may be a secret.
    """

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
    TOKEN_CHARS_MIN: ClassVar[int] = 32

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the check.

        Args:
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def looks_like_token(self, value: str) -> bool:
        """Tell whether a value looks like an access token.

        Args:
            value (str): The value typed.

        Returns:
            bool: ``True`` for a known prefix, or a long word of letters and digits.
        """
        text = value.strip()
        if text.startswith(self.TOKEN_PREFIXES):
            self.logger.debug("A value starts with a token prefix.")
            return True
        allowed = text.replace("_", "").replace("-", "")
        is_word = (
            len(text) >= self.TOKEN_CHARS_MIN
            and allowed.isascii()
            and allowed.isalnum()
            and any(char.isalpha() for char in allowed)
            and any(char.isdigit() for char in allowed)
        )
        self.logger.debug("A value was judged %s a token.", "to be" if is_word else "not to be")
        return is_word
