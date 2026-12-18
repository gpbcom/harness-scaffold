from __future__ import annotations

# Standard library imports
import shutil
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Sequence, Tuple

# First-party imports
from bootstrap_harness.checks.models.check_base import CheckBase
from bootstrap_harness.checks.models.conflict_hunk import ConflictHunk
from bootstrap_harness.layout.mergeable_files import MergeableFiles


class MergeConflicts:
    """The 3-way merge of each file a ticket and ``origin/develop`` both changed, that does not merge (TKT-6, TKT-19).

    Attributes:
        FOLDER (str): The folder of ``tests-evidences/`` that holds the merges, beside ``onto-develop.txt``.
        SUFFIX (str): The end of the name of a merge's evidence file.
        LABELS (Tuple[str, str, str]): The names the conflict markers give the ticket's version, the merge base and
            ``origin/develop``'s version.
        OURS (str): The start of the line that opens a conflict.
        BASE (str): The start of the line that opens the base version in a conflict.
        THEIRS (str): The line that opens ``origin/develop``'s version in a conflict.
        END (str): The start of the line that closes a conflict.
        INDENT (str): The start of each quoted line.
        HUNKS_MAX (int): The most conflicting hunks a detail quotes.
        SIDE_LINES_MAX (int): The most lines a detail quotes of one side of a hunk.
        SIDE_CHARS_MAX (int): The most characters a detail quotes of one side of a hunk.
        mergeable (MergeableFiles): Reads the versions of a file and merges them.
        logger (Logger): Logger instance.

    Notes:
        - On T6.05 (2026-12-18) the detail only said to merge develop's version of a README into the change: its
          doc-writer wrote the file again and kept its own wording in the one paragraph develop had also changed, and
          three check rounds failed on the same file. The rest of develop's changes merged cleanly.
        - **The owner gets the merge, not an order to make it**: the merged text with its conflict markers is written
          as evidence, and the detail quotes each conflicting hunk, the ticket's side and develop's, and says how the
          file merges.
        - The ticket's version is the file in the checkout, as the checks merge it, and the base is the merge base of
          the shared branch and ``origin/develop``.
    """

    FOLDER: ClassVar[str] = "onto-develop"
    SUFFIX: ClassVar[str] = ".merge"
    LABELS: ClassVar[Tuple[str, str, str]] = ("ticket", "merge base", "origin/develop")
    OURS: ClassVar[str] = "<<<<<<< "
    BASE: ClassVar[str] = "||||||| "
    THEIRS: ClassVar[str] = "======="
    END: ClassVar[str] = ">>>>>>> "
    INDENT: ClassVar[str] = "    "
    HUNKS_MAX: ClassVar[int] = 3
    SIDE_LINES_MAX: ClassVar[int] = 15
    SIDE_CHARS_MAX: ClassVar[int] = 1200

    def __init__(self, mergeable: Optional[MergeableFiles] = None, logger: Optional[Logger] = None) -> None:
        """Create the merges of the conflicting files.

        Args:
            mergeable (Optional[MergeableFiles]): Reads and merges the versions of a file. Defaults to a new one.
            logger (Optional[Logger]): Logger instance.
        """
        self.mergeable = mergeable if mergeable else MergeableFiles()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _hunks(self, merged: str) -> List[ConflictHunk]:
        """Return the conflicting hunks of a merge written with the base version of its conflicts.

        Args:
            merged (str): The merge, as ``git merge-file -p --diff3`` writes it.

        Returns:
            List[ConflictHunk]: Each conflict, in the order of the file.
        """
        found: List[ConflictHunk] = []
        sides: List[List[str]] = []
        start = 0
        for number, line in enumerate(merged.splitlines(), start=1):
            if not sides and line.startswith(self.OURS):
                sides, start = [[]], number
            elif len(sides) == 1 and line.startswith(self.BASE):
                sides.append([])
            elif sides and len(sides) < 3 and line == self.THEIRS:
                sides += [[] for _ in range(3 - len(sides))]
            elif len(sides) == 3 and line.startswith(self.END):
                found.append(ConflictHunk(start, tuple(sides[0]), tuple(sides[1]), tuple(sides[2])))
                sides = []
            elif sides:
                sides[-1].append(line)
        self.logger.debug("The merge holds %d conflicting hunks.", len(found))
        return found

    def _quoted(self, lines: Sequence[str]) -> str:
        """Return one side of a hunk, indented and cut to ``SIDE_LINES_MAX`` lines and ``SIDE_CHARS_MAX`` characters.

        Args:
            lines (Sequence[str]): The lines of the side.

        Returns:
            str: The quote, which says how many lines it leaves to the merge file.
        """
        if not lines:
            return f"{self.INDENT}(no line)"
        shown = [f"{self.INDENT}{line}" for line in lines[: self.SIDE_LINES_MAX]]
        text = "\n".join(shown)
        if len(text) > self.SIDE_CHARS_MAX:
            text = text[: self.SIDE_CHARS_MAX] + " [cut]"
        left = len(lines) - len(shown)
        if left:
            text += f"\n{self.INDENT}[and {left} more lines in the merge file]"
        self.logger.debug("Quoted %d of the %d lines of a side.", len(shown), len(lines))
        return text

    ############################
    # Publicly Exposed Methods #
    ############################

    def evidence_file(self, evidence: Path, name: str) -> Path:
        """Return the evidence file of a file's merge.

        Args:
            evidence (Path): The ticket's ``tests-evidences/`` folder.
            name (str): The file, relative to the repository.

        Returns:
            Path: ``<evidence>/onto-develop/<name, its slashes turned into dashes>.merge``.
        """
        return evidence / self.FOLDER / (name.replace("/", "-") + self.SUFFIX)

    def clear(self, evidence: Path) -> None:
        """Remove the merges an earlier run of the checks wrote.

        Args:
            evidence (Path): The ticket's ``tests-evidences/`` folder.
        """
        folder = evidence / self.FOLDER
        if folder.is_dir():
            shutil.rmtree(folder, ignore_errors=True)
            self.logger.info("Removed the merges of an earlier run from %s.", folder)

    def detail(self, repository: Path, onto: CheckBase, name: str, evidence: Path) -> str:
        """Write the 3-way merge of a file that does not merge onto ``origin/develop``, and return its failure's detail.

        Args:
            repository (Path): The checkout that holds the ticket's version of the file.
            onto (CheckBase): The commits the ticket's changes were merged onto.
            name (str): The file, relative to the repository.
            evidence (Path): The ticket's ``tests-evidences/`` folder.

        Returns:
            str: What failed, where the merge is, how the file merges, and each conflicting hunk quoted, both sides.

        Notes:
            - A file one side deleted, or that git cannot merge (a binary one), has no merge: its detail says to start
              again from develop's version.
            - The detail is cut here, each side of at most ``HUNKS_MAX`` hunks to ``SIDE_LINES_MAX`` lines and
              ``SIDE_CHARS_MAX`` characters, so that it reaches the owner whole.
        """
        head = (
            f"{name}: origin/develop {onto.develop[:12]} changed this file too, and the ticket's change does not merge with it. "  # noqa: E501
            "CI builds the merge with develop and would refuse it."
        )
        ticket_path = repository / name
        ticket = ticket_path.read_bytes() if ticket_path.is_file() else None
        base = self.mergeable.version(repository, onto.merge_base, name)
        develop = self.mergeable.version(repository, onto.develop, name)
        if ticket is None or develop is None:
            side = "The ticket deleted the file, which" if ticket is None else "origin/develop deleted the file, which"
            self.logger.warning("%s: one side deleted the file, there is no merge to write.", name)
            return (
                f"{head}\n{side} the other side changed. "  # noqa: E501
                f"Start again from develop's version of the file (git show origin/develop:{name}, or no file when develop deleted it). "  # noqa: E501
                "Put the ticket's change on top of it, then verify again."
            )
        found = self.mergeable.three_way(base or b"", ticket, develop, self.LABELS)
        if found is None:
            self.logger.warning("git cannot merge %s: there is no merge to write.", name)
            return (
                f"{head}\ngit cannot merge the file, such as a binary one. "  # noqa: E501
                f"Merge develop's version of the file (git show origin/develop:{name}) into the change. "
                "Then verify again."
            )
        path = self.evidence_file(evidence, name)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(found[1])
        shown = path.relative_to(repository) if repository in path.parents else path
        self.logger.info("Wrote the merge of %s with %d conflicts to %s.", name, found[0], shown)
        hunks = self._hunks(found[1].decode("utf-8", errors="replace"))
        if not hunks:
            return (
                f"{head}\ngit merge-file merges the file without a conflict, and its merge is in {shown}. "  # noqa: E501
                "Take that merge as the file, then verify again."
            )
        count = f"{len(hunks)} conflicting hunk" + ("" if len(hunks) == 1 else "s")
        lines = [
            head,
            f"The 3-way merge of the file (the merge base {onto.merge_base[:12]}, the ticket's version and origin/develop's), "  # noqa: E501
            f"with its conflict markers, is in {shown}: {count}.",
            "The file merges once each conflicting hunk equals develop's text or the base text.",
            "So keep develop's wording in those hunks and add the ticket's lines outside them, never on a line right "
            "next to one, which git counts as the same conflict, then verify again.",
        ]
        for index, hunk in enumerate(hunks[: self.HUNKS_MAX], start=1):
            lines += [
                f"Hunk {index}, at line {hunk.line} of the merge, the ticket's side:",
                self._quoted(hunk.ticket),
                f"Hunk {index}, develop's side:",
                self._quoted(hunk.develop),
            ]
        if len(hunks) > self.HUNKS_MAX:
            lines.append(f"{len(hunks) - self.HUNKS_MAX} more conflicting hunks are in the merge file.")
        return "\n".join(lines)
