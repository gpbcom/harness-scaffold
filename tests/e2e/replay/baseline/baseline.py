from __future__ import annotations

# Standard library imports
import json
from pathlib import Path
from typing import ClassVar, Optional, Tuple

# Third-party imports
from pydantic import JsonValue, TypeAdapter

# First-party imports
from tests.e2e.replay.baseline.record import BaselineRecord


class ReplayBaseline:
    """Reads and writes the baseline file kept with each release (REQ-T11-07, criterion 7).

    Attributes:
        PATH (Path): The baseline file of the repository, in ``docs/head-to-head/``.
        MODES (Tuple[str, ...]): The modes a baseline has.
        path (Path): The file this instance reads and writes.

    Notes:
        - The format is the plan's proposal (TKT-8): a UTF-8 JSON mapping, indented by two spaces and ended by a new
          line, with the keys ``release``, ``mode``, ``cost-usd`` and ``spreads``.
        - Each entry of ``spreads`` has the keys ``contender``, ``sample``, ``measure``, ``median``, ``low``,
          ``high`` and ``runs``, and the entries are sorted by sample then measure.
        - ``pending`` says that no paid run has been made. The maintainer's first paid run replaces that file.
    """

    PATH: ClassVar[Path] = Path(__file__).resolve().parents[4] / "docs" / "head-to-head" / "baseline.json"
    MODES: ClassVar[Tuple[str, ...]] = ("pending", "stand-in", "full")

    def __init__(self, path: Optional[Path] = None) -> None:
        """Create the access to one baseline file.

        Args:
            path (Optional[Path]): The baseline file, ``PATH`` when ``None``.
        """
        self.path: Path = self.PATH if path is None else path

    ############################
    # Internal Helpers Methods #
    ############################

    def _checked_mode(self, mode: str) -> str:
        """Check that a mode is one a baseline has.

        Args:
            mode (str): The mode.

        Returns:
            str: The same mode.

        Raises:
            ValueError: If the mode is not one of ``MODES``.
        """
        if mode not in self.MODES:
            raise ValueError(f"Invalid mode: {mode!r}. Must be one of {', '.join(self.MODES)}.")
        return mode

    def _parsed(self, data: JsonValue) -> BaselineRecord:
        """Build the record from the content of the file.

        Args:
            data (JsonValue): The content of the file.

        Returns:
            BaselineRecord: The record.

        Raises:
            ValueError: If the content is not a mapping of exactly the expected keys and values, or its mode is unknown.
        """
        keys = {"release", "mode", "cost-usd", "spreads"}
        if not isinstance(data, dict) or set(data) != keys:
            raise ValueError(f"Invalid content. Must be a mapping of the keys {', '.join(sorted(keys))}.")
        record = TypeAdapter(BaselineRecord).validate_python(
            {
                "release": data["release"],
                "mode": data["mode"],
                "cost_usd": data["cost-usd"],
                "spreads": data["spreads"],
            }
        )
        self._checked_mode(record.mode)
        return record

    ############################
    # Publicly Exposed Methods #
    ############################

    def read(self) -> BaselineRecord:
        """Read the baseline file.

        Returns:
            BaselineRecord: What the file keeps.

        Raises:
            ValueError: If the file is missing or does not hold a baseline, naming its path.
        """
        try:
            return self._parsed(json.loads(self.path.read_text(encoding="utf-8")))
        except (OSError, ValueError) as error:
            raise ValueError(f"Unreadable baseline file {self.path}: {error}") from error

    def write(self, record: BaselineRecord) -> Path:
        """Write the baseline file, creating the folders above it.

        Args:
            record (BaselineRecord): What the file keeps.

        Returns:
            Path: The file written.

        Raises:
            ValueError: If the mode of the record is not one of ``MODES``.
        """
        spreads = sorted(record.spreads, key=lambda spread: (spread.sample, spread.measure))
        data = {
            "release": record.release,
            "mode": self._checked_mode(record.mode),
            "cost-usd": record.cost_usd,
            "spreads": [spread._asdict() for spread in spreads],
        }
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8", newline="\n")
        return self.path

    def pending(self) -> bool:
        """Say whether no run has recorded a baseline yet.

        Returns:
            bool: Whether the mode of the file is ``pending``.
        """
        return self.read().mode == "pending"
