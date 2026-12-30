from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from re import compile as compile_pattern
from typing import ClassVar, Dict, List, Optional, Sequence, Set, Tuple

# First-party imports
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.model.module.ticket.row.row import RoadmapTicketRow
from hscaffold.module.board.board.exception import SEBoardCreationFileInvalid
from hscaffold.module.board.board.file.file import BoardFile
from hscaffold.module.ticket.flow import TicketFlow
from hscaffold.module.ticket.group.exception import SETicketGroupEmpty, SETicketGroupReferenceUnknown
from hscaffold.module.ticket.opening.roadmap.roadmap import Roadmap
from hscaffold.module.ticket.start.rule.done.done import DoneTickets


class TicketGroup(TicketFlow):
    """The tickets a list of references names: tickets, epics and phases, ordered by their prerequisites.

    Attributes:
        TICKET_REFERENCE (ClassVar[str]): The form of a ticket reference.
        EPIC_REFERENCE (ClassVar[str]): The form of an epic reference.
        PHASE_REFERENCE (ClassVar[str]): The form of a phase reference.
        ISSUE_REFERENCE (ClassVar[str]): The form of an issue reference of the project-management tool.
        root (Path): The project root.
        console (TerminalConsole): The console of the flow.
        logger (Logger): The logger of the group.
        roadmap (Roadmap): The reader of the roadmap.
        done (Optional[DoneTickets]): The reader of the done tickets, built from the configuration when ``None``.
        board (BoardFile): The reader of the board file, which links issues to roadmap items.
        left_out (List[str]): The done members the last ``resolve`` left out, in group order.
    """

    TICKET_REFERENCE: ClassVar[str] = r"^T\d+\.\d{2}$"
    EPIC_REFERENCE: ClassVar[str] = r"^E\d+\.\d+$"
    PHASE_REFERENCE: ClassVar[str] = r"^P\d+$"
    ISSUE_REFERENCE: ClassVar[str] = r"^(#[A-Za-z0-9][A-Za-z0-9-]*|[A-Z][A-Z0-9]*-\d+)$"

    def __init__(
        self,
        root: Path,
        console: Optional[TerminalConsole] = None,
        roadmap: Optional[Roadmap] = None,
        done: Optional[DoneTickets] = None,
        board: Optional[BoardFile] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the group resolver.

        Args:
            root (Path): The project root.
            console (Optional[TerminalConsole]): The console to use, a new one when ``None``.
            roadmap (Optional[Roadmap]): The roadmap reader, a new one when ``None``.
            done (Optional[DoneTickets]): The done reader, built at resolve time when ``None``.
            board (Optional[BoardFile]): The board file reader, a new one when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        super().__init__(root, console)
        self.roadmap = roadmap if roadmap else Roadmap(root)
        self.done = done
        self.board = board if board else BoardFile(root)
        self.left_out: List[str] = []
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _kind(self, reference: str) -> str:
        """Tell which kind a reference is.

        Args:
            reference (str): A stripped reference.

        Returns:
            str: ``T``, ``E``, ``P`` or ``I`` (an issue), or an empty text when the reference is malformed.
        """
        for pattern in (self.TICKET_REFERENCE, self.EPIC_REFERENCE, self.PHASE_REFERENCE):
            if compile_pattern(pattern).fullmatch(reference):
                self.logger.debug("A reference is of kind %s.", reference[0])
                return reference[0]
        if compile_pattern(self.ISSUE_REFERENCE).fullmatch(reference):
            self.logger.debug("A reference is an issue reference.")
            return "I"
        self.logger.debug("A reference is malformed.")
        return ""

    def _named(self, reference: str, rows: List[RoadmapTicketRow]) -> List[RoadmapTicketRow]:
        """Give the rows one reference names.

        Args:
            reference (str): A stripped reference.
            rows (List[RoadmapTicketRow]): Every row of the roadmap.

        Returns:
            List[RoadmapTicketRow]: The rows named, empty when the reference is malformed or names none.
        """
        found: List[RoadmapTicketRow] = []
        kind = self._kind(reference)
        if kind == "I":
            reference = self.issue(reference) or ""
            kind = self._kind(reference)
        match kind:
            case "T":
                found = [row for row in rows if row.id == reference]
            case "E":
                found = [row for row in rows if row.epic and row.epic.split(" ")[0] == reference]
            case "P":
                found = [row for row in rows if row.id.startswith(f"T{reference[1:]}.")]
        self.logger.debug("A reference names %d tickets.", len(found))
        return found

    def _key(self, row: RoadmapTicketRow) -> Tuple[int, int]:
        """Give the sort key of a row.

        Args:
            row (RoadmapTicketRow): A row.

        Returns:
            Tuple[int, int]: The phase number and the ticket number, as integers.
        """
        phase, number = row.id[1:].split(".")
        self.logger.debug("Sorting %s as phase %s, number %s.", row.id, phase, number)
        return int(phase), int(number)

    def _sorted(self, rows: List[RoadmapTicketRow]) -> List[RoadmapTicketRow]:
        """Order rows so that each prerequisite inside the group comes first.

        Args:
            rows (List[RoadmapTicketRow]): The rows of the group, each once.

        Returns:
            List[RoadmapTicketRow]: The rows, by phase then number among those that are ready.
        """
        pending: Dict[str, RoadmapTicketRow] = {row.id: row for row in rows}
        done: Set[str] = set()
        ordered: List[RoadmapTicketRow] = []
        while pending:
            ready = [row for row in pending.values() if all(p in done or p not in pending for p in row.prerequisites)]
            if not ready:
                self.logger.warning("The prerequisites of the group hold a cycle.")
                ready = list(pending.values())
            first = min(ready, key=self._key)
            ordered.append(first)
            done.add(first.id)
            del pending[first.id]
        self.logger.debug("Ordered %d tickets.", len(ordered))
        return ordered

    ############################
    # Publicly Exposed Methods #
    ############################

    def issue(self, reference: str) -> Optional[str]:
        """Give the roadmap ID an issue reference stands for.

        Args:
            reference (str): A stripped issue reference, such as ``#12`` or ``DEMO-7``.

        Returns:
            Optional[str]: The roadmap ID of the board record holding the issue, ``None`` when no record holds it or
                the board file is missing or unreadable.
        """
        tool_id = reference.removeprefix("#")
        try:
            register = self.board.read()
        except (SEBoardCreationFileInvalid, OSError) as error:
            self.logger.warning("The board file cannot be read: %s.", type(error).__name__)
            return None
        for record in register.items:
            if record.tool_id == tool_id:
                self.logger.debug("An issue reference names %s.", record.roadmap_id)
                return record.roadmap_id
        self.logger.warning("No record of the board file holds an issue reference.")
        return None

    def is_single(self, refs: Sequence[str]) -> bool:
        """Tell whether the references are one ticket ID.

        Args:
            refs (Sequence[str]): The references.

        Returns:
            bool: ``True`` when there is exactly one and it is a ticket ID.
        """
        return len(refs) == 1 and self._kind(refs[0].strip()) == "T"

    def members(self, refs: Sequence[str]) -> List[RoadmapTicketRow]:
        """Name every ticket the references name, done ones included.

        Args:
            refs (Sequence[str]): The references: ticket IDs, epics such as ``E5.2``, phases such as ``P5`` and
                issues such as ``#12``.

        Returns:
            List[RoadmapTicketRow]: The tickets, each once, prerequisites first, else by phase then number.

        Raises:
            SETicketGroupEmpty: When no reference is given.
            SETicketGroupReferenceUnknown: When a reference is malformed or names no ticket.
        """
        wanted = [ref.strip() for ref in refs if ref.strip()]
        if not wanted:
            self.logger.error("No reference was given.")
            raise SETicketGroupEmpty("No reference was given.", "Give a ticket, an epic or a phase, such as T5.06.")
        rows = self.roadmap.rows()
        chosen: Dict[str, RoadmapTicketRow] = {}
        unknown: List[str] = []
        for reference in wanted:
            named = self._named(reference, rows)
            if not named and reference not in unknown:
                unknown.append(reference)
            for row in named:
                chosen[row.id] = row
        if unknown:
            self.logger.error("%d references name no ticket.", len(unknown))
            raise SETicketGroupReferenceUnknown(
                f"Unknown references: {', '.join(unknown)}.",
                "Write each as a ticket (T5.06), an epic (E5.2), a phase (P5) or an issue (#12) of the board.",
            )
        self.logger.info("The references name %d tickets.", len(chosen))
        return self._sorted(list(chosen.values()))

    async def resolve(self, refs: Sequence[str]) -> List[RoadmapTicketRow]:
        """Name the tickets of the references that are not done.

        Args:
            refs (Sequence[str]): The references, as for ``members``.

        Returns:
            List[RoadmapTicketRow]: The members without the done tickets, which go to ``left_out``.

        Raises:
            SETicketGroupEmpty: When no reference is given.
            SETicketGroupReferenceUnknown: When a reference is malformed or names no ticket.
        """
        rows = self.members(refs)
        reader = self.done if self.done else DoneTickets(self.root, self.harness().git.development_branch)
        finished = await reader.done()
        self.left_out = [row.id for row in rows if row.id in finished]
        self.logger.info("Left out %d done tickets.", len(self.left_out))
        return [row for row in rows if row.id not in finished]
