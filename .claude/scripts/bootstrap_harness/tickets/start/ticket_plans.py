from __future__ import annotations

# Standard library imports
import json
from fnmatch import fnmatch
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Set, Tuple

# First-party imports
from bootstrap_harness.layout.backend_layout import BackendLayout
from bootstrap_harness.layout.derived_files import DerivedFiles
from bootstrap_harness.plans.rendering.plan_reader import PlanReader
from bootstrap_harness.reports.gantt.roadmap.roadmap_pages import RoadmapPages
from bootstrap_harness.tickets.start.ticket_ledger import TicketLedger
from bootstrap_harness.tickets.tree.finish.lock_rebuilder import LockRebuilder
from bootstrap_harness.tickets.tree.state.ticket_homes import TicketHomes


class TicketPlans:
    """What a ticket's documents say: its title, the state of its plan and the files its plan and its tasks change.

    Attributes:
        PLAN_LINE (str): The start of a plan's status line.
        PUSH_LINE (str): The start of a plan's push line.
        PLAN_APPROVED (str): The line of an approved plan.
        PUSH_AWAITING (str): The start of the line of a push that awaits the person's code review (TKT-18).
        LOCKED_PACKAGES (Dict[str, Tuple[str, ...]]): The package folders of the layout (D438) whose manifest each lock
            file is computed from: a plan that creates one of them changes that lock too. A service folder, of either
            layout (D576), holds ``uv.lock`` as well.
        SERVICE_LOCK (str): The lock file a service folder's manifest is computed into.
        ledger (TicketLedger): Finds each ticket's home.
        pages (RoadmapPages): Reads the titles of the roadmap.
        notes (List[str]): The notes for the person, in the order they arise: the command prints them on stderr.
        titles (Dict[str, str]): The titles of the roadmap, read once.
        derived (DerivedFiles): The files that belong to no ticket, left out of every plan and every holding.
        logger (Logger): Logger instance.

    Notes:
        **A derived file is held by no ticket** (TKT-16, TKT-29, D576): ``backend/models/importers.yaml`` is written
        again by ``integrate`` and ``finish``, and a README graph only when a phase ends, so a plan that names them
        locks nothing.
    """

    PLAN_LINE: ClassVar[str] = "**Plan:**"
    PUSH_LINE: ClassVar[str] = "**Push:**"
    PLAN_APPROVED: ClassVar[str] = "**Plan:** 🟢 Approved"
    PUSH_AWAITING: ClassVar[str] = "**Push:** 🟡"
    LOCKED_PACKAGES: ClassVar[Dict[str, Tuple[str, ...]]] = {
        "uv.lock": ("backend/models", "backend/shared/*", "plugins/*", "sdk"),
        "pnpm-lock.yaml": ("frontend/*", "frontend/portals/*", "frontend/packages/*"),
    }
    SERVICE_LOCK: ClassVar[str] = "uv.lock"

    def __init__(
        self,
        ledger: Optional[TicketLedger] = None,
        notes: Optional[List[str]] = None,
        pages: Optional[RoadmapPages] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the reading of the plans.

        Args:
            ledger (Optional[TicketLedger]): Finds each ticket's home. Defaults to a new one.
            notes (Optional[List[str]]): The notes for the person, shared with the command. Defaults to a new list.
            pages (Optional[RoadmapPages]): Reads the roadmap. Defaults to new ones.
            logger (Optional[Logger]): Logger instance.
        """
        self.ledger = ledger if ledger else TicketLedger()
        self.notes = notes if notes is not None else []
        self.pages = pages if pages else RoadmapPages()
        self.titles: Dict[str, str] = {}
        self.derived = DerivedFiles()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def title_of(self, main: Path, ticket: str) -> str:
        """Return the title of the ticket's TICKET.md, or of its row on the roadmap before it is planned.

        Args:
            main (Path): The main checkout.
            ticket (str): The ticket ID.

        Returns:
            str: The title, empty when neither knows it.

        Notes:
            A roadmap that cannot be read is a note for the person, never a failure: the titles are left empty.
        """
        path = self.ledger.folder_of(main, ticket) / "TICKET.md"
        if path.is_file():
            for line in path.read_text(encoding="utf-8").splitlines():
                if line.startswith("# "):
                    return line[2:].split(":", 1)[-1].strip()
        if not self.titles:
            try:
                self.titles.update({ident: row["title"] for ident, row in self.pages.roadmap_rows().items()})
            except (OSError, ValueError) as error:
                self.logger.info("The titles of the roadmap cannot be read (%s).", type(error).__name__)
                self.notes.append(f"note: roadmap titles unavailable ({type(error).__name__})")
        return self.titles.get(ticket, "")

    def with_lock_files(self, names: Set[str]) -> Set[str]:
        """Return ``names`` with the lock files they change without naming them (TKT-16, LV-P0-02).

        Args:
            names (Set[str]): Files and folders a ticket changes.

        Returns:
            Set[str]: The same, with the lock files they imply.

        Notes:
            A ticket that changes a ``pyproject.toml`` changes ``uv.lock``, and one that changes a ``package.json``
            changes ``pnpm-lock.yaml``, whether or not its plan says so; so does a plan that creates a whole package
            folder. Two such tickets running at once leave the shared checkout's lock holding both their packages,
            which neither can commit (T0.09, T0.10 and T0.12 stopped on it in P0): the file lock keeps them apart.
        """
        self.logger.debug("With lock files: %d names.", len(names))
        implied: Set[str] = set()
        layout = BackendLayout(Path())
        for name in names:
            bare = name.rstrip("/")
            for lock, sources, _ in LockRebuilder.LOCK_FILES:
                folders = self.LOCKED_PACKAGES.get(lock, ())
                if (
                    Path(bare).name in sources
                    or any(bare.count("/") == folder.count("/") and fnmatch(bare, folder) for folder in folders)
                    or (lock == self.SERVICE_LOCK and layout.is_service_folder(bare))
                ):
                    implied.add(lock)
        return names | implied

    def plan_files(self, main: Path, ticket: str) -> Set[str]:
        """Return the files the tasks of a ticket's plan change: the ``files`` of the json block of its ``PLAN.md``.

        Args:
            main (Path): The main checkout.
            ticket (str): The ticket ID.

        Returns:
            Set[str]: The files, with the lock files they imply, the ticket's own folder and the derived files left
            out.

        Notes:
            The plan is read from the ticket's home, or from ``feature/tickets`` once the ticket is committed there; a
            ticket with no plan, or a plan that does not parse, changes no file known yet.
        """
        folder = self.ledger.states.ticket_folder(ticket)
        plan = self.ledger.folder_of(main, ticket) / "PLAN.md"
        if plan.is_file():
            text = plan.read_text(encoding="utf-8")
        else:
            shared = f"{TicketHomes.SHARED_BRANCH}:{folder}PLAN.md"
            code, text = self.ledger.git.command(main, "show", shared, check=False)
            if code != 0:
                return set()
        blocks = PlanReader.JSON_BLOCK.findall(text)
        try:
            tasks = json.loads(blocks[-1]) if blocks else []
        except json.JSONDecodeError:
            self.logger.debug("The plan of %s does not parse: it changes no file known yet.", ticket)
            return set()
        found: Set[str] = set()
        for task in tasks if isinstance(tasks, list) else []:
            files = task.get("files") if isinstance(task, dict) else None
            found |= {str(name).strip().removeprefix("./") for name in files or [] if str(name).strip()}
        own = self.derived.owned({name for name in found if not name.startswith(folder)})
        return self.with_lock_files(own)

    def held_files(self, main: Path, ticket: str) -> Set[str]:
        """Return the files an open ticket holds: those of its plan, and those its tasks changed (``state.json``).

        Args:
            main (Path): The main checkout.
            ticket (str): The ticket ID.

        Returns:
            Set[str]: The files, the derived files left out.
        """
        self.logger.debug("Held files: main %s, ticket %s.", main, ticket)
        recorded = self.ledger.states.load_state(main, ticket).get("paths")
        changed = {str(path) for path in recorded} if isinstance(recorded, list) else set()
        folder = self.ledger.states.ticket_folder(ticket)
        own = self.derived.owned({path for path in changed if path not in (".", folder)})
        return self.plan_files(main, ticket) | self.with_lock_files(own)

    def plan_state(self, main: Path, ticket: str) -> str:
        """Return the state of a ticket's plan.

        Args:
            main (Path): The main checkout.
            ticket (str): The ticket ID.

        Returns:
            str: ``no_plan``, ``planned``, ``approved``, or ``code_review`` while its push awaits the person's review.

        Notes:
            **Only the status lines count**: the first line that starts with ``**Plan:**`` and the first that starts
            with ``**Push:**``. A plan whose tasks quote ``**Plan:** 🟢 Approved``, as one about approvals does, is
            not approved by that quote.
        """
        self.logger.debug("Plan state: main %s, ticket %s.", main, ticket)
        plan = self.ledger.folder_of(main, ticket) / "PLAN.md"
        if not plan.is_file():
            return "no_plan"
        lines = [line.strip() for line in plan.read_text(encoding="utf-8").splitlines()]
        plan_line = next((line for line in lines if line.startswith(self.PLAN_LINE)), "")
        push_line = next((line for line in lines if line.startswith(self.PUSH_LINE)), "")
        if push_line.startswith(self.PUSH_AWAITING):
            return "code_review"
        return "approved" if plan_line == self.PLAN_APPROVED else "planned"
