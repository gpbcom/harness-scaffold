"""One frozen reference ticket of the replay suite (REQ-T11-07)."""

from __future__ import annotations

# Standard library imports
import os
import re
import subprocess
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Tuple

# Third-party imports
import yaml
from pydantic import JsonValue

# First-party imports
from tests.e2e.benchmark.contender.command import PlannedCommand
from tests.e2e.benchmark.sample.sample import SampleProject


class FrozenTicket:
    """One reference ticket whose specifications, plan and starting tree never change.

    Attributes:
        FOLDER (ClassVar[Path]): The folder that holds the shipped frozen tickets.
        DESCRIPTOR (ClassVar[str]): The name of the descriptor of a frozen ticket.
        TICKET_FILE (ClassVar[str]): The name of the frozen ticket page.
        PLAN_FILE (ClassVar[str]): The name of the frozen plan.
        HARNESS_FILE (ClassVar[str]): The name of the frozen harness configuration.
        SPEC_FOLDER (ClassVar[str]): The folder of the frozen specification pages.
        START_FOLDER (ClassVar[str]): The folder of the files added to the sample at the start.
        ACCEPTANCE_FOLDER (ClassVar[str]): The folder of the hidden acceptance tests.
        APPROVED (ClassVar[str]): The line that marks a plan as approved.
        ID_PATTERN (ClassVar[str]): The shape of a roadmap ticket's id.
        name (str): The frozen ticket's folder name.
        folder (Path): The folder of this frozen ticket.
        document (Dict[str, JsonValue]): The descriptor as read.
    """

    FOLDER: ClassVar[Path] = Path(__file__).resolve().parent
    DESCRIPTOR: ClassVar[str] = "ticket.yaml"
    TICKET_FILE: ClassVar[str] = "TICKET.md"
    PLAN_FILE: ClassVar[str] = "PLAN.md"
    HARNESS_FILE: ClassVar[str] = "harness.yaml"
    SPEC_FOLDER: ClassVar[str] = "spec"
    START_FOLDER: ClassVar[str] = "start"
    ACCEPTANCE_FOLDER: ClassVar[str] = "acceptance"
    APPROVED: ClassVar[str] = "**Plan:** 🟢 Approved"
    ID_PATTERN: ClassVar[str] = r"^T\d+\.\d{2}$"

    def __init__(self, name: str, folder: Optional[Path] = None) -> None:
        """Read the descriptor of one frozen ticket.

        Args:
            name (str): The frozen ticket's folder name.
            folder (Optional[Path]): The folder of the frozen tickets, ``FOLDER`` when not given.

        Raises:
            ValueError: If the descriptor is missing or holds no mapping.
        """
        self.name = name
        self.folder = (folder if folder else self.FOLDER) / name
        descriptor = self.folder / self.DESCRIPTOR
        if not descriptor.is_file():
            raise ValueError(f"Invalid descriptor: {str(descriptor)!r}. Must be an existing file.")
        document = yaml.safe_load(descriptor.read_text(encoding="utf-8"))
        if not isinstance(document, dict):
            raise ValueError(f"Invalid descriptor: {str(descriptor)!r}. Must hold a mapping.")
        self.document: Dict[str, JsonValue] = document

    ############################
    # Internal Helpers Methods #
    ############################

    def _entries(self, key: str) -> List[Dict[str, JsonValue]]:
        """Read a list of mappings of the descriptor.

        Args:
            key (str): The descriptor's key.

        Returns:
            List[Dict[str, JsonValue]]: The mappings, in order.

        Raises:
            ValueError: If the value is no list of mappings, or is empty.
        """
        entries = self.document.get(key)
        mappings = [entry for entry in entries if isinstance(entry, dict)] if isinstance(entries, list) else []
        if not isinstance(entries, list) or not entries or len(mappings) != len(entries):
            raise ValueError(f"Invalid {key}: {entries!r}. Must be a non-empty list of mappings.")
        return mappings

    def _text(self, entry: Dict[str, JsonValue], key: str) -> str:
        """Read a text of one entry of the descriptor.

        Args:
            entry (Dict[str, JsonValue]): The entry.
            key (str): The entry's key.

        Returns:
            str: The text.

        Raises:
            ValueError: If the value is no text.
        """
        value = entry.get(key)
        if not isinstance(value, str):
            raise ValueError(f"Invalid {key}: {value!r}. Must be a string.")
        return value

    def _arguments(self, entry: Dict[str, JsonValue]) -> List[str]:
        """Read the program and arguments of one entry of the descriptor.

        Args:
            entry (Dict[str, JsonValue]): The entry.

        Returns:
            List[str]: The ``run`` list.

        Raises:
            ValueError: If ``run`` is no non-empty list of texts.
        """
        value = entry.get("run")
        arguments = [argument for argument in value if isinstance(argument, str)] if isinstance(value, list) else []
        if not isinstance(value, list) or not value or len(arguments) != len(value):
            raise ValueError(f"Invalid run: {value!r}. Must be a non-empty list of strings.")
        return arguments

    def _interventions(self, entry: Dict[str, JsonValue]) -> int:
        """Read the interventions of one step.

        Args:
            entry (Dict[str, JsonValue]): The step.

        Returns:
            int: The count.

        Raises:
            ValueError: If the value is no whole number.
        """
        value = entry.get("interventions")
        if not isinstance(value, int) or isinstance(value, bool):
            raise ValueError(f"Invalid interventions: {value!r}. Must be a whole number.")
        return value

    def _environment(self) -> Dict[str, str]:
        """Give the environment Git runs in.

        Returns:
            Dict[str, str]: The environment without any ``GIT_*`` variable.

        Notes:
            - **Every ``GIT_*`` variable is left out**, so that a caller running inside a Git hook never has its own
              repository written to.
        """
        return {key: value for key, value in os.environ.items() if not key.startswith("GIT_")}

    def _write_start(self, target: Path, sample: SampleProject, ticket_id: str) -> None:
        """Lay the frozen files of the ticket over a copy of its sample.

        Args:
            target (Path): The root of the copy.
            sample (SampleProject): The sample, which names the copied files.
            ticket_id (str): The ticket's id.
        """
        start = self.folder / self.START_FOLDER
        files: List[Tuple[Path, Path]] = [
            (stored, stored.parent.relative_to(start) / sample.stored_name(stored.name))
            for stored in sorted(start.rglob(f"*{SampleProject.SUFFIX}"))
        ]
        tickets = Path("docs") / "tickets" / ticket_id
        files += [(self.folder / name, tickets / name) for name in (self.TICKET_FILE, self.PLAN_FILE)]
        files += [(page, Path("docs") / "specs" / page.name) for page in self.specifications()]
        for source, relative in files:
            copied = target / relative
            copied.parent.mkdir(parents=True, exist_ok=True)
            copied.write_bytes(source.read_bytes())

    def _commit(self, target: Path, ticket_id: str) -> None:
        """Commit the frozen files of the ticket, under a local identity.

        Args:
            target (Path): The root of the copy, already a Git repository.
            ticket_id (str): The ticket's id.

        Notes:
            - Signing, hooks and ignore files of the machine do not apply to the commit.
        """
        environment = self._environment()
        for arguments in (
            ("config", "user.name", "Replay"),
            ("config", "user.email", "replay@example.com"),
            ("config", "commit.gpgsign", "false"),
            ("add", "--all", "--force"),
            ("commit", "--no-verify", "-m", f"Frozen ticket {ticket_id}"),
        ):
            subprocess.run(["git", *arguments], cwd=target, env=environment, check=True, capture_output=True)

    ############################
    # Publicly Exposed Methods #
    ############################

    def ticket_id(self) -> str:
        """Read the ticket's id.

        Returns:
            str: The key ``id``.

        Raises:
            ValueError: If it does not match ``ID_PATTERN``.
        """
        value = self.document.get("id")
        if not isinstance(value, str) or not re.fullmatch(self.ID_PATTERN, value):
            raise ValueError(f"Invalid id: {value!r}. Must match {self.ID_PATTERN}.")
        return value

    def sample(self) -> str:
        """Read the sample the ticket starts from.

        Returns:
            str: The key ``sample``.

        Raises:
            ValueError: If it is not one of ``SampleProject.NAMES``.
        """
        value = self.document.get("sample")
        if not isinstance(value, str) or value not in SampleProject.NAMES:
            raise ValueError(f"Invalid sample: {value!r}. Must be one of {SampleProject.NAMES}.")
        return value

    def start_tree(self) -> str:
        """Read the frozen tree of the start.

        Returns:
            str: The key ``start-tree``.

        Raises:
            ValueError: If it is not 40 lower-case hexadecimal characters.
        """
        value = self.document.get("start-tree")
        if not isinstance(value, str) or not re.fullmatch(r"[0-9a-f]{40}", value):
            raise ValueError(f"Invalid start-tree: {value!r}. Must be 40 lower-case hexadecimal characters.")
        return value

    def steps(self) -> List[PlannedCommand]:
        """Read the steps of the run.

        Returns:
            List[PlannedCommand]: One command per entry of the key ``steps``.

        Raises:
            ValueError: If the list or one of its entries is malformed.
        """
        return [
            PlannedCommand(
                self._text(entry, "step"),
                self._text(entry, "kind"),
                self._arguments(entry),
                self._interventions(entry),
            )
            for entry in self._entries("steps")
        ]

    def done_check(self) -> List[PlannedCommand]:
        """Read the commands of the done check.

        Returns:
            List[PlannedCommand]: One command per entry of the key ``done-check``.

        Raises:
            ValueError: If the list or one of its entries is malformed.
        """
        return [
            PlannedCommand(self._text(entry, "name"), "command", self._arguments(entry), 0)
            for entry in self._entries("done-check")
        ]

    def specifications(self) -> List[Path]:
        """List the frozen specification pages.

        Returns:
            List[Path]: The Markdown files of ``spec/``, sorted.
        """
        return sorted((self.folder / self.SPEC_FOLDER).glob("*.md"))

    def check(self) -> None:
        """Check that the frozen ticket is complete.

        Raises:
            ValueError: If a file is missing, the plan is not approved or the descriptor is wrong.
        """
        for name in (self.TICKET_FILE, self.PLAN_FILE, self.HARNESS_FILE):
            if not (self.folder / name).is_file():
                raise ValueError(f"Invalid frozen ticket: {str(self.folder / name)!r}. Must be an existing file.")
        if not self.specifications():
            folder = self.folder / self.SPEC_FOLDER
            raise ValueError(f"Invalid spec folder: {str(folder)!r}. Must hold at least one Markdown page.")
        plan = self.folder / self.PLAN_FILE
        if self.APPROVED not in plan.read_text(encoding="utf-8"):
            raise ValueError(f"Invalid plan: {str(plan)!r}. Must hold {self.APPROVED!r}.")
        self.ticket_id()
        self.sample()
        self.start_tree()
        for step in self.steps():
            if step.kind not in ("command", "agent"):
                raise ValueError(f"Invalid step kind: {step.kind!r}. Must be 'command' or 'agent'.")
            if step.interventions < 0:
                raise ValueError(f"Invalid interventions: {step.interventions!r}. Must not be negative.")
        self.done_check()

    def acceptance(self, target: Path) -> Path:
        """Copy the hidden acceptance tests under their copied names.

        Args:
            target (Path): The folder to copy into.

        Returns:
            Path: The target.
        """
        sample = SampleProject(self.sample())
        target.mkdir(parents=True, exist_ok=True)
        for stored in sorted((self.folder / self.ACCEPTANCE_FOLDER).glob(f"*{SampleProject.SUFFIX}")):
            (target / sample.stored_name(stored.name)).write_bytes(stored.read_bytes())
        return target

    def start(self, target: Path) -> Path:
        """Build the starting project of the ticket, as a clean Git repository.

        Args:
            target (Path): The folder to fill, absent or empty.

        Returns:
            Path: The target.

        Raises:
            ValueError: If the target exists and is not empty, or the descriptor's id or sample is wrong.
        """
        ticket_id = self.ticket_id()
        sample = SampleProject(self.sample())
        sample.copy(target)
        self._write_start(target, sample, ticket_id)
        self._commit(target, ticket_id)
        return target

    def tree(self, project: Path) -> str:
        """Read the tree of the head commit of a project.

        Args:
            project (Path): The root of the project.

        Returns:
            str: The tree's id.
        """
        return subprocess.run(
            ["git", "rev-parse", "HEAD^{tree}"],
            cwd=project,
            env=self._environment(),
            check=True,
            capture_output=True,
            text=True,
        ).stdout.strip()
