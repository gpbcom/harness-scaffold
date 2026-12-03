from __future__ import annotations

# Standard library imports
import re
from datetime import datetime
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Set, Tuple

# First-party imports
from bootstrap_harness.reports.progress.models.coordinator.coordinator_facts import CoordinatorFacts
from bootstrap_harness.reports.progress.progress_paths import ProgressPaths
from bootstrap_harness.reports.progress.transcripts.transcript_reader import TranscriptReader


class CoordinatorWork:
    """The work of the main session and of the agents it started outside the ticket workflows, by branch (TKT-30).

    Attributes:
        HARNESS_BRANCHES (Tuple[str, ...]): The starts of the branch names that hold harness and fix work.
        TICKET_BRANCHES (Tuple[str, ...]): The starts of the branch names that hold the tickets' work.
        TICKET_BRANCH (re.Pattern[str]): A ticket's own branch.
        ACTIVE_GAP_S (int): Two rows at most this far apart count as work in between, a longer gap is a wait.
        KINDS (Tuple[str, ...]): The kinds of work, in the order the page lists them.
        paths (ProgressPaths): Finds the transcripts.
        reader (TranscriptReader): Reads them.
        logger (Logger): Logger instance.

    Notes:
        - It reads the main sessions' transcripts and those of the agents they started (the Agent tool), never the
          workflows' steps, which the timings of each ticket already count.
        - **Each row belongs to the branch it names (``gitBranch``), or to the last one named before it**, and each API
          call is counted once.
    """

    HARNESS_BRANCHES: ClassVar[Tuple[str, ...]] = ("feature/harness-", "harness-", "bugfix/", "hotfix/")
    TICKET_BRANCHES: ClassVar[Tuple[str, ...]] = ("feature/tickets", "ticket/")
    TICKET_BRANCH: ClassVar[re.Pattern[str]] = re.compile(r"^feature/T\d+\.\d{2}$")
    ACTIVE_GAP_S: ClassVar[int] = 300
    KINDS: ClassVar[Tuple[str, ...]] = ("harness", "tickets", "other")

    def __init__(
        self,
        paths: Optional[ProgressPaths] = None,
        reader: Optional[TranscriptReader] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the measure.

        Args:
            paths (Optional[ProgressPaths]): Finds the transcripts. Defaults to a new one.
            reader (Optional[TranscriptReader]): Reads them. Defaults to a new one.
            logger (Optional[Logger]): Logger instance.
        """
        self.logger = logger if logger else getLogger(__name__)
        self.reader = reader if reader else TranscriptReader(self.logger)
        self.paths = paths if paths else ProgressPaths(self.reader, logger=self.logger)

    ############################
    # Internal Helpers Methods #
    ############################

    def _transcripts(self) -> Tuple[List[Path], List[Path]]:
        """Return the transcripts of the main sessions and of the agents they started outside the workflows.

        Returns:
            Tuple[List[Path], List[Path]]: The transcripts of the main sessions, then those of the agents
                outside the workflows.
        """
        self.logger.debug(
            "Returning the transcripts of the main sessions and of the agents they started outside the workflows."
        )
        project = self.paths.project_dir()
        return sorted(project.glob("*.jsonl")), sorted(project.glob("*/subagents/agent-*.jsonl"))

    ############################
    # Publicly Exposed Methods #
    ############################

    def branch_kind(self, branch: str) -> str:
        """Return what work a branch holds.

        Args:
            branch (str): The branch name.

        Returns:
            str: ``harness`` (harness and fix branches), ``tickets`` or ``other``.
        """
        self.logger.debug("Returning what work a branch holds.")
        if branch.startswith(self.HARNESS_BRANCHES):
            return "harness"
        if branch.startswith(self.TICKET_BRANCHES) or self.TICKET_BRANCH.match(branch):
            return "tickets"
        return "other"

    def measure(self, since: float, until: float) -> CoordinatorFacts:
        """Return the active time and the tokens of the coordinator's work between two moments, by kind of branch.

        Args:
            since (float): The start of the window.
            until (float): The end of the window.

        Returns:
            CoordinatorFacts: The time between two rows of the window at most ``ACTIVE_GAP_S`` apart is active time,
                counted for the later row's branch.
        """
        self.logger.debug(
            "Returning the active time and the tokens of the coordinator's work between two moments, by kind of branch."
        )
        sessions, helpers = self._transcripts()
        kinds = self.reader.TOKEN_KINDS
        active_s: Dict[str, float] = {kind: 0.0 for kind in self.KINDS}
        tokens: Dict[str, Dict[str, int]] = {kind: {name: 0 for _, name in kinds} for kind in self.KINDS}
        branch_active_s: Dict[str, float] = {}
        branch_tokens: Dict[str, int] = {}
        counted = {"sessions": 0, "agents": 0}
        for group, paths in (("sessions", sessions), ("agents", helpers)):
            for path in paths:
                branch, previous, touched = "", None, False
                seen: Set[str] = set()
                for row in self.reader.read_jsonl(path):
                    if isinstance(row.get("gitBranch"), str) and row.get("gitBranch"):
                        branch = str(row["gitBranch"])
                    moment = self.reader.stamp_of(row)
                    if moment is None or not since <= moment <= until:
                        continue
                    touched = True
                    kind = self.branch_kind(branch)
                    name = branch or "(none)"
                    branch_active_s.setdefault(name, 0.0)
                    branch_tokens.setdefault(name, 0)
                    if previous is not None and 0 < moment - previous <= self.ACTIVE_GAP_S:
                        active_s[kind] += moment - previous
                        branch_active_s[name] += moment - previous
                    previous = moment
                    call = self.reader.new_call(row, seen)
                    if call is not None:
                        for key, short_name in kinds:
                            tokens[kind][short_name] += call[0][key]
                        branch_tokens[name] += sum(call[0].values())
                counted[group] += 1 if touched else 0
        return CoordinatorFacts(
            since, until, counted["sessions"], counted["agents"], active_s, tokens, branch_active_s, branch_tokens
        )

    def phase_start(self, top: Path, number: int) -> Optional[float]:
        """Return the moment the first ticket of a phase started, read from the timings of its ``PROGRESS.md``.

        Args:
            top (Path): The root of the repository.
            number (int): The number of the phase.

        Returns:
            Optional[float]: The earliest ``Ticket started`` moment, ``None`` when no ticket has timings.
        """
        self.logger.debug(
            "Returning the moment the first ticket of a phase started, read from the timings of its ``PROGRESS.md``."
        )
        found: List[float] = []
        for path in (top / "docs" / "tickets").glob(f"T{number}.*/PROGRESS.md"):
            pattern = r"Ticket started \| (\d{4}-\d\d-\d\d \d\d:\d\d:\d\d)"
            started = re.search(pattern, path.read_text(encoding="utf-8"))
            if started:
                found.append(datetime.strptime(started.group(1), "%Y-%m-%d %H:%M:%S").timestamp())
        return min(found) if found else None
