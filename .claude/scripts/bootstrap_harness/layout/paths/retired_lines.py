from __future__ import annotations

# Standard library imports
import re
from logging import Logger, getLogger
from typing import ClassVar, Optional, Tuple


class RetiredLines:
    """The lines of a text that name a path the repository layout retired, and their rewrite (D576).

    Attributes:
        RETIRED_PATHS (Tuple[str, ...]): The retired paths.
        OLD_PREFIX (str): The prefix of a service's retired path.
        NEW_PREFIX (str): The prefix that replaces it.
        RETIRED_PATTERN (re.Pattern[str]): A retired path not followed by a letter, a digit, ``_`` or ``-``.
        OLD_SEGMENT_PATTERN (re.Pattern[str]): A retired service path and its segment.
        REWRITE_PATTERN (re.Pattern[str]): A retired prefix that opens a path to rewrite.
        SEGMENT_END (str): What may not follow a segment for it to be a whole one.
        logger (Logger): Logger instance.

    Notes:
        A line that names both ``backend/services/<seg>`` and ``backend/<seg>`` states the move itself, so it is
        neither reported nor rewritten.
    """

    RETIRED_PATHS: ClassVar[Tuple[str, ...]] = ("backend/services",)
    OLD_PREFIX: ClassVar[str] = "backend/services/"
    NEW_PREFIX: ClassVar[str] = "backend/"
    RETIRED_PATTERN: ClassVar[re.Pattern[str]] = re.compile(r"backend/services(?![A-Za-z0-9_-])")
    OLD_SEGMENT_PATTERN: ClassVar[re.Pattern[str]] = re.compile(r"backend/services/([A-Za-z0-9_<>*-]+)")
    REWRITE_PATTERN: ClassVar[re.Pattern[str]] = re.compile(r"backend/services/(?=[A-Za-z0-9_<*{])")
    SEGMENT_END: ClassVar[str] = r"(?![A-Za-z0-9_<>*-])"

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the finder of retired paths.

        Args:
            logger (Optional[Logger]): Logger instance.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def names_retired(self, line: str) -> bool:
        """Tell whether a line names a retired path.

        Args:
            line (str): The line.

        Returns:
            bool: ``True`` when a retired path appears whole in it.
        """
        found = self.RETIRED_PATTERN.search(line) is not None
        self.logger.debug("Retired path found in the line: %s.", found)
        return found

    def records_move(self, line: str) -> bool:
        """Tell whether a line states the move itself.

        Args:
            line (str): The line.

        Returns:
            bool: ``True`` when it names both ``backend/services/<seg>`` and ``backend/<seg>`` for one segment.
        """
        for found in self.OLD_SEGMENT_PATTERN.finditer(line):
            new_path = re.compile(re.escape(self.NEW_PREFIX + found.group(1)) + self.SEGMENT_END)
            if new_path.search(line):
                self.logger.debug("The line states the move of %s.", found.group(1))
                return True
        return False

    def rewrite_line(self, line: str) -> str:
        """Rewrite the retired paths of a line.

        Args:
            line (str): The line.

        Returns:
            str: The line with each retired prefix replaced, or the line itself when it states the move.
        """
        if self.records_move(line):
            self.logger.debug("The line states a move and is left as it is.")
            return line
        rewritten = self.REWRITE_PATTERN.sub(self.NEW_PREFIX, line)
        self.logger.debug("Rewrote a line: %s.", rewritten != line)
        return rewritten
