from __future__ import annotations

# Standard library imports
import re
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Optional, Tuple

# First-party imports
from hscaffold.model.module.qa.bug.bug import BugReport


class SecretRedaction:
    """The redaction of every secret out of a text or a text file (NFR-PRIV-05).

    Attributes:
        MASK (ClassVar[str]): What replaces a secret.
        PATTERNS (ClassVar[Tuple[str, ...]]): What a secret looks like.
        TEXT_SUFFIXES (ClassVar[Tuple[str, ...]]): The suffixes of the files read as text.
        logger (Logger): The logger of the redaction.

    Notes:
        - The patterns run last to first, so that a ``Bearer`` token is masked before the header that holds it.
        - **Never logs a secret, a file's content or a matched value**, only paths and counts.
    """

    MASK: ClassVar[str] = "[redacted]"
    PATTERNS: ClassVar[Tuple[str, ...]] = (*BugReport.CREDENTIAL_PATTERNS, r"(?i:\bpassword\s*[=:]\s*\S+)")
    TEXT_SUFFIXES: ClassVar[Tuple[str, ...]] = (
        ".csv",
        ".har",
        ".html",
        ".json",
        ".log",
        ".md",
        ".txt",
        ".xml",
        ".yaml",
        ".yml",
    )

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the redaction.

        Args:
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def redact(self, text: str) -> str:
        """Replace every secret of a text by the mask.

        Args:
            text (str): The text.

        Returns:
            str: The text, with every match of the patterns replaced, or the text itself when none matches.
        """
        result = text
        count = 0
        for pattern in reversed(self.PATTERNS):
            result, replaced = re.subn(pattern, self.MASK, result)
            count += replaced
        self.logger.debug("Redacted %d secrets.", count)
        return result

    def redact_file(self, path: Path) -> Optional[str]:
        """Give the redacted text of a UTF-8 text file.

        Args:
            path (Path): The file.

        Returns:
            Optional[str]: The redacted text, or ``None`` when the file is missing, is not a text file or is not
                valid UTF-8.
        """
        if path.suffix.lower() not in self.TEXT_SUFFIXES:
            self.logger.warning("The file %s is not a text file, so it is left out.", path)
            return None
        try:
            raw = path.read_bytes()
        except OSError:
            self.logger.warning("The file %s cannot be read, so it is left out.", path)
            return None
        try:
            text = raw.decode("utf-8", errors="strict")
        except UnicodeDecodeError:
            self.logger.warning("The file %s is not valid UTF-8, so it is left out.", path)
            return None
        self.logger.info("Redacted the file %s.", path)
        return self.redact(text)
