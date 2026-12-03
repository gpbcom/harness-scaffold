from __future__ import annotations

# Standard library imports
import os
import re
import subprocess
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional

# First-party imports
from bootstrap_harness.reports.progress.models.workflow_meta import WorkflowMeta
from bootstrap_harness.reports.progress.models.worktree import Worktree
from bootstrap_harness.reports.progress.transcripts.transcript_reader import TranscriptReader


class ProgressPaths:
    """Where the progress reports find the checkouts, the tickets' folders and the workflow runs.

    Attributes:
        REPOSITORY (Path): The root of the repository that holds this package.
        reader (TranscriptReader): Reads the journals of the runs.
        repository (Path): The checkout whose worktrees, runs and tickets are read, ``REPOSITORY`` by default.
        logger (Logger): Logger instance.

    Notes:
        - ``CLAUDE_CONFIG_DIR`` names Claude Code's configuration folder when the project runs on its own account,
          and ``~/.claude`` is read only without it (TKT-24).
        - **The runs are read from the main checkout's project folder**, whichever worktree the script runs in, since
          the transcripts of every run are kept there.
    """

    REPOSITORY: ClassVar[Path] = Path(__file__).resolve().parents[5]

    def __init__(
        self,
        reader: Optional[TranscriptReader] = None,
        repository: Optional[Path] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the locator.

        Args:
            reader (Optional[TranscriptReader]): Reads the journals. Defaults to a new one.
            repository (Optional[Path]): A checkout of the repository to read. Defaults to the one of this package:
                ``tickets.py watch`` gives the checkout it runs in.
            logger (Optional[Logger]): Logger instance.
        """
        self.logger = logger if logger else getLogger(__name__)
        self.reader = reader if reader else TranscriptReader(self.logger)
        self.repository = repository if repository else self.REPOSITORY

    ############################
    # Publicly Exposed Methods #
    ############################

    def worktrees(self) -> List[Worktree]:
        """Return every checkout of the repository with its branch, the main checkout first.

        Returns:
            List[Worktree]: The checkouts of ``git worktree list``, or this repository alone when git fails.
        """
        here = self.repository
        try:
            out = subprocess.run(
                ["git", "-C", str(here), "worktree", "list", "--porcelain"], capture_output=True, text=True, check=True
            ).stdout
        except (OSError, subprocess.CalledProcessError):
            self.logger.warning("Cannot list the worktrees of %s.", here)
            return [Worktree(here, "")]
        found: List[Worktree] = []
        for block in out.strip().split("\n\n"):
            fields = dict(line.split(" ", 1) for line in block.splitlines() if " " in line)
            if "worktree" in fields:
                found.append(Worktree(Path(fields["worktree"]), fields.get("branch", "").removeprefix("refs/heads/")))
        return found or [Worktree(here, "")]

    def main_checkout(self) -> Path:
        """Return the main checkout, whose transcripts hold every run even when this runs in a ticket's worktree.

        Returns:
            Path: The first worktree.
        """
        return self.worktrees()[0].path

    def ticket_folder(self, ticket: str) -> Path:
        """Return ``docs/tickets/<ID>/`` in the ticket's own worktree when it has one (TKT-16), else in the main one.

        Args:
            ticket (str): The ticket ID.

        Returns:
            Path: The folder of the ticket's documents.
        """
        self.logger.debug("Returning ``docs/tickets/<ID>/`` in the ticket's own worktree.")
        for worktree in self.worktrees():
            if worktree.branch in (f"feature/{ticket}", f"ticket/{ticket}"):
                return worktree.path / "docs" / "tickets" / ticket
        return self.main_checkout() / "docs" / "tickets" / ticket

    def claude_config_dir(self) -> Path:
        """Return Claude Code's configuration folder.

        Returns:
            Path: ``CLAUDE_CONFIG_DIR`` when set (one per account), else ``~/.claude``.
        """
        self.logger.debug("Returning Claude Code's configuration folder.")
        configured = os.environ.get("CLAUDE_CONFIG_DIR", "").strip()
        return Path(configured).expanduser() if configured else Path.home() / ".claude"

    def project_dir(self) -> Path:
        """Return the folder that holds the transcripts of this project.

        Returns:
            Path: The project folder of the main checkout under the configuration folder.
        """
        return self.claude_config_dir() / "projects" / re.sub(r"[^A-Za-z0-9]", "-", str(self.main_checkout()))

    def find_run(self, run_id: Optional[str]) -> Optional[Path]:
        """Return the folder of a workflow run.

        Args:
            run_id (Optional[str]): The run to find, or ``None`` for the most recently changed one.

        Returns:
            Optional[Path]: The folder of the run, ``None`` when there is none.
        """
        self.logger.debug("Returning the folder of a workflow run.")
        journals = list(self.project_dir().glob("*/subagents/workflows/*/journal.jsonl"))
        if run_id:
            journals = [journal for journal in journals if journal.parent.name == run_id]
        return max(journals, key=lambda journal: journal.stat().st_mtime).parent if journals else None

    def workflow_meta(self, run: Path) -> WorkflowMeta:
        """Return the name and the phases of the workflow a run belongs to.

        Args:
            run (Path): The folder of the run.

        Returns:
            WorkflowMeta: Read from the workflow's script, ``workflow`` and no phases when it is not found.
        """
        self.logger.debug("Returning the name and the phases of the workflow a run belongs to.")
        scripts = list(run.parents[2].glob(f"workflows/scripts/*-{run.name}.js"))
        if not scripts:
            return WorkflowMeta("workflow", [])
        name = scripts[0].name[: -len(f"-{run.name}.js")]
        meta = scripts[0].read_text(encoding="utf-8").split("phases:", 1)
        phases = re.findall(r"title:\s*'([^']+)'", meta[1].split("]", 1)[0]) if len(meta) > 1 else []
        return WorkflowMeta(name, phases)

    def ticket_runs(self, ticket: str) -> List[Path]:
        """Return the workflow runs that worked on a ticket.

        Args:
            ticket (str): The ticket ID.

        Returns:
            List[Path]: The folders of the runs with a step labelled with the ticket.
        """
        self.logger.debug("Returning the workflow runs that worked on a ticket.")
        runs: List[Path] = []
        for journal in self.project_dir().glob("*/subagents/workflows/*/journal.jsonl"):
            rows = self.reader.read_jsonl(journal)
            if any(ticket in str(row.get("label", "")) for row in rows if row.get("type") == "started"):
                runs.append(journal.parent)
        return runs
