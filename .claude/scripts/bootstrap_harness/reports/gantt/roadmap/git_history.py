from __future__ import annotations

# Standard library imports
import datetime as dt
import re
import subprocess
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Set, Tuple, Union

# First-party imports
from bootstrap_harness.reports.gantt.models.merged_tickets import MergedTickets
from bootstrap_harness.reports.gantt.roadmap.roadmap_paths import RoadmapPaths


class GitHistory:
    """What ``develop`` says of the roadmap: the tickets merged on it, and what they measured.

    Attributes:
        AGENT_TIME (re.Pattern[str]): The ``Time with agents working`` cell of a ``PROGRESS.md``.
        TOKENS (re.Pattern[str]): The ``Tokens consumed`` cell of a ``PROGRESS.md``.
        paths (RoadmapPaths): Where the roadmap is.
        logger (Logger): Logger instance.
    """

    AGENT_TIME: ClassVar[re.Pattern[str]] = re.compile(r"Time with agents working[^|]*\|\s*(?:(\d+)h)?(\d+)m")
    TOKENS: ClassVar[re.Pattern[str]] = re.compile(r"Tokens consumed[^|]*\|\s*\*\*([\d.]+)M\*\*")

    def __init__(self, paths: Optional[RoadmapPaths] = None, logger: Optional[Logger] = None) -> None:
        """Create the reader of the history.

        Args:
            paths (Optional[RoadmapPaths]): Where the roadmap is. Defaults to the environment's repository.
            logger (Optional[Logger]): Logger instance.
        """
        self.logger = logger if logger else getLogger(__name__)
        self.paths = paths if paths else RoadmapPaths()

    ############################
    # Internal Helpers Methods #
    ############################

    def _git(self, *args: str) -> Tuple[int, str]:
        """Run one git command in the repository and return its exit code and stdout.

        Args:
            *args (str): The arguments of git.

        Returns:
            Tuple[int, str]: The exit code and the standard output.
        """
        self.logger.debug("Running one git command in the repository and return its exit code and stdout.")
        result = subprocess.run(["git", *args], cwd=self.paths.root, check=False, capture_output=True, text=True)
        return result.returncode, result.stdout

    ############################
    # Publicly Exposed Methods #
    ############################

    def develop_ref(self, root: Union[str, Path, None] = None) -> str:
        """Return ``origin/develop``, else ``develop``, else ``HEAD`` (a CI checkout of a pull request has neither).

        Args:
            root (Union[str, Path, None]): The repository to ask. Defaults to the one the roadmap is read from.

        Returns:
            str: The first of the three references that exists.

        Notes:
            ``origin/develop`` comes first, as in ``TicketLedger.develop_ref``: a local ``develop`` left behind it
            would hide the tickets merged since (TKT-24).
        """
        folder = root if root is not None else self.paths.root
        for ref in ("origin/develop", "develop"):
            found = subprocess.run(
                ["git", "-C", str(folder), "rev-parse", "--verify", "--quiet", ref], capture_output=True, check=False
            )
            if found.returncode == 0:
                self.logger.debug("Reading %s of %s.", ref, folder)
                return ref
        self.logger.debug("%s has no develop: reading HEAD.", folder)
        return "HEAD"

    def merged(self) -> MergedTickets:
        """Return the tickets merged on develop and the day of the last one.

        Returns:
            MergedTickets: The tickets whose ``EXPLAIN.md`` is committed on develop, and the day of the last one.

        Notes:
            A shallow checkout (CI) may not hold the commit that added the last ``EXPLAIN.md``: the day of ``ref`` is
            used. A repository with no commit yet has no merged ticket, and the schedule starts today.
        """
        ref = self.develop_ref()
        code, listed = self._git("ls-tree", "-r", "--name-only", ref, "docs/tickets")
        files = listed.split() if code == 0 else []
        done = {path.split("/")[2] for path in files if path.endswith("/EXPLAIN.md")}
        last = ""
        if done:
            last = self._git(
                "log", "-1", "--format=%ad", "--date=short", ref, "--", *[f"docs/tickets/{t}/EXPLAIN.md" for t in done]
            )[1]
        if not last.strip():
            last = self._git("log", "-1", "--format=%ad", "--date=short", ref)[1]
        day = dt.date.fromisoformat(last.strip()) if last.strip() else dt.date.today()
        self.logger.debug("%d tickets merged on %s, the last on %s.", len(done), ref, day)
        return MergedTickets(done, day)

    def measured(self, done: Set[str]) -> Tuple[float, float]:
        """Return the mean agent minutes and the mean tokens (millions) of the merged tickets, from PROGRESS.md.

        Args:
            done (Set[str]): The merged tickets.

        Returns:
            Tuple[float, float]: The mean agent minutes and the mean millions of tokens, ``0.0`` when none is known.
        """
        self.logger.debug(
            "Returning the mean agent minutes and the mean tokens (millions) of the merged tickets, from PROGRESS.md."
        )
        minutes: List[float] = []
        tokens: List[float] = []
        for ticket in done:
            progress = self.paths.tickets / ticket / "PROGRESS.md"
            text = progress.read_text(encoding="utf-8") if progress.is_file() else ""
            agent = self.AGENT_TIME.search(text)
            total = self.TOKENS.search(text)
            if agent:
                minutes.append(int(agent.group(1) or 0) * 60 + int(agent.group(2)))
            if total:
                tokens.append(float(total.group(1)))
        return (sum(minutes) / len(minutes) if minutes else 0.0, sum(tokens) / len(tokens) if tokens else 0.0)
