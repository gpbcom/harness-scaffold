from __future__ import annotations

# Standard library imports
from typing import ClassVar, List, Optional, Set, Tuple

# Third-party imports
from pydantic import JsonValue

# First-party imports
from hscaffold.core.config.app.file import AppConfigFile
from tests.e2e.benchmark.catalog.criterion import Criterion


class HeadToHeadCatalog:
    """The catalogue of the head-to-head, read from the ``head-to-head`` section of ``app.yaml``.

    Attributes:
        SECTION (ClassVar[str]): The name of the section.
        BETTER (ClassVar[Tuple[str, ...]]): The values ``better`` may take.
        config (AppConfigFile): The configuration file read.
    """

    SECTION: ClassVar[str] = "head-to-head"
    BETTER: ClassVar[Tuple[str, ...]] = ("higher", "lower")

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

    def _list(self, key: str) -> List[JsonValue]:
        """Give the list under one key of the section.

        Args:
            key (str): The key.

        Returns:
            List[JsonValue]: The raw list.

        Raises:
            ValueError: If the value is not a list.
        """
        value = self._value(key)
        if not isinstance(value, list):
            raise ValueError(f"Invalid {key}: {value!r}. Must be a list.")
        return value

    def _names(self, key: str) -> List[str]:
        """Give the names listed under one key of the section.

        Args:
            key (str): The key.

        Returns:
            List[str]: A new list of the names, in file order.

        Raises:
            ValueError: If the value is not a list.
        """
        return [str(name) for name in self._list(key)]

    def _criterion(self, row: JsonValue, scored: Set[str]) -> Criterion:
        """Read one row of the criteria.

        Args:
            row (JsonValue): The raw row.
            scored (Set[str]): The names of the measures and checks.

        Returns:
            Criterion: The criterion of the row.

        Raises:
            ValueError: If the row is not a mapping, ``better`` or ``measure`` is unknown, or the id is a tracked item.
        """
        if not isinstance(row, dict):
            raise ValueError(f"Invalid criterion: {row!r}. Must be a mapping.")
        identifier = str(row["id"])
        better = str(row["better"])
        measure = str(row["measure"])
        if better not in self.BETTER:
            raise ValueError(f"Invalid better of {identifier}: {better!r}. Must be higher or lower.")
        if measure not in scored:
            raise ValueError(f"Invalid measure of {identifier}: {measure!r}. Must be a measure or a check.")
        if identifier in self.tracked():
            raise ValueError(f"Invalid criterion: {identifier!r}. A tracked item is never scored.")
        return Criterion(
            id=identifier,
            title=str(row["title"]),
            measure=measure,
            better=better,
            next_step=str(row["next-step"]),
            nobody_wins=bool(row["nobody-wins"]),
        )

    ############################
    # Publicly Exposed Methods #
    ############################

    def samples(self) -> List[str]:
        """Give the sample projects.

        Returns:
            List[str]: Their names.
        """
        return self._names("samples")

    def steps(self) -> List[str]:
        """Give the steps each contender is taken through.

        Returns:
            List[str]: Their names, in order.
        """
        return self._names("steps")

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
        names = self._names("model-measures")
        unknown = [name for name in names if name not in self.measures()]
        if unknown:
            raise ValueError(f"Invalid model measure: {unknown[0]!r}. Must be a measure.")
        return names

    def checks(self) -> List[str]:
        """Give the checks probed on each contender.

        Returns:
            List[str]: Their names.
        """
        return self._names("checks")

    def tracked(self) -> List[str]:
        """Give the items tracked beside the result and never scored.

        Returns:
            List[str]: Their names.
        """
        return self._names("tracked")

    def minutes_per_intervention(self) -> float:
        """Give the minutes one intervention of the person counts.

        Returns:
            float: The minutes.

        Raises:
            ValueError: If the value is not a number.
        """
        value = self._value("minutes-per-intervention")
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ValueError(f"Invalid minutes-per-intervention: {value!r}. Must be a number.")
        return float(value)

    def criteria(self) -> List[Criterion]:
        """Give the criteria, in file order.

        Returns:
            List[Criterion]: The criteria.

        Raises:
            ValueError: If a row is wrong or an id repeats.
        """
        scored = {*self.measures(), *self.checks()}
        criteria = [self._criterion(row, scored) for row in self._list("criteria")]
        identifiers = [criterion.id for criterion in criteria]
        repeated = [identifier for identifier in identifiers if identifiers.count(identifier) > 1]
        if repeated:
            raise ValueError(f"Repeated criterion id: {repeated[0]!r}. Must be unique.")
        return criteria
