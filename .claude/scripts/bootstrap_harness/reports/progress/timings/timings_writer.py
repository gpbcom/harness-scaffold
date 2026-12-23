from __future__ import annotations

# Standard library imports
import re
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Optional

# First-party imports
from bootstrap_harness.reports.progress.progress_paths import ProgressPaths


class TimingsWriter:
    """Puts the timings of a ticket into its ``PROGRESS.md``, between the ``timings`` markers (TKT-10).

    Attributes:
        START (str): The marker that opens the block.
        END (str): The marker that closes it.
        paths (ProgressPaths): Finds the ticket's folder.
        logger (Logger): Logger instance.
    """

    START: ClassVar[str] = "<!-- timings -->"
    END: ClassVar[str] = "<!-- /timings -->"

    def __init__(self, paths: Optional[ProgressPaths] = None, logger: Optional[Logger] = None) -> None:
        """Create the writer.

        Args:
            paths (Optional[ProgressPaths]): Finds the ticket's folder. Defaults to a new one.
            logger (Optional[Logger]): Logger instance.
        """
        self.logger = logger if logger else getLogger(__name__)
        self.paths = paths if paths else ProgressPaths(logger=self.logger)

    ############################
    # Publicly Exposed Methods #
    ############################

    def write(self, ticket: str, text: str, path: Optional[Path] = None) -> Path:
        """Write ``text`` between the timings markers of the ticket's ``PROGRESS.md``, or of ``path`` when given.

        Args:
            ticket (str): The ticket ID.
            text (str): The Markdown of the timings.
            path (Optional[Path]): The file to write instead of the ticket's ``PROGRESS.md``.

        Returns:
            Path: The file written.

        Notes:
            The block is replaced when the file has one and appended at the end otherwise. The file and its folder
            are made when missing.
        """
        path = path if path is not None else self.paths.ticket_folder(ticket) / "PROGRESS.md"
        current = path.read_text(encoding="utf-8") if path.exists() else f"# 🎫 {ticket}: Progress\n\n## ⏱️ Timings\n"
        block = f"{self.START}\n{text}\n{self.END}"
        if self.START in current:
            current = re.sub(f"{self.START}.*?{self.END}", lambda _: block, current, flags=re.DOTALL)
        else:
            current = f"{current.rstrip()}\n\n{block}\n"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(current.rstrip("\n") + "\n", encoding="utf-8")
        self.logger.info("Wrote the timings of %s to %s.", ticket, path)
        return path
