from __future__ import annotations

# Standard library imports
from typing import ClassVar, Dict, List, Optional, Tuple

# Third-party imports
from pydantic import JsonValue

# First-party imports
from hscaffold.core.config.app.file import AppConfigFile


class ReplayCatalog:
    """The catalogue of the replay suite, read from the ``replay`` section of ``app.yaml``.

    Attributes:
        SECTION (ClassVar[str]): The name of the section.
        BETTER (ClassVar[Tuple[str, ...]]): The values a direction of ``better`` may take.
        RUNS_MIN (ClassVar[int]): The fewest runs of each ticket.
        config (AppConfigFile): The configuration file read.
    """

    SECTION: ClassVar[str] = "replay"
    BETTER: ClassVar[Tuple[str, ...]] = ("higher", "lower")
    RUNS_MIN: ClassVar[int] = 2

    def __init__(self, config: Optional[AppConfigFile] = None) -> None:
        """Create the reader of the catalogue.

        Args:
            config (Optional[AppConfigFile]): The file to read, the one shipped with the engine by default.
        """
        self.config = config if config else AppConfigFile()

    ############################
    # Internal Helpers Methods #
    ############################

    def _value(self, key: str) -> JsonValue:
        """Give the value of one key of the section.

        Args:
            key (str): The key.

        Returns:
            JsonValue: The raw value.
        """
        return self.config.section(self.SECTION, key)

    def _names(self, key: str) -> List[str]:
        """Give the names listed under one key of the section.

        Args:
            key (str): The key.

        Returns:
            List[str]: A new list of the names, in file order.

        Raises:
            ValueError: If the value is not a list.
        """
        value = self._value(key)
        if not isinstance(value, list):
            raise ValueError(f"Invalid {key}: {value!r}. Must be a list.")
        return [str(name) for name in value]

    def _measure_names(self, key: str) -> List[str]:
        """Give the names under one key of the section, each of them a measure.

        Args:
            key (str): The key.

        Returns:
            List[str]: Their names, in file order.

        Raises:
            ValueError: If the value is not a list or one of the names is not a measure.
        """
        names = self._names(key)
        unknown = [name for name in names if name not in self.measures()]
        if unknown:
            raise ValueError(f"Invalid {key}: {unknown[0]!r}. Must be a measure.")
        return names

    ############################
    # Publicly Exposed Methods #
    ############################

    def tickets(self) -> List[str]:
        """Give the reference tickets.

        Returns:
            List[str]: Their names, in file order.
        """
        return self._names("tickets")

    def changes(self) -> List[str]:
        """Give the changes tried against the baseline.

        Returns:
            List[str]: Their names.
        """
        return self._names("changes")

    def additions(self) -> List[str]:
        """Give the additions tried on top of the baseline.

        Returns:
            List[str]: Their names.
        """
        return self._names("additions")

    def measures(self) -> List[str]:
        """Give the measures of a run.

        Returns:
            List[str]: Their names.
        """
        return self._names("measures")

    def model_measures(self) -> List[str]:
        """Give the measures that depend on a model.

        Returns:
            List[str]: Their names.

        Raises:
            ValueError: If one of them is not a measure.
        """
        return self._measure_names("model-measures")

    def flag_measures(self) -> List[str]:
        """Give the measures whose worsening flags a change.

        Returns:
            List[str]: Their names.

        Raises:
            ValueError: If one of them is not a measure.
        """
        return self._measure_names("flag-measures")

    def better(self) -> Dict[str, str]:
        """Give the direction in which each measure improves.

        Returns:
            Dict[str, str]: The direction of each measure.

        Raises:
            ValueError: If the value is not a mapping, a measure has no entry or a direction is unknown.
        """
        value = self._value("better")
        if not isinstance(value, dict):
            raise ValueError(f"Invalid better: {value!r}. Must be a mapping.")
        missing = [name for name in self.measures() if name not in value]
        if missing:
            raise ValueError(f"Invalid better: {missing[0]!r} has no direction. Must have one for each measure.")
        directions = {name: str(direction) for name, direction in value.items()}
        unknown = [direction for direction in directions.values() if direction not in self.BETTER]
        if unknown:
            raise ValueError(f"Invalid better: {unknown[0]!r}. Must be higher or lower.")
        return directions

    def runs(self) -> int:
        """Give the number of runs of each ticket.

        Returns:
            int: The number of runs.

        Raises:
            ValueError: If the value is not a whole number or is below ``RUNS_MIN``.
        """
        value = self._value("runs")
        if isinstance(value, bool) or not isinstance(value, int) or value < self.RUNS_MIN:
            raise ValueError(f"Invalid runs: {value!r}. Must be a whole number of at least {self.RUNS_MIN}.")
        return value

    def baseline_tier(self) -> str:
        """Give the model tier of the plain session baseline.

        Returns:
            str: The name of the tier.
        """
        return str(self._value("baseline-tier"))

    def finding_cost_max_usd(self) -> float:
        """Give the highest cost accepted for one more review finding.

        Returns:
            float: The cost in US dollars.

        Raises:
            ValueError: If the value is not a number or is negative.
        """
        value = self._value("finding-cost-max-usd")
        if isinstance(value, bool) or not isinstance(value, (int, float)) or value < 0:
            raise ValueError(f"Invalid finding-cost-max-usd: {value!r}. Must be a number of at least 0.")
        return float(value)
