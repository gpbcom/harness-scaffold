from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import Dict, Optional

# Third-party imports
import yaml
from pydantic import JsonValue


class PersonMinutes:
    """The person's minutes of a contender on a sample: those recorded, else those of its interventions.

    Attributes:
        minutes_per_intervention (float): The minutes one intervention counts.
        recorded (Dict[str, Dict[str, float]]): The measured minutes, by contender then sample.
    """

    def __init__(self, minutes_per_intervention: float, recorded: Optional[Path] = None) -> None:
        """Keep the rate and read the recorded minutes.

        Args:
            minutes_per_intervention (float): The minutes one intervention counts.
            recorded (Optional[Path]): The YAML file the maintainer writes during a real run, if any.

        Raises:
            ValueError: If the rate or a recorded value is negative, or the file is not the expected mapping.
        """
        if minutes_per_intervention < 0:
            raise ValueError(f"Invalid minutes_per_intervention: {minutes_per_intervention!r}. Must not be negative.")
        self.minutes_per_intervention = minutes_per_intervention
        self.recorded: Dict[str, Dict[str, float]] = self._read(recorded) if recorded else {}

    ############################
    # Internal Helpers Methods #
    ############################

    def _read(self, path: Path) -> Dict[str, Dict[str, float]]:
        """Read the file of the recorded minutes.

        Args:
            path (Path): The YAML file.

        Returns:
            Dict[str, Dict[str, float]]: The minutes, by contender then sample.

        Raises:
            ValueError: If the file is not YAML, or not a mapping of contenders to mappings of samples to minutes.
        """
        try:
            content: JsonValue = yaml.safe_load(path.read_text(encoding="utf-8"))
        except yaml.YAMLError as error:
            raise ValueError(f"Invalid recorded file: {path}. Must be YAML.") from error
        refusal = f"Invalid recorded file: {path}. Must map each contender to its minutes by sample."
        if not isinstance(content, dict):
            raise ValueError(refusal)
        read: Dict[str, Dict[str, float]] = {}
        for contender, samples in content.items():
            if not isinstance(samples, dict):
                raise ValueError(refusal)
            read[str(contender)] = {str(sample): self._minutes_of(value) for sample, value in samples.items()}
        return read

    def _minutes_of(self, value: JsonValue) -> float:
        """Check one recorded value.

        Args:
            value (JsonValue): The raw value.

        Returns:
            float: The minutes.

        Raises:
            ValueError: If the value is not a number, or is negative.
        """
        if isinstance(value, bool) or not isinstance(value, (int, float)) or value < 0:
            raise ValueError(f"Invalid recorded minutes: {value!r}. Must be a number that is not negative.")
        return float(value)

    ############################
    # Publicly Exposed Methods #
    ############################

    def minutes(self, contender: str, sample: str, interventions: int) -> float:
        """Give the minutes the person spent.

        Args:
            contender (str): The contender.
            sample (str): The sample project.
            interventions (int): The answers and approvals of the steps.

        Returns:
            float: The recorded minutes when the file names the pair, else the interventions times the rate.
        """
        recorded = self.recorded.get(contender, {}).get(sample)
        return interventions * self.minutes_per_intervention if recorded is None else recorded
