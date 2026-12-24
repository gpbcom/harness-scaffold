from __future__ import annotations

# Standard library imports
from fnmatch import fnmatchcase
from logging import Logger, getLogger
from pathlib import PurePosixPath
from typing import ClassVar, List, Optional, Tuple


class SecretFilePattern:
    """The names of the files that hold secrets, which the inference never reads.

    Attributes:
        PATTERNS (ClassVar[Tuple[str, ...]]): The patterns of the names of secret files.
        logger (Logger): The logger of the patterns.
    """

    PATTERNS: ClassVar[Tuple[str, ...]] = (".env", ".env.*", "*.key", "*.pem")

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the patterns.

        Args:
            logger (Optional[Logger]): The logger of the patterns.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def matches(self, path: str) -> bool:
        """Tell whether a path names a secret file.

        Args:
            path (str): A POSIX path.

        Returns:
            bool: Whether the last part of the path matches one pattern.
        """
        name = PurePosixPath(path).name
        found = any(fnmatchcase(name, pattern) for pattern in self.PATTERNS)
        if found:
            self.logger.debug("The path %s names a secret file.", path)
        return found

    def patterns(self) -> List[str]:
        """Give the patterns of the names of secret files.

        Returns:
            List[str]: A copy of ``PATTERNS``.
        """
        return list(self.PATTERNS)
