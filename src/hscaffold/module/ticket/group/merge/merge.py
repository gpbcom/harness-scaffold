from __future__ import annotations

# Standard library imports
from difflib import SequenceMatcher
from logging import Logger, getLogger
from typing import Dict, List, Optional

# First-party imports
from hscaffold.model.extension.pack.merge.enums import MergeKind
from hscaffold.model.extension.pack.merge.file.file import MergeableFile
from hscaffold.module.ticket.group.exception import SETicketGroupMergeConflict


class MergeableMerge:
    """How a mergeable file merges the development branch's text and a ticket's.

    Attributes:
        logger (Logger): The logger of the merge.

    Notes:
        - A generated file takes the development text, and the caller runs its command afterwards.
        - A list keeps the lines both sides added, those of the development branch first.
    """

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the merge.

        Args:
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _insertions(self, file: MergeableFile, base: List[str], side: List[str], who: str) -> Dict[int, List[str]]:
        """Return the blocks one side inserted, by the base line they precede.

        Args:
            file (MergeableFile): The file, named in a conflict.
            base (List[str]): The lines of the base.
            side (List[str]): The lines of the side.
            who (str): The side's name, for the message.

        Returns:
            Dict[int, List[str]]: The inserted lines by base index.

        Raises:
            SETicketGroupMergeConflict: If the side removed or changed a base line.
        """
        inserted: Dict[int, List[str]] = {}
        for tag, i1, _, j1, j2 in SequenceMatcher(None, base, side, autojunk=False).get_opcodes():
            match tag:
                case "equal":
                    continue
                case "insert":
                    inserted.setdefault(i1, []).extend(side[j1:j2])
                case _:
                    self.logger.error("The %s changed or removed a line of %s.", who, file.pattern)
                    raise SETicketGroupMergeConflict(
                        f"The {who} changed or removed a line of {file.pattern}.",
                        f"Merge {file.pattern} by hand.",
                    )
        return inserted

    ############################
    # Publicly Exposed Methods #
    ############################

    def merge(self, file: MergeableFile, base: str, development: str, ticket: str) -> str:
        """Merge the ticket's text of a file into the development branch's.

        Args:
            file (MergeableFile): The mergeable file.
            base (str): The text both sides started from.
            development (str): The text of the development branch.
            ticket (str): The text of the ticket.

        Returns:
            str: The merged text.

        Raises:
            SETicketGroupMergeConflict: If a list's base line was changed or removed.
        """
        match file.kind:
            case MergeKind.GENERATED:
                self.logger.debug("Took the development text of %s.", file.pattern)
                return development
            case MergeKind.LIST:
                base_lines = base.splitlines(keepends=True)
                dev_lines = development.splitlines(keepends=True)
                ticket_lines = ticket.splitlines(keepends=True)
                dev_added = self._insertions(file, base_lines, dev_lines, "development branch")
                added = self._insertions(file, base_lines, ticket_lines, "ticket")
                merged: List[str] = []
                for index in range(len(base_lines) + 1):
                    block = dev_added.get(index, [])
                    merged.extend(block)
                    merged.extend(line for line in added.get(index, []) if line not in block)
                    if index < len(base_lines):
                        merged.append(base_lines[index])
                self.logger.debug("Merged the lines of %s.", file.pattern)
                return "".join(merged)
        return development
