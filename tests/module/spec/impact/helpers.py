from __future__ import annotations

# Standard library imports
import io
import json
from pathlib import Path
from typing import Dict, Optional, Sequence, Tuple

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.mode.mode import ModeProbe
from hscaffold.model.module.spec.impact.enums import SpecImpactFormat
from hscaffold.module.spec.impact.impact import SpecImpact
from tests.module.lifecycle.tty import TtyProbe
from tests.module.spec.check.helpers import CheckProject


class ImpactProject(CheckProject):
    """A project in ``tmp_path`` whose pages cite nothing outside their navigation and their Contents.

    It adds the writers of what cites an ID (a page, a ticket, a plan, a test, a source file) and the run of
    ``SpecImpact`` on a plain console that writes to memory.
    """

    TICKETS = "docs/tickets"

    def __init__(self, tmp_path: Path, specs: bool = True, with_config: bool = True, populate: bool = True) -> None:
        super().__init__(tmp_path, specs=specs, with_config=with_config, populate=populate)
        self.stream = self.probe.output
        self.console: Optional[TerminalConsole] = None

    ############################
    # Publicly Exposed Methods #
    ############################

    def cite(self, relative: str, spec_id: str) -> int:
        """Make a page of the specifications folder cite an ID in its first filled section.

        Args:
            relative (str): The page, relative to the specifications folder.
            spec_id (str): The ID to cite.

        Returns:
            int: The 1-based number of the line that cites it.
        """
        self.replace(relative, "Filled in.", f"Filled in. See {spec_id}.")
        return self.line_of_text(f"{self.FOLDER}/{relative}", f"See {spec_id}.")

    def write_file(self, relative: str, text: str) -> str:
        """Write a file given relative to the project root, with its folders.

        Args:
            relative (str): The file, relative to the project root.
            text (str): Its content.

        Returns:
            str: The same path.
        """
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return relative

    def write_bytes(self, relative: str, data: bytes) -> str:
        """Write the bytes of a file given relative to the project root, with its folders.

        Args:
            relative (str): The file, relative to the project root.
            data (bytes): Its content.

        Returns:
            str: The same path.
        """
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
        return relative

    def write_ticket(self, ticket: str, text: str) -> str:
        """Write the ``TICKET.md`` of a ticket and return its path relative to the project root."""
        return self.write_file(f"{self.TICKETS}/{ticket}/TICKET.md", text)

    def write_plan(self, ticket: str, tasks: Sequence[Dict[str, str]]) -> str:
        """Write the ``PLAN.md`` of a ticket and return its path relative to the project root.

        Args:
            ticket (str): The ticket ID.
            tasks (Sequence[Dict[str, str]]): The tasks, written as the json block, one key per line.

        Returns:
            str: The path of the plan.
        """
        view = "\n".join(f"- {task['id']} {task.get('title', '')}".rstrip() for task in tasks)
        text = (
            f"**Plan:** Approved\n\n# Plan of {ticket}\n\n{view}\n\n```json\n{json.dumps(list(tasks), indent=2)}\n```\n"
        )
        return self.write_file(f"{self.TICKETS}/{ticket}/PLAN.md", text)

    def line_of_text(self, relative: str, text: str) -> int:
        """Return the 1-based number of the first line of a file of the project that holds ``text``."""
        for number, line in enumerate((self.root / relative).read_text(encoding="utf-8").splitlines(), start=1):
            if text in line:
                return number
        raise AssertionError(f"No line of {relative} holds {text!r}")

    def terminal(self, monkeypatch: pytest.MonkeyPatch, width: int, plain: bool = True) -> None:
        """Run the next flows on a terminal of a known width, whose stream says it is a tty."""
        out = io.StringIO()
        keys = io.StringIO()
        monkeypatch.setattr(out, "isatty", lambda: True)
        monkeypatch.setattr(keys, "isatty", lambda: True)
        environment: Dict[str, str] = {"COLUMNS": str(width), "TERM": "xterm-256color"}
        if plain:
            environment["NO_COLOR"] = "1"
        self.stream = out
        self.console = TerminalConsole(ModeProbe(environment=environment, stdout=out, stdin=keys))

    def impact(self, folder: Optional[str] = None) -> SpecImpact:
        """Return the flow on the project, with a plain console that writes to ``self.stream``."""
        if self.console is None:
            self.probe = TtyProbe(interactive=False)
            self.stream = self.probe.output
            self.console = TerminalConsole(probe=self.probe)
        return SpecImpact(self.roots(), folder=folder, console=self.console)

    def run_impact(
        self,
        spec_ids: Sequence[str],
        output_format: SpecImpactFormat = SpecImpactFormat.TEXT,
        folder: Optional[str] = None,
    ) -> Tuple[ExitCode, str]:
        """Run ``SpecImpact`` and return its exit code with what it printed."""
        flow = self.impact(folder)
        code = flow.impact(spec_ids, output_format)
        return code, self.stream.getvalue()

    def row(self, path: str, line: int, kind: str, ids: str, task: Optional[str] = None) -> str:
        """Return the text line of one citation, as the report prints it on a wide terminal."""
        suffix = f" in {task}" if task is not None else ""
        return f"{path}  line {line}  {kind}  {ids}{suffix}"
