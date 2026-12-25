from __future__ import annotations

# Standard library imports
import json
import posixpath
import re
from logging import Logger, getLogger
from pathlib import Path, PurePosixPath
from typing import ClassVar, Dict, List, Optional

# First-party imports
from bootstrap_harness.models.json_types import JsonTypes
from bootstrap_harness.tickets.tree.git.ticket_git import TicketGit
from bootstrap_harness.tickets.tree.scope.repository_path import RepositoryPath
from bootstrap_harness.tickets.tree.state.done_definition import DoneDefinition
from bootstrap_harness.tickets.tree.state.task_definitions import TaskDefinitions


class TicketStates:
    """The state of each running ticket, ``<git common dir>/erp/<ID>/state.json``, and the files it owns (TKT-16).

    Attributes:
        TICKET_PATTERN (re.Pattern[str]): A ticket ID, such as ``T0.07``.
        STATE_FOLDER (str): The folder of the states, in the common git directory.
        STATE_FILE (str): The state of one ticket, in its folder.
        PATHS_KEY (str): The key of the state that lists the ticket's own files.
        HOME_KEY (str): The key of the checkout the ticket lives in.
        UNREFRESHED_KEY (str): The key of the tasks applied whose derived files are not written again yet (TKT-11).
        PENDING (str): The folder of the hand-offs not integrated yet.
        APPLIED (str): The folder of the hand-offs integrated.
        REFUSED (str): The folder of the hand-offs refused as a whole, with a path out of their task's scope.
        INTEGRATED_PATCH (str): The patch of the ticket's whole integrated work.
        SLUG_PATTERN (re.Pattern[str]): The characters a task ID cannot keep in a file name.
        git (TicketGit): Runs git.
        done (DoneDefinition): The definition of done (TKT-23).
        definitions (TaskDefinitions): What each integrated task was asked to do (TKT-11).
        paths (RepositoryPath): Reads a recorded path as the repository names it (TKT-5).
        logger (Logger): Logger instance.

    Notes:
        - The state lives in the git directory shared by the main checkout and every worktree, so that a worker, the
          integrator and the main session read the same one.
        - A state written before TKT-16 has no ``paths``: the ticket owns the whole checkout (``["."]``), and it locks
          no file of another ticket.
        - **A done ticket is never open** (TKT-16, TKT-23): a state it left behind, merged or its issue closed, owns
          no file and holds no other ticket (L-106).
        - **A ticket's own files are repository paths, never paths inside a worker worktree** (TKT-5, L-172): T9.15's
          state listed ``.claude/worktrees/wf_6c3cddeb-d77-54/mkdocs.yml`` beside ``mkdocs.yml``, and its ``finish``
          exited 1 on ``git add`` of the ignored path. ``ticket_paths`` reads every recorded path through
          ``RepositoryPath``, so a state written before the writers normalised still finishes.
    """

    TICKET_PATTERN: ClassVar[re.Pattern[str]] = re.compile(r"^T\d{1,2}\.\d{2}$")
    STATE_FOLDER: ClassVar[str] = "erp"
    STATE_FILE: ClassVar[str] = "state.json"
    PATHS_KEY: ClassVar[str] = "paths"
    HOME_KEY: ClassVar[str] = "home"
    UNREFRESHED_KEY: ClassVar[str] = "unrefreshed"
    PENDING: ClassVar[str] = "pending"
    APPLIED: ClassVar[str] = "applied"
    REFUSED: ClassVar[str] = "refused"
    INTEGRATED_PATCH: ClassVar[str] = "integrated.patch"
    SLUG_PATTERN: ClassVar[re.Pattern[str]] = re.compile(r"[^A-Za-z0-9._-]+")

    def __init__(
        self, git: Optional[TicketGit] = None, done: Optional[DoneDefinition] = None, logger: Optional[Logger] = None
    ) -> None:
        """Create the access to the states.

        Args:
            git (Optional[TicketGit]): Runs git. Defaults to a new one.
            done (Optional[DoneDefinition]): The definition of done. Defaults to one on ``git``.
            logger (Optional[Logger]): Logger instance.
        """
        self.git = git if git else TicketGit()
        self.done = done if done else DoneDefinition(self.git)
        self.definitions = TaskDefinitions()
        self.paths = RepositoryPath()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _repository_path(self, state: JsonTypes.Object, name: str) -> Optional[str]:
        """Return a recorded path as the repository names it, or ``None`` when it names no file of the repository.

        Args:
            state (JsonTypes.Object): The ticket's state, whose ``home`` an absolute path is read against.
            name (str): The path, as the state records it.

        Returns:
            Optional[str]: The repository path, a folder keeping its trailing slash, ``.`` kept as it is, or ``None``
                for a path outside the repository or still under ``.claude/worktrees/`` once read.

        Notes:
            - A plain relative path, the usual entry, is returned unchanged without being read again.
        """
        text = name.strip()
        plain = PurePosixPath(text)
        if text == "." or (
            text
            and not plain.is_absolute()
            and posixpath.normpath(text) == text.rstrip("/")
            and plain.parts[: len(self.paths.WORKTREES)] != self.paths.WORKTREES
        ):
            return text
        found = self.paths.relative(Path(str(state.get(self.HOME_KEY) or ".")), text)
        if found is None or PurePosixPath(found).parts[: len(self.paths.WORKTREES)] == self.paths.WORKTREES:
            self.logger.warning("The state names %r, no file of the repository: it is not the ticket's (TKT-5).", name)
            return None
        return f"{found}/" if text.endswith("/") else found

    ############################
    # Publicly Exposed Methods #
    ############################

    def ticket_folder(self, ticket: str) -> str:
        """Return the ticket's folder.

        Args:
            ticket (str): The ticket ID.

        Returns:
            str: The folder, relative to the repository root, with a trailing slash.
        """
        return f"docs/tickets/{ticket}/"

    def state_dir(self, top: Path, ticket: str) -> Path:
        """Return the folder that holds the ticket's hand-offs and state, shared by every worktree.

        Args:
            top (Path): A checkout of the repository.
            ticket (str): The ticket ID.

        Returns:
            Path: The folder.
        """
        return self.git.common_dir(top) / self.STATE_FOLDER / ticket

    def load_state(self, top: Path, ticket: str) -> JsonTypes.Object:
        """Return the ticket's state.

        Args:
            top (Path): A checkout of the repository.
            ticket (str): The ticket ID.

        Returns:
            JsonTypes.Object: The state, or an empty one when the ticket has none.
        """
        self.logger.debug("Load state: top %s, ticket %s.", top, ticket)
        path = self.state_dir(top, ticket) / self.STATE_FILE
        if path.is_file():
            loaded: JsonTypes.Object = json.loads(path.read_text(encoding="utf-8"))
            return loaded
        return {"ticket": ticket, "integrated": [], "tree": ""}

    def has_state(self, top: Path, ticket: str) -> bool:
        """Tell whether the ticket has a state: prepared, and not finished yet.

        Args:
            top (Path): A checkout of the repository.
            ticket (str): The ticket ID.

        Returns:
            bool: ``True`` when its ``state.json`` exists.

        Notes:
            - **``load_state`` returns an empty state for a ticket that has none, whose ``ticket_paths`` is the whole
              checkout** (``["."]``): ``finish`` asks here first, so that a ticket finished already never commits the
              shared checkout (L-123).
        """
        found = (self.state_dir(top, ticket) / self.STATE_FILE).is_file()
        self.logger.debug("%s has a state: %s.", ticket, found)
        return found

    def save_state(self, top: Path, ticket: str, state: JsonTypes.Object) -> None:
        """Write the ticket's state.

        Args:
            top (Path): A checkout of the repository.
            ticket (str): The ticket ID.
            state (JsonTypes.Object): The state.
        """
        folder = self.state_dir(top, ticket)
        folder.mkdir(parents=True, exist_ok=True)
        (folder / self.STATE_FILE).write_text(json.dumps(state, indent=2) + "\n", encoding="utf-8")
        self.logger.debug("Saved the state of %s.", ticket)

    def open_states(self, top: Path) -> List[str]:
        """Return the tickets that have a state: prepared, and not finished yet, nor done.

        Args:
            top (Path): A checkout of the repository.

        Returns:
            List[str]: The ticket IDs, sorted, the done ones left out (TKT-23).
        """
        self.logger.debug("Open states: top %s.", top)
        root = self.git.common_dir(top) / self.STATE_FOLDER
        if not root.is_dir():
            return []
        found = {
            path.name
            for path in root.iterdir()
            if self.TICKET_PATTERN.match(path.name) and (path / self.STATE_FILE).is_file()
        }
        done = self.done.done_tickets(top, among=found)
        if done:
            self.logger.info("Done tickets left a state, which holds nothing: %s.", ", ".join(sorted(done)))
        return sorted(found - set(done))

    def states_in(self, home: Path) -> List[str]:
        """Return the open tickets that live in a checkout (TKT-16).

        Args:
            home (Path): The main checkout, or a ticket's own worktree.

        Returns:
            List[str]: The ticket IDs, sorted; a state that records no home lives in the main checkout.
        """
        main = str(self.git.main_checkout(home))
        found = [
            ticket
            for ticket in self.open_states(home)
            if str(self.load_state(home, ticket).get(self.HOME_KEY) or main) == str(home)
        ]
        self.logger.debug("%d open tickets live in %s.", len(found), home)
        return found

    def ticket_paths(self, state: JsonTypes.Object, ticket: str) -> List[str]:
        """Return the ticket's own files: its folder and every file its tasks changed.

        Args:
            state (JsonTypes.Object): The ticket's state.
            ticket (str): The ticket ID.

        Returns:
            List[str]: The files and folders, sorted, each once, as the repository names them, or ``["."]`` for a
                state written before TKT-16.

        Notes:
            - **A recorded path inside a worker worktree is its repository path** (TKT-5, L-172):
              ``.claude/worktrees/<name>/mkdocs.yml`` is ``mkdocs.yml``, listed once, and a path that still names no
              file of the repository is left out with a ``WARNING``, so ``finish`` never hands git an ignored path.
        """
        self.logger.debug("Ticket paths: ticket %s.", ticket)
        recorded = state.get(self.PATHS_KEY)
        if not isinstance(recorded, list):
            return ["."]
        found = {self._repository_path(state, str(path)) for path in recorded}
        return sorted({path for path in found if path} | {self.ticket_folder(ticket)})

    def owners_of_files(self, top: Path, ticket: str) -> Dict[str, str]:
        """Return every file or folder another open ticket of the same home owns, with that ticket (TKT-16).

        Args:
            top (Path): A checkout of the repository.
            ticket (str): The ticket asking, whose own files are left out.

        Returns:
            Dict[str, str]: Each file or folder with its owner, the states written before TKT-16 left out.

        Notes:
            A ticket in its own worktree shares its files with nobody: its changes meet the others' on ``develop``.
        """
        owners: Dict[str, str] = {}
        main = self.git.main_checkout(top)
        home = Path(str(self.load_state(top, ticket).get(self.HOME_KEY) or main))
        for other in self.states_in(home):
            if other == ticket:
                continue
            state = self.load_state(top, other)
            if isinstance(state.get(self.PATHS_KEY), list):
                for path in self.ticket_paths(state, other):
                    owners.setdefault(path, other)
        self.logger.debug("The other open tickets own %d files.", len(owners))
        return owners

    def owner_of(self, name: str, owners: Dict[str, str]) -> Optional[str]:
        """Return the open ticket that owns a file: one it changed, or one under a folder it owns.

        Args:
            name (str): The file, relative to the repository.
            owners (Dict[str, str]): The files of the other open tickets, from ``owners_of_files``.

        Returns:
            Optional[str]: The owner, or ``None``.
        """
        self.logger.debug("Owner of: name %s, %d owners.", name, len(owners))
        for path, ticket in owners.items():
            if name == path.rstrip("/") or name.startswith(path.rstrip("/") + "/"):
                return ticket
        return None

    def unowned(self, home: Path, names: List[str]) -> List[str]:
        """Return the files that no open ticket living in a checkout owns: the person's own changes (L-179).

        Args:
            home (Path): The main checkout, or a ticket's own worktree.
            names (List[str]): The files, relative to the repository.

        Returns:
            List[str]: The files no open ticket of ``home`` changed nor holds under a folder it owns, sorted; none when
            a state written before TKT-16 owns the whole checkout.
        """
        owners: Dict[str, str] = {}
        for ticket in self.states_in(home):
            for path in self.ticket_paths(self.load_state(home, ticket), ticket):
                owners.setdefault(path, ticket)
        if "." in owners:
            self.logger.debug("A ticket owns the whole of %s: no file is the person's.", home)
            return []
        found = sorted(name for name in names if self.owner_of(name, owners) is None)
        self.logger.debug("%d of %d files belong to no open ticket of %s.", len(found), len(names), home)
        return found

    def integrated_ids(self, state: JsonTypes.Object) -> List[str]:
        """Return the integrated task IDs.

        Args:
            state (JsonTypes.Object): The ticket's state.

        Returns:
            List[str]: The task IDs, once each, in order.
        """
        self.logger.debug("Integrated ids.")
        seen: List[str] = []
        recorded = state.get("integrated") or []
        for task in recorded if isinstance(recorded, list) else []:
            if isinstance(task, str) and task not in seen:
                seen.append(task)
        return seen

    def plan_file(self, top: Path, ticket: str, state: JsonTypes.Object) -> Path:
        """Return the ``PLAN.md`` of the ticket, in its home.

        Args:
            top (Path): A checkout of the repository.
            ticket (str): The ticket ID.
            state (JsonTypes.Object): The ticket's state.

        Returns:
            Path: The plan, in the main checkout when the state records no home.
        """
        home = Path(str(state.get(self.HOME_KEY) or self.git.main_checkout(top)))
        self.logger.debug("The home of %s is %s.", ticket, home)
        return home / self.ticket_folder(ticket) / "PLAN.md"

    def changed_ids(self, top: Path, ticket: str, state: JsonTypes.Object) -> List[str]:
        """Return the integrated tasks whose definition in the plan changed since their integration (TKT-11).

        Args:
            top (Path): A checkout of the repository.
            ticket (str): The ticket ID.
            state (JsonTypes.Object): The ticket's state.

        Returns:
            List[str]: The task IDs, sorted.
        """
        integrated = self.integrated_ids(state)
        if not integrated:
            return []
        found = self.definitions.changed(self.plan_file(top, ticket, state), state, integrated)
        if found:
            self.logger.info("Tasks of %s changed since their integration: %s.", ticket, ", ".join(found))
        return found

    def current_ids(self, top: Path, ticket: str, state: JsonTypes.Object) -> List[str]:
        """Return the integrated tasks whose work still answers the plan: those not changed since (TKT-11).

        Args:
            top (Path): A checkout of the repository.
            ticket (str): The ticket ID.
            state (JsonTypes.Object): The ticket's state.

        Returns:
            List[str]: The task IDs, once each, in the order they were integrated.
        """
        changed = set(self.changed_ids(top, ticket, state))
        current = [task for task in self.integrated_ids(state) if task not in changed]
        self.logger.debug("%d integrated tasks of %s are current.", len(current), ticket)
        return current

    def slug(self, task: str) -> str:
        """Return a file name for a task ID, which may hold a path (``FIX-backend/a.py``).

        Args:
            task (str): The task ID.

        Returns:
            str: The file name, without its suffix.
        """
        return self.SLUG_PATTERN.sub("_", task)
