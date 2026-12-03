from __future__ import annotations

# Standard library imports
import re
from logging import Logger, getLogger
from pathlib import Path, PurePosixPath
from typing import ClassVar, Dict, List, Optional, Set, Tuple

# First-party imports
from bootstrap_harness.docs.readme_sources import ReadmeSources
from bootstrap_harness.tickets.tree.git.git_trees import GitTrees
from bootstrap_harness.tickets.tree.git.ticket_git import TicketGit
from bootstrap_harness.tickets.tree.models.exceptions import SETicketTreeError
from bootstrap_harness.tickets.tree.state.ticket_homes import TicketHomes
from bootstrap_harness.tickets.tree.state.ticket_states import TicketStates


class ChangesTable:
    """The table of the files a ticket changes, with their line ranges, between the markers of ``EXPLAIN.md`` (TKT-14).

    Attributes:
        HUNK_PATTERN (re.Pattern[str]): The header of one hunk of a unified diff.
        RENAME_PATTERN (re.Pattern[str]): A renamed path as ``--numstat`` writes it with braces.
        CHANGES_START (str): The marker that opens the table.
        CHANGES_END (str): The marker that closes it.
        REPO_FROM_TICKET_FOLDER (str): The way from a ticket's folder up to the repository root.
        STATUS_NAMES (Dict[str, str]): The change each status letter of git names.
        MINUS (str): The minus sign of the removed lines.
        EXPLAIN (str): The document that holds the table.
        PRINT (str): The mode that returns the table.
        CHECK (str): The mode that checks the table of the document.
        WRITE (str): The mode that writes the table into the document.
        GENERATED (str): The lines cell of a generated file, which links no line.
        GENERATED_FOLDERS (Set[str]): The folders whose files the harness writes whole: the graphify graphs.
        GENERATED_NAMES (Set[str]): The files a tool writes whole wherever they are: the lock files.
        MAX_SPANS (int): The most line links one lines cell holds before it counts the rest.
        git (TicketGit): Runs git.
        trees (GitTrees): Writes the trees.
        states (TicketStates): Reads the tickets' states.
        homes (TicketHomes): Finds the tickets' homes.
        logger (Logger): Logger instance.

    Notes:
        - The table leaves out the ticket's own folder, and every file and every line range in it is a link,
          relative to ``docs/tickets/<ID>/``.
        - A file whose lines were only removed links to the line after which they were.
        - **A generated file gets one link to the file and ``🔄 generated``, never its line ranges**: a graph that
          ``readmes.py graph`` redraws whole (TKT-29) or a lock file has no line a reader would open, and listing
          every hunk of ``backend/.graphify/graph.svg`` made one row of T1.11's ``EXPLAIN.md`` 1.1 million
          characters long. What counts as generated is what the harness already names: the graph folder and the
          lock files of ``ReadmeSources``.
        - Any other lines cell holds at most ``MAX_SPANS`` links, then counts the ranges it leaves out.
    """

    HUNK_PATTERN: ClassVar[re.Pattern[str]] = re.compile(r"^@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@")
    RENAME_PATTERN: ClassVar[re.Pattern[str]] = re.compile(r"^(.*)\{(.*) => (.*)\}(.*)$")
    CHANGES_START: ClassVar[str] = "<!-- changes -->"
    CHANGES_END: ClassVar[str] = "<!-- /changes -->"
    REPO_FROM_TICKET_FOLDER: ClassVar[str] = "../../../"
    STATUS_NAMES: ClassVar[Dict[str, str]] = {
        "A": "Added",
        "M": "Modified",
        "D": "Deleted",
        "R": "Renamed",
        "C": "Copied",
        "T": "Type changed",
    }
    MINUS: ClassVar[str] = "\u2212"
    EXPLAIN: ClassVar[str] = "EXPLAIN.md"
    PRINT: ClassVar[str] = "print"
    CHECK: ClassVar[str] = "check"
    WRITE: ClassVar[str] = "write"
    GENERATED: ClassVar[str] = "🔄 generated"
    GENERATED_FOLDERS: ClassVar[Set[str]] = {ReadmeSources.GRAPH_FOLDER}
    GENERATED_NAMES: ClassVar[Set[str]] = ReadmeSources.EXCLUDED_NAMES
    MAX_SPANS: ClassVar[int] = 20

    def __init__(
        self,
        git: Optional[TicketGit] = None,
        trees: Optional[GitTrees] = None,
        states: Optional[TicketStates] = None,
        homes: Optional[TicketHomes] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the table.

        Args:
            git (Optional[TicketGit]): Runs git. Defaults to a new one.
            trees (Optional[GitTrees]): Writes the trees. Defaults to new ones on ``git``.
            states (Optional[TicketStates]): Reads the states. Defaults to new ones on ``git``.
            homes (Optional[TicketHomes]): Finds the homes. Defaults to new ones on ``git``.
            logger (Optional[Logger]): Logger instance.
        """
        self.git = git if git else TicketGit()
        self.trees = trees if trees else GitTrees(self.git)
        self.states = states if states else TicketStates(self.git)
        self.homes = homes if homes else TicketHomes(self.git)
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _line_ranges(self, numbers: List[Tuple[int, int]]) -> List[Tuple[int, int]]:
        """Merge line ranges that touch or overlap.

        Args:
            numbers (List[Tuple[int, int]]): The first and last line of each range.

        Returns:
            List[Tuple[int, int]]: The merged ranges, in order.
        """
        self.logger.debug("Line ranges: %d numbers.", len(numbers))
        merged: List[Tuple[int, int]] = []
        for first, last in sorted(numbers):
            if merged and first <= merged[-1][1] + 1:
                merged[-1] = (merged[-1][0], max(merged[-1][1], last))
            else:
                merged.append((first, last))
        return merged

    def _is_generated(self, path: str) -> bool:
        """Tell whether a tool writes a file whole, so that its line ranges mean nothing to a reader.

        Args:
            path (str): The file, relative to the repository root.

        Returns:
            bool: ``True`` for a file under a graph folder, or a lock file.
        """
        self.logger.debug("Is generated: path %s.", path)
        posix = PurePosixPath(path)
        return posix.name in self.GENERATED_NAMES or not self.GENERATED_FOLDERS.isdisjoint(posix.parts[:-1])

    def _capped(self, spans: List[str]) -> str:
        """Join the line links of one file, at most ``MAX_SPANS`` of them, then the count of the others.

        Args:
            spans (List[str]): The links, in order.

        Returns:
            str: The cell, ``➖`` when there is no link.
        """
        if len(spans) <= self.MAX_SPANS:
            return ", ".join(spans) or "➖"
        left_out = len(spans) - self.MAX_SPANS
        self.logger.debug("A lines cell leaves out %d of its %d ranges.", left_out, len(spans))
        return f"{', '.join(spans[: self.MAX_SPANS])} … and {left_out} more"

    def _statuses_key(self, numstat_path: str, statuses: Dict[str, str]) -> str:
        """Return the new path of a renamed file as ``--numstat`` writes it (``a/{x => y}/b`` or ``x => y``).

        Args:
            numstat_path (str): The path ``--numstat`` printed.
            statuses (Dict[str, str]): The change of each new path, from ``--name-status``.

        Returns:
            str: The new path when it is known, else the path as printed.
        """
        self.logger.debug("Statuses key: %d statuses.", len(statuses))
        braces = self.RENAME_PATTERN.match(numstat_path)
        if braces:
            candidate = f"{braces.group(1)}{braces.group(3)}{braces.group(4)}".replace("//", "/")
        else:
            candidate = numstat_path.split(" => ", 1)[1]
        return candidate if candidate in statuses else numstat_path

    ############################
    # Publicly Exposed Methods #
    ############################

    def table(self, top: Path, ticket: str) -> str:
        """Return the Markdown table of the files the ticket changes, with the line ranges in their new version.

        Args:
            top (Path): The ticket's home.
            ticket (str): The ticket ID.

        Returns:
            str: The table, its total row last.
        """
        tree = self.trees.snapshot(top)
        excluded = f":(exclude){self.states.ticket_folder(ticket)}"
        paths = self.states.ticket_paths(self.states.load_state(top, ticket), ticket)
        head = self.git.head(top)
        statuses: Dict[str, str] = {}
        for line in self.git.command(top, "diff", "--name-status", "-M", head, tree, "--", *paths, excluded)[
            1
        ].splitlines():
            parts = line.split("\t")
            if len(parts) >= 2:
                code = parts[0][:1]
                name = self.STATUS_NAMES.get(code, code)
                statuses[parts[-1]] = f"{name} from `{parts[1]}`" if code in "RC" and len(parts) == 3 else name
        counts: Dict[str, Tuple[str, str]] = {}
        for line in self.git.command(top, "diff", "--numstat", "-M", head, tree, "--", *paths, excluded)[
            1
        ].splitlines():
            parts = line.split("\t")
            if len(parts) == 3:
                path = parts[2]
                if " => " in path:
                    path = self._statuses_key(path, statuses)
                counts[path] = (parts[0], parts[1])
        ranges: Dict[str, List[Tuple[int, int]]] = {}
        removed_only: Dict[str, List[int]] = {}
        current = ""
        unified = self.git.command(top, "diff", "-U0", "-M", "--no-color", head, tree, "--", *paths, excluded)[1]
        for line in unified.splitlines():
            if line.startswith("+++ "):
                current = line[6:] if line.startswith("+++ b/") else ""
                continue
            found = self.HUNK_PATTERN.match(line)
            if found and current:
                start_line = int(found.group(3))
                length = int(found.group(4)) if found.group(4) is not None else 1
                if length:
                    ranges.setdefault(current, []).append((start_line, start_line + length - 1))
                else:
                    removed_only.setdefault(current, []).append(start_line)
        rows = ["| File | Change | Lines in the new version | Added | Removed |", "| --- | --- | --- | --- | --- |"]
        total_added = 0
        total_removed = 0
        for path in sorted(statuses):
            added, removed = counts.get(path, ("-", "-"))
            total_added += int(added) if added.isdigit() else 0
            total_removed += int(removed) if removed.isdigit() else 0
            link = f"{self.REPO_FROM_TICKET_FOLDER}{path}"
            if statuses[path] == self.STATUS_NAMES["D"]:
                file_cell, lines = f"`{path}`", "➖ deleted"
            elif self._is_generated(path):
                file_cell, lines = f"[`{path}`]({link})", self.GENERATED
            elif added == "-":
                file_cell, lines = f"[`{path}`]({link})", "binary"
            else:
                file_cell = f"[`{path}`]({link})"
                spans = [
                    f"[{a}]({link}#L{a})" if a == b else f"[{a}-{b}]({link}#L{a})"
                    for a, b in self._line_ranges(ranges.get(path, []))
                ]
                spans += [
                    f"[removed after {n}]({link}#L{n})" if n else f"[removed at the top]({link}#L1)"
                    for n in removed_only.get(path, [])
                ]
                lines = self._capped(spans)
            rows.append(f"| {file_cell} | {statuses[path]} | {lines} | +{added} | {self.MINUS}{removed} |")
        rows.append(f"| **{len(statuses)} files** | | | **+{total_added}** | **{self.MINUS}{total_removed}** |")
        self.logger.debug("The changes table of %s lists %d files.", ticket, len(statuses))
        return "\n".join(rows)

    def changes(self, top: Path, ticket: str, mode: str) -> Tuple[str, int]:
        """Print, write or check the changes table of ``EXPLAIN.md``.

        Args:
            top (Path): The checkout the command runs in.
            ticket (str): The ticket ID.
            mode (str): ``print``, ``check`` or ``write``.

        Returns:
            Tuple[str, int]: The table printed or the problem found, and 1 when the table is out of date, else 0.

        Raises:
            SETicketTreeError: When ``EXPLAIN.md`` has no markers to check or write between.
        """
        top = self.homes.require_home(top, ticket)
        table = self.table(top, ticket)
        if mode == self.PRINT:
            return table, 0
        path = top / self.states.ticket_folder(ticket) / self.EXPLAIN
        text = path.read_text(encoding="utf-8") if path.is_file() else ""
        if self.CHANGES_START not in text or self.CHANGES_END not in text:
            self.logger.error("%s of %s has no changes markers.", path.name, ticket)
            raise SETicketTreeError(f"{path.name} has no {self.CHANGES_START} ... {self.CHANGES_END} markers.")
        before, rest = text.split(self.CHANGES_START, 1)
        _, after = rest.split(self.CHANGES_END, 1)
        wanted = f"{before}{self.CHANGES_START}\n{table}\n{self.CHANGES_END}{after}"
        if mode == self.CHECK:
            if text != wanted:
                self.logger.info("The changes table of %s is out of date.", ticket)
                folder = self.states.ticket_folder(ticket)
                return f"{folder}EXPLAIN.md: the changes table is out of date. Run changes --write.", 1
            return "", 0
        path.write_text(wanted, encoding="utf-8")
        self.logger.info("Wrote the changes table of %s.", ticket)
        return "", 0

    def regenerate(self, top: Path, ticket: str) -> None:
        """Rewrite the changes table of ``EXPLAIN.md`` when it has its markers, so that no other commit stales it.

        Args:
            top (Path): The ticket's home.
            ticket (str): The ticket ID.

        Notes:
            Another ticket's commit on the shared branch moves ``HEAD``, so the line ranges of a table written before
            it no longer match (L-42).
        """
        self.logger.debug("Regenerate: top %s, ticket %s.", top, ticket)
        explain = top / self.states.ticket_folder(ticket) / self.EXPLAIN
        if explain.is_file() and self.CHANGES_START in explain.read_text(encoding="utf-8"):
            self.changes(top, ticket, self.WRITE)
