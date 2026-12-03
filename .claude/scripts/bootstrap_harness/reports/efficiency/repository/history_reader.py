from __future__ import annotations

# Standard library imports
import re
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Pattern

# First-party imports
from bootstrap_harness.models.json_types import JsonTypes
from bootstrap_harness.reports.efficiency.parsing.progress_text import ProgressText
from bootstrap_harness.tickets.tree.finish.ticket_publisher import TicketPublisher
from bootstrap_harness.tickets.tree.git.ticket_git import TicketGit


class HistoryReader:
    """The first-parent history of a ref: the merges, what each brought, and the size of the context files.

    Attributes:
        git (TicketGit): Runs git.
        progress (ProgressText): Reads the dates.
        logger (Logger): Logger instance.
    """

    TICKET_IN_TEXT: ClassVar[Pattern[str]] = re.compile(r"T\d+\.\d{2}")
    PR_NUMBER: ClassVar[Pattern[str]] = re.compile(r"\(#(\d+)\)\s*$|^Merge pull request #(\d+)")

    def __init__(
        self, git: Optional[TicketGit] = None, progress: Optional[ProgressText] = None, logger: Optional[Logger] = None
    ) -> None:
        """Create the reader.

        Args:
            git (Optional[TicketGit]): Runs git. Defaults to a new one.
            progress (Optional[ProgressText]): Reads the dates. Defaults to a new one.
            logger (Optional[Logger]): Logger instance.
        """
        self.logger = logger if logger else getLogger(__name__)
        self.git = git if git else TicketGit()
        self.progress = progress if progress else ProgressText()

    ############################
    # Publicly Exposed Methods #
    ############################

    def merges(self, root: Path, ref: str) -> List[JsonTypes.Object]:
        """Return the first-parent merges of ``ref``, oldest first, with their pull request, size and own commits.

        Args:
            root (Path): The root.
            ref (str): The ref.

        Returns:
            List[JsonTypes.Object]: First-parent merges of ``ref``, oldest first, with their pull request, size and own commits.
        """  # noqa: E501
        self.logger.debug(
            "Returning the first-parent merges of ``ref``, oldest first, with their pull request, size and own commits."
        )
        code, out = self.git.command(
            root,
            "log",
            "--first-parent",
            "--merges",
            "-m",
            "--shortstat",
            "--format=@@%H%x09%cI%x09%s",
            ref,
            check=False,
        )
        if code != 0:
            return []
        found: List[JsonTypes.Object] = []
        for chunk in out.split("@@")[1:]:
            head, _, stat = chunk.partition("\n")
            sha, date, subject = [*head.split("\t", 2), "", ""][:3]
            files = re.search(r"(\d+) files? changed", stat)
            added = re.search(r"(\d+) insertions?", stat)
            removed = re.search(r"(\d+) deletions?", stat)
            number = self.PR_NUMBER.search(subject)
            found.append(
                {
                    "sha": sha[:9],
                    "date": date,
                    "subject": subject,
                    "pr": int(number.group(1) or number.group(2)) if number else None,
                    "files": int(files.group(1)) if files else 0,
                    "lines": (int(added.group(1)) if added else 0) + (int(removed.group(1)) if removed else 0),
                    "commits": [],
                }
            )
        for merge in found:
            code, listed = self.git.command(
                root,
                "log",
                "--no-merges",
                "--format=%h%x09%aI%x09%s",
                f"{merge['sha']}^1..{merge['sha']}^2",
                check=False,
            )
            merge["commits"] = (
                [
                    dict(zip(("sha", "date", "subject"), line.split("\t", 2), strict=False))
                    for line in listed.splitlines()
                    if "\t" in line
                ]
                if code == 0
                else []
            )
        found.reverse()
        return found

    def merge_kind(self, merge: JsonTypes.Object) -> str:
        """Return what a merge brought: ``ticket``, ``harness``, ``ci``, ``fix`` or ``other``, from its subject.

        Args:
            merge (JsonTypes.Object): The merge.

        Returns:
            str: What a merge brought: ``ticket``, ``harness``, ``ci``, ``fix`` or ``other``, from its subject.
        """
        self.logger.debug(
            "Returning what a merge brought: ``ticket``, ``harness``, ``ci``, ``fix`` or ``other``, from its subject."
        )
        subject = str(merge["subject"])
        if subject.startswith("Harness:") or "feature/harness-" in subject:
            return "harness"
        if subject.startswith("CI"):
            return "ci"
        if subject.startswith("Fix:") or "bugfix/" in subject or "hotfix/" in subject:
            return "fix"
        if self.TICKET_IN_TEXT.match(subject.removeprefix("Tickets ")) or "feature/tickets" in subject:
            return "ticket"
        return "other"

    def merged_tickets_of(self, merge: JsonTypes.Object) -> List[str]:
        """Return the tickets a merge brought: its ticket commits, or the IDs its subject names.

        Args:
            merge (JsonTypes.Object): The merge.

        Returns:
            List[str]: Tickets a merge brought: its ticket commits, or the IDs its subject names.
        """
        self.logger.debug("Returning the tickets a merge brought: its ticket commits, or the IDs its subject names.")
        found = [
            m.group(1)
            for m in (TicketPublisher.TICKET_SUBJECT.match(str(c["subject"])) for c in merge["commits"])  # type: ignore
            if m  # type: ignore
        ]  # type: ignore
        if self.merge_kind(merge) == "ticket":
            found += self.TICKET_IN_TEXT.findall(str(merge["subject"]).split(":", 1)[0])
        return sorted(set(found))

    def context_bytes(self, root: Path, ref: str) -> Dict[str, int]:
        """Return the size, on ``ref``, of the instruction files loaded into every session.

        Notes:
            The files are CLAUDE.md, its AGENT.md and the rules of ``.claude/rules/``. They are read on ``ref``
            rather than in the checkout, so that a change in progress does not count.

        Args:
            root (Path): The root.
            ref (str): The ref.

        Returns:
            Dict[str, int]: Size, on ``ref``, of the instruction files loaded into every session.
        """
        self.logger.debug("Returning the size, on ``ref``, of the instruction files loaded into every session.")
        listed = self.git.command(root, "ls-tree", "--name-only", f"{ref}:.claude/rules", check=False)
        rules = (
            sorted(f".claude/rules/{name}" for name in listed[1].splitlines() if name.endswith(".md"))
            if listed[0] == 0
            else []
        )
        found: Dict[str, int] = {}
        for name in ["CLAUDE.md", "AGENT.md", *rules]:
            code, size = self.git.command(root, "cat-file", "-s", f"{ref}:{name}", check=False)
            if code == 0 and size.isdigit():
                found[name] = int(size)
        return found
