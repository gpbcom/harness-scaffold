"""The plan of one contender of the head-to-head: what it runs at each step, for each sample (REQ-T11-06)."""

from __future__ import annotations

# Standard library imports
import shutil
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Sequence, Tuple

# Third-party imports
import yaml
from pydantic import JsonValue

# First-party imports
from tests.e2e.benchmark.contender.command import PlannedCommand


class ContenderPlan:
    """The plan of one contender, read from its YAML file.

    Attributes:
        FOLDER (ClassVar[Path]): The folder that holds the shipped plans.
        CONTENDERS (ClassVar[Tuple[str, ...]]): The contenders of the head-to-head.
        SUBJECT (ClassVar[str]): The contender the head-to-head is about.
        BASELINE (ClassVar[str]): The plain session of the same AI tool, which the subject is compared with.
        KINDS (ClassVar[Tuple[str, ...]]): The kinds a command may have.
        contender (str): The contender the plan is of.
        version (str): The version of the contender that is run.
        folder (Path): The folder the plan is read from.
        document (Dict[str, JsonValue]): The mapping the file holds.
    """

    FOLDER: ClassVar[Path] = Path(__file__).resolve().parent
    CONTENDERS: ClassVar[Tuple[str, ...]] = ("bmad", "openspec", "harness-scaffold", "plain-session")
    SUBJECT: ClassVar[str] = "harness-scaffold"
    BASELINE: ClassVar[str] = "plain-session"
    KINDS: ClassVar[Tuple[str, ...]] = ("command", "agent")

    def __init__(self, contender: str, version: str, folder: Optional[Path] = None) -> None:
        """Read the plan of one contender.

        Args:
            contender (str): The contender, which names the file ``<contender>.yaml``.
            version (str): The version of the contender that is run.
            folder (Optional[Path]): The folder of the plans, ``FOLDER`` when not given.

        Raises:
            ValueError: If the file is missing or does not hold a mapping.
        """
        self.contender = contender
        self.version = version
        self.folder = folder if folder else self.FOLDER
        self.document: Dict[str, JsonValue] = self._read(self.folder / f"{contender}.yaml")

    ############################
    # Internal Helpers Methods #
    ############################

    def _read(self, path: Path) -> Dict[str, JsonValue]:
        """Read the mapping of a plan file.

        Args:
            path (Path): The file.

        Returns:
            Dict[str, JsonValue]: The mapping.

        Raises:
            ValueError: If the file is missing or does not hold a mapping.
        """
        if not path.is_file():
            raise ValueError(f"The plan file is missing: {path}.")
        document = yaml.safe_load(path.read_text(encoding="utf-8"))
        if not isinstance(document, dict):
            raise ValueError(f"The plan file holds no mapping: {path}.")
        return document

    def _mapping(self, value: JsonValue) -> Dict[str, JsonValue]:
        """Narrow a raw value of the plan to a mapping.

        Args:
            value (JsonValue): The raw value.

        Returns:
            Dict[str, JsonValue]: The mapping.

        Raises:
            ValueError: If the value is not a mapping.
        """
        if not isinstance(value, dict):
            raise ValueError(f"The plan of {self.contender} holds no mapping where one is expected: {value!r}.")
        return value

    def _list(self, value: JsonValue) -> List[JsonValue]:
        """Narrow a raw value of the plan to a list.

        Args:
            value (JsonValue): The raw value.

        Returns:
            List[JsonValue]: The list.

        Raises:
            ValueError: If the value is not a list.
        """
        if not isinstance(value, list):
            raise ValueError(f"The plan of {self.contender} holds no list where one is expected: {value!r}.")
        return value

    def _strings(self, value: JsonValue) -> List[str]:
        """Read a raw list of the plan as strings.

        Args:
            value (JsonValue): The raw list.

        Returns:
            List[str]: Each item as a string.
        """
        return [str(item) for item in self._list(value)]

    def _command(self, step: str, row: JsonValue) -> PlannedCommand:
        """Build one command of a step.

        Args:
            step (str): The step the command belongs to.
            row (JsonValue): The raw command.

        Returns:
            PlannedCommand: The command.
        """
        command = self._mapping(row)
        arguments = self._strings(command["run"])
        return PlannedCommand(step, str(command["kind"]), arguments, int(str(command["interventions"])))

    ############################
    # Publicly Exposed Methods #
    ############################

    def check(self, steps: Sequence[str], samples: Sequence[str]) -> None:
        """Check that the plan takes each sample through exactly the steps given.

        Args:
            steps (Sequence[str]): The steps of the catalogue.
            samples (Sequence[str]): The samples of the catalogue.

        Raises:
            ValueError: If a step is missing for a sample or is not one of ``steps``, a kind is not in ``KINDS``,
                or interventions is negative.
        """
        planned = self._mapping(self.document.get("steps") or {})
        for step in planned:
            if step not in steps:
                raise ValueError(f"{self.contender} has a step the catalogue does not hold: {step}.")
        for step in steps:
            for sample in samples:
                if sample not in self._mapping(planned.get(step) or {}):
                    raise ValueError(f"{self.contender} has no entry for sample {sample} at step {step}.")
                for command in self.step_commands(step, sample):
                    if command.kind not in self.KINDS or command.interventions < 0:
                        raise ValueError(
                            f"{self.contender} has a bad command for sample {sample} at step {step}: {command}."
                        )

    def requires(self) -> List[str]:
        """Give the programs the contender needs.

        Returns:
            List[str]: The names of the programs.
        """
        return self._strings(self.document["requires"])

    def available(self) -> bool:
        """Tell whether every program the contender needs is on the ``PATH``.

        Returns:
            bool: ``True`` when each one is found.
        """
        return all(shutil.which(program) is not None for program in self.requires())

    def version_command(self) -> List[str]:
        """Give the command that prints the contender's version.

        Returns:
            List[str]: The program then its arguments, placeholders left in.
        """
        return self._strings(self.document["version"])

    def step_commands(self, step: str, sample: str) -> List[PlannedCommand]:
        """Give the commands of one step for one sample.

        Args:
            step (str): The step.
            sample (str): The sample.

        Returns:
            List[PlannedCommand]: The commands in the order they run.

        Raises:
            ValueError: If the plan does not hold the step or the sample.
        """
        planned = self._mapping(self.document.get("steps") or {})
        if step not in planned:
            raise ValueError(f"{self.contender} has no step {step}.")
        samples = self._mapping(planned[step] or {})
        if sample not in samples:
            raise ValueError(f"{self.contender} has no sample {sample} at step {step}.")
        return [self._command(step, row) for row in self._list(samples[sample])]

    def probes(self) -> Dict[str, List[List[str]]]:
        """Give the commands that prove each check.

        Returns:
            Dict[str, List[List[str]]]: The commands of each check the contender can be probed on.
        """
        probes = self._mapping(self.document.get("probes") or {})
        return {name: [self._strings(command) for command in self._list(commands)] for name, commands in probes.items()}

    def additions(self) -> List[str]:
        """Give the roadmap tickets whose additions the plan uses.

        Returns:
            List[str]: The ticket IDs, empty when the plan names none.
        """
        return self._strings(self.document.get("additions") or [])
