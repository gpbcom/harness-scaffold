from __future__ import annotations

# Standard library imports
import json
from pathlib import Path
from typing import List, Tuple


class UsageLog:
    """The usage log of the wrapper: one JSON line per call of the agent.

    Attributes:
        path (Path): The log file, which may not exist yet.
    """

    def __init__(self, path: Path) -> None:
        """Keep the path of the log.

        Args:
            path (Path): The log file.
        """
        self.path = path

    ############################
    # Internal Helpers Methods #
    ############################

    def _lines(self) -> List[str]:
        """Read the lines of the log.

        Returns:
            List[str]: The lines, none when the file is missing.
        """
        if not self.path.exists():
            return []
        return self.path.read_text(encoding="utf-8").splitlines()

    def _entry(self, line: str, number: int) -> Tuple[int, int, float]:
        """Read one line of the log.

        Args:
            line (str): The line.
            number (int): The line number, from 1.

        Returns:
            Tuple[int, int, float]: The input tokens, the output tokens and the cost in USD.

        Raises:
            ValueError: When the line is not a JSON object with the three keys, each a number.
        """
        refusal = f"Line {number} of {self.path} is not a usage entry."
        try:
            entry = json.loads(line)
            return int(entry["input_tokens"]), int(entry["output_tokens"]), float(entry["cost_usd"])
        except (ValueError, TypeError, KeyError) as error:
            raise ValueError(refusal) from error

    ############################
    # Publicly Exposed Methods #
    ############################

    def mark(self) -> int:
        """Count the lines in the log now.

        Returns:
            int: The number of lines, 0 when the file is missing.
        """
        return len(self._lines())

    def since(self, mark: int) -> Tuple[int, int, float]:
        """Sum the usage of the lines after a mark.

        Args:
            mark (int): The number of lines to leave out.

        Returns:
            Tuple[int, int, float]: The input tokens, the output tokens and the cost in USD.

        Raises:
            ValueError: When a line after the mark is not a usage entry.
        """
        entries = [self._entry(line, number) for number, line in enumerate(self._lines()[mark:], start=mark + 1)]
        return (
            sum(entry[0] for entry in entries),
            sum(entry[1] for entry in entries),
            sum((entry[2] for entry in entries), 0.0),
        )
