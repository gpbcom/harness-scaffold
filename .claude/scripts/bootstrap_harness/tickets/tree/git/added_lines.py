from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Set, Tuple

# First-party imports
from bootstrap_harness.tickets.tree.git.ticket_git import TicketGit
from bootstrap_harness.tickets.tree.models.exceptions import SETicketTreeError


class AddedLines:
    """The lines ``develop`` added to a file that a copy merged by hand must keep (TKT-16, TKT-25, L-145).

    Attributes:
        SHOWN_MAX (int): How many lost lines a refusal quotes.
        HUNK_START (str): How ``git diff`` starts the header of a hunk.
        git (TicketGit): Runs git.
        logger (Logger): Logger instance.

    Notes:
        - The lines ``develop`` added are read hunk by hunk from ``git diff -U0 <base> <new> -- <file>``, the base being
          the commit the ticket's work started from. Blank lines are left out.
        - **An added line is lost when the copy lacks it and still holds every line its hunk removed**: the copy then
          reads as the base there, as a copy written before ``develop`` moved does. A line ``develop`` only inserted
          removes nothing, so it is lost whenever the copy lacks it. A line ``develop`` changed that the copy changed
          too, such as a sentence both sides reworded and the person combined, is the person's merge and is kept.
        - Lines are compared with their surrounding blanks stripped.
        - T3.10's refresh of #421 took copies of three READMEs written before ``develop`` gained other tickets' lines
          in them, and pushed a commit that deleted T8.04's ``qa doctor`` section, T8.03's ``templates/qa/`` rows and
          T3.33's wording catalogue, with no warning (L-145).
    """

    SHOWN_MAX: ClassVar[int] = 3
    HUNK_START: ClassVar[str] = "@@"

    def __init__(self, git: Optional[TicketGit] = None, logger: Optional[Logger] = None) -> None:
        """Create the reader of the lines ``develop`` added.

        Args:
            git (Optional[TicketGit]): Runs git. Defaults to a new one.
            logger (Optional[Logger]): Logger instance.
        """
        self.git = git if git else TicketGit()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _hunks(self, cwd: Path, base: str, new: str, name: str) -> List[Tuple[List[str], List[str]]]:
        """Return each hunk of a file's change between two commits, as its removed and its added lines.

        Args:
            cwd (Path): A checkout of the repository.
            base (str): The older commit.
            new (str): The newer commit.
            name (str): The file, relative to the repository.

        Returns:
            List[Tuple[List[str], List[str]]]: Each hunk's removed and added lines, stripped, blank ones left out.
        """
        diff = self.git.command(
            cwd, "diff", "--no-color", "--no-ext-diff", "--no-renames", "-U0", base, new, "--", name
        )
        hunks: List[Tuple[List[str], List[str]]] = []
        for line in diff[1].splitlines():
            if line.startswith(self.HUNK_START):
                hunks.append(([], []))
            elif hunks and line[:1] in ("-", "+") and line[1:].strip():
                hunks[-1][0 if line[0] == "-" else 1].append(line[1:].strip())
        self.logger.debug("%s changed in %d hunks between %s and %s.", name, len(hunks), base[:12], new[:12])
        return hunks

    ############################
    # Publicly Exposed Methods #
    ############################

    def lost(self, cwd: Path, base: str, new: str, name: str, content: bytes) -> List[str]:
        """Return the lines the newer commit added to a file that a copy of it drops.

        Args:
            cwd (Path): A checkout of the repository.
            base (str): The commit the copy's work started from.
            new (str): The commit whose added lines the copy must keep, ``origin/develop`` or a rebuild on it.
            name (str): The file, relative to the repository.
            content (bytes): The copy's content.

        Returns:
            List[str]: The lost lines, stripped, in the order of the file, or an empty list when the copy keeps them.
        """
        held: Set[str] = {line.strip() for line in content.decode("utf-8", errors="replace").splitlines()}
        lost: List[str] = []
        for removed, added in self._hunks(cwd, base, new, name):
            if all(line in held for line in removed):
                lost.extend(line for line in added if line not in held)
        self.logger.debug("The copy of %s drops %d lines added since %s.", name, len(lost), base[:12])
        return lost

    def refuse_lost(self, cwd: Path, base: str, new: str, name: str, content: bytes, option: str) -> None:
        """Refuse a copy merged by hand that drops lines the newer commit added to its file.

        Args:
            cwd (Path): The checkout that holds the copy, named in the refusal.
            base (str): The commit the copy's work started from.
            new (str): The commit whose added lines the copy must keep.
            name (str): The file, relative to the repository.
            content (bytes): The copy's content.
            option (str): The option that named the file, ``merged`` or ``resolved``.

        Raises:
            SETicketTreeError: When the copy drops a line the newer commit added. Nothing is changed.
        """
        lost = self.lost(cwd, base, new, name, content)
        if not lost:
            self.logger.debug("The copy of %s keeps every line develop added.", name)
            return
        shown = ", ".join(repr(line) for line in lost[: self.SHOWN_MAX])
        self.logger.error("Refused the copy of %s: it drops %d lines develop added.", name, len(lost))
        raise SETicketTreeError(
            f"{name} is named --{option} but its copy in {cwd} drops {len(lost)} lines develop added since its base. "  # noqa: E501
            f"The first ones are {shown}. "
            f"Merge them into it, as it must read on top of develop, then run again. "
            f"Nothing was changed."
        )
