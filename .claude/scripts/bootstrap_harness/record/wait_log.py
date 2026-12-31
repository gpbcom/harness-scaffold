from __future__ import annotations

# Standard library imports
import json
from logging import Logger, getLogger
from pathlib import Path
from typing import List, Optional

# First-party imports
from bootstrap_harness.models.json_types import JsonTypes


class WaitLog:
    """An append-only record of waits, one JSON object per line, which the efficiency collector reads (TKT-30).

    Attributes:
        path (Path): The file of the record.
        logger (Logger): Logger instance.

    Notes:
        - A line is written in one call on a file opened to append, so that two writers never share a line.
        - A record that cannot be written is a warning, never a failure: measuring a wait never stops the work.
    """

    def __init__(self, path: Path, logger: Optional[Logger] = None) -> None:
        """Create the record.

        Args:
            path (Path): The file of the record.
            logger (Optional[Logger]): Logger instance.
        """
        self.path = path
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def append(self, entry: JsonTypes.Object) -> None:
        """Add one wait at the end of the record.

        Args:
            entry (JsonTypes.Object): The wait.
        """
        try:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            with self.path.open("a", encoding="utf-8") as handle:
                handle.write(json.dumps(entry) + "\n")
        except OSError as error:
            self.logger.warning("The wait is not recorded in %s: %s.", self.path, type(error).__name__)
            return
        self.logger.debug("Recorded a wait in %s.", self.path)

    def read(self) -> List[JsonTypes.Object]:
        """Return the waits of the record, a line that is no JSON object left out.

        Returns:
            List[JsonTypes.Object]: The waits, oldest first, none when there is no record.
        """
        try:
            lines = self.path.read_text(encoding="utf-8").splitlines()
        except OSError:
            self.logger.debug("No record of waits at %s.", self.path)
            return []
        found: List[JsonTypes.Object] = []
        for line in lines:
            try:
                entry = json.loads(line)
            except ValueError:
                self.logger.debug("A line of %s is no JSON: left out.", self.path)
                continue
            if isinstance(entry, dict):
                found.append(entry)
        self.logger.debug("Read %d waits from %s.", len(found), self.path)
        return found
