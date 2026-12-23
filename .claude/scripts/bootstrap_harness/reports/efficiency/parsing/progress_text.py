from __future__ import annotations

# Standard library imports
import re
from datetime import datetime
from logging import Logger, getLogger
from typing import Dict, List, Optional

# First-party imports
from bootstrap_harness.markdown.markdown_heading_words import MarkdownHeadingWords


class ProgressText:
    """The small readings of a ``PROGRESS.md``: durations, token figures, table rows and dates.

    Attributes:
        words (MarkdownHeadingWords): Reads a heading by its words, without its icon.
        logger (Logger): Logger instance.
    """

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the reader.

        Args:
            logger (Optional[Logger]): Logger instance.
        """
        self.logger = logger if logger else getLogger(__name__)
        self.words = MarkdownHeadingWords()

    ############################
    # Publicly Exposed Methods #
    ############################

    def seconds(self, text: str) -> Optional[int]:
        """Return the seconds of a duration of ``progress.py`` (``4h15m31s``, ``0m06s``), or None for ``?``.

        Args:
            text (str): The text.

        Returns:
            Optional[int]: Seconds of a duration of ``progress.py`` (``4h15m31s``, ``0m06s``), or None for ``?``.
        """
        self.logger.debug(
            "Returning the seconds of a duration of ``progress.py`` (``4h15m31s``, ``0m06s``), or None for ``?``."
        )
        match = re.fullmatch(r"\*{0,2}(?:(\d+)h)?(\d+)m(\d+)s\*{0,2}", text.strip())
        if not match:
            return None
        return int(match.group(1) or 0) * 3600 + int(match.group(2)) * 60 + int(match.group(3))

    def tokens(self, text: str) -> int:
        """Return the tokens of a rounded figure of ``progress.py`` (``0k``, ``155k``, ``**1.40M**``).

        Args:
            text (str): The text.

        Returns:
            int: Tokens of a rounded figure of ``progress.py`` (``0k``, ``155k``, ``**1.40M**``).
        """
        self.logger.debug(
            "Returning the tokens of a rounded figure of ``progress.py`` (``0k``, ``155k``, ``**1.40M**``)."
        )
        match = re.fullmatch(r"\*{0,2}([\d.]+)([kM])\*{0,2}", text.strip())
        if not match:
            return 0
        return round(float(match.group(1)) * (1_000_000 if match.group(2) == "M" else 1000))

    def cells(self, line: str) -> List[str]:
        """Return the cells of one Markdown table row, stripped.

        Args:
            line (str): The row, with its ``|`` separators.

        Returns:
            List[str]: The text of each cell.
        """
        return [cell.strip() for cell in line.strip().strip("|").split("|")]

    def section(self, text: str, heading: str) -> str:
        """Return the body of the first ``## `` or ``### `` section whose heading words start with ``heading``.

        Args:
            text (str): The text.
            heading (str): The words wanted, with or without a leading icon.

        Returns:
            str: The body of the section, or an empty string when there is none.

        Notes:
            - The words of both sides come from ``MarkdownHeadingWords``, without icons and ``<a id>`` tags.
        """
        self.logger.debug("Returning the body of the section whose heading words start with ``%s``.", heading)
        wanted = self.words.words(heading)
        body: List[str] = []
        inside = False
        for line in text.splitlines(keepends=True):
            level = self.words.level(line.rstrip("\n"))
            if inside and level in (2, 3):
                break
            if not inside and level in (2, 3) and self.words.words(line.rstrip("\n")).startswith(wanted):
                inside = True
                continue
            if inside:
                body.append(line)
        return "".join(body)

    def table_rows(self, body: str) -> List[List[str]]:
        """Return the data rows of the Markdown tables of ``body``, without their header and separator rows.

        Args:
            body (str): The body.

        Returns:
            List[List[str]]: Data rows of the Markdown tables of ``body``, without their header and separator rows.
        """
        self.logger.debug(
            "Returning the data rows of the Markdown tables of ``body``, without their header and separator rows."
        )
        rows: List[List[str]] = []
        lines = [line for line in body.splitlines()]
        for index, line in enumerate(lines):
            if not line.startswith("|") or re.match(r"^\|\s*-{3}", line):
                continue
            following = lines[index + 1] if index + 1 < len(lines) else ""
            if re.match(r"^\|\s*-{3}", following):
                continue
            rows.append(self.cells(line))
        return rows

    def moment(self, text: str) -> Optional[datetime]:
        """Return a local time of ``PROGRESS.md`` (``2026-11-27 18:14`` or with seconds), or None.

        Args:
            text (str): The text.

        Returns:
            Optional[datetime]: Local time of ``PROGRESS.md`` (``2026-11-27 18:14`` or with seconds), or None.
        """
        self.logger.debug("Returning a local time of ``PROGRESS.md`` (``2026-11-27 18:14`` or with seconds), or None.")
        for shape in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M"):
            try:
                return datetime.strptime(text.strip(), shape)
            except ValueError:
                continue
        return None

    def minutes_between(self, start: Optional[datetime], end: Optional[datetime]) -> Optional[int]:
        """Return the whole minutes from one time to a later one.

        Args:
            start (Optional[datetime]): The first time.
            end (Optional[datetime]): The later time.

        Returns:
            Optional[int]: The minutes, or None when a time is missing or the end comes first.
        """
        return int((end - start).total_seconds() // 60) if start and end and end >= start else None

    def local(self, iso: str) -> Optional[datetime]:
        """Return a git ISO date as this machine's local time, without its zone, to compare with ``PROGRESS.md``.

        Args:
            iso (str): The iso.

        Returns:
            Optional[datetime]: Git ISO date as this machine's local time, without its zone, to compare with ``PROGRESS.md``.
        """  # noqa: E501
        try:
            return datetime.fromisoformat(iso.strip()).astimezone().replace(tzinfo=None)
        except ValueError:
            return None

    def measure(self, measures: Dict[str, str], name: str) -> str:
        """Return the first measure whose name holds a text.

        Args:
            measures (Dict[str, str]): The measures of a block, by name.
            name (str): A part of the measure's name.

        Returns:
            str: The measure's value, empty when no measure matches.
        """
        return next((value for key, value in measures.items() if name in key), "")
