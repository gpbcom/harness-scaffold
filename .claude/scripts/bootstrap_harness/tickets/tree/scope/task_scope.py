from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path, PurePosixPath
from typing import ClassVar, List, Optional, Set, Tuple

# First-party imports
from bootstrap_harness.layout.mergeable_files import MergeableFiles
from bootstrap_harness.models.json_types import JsonTypes
from bootstrap_harness.plans.models.exceptions import SEPlanError
from bootstrap_harness.plans.plan_graph import PlanGraph
from bootstrap_harness.plans.rendering.plan_reader import PlanReader
from bootstrap_harness.tickets.start.ticket_plans import TicketPlans
from bootstrap_harness.tickets.tree.git.ticket_git import TicketGit
from bootstrap_harness.tickets.tree.models.scope_verdict import ScopeVerdict
from bootstrap_harness.tickets.tree.scope.guard_tests import GuardTests
from bootstrap_harness.tickets.tree.scope.repository_path import RepositoryPath
from bootstrap_harness.tickets.tree.state.ticket_states import TicketStates
from bootstrap_harness.verification.checks.weakening_finder import WeakeningFinder


class TaskScope:
    """The judgement of a hand-off's files against its task in the plan: listed, added, or refused (TKT-19).

    Attributes:
        FIX_PREFIX (str): What starts the ID of a fix task the workflow made of several tasks (``FIX-K01+K02``), or
            for a failing file no task of the plan owns (``FIX-tests/x/test_a.py``).
        FIX_JOIN (str): What joins their IDs.
        NEW_STATUSES (str): The ``git diff --name-status`` letters whose last path is new in the ticket.
        MARKER (str): The name of the file that makes a folder a Python package.
        TEST_AGENT (str): The agent of a task that writes tests only.
        DOCUMENTS (Tuple[str, ...]): The ticket's own documents in its folder, which the person, the scribe, the
            ticket-writer or the explainer write, never a task.
        git (TicketGit): Runs git.
        states (TicketStates): Reads the tickets' states and folders.
        reader (PlanReader): Reads the task graph of a ``PLAN.md``.
        plans (Optional[TicketPlans]): The files the other open tickets hold, made when first needed.
        mergeable (MergeableFiles): Says which files two tickets in two worktrees may both change.
        guards (GuardTests): Says which tests guard code no task owns.
        paths (RepositoryPath): Reads a path a worker named as the repository names it.
        tests (WeakeningFinder): Says which paths are test files.
        logger (Logger): Logger instance.

    Notes:
        - **A fixer may add files under its task's own folders** (2026-12-01: T1.40's ``entity_operations.py`` beside
          the base classes of K09, T1.42's test files of K01 moved to a new ``modules/`` sub-folder). A path the task
          does not list is added to it when it is new in the ticket (absent from the tree the worker started from),
          no other task of the plan and no other open ticket holds it, and the deepest folder above it that exists
          there is the folder of one of the task's files: that folder itself, or a new sub-folder of it.
        - **The package marker of a new folder a task has a file in is the task's** (TKT-19, T7.05): K84 of T7.05 was
          given two files in new folders by ``adopt``, and its hand-off was refused as a whole for the ``__init__.py``
          of each, new paths outside its folders, so that it ran a third time once they were adopted too. A new
          ``__init__.py`` whose folder is absent from the tree the worker started from is added to the task that has a
          file in that folder, or else, when no other task of the plan has one there, in a folder below it that the
          same new chain creates. Any other new path, or a marker of a folder that exists, is judged as before, and a
          marker of a new folder another task has a file in stays that task's: refused with it as its owner.
        - **An existing file another task of the plan owns is sent to that task, and the rest is applied** (L-69):
          T0.09's K16 changed 42 snapshots of K17 with its fix, and the whole hand-off was refused twice, its correct
          fix lost. The owner's file was there before, so nothing applied can need it to load.
        - **A new path the task may not add refuses the whole hand-off, as before** (TKT-19): a new file of another
          task, a new path outside the task's folders or one another open ticket holds, never applied, and nor is the
          rest (``TicketIntegrator``), since the applied code may import it (T1.12). An existing file no task owns is
          applied as before (a lock file a manifest rewrote), but a guard test.
        - A task the plan does not know (a fix task named after a file no task owns) is not judged: its files are
          applied as before.
        - **A fix task named after a failing file no task owns is given a file no task owns, under the same checks**
          (TKT-19, T9.47): the Verify round makes ``FIX-<file>`` for such a failure (``ownersOf`` of
          ``ticket-run.js``), and its worker was blocked by ``docs/manual/f03-harness-lifecycle.md``, which no task
          owned either. ``adopt`` refused it, and every other path, as given to no task of the plan, and the run ended
          without a review. ``adopt`` now reads that fix task as owning its failing file, a test-writer when the file
          is a test (as ``agentFor`` makes it), and gives it what it may be given as to any task; the file is the
          ticket's own, not a task's of ``PLAN.md``, exactly as the fix task's failing file is. A fix task of IDs
          (``FIX-K09``) the plan does not know, or one merged with another, still gets nothing.
        - **A file no task of the plan owns that a task needs is given to it by ``adopt``** (LV-P0-02): before, the
          run stopped for a plan change (five stops in P0, T0.06 and T0.07 on the README of a parent folder). A file
          another task owns, or one another open ticket holds, is never given.
        - **A guard test no task of the plan owns is never given, nor changed by a hand-off** (TKT-19, T3.24): a
          convention test, or a test that walks the whole source tree, fails on the ticket's own code. ``adopt`` refuses
          it, and ``judge`` refuses a hand-off that changes it, so that the run stops for a design change of the
          ticket's code or a plan change the person approves, never an exemption written into the test.
        - **``adopt`` judges a path as the repository names it** (TKT-19, T9.15): a worker may name a file by its
          absolute path in its own worktree, ``<home>/.claude/worktrees/<name>/mkdocs.yml``, and K20 of T9.15 was given
          that path, which is no file of the repository, while ``mkdocs.yml`` was owned by nobody. ``RepositoryPath``
          makes it ``mkdocs.yml``, and a path still outside the repository is refused, never given.
        - The repository root is no folder of a task: a top-level file owns no folder. The ticket's own folder,
          ``docs/tickets/<ID>/``, is the ticket's, never judged, but for its documents.
        - **The ticket's own documents are never given to a task, nor changed by its hand-off** (TKT-11, L-178): K05 of
          T7.07 named ``PLAN.md`` as its blocker, ``adopt`` gave it the approved plan, and its retry changed another
          task's interface and files in the json block. ``TICKET.md``, ``PLAN.md``, ``PROGRESS.md``, ``REVIEW.md``,
          ``EXPLAIN.md`` and ``IMPLEMENTATION.md`` of ``docs/tickets/<ID>/`` are refused, so that the run stops for a
          plan change the person approves (TKT-3). Only a task whose plan entry lists the document itself keeps it.
        - **A file ``origin/develop`` changed after the shared branch's base is never given** (TKT-16, TKT-19, T6.13):
          K06 named ``approval.py``, merged on ``develop`` by #526 while ``feature/tickets`` still had the old one, and
          ``adopt`` gave it to K06, which rewrote another ticket's merged file. ``adopt`` refuses it with ``behind``,
          and the workflow stops for ``ticket_tree.py refresh``, which brings develop's version to the shared branch.
        - **A test-writer is never given a file that is no test** (TKT-4, TKT-19, T5.26): the test-writer K02 was given
          ``agent.py`` of ``src/``. ``adopt`` refuses it with ``tests_only``, naming the coding tasks whose folder holds
          it, so that the run stops for the plan change the person approves; a fix task made of a test-writer and a
          coding task gives it to the coding task.
    """

    FIX_PREFIX: ClassVar[str] = "FIX-"
    FIX_JOIN: ClassVar[str] = "+"
    NEW_STATUSES: ClassVar[str] = "ACR"
    MARKER: ClassVar[str] = "__init__.py"
    TEST_AGENT: ClassVar[str] = "test-writer"
    DOCUMENTS: ClassVar[Tuple[str, ...]] = (
        "TICKET.md",
        "PLAN.md",
        "PROGRESS.md",
        "REVIEW.md",
        "EXPLAIN.md",
        "IMPLEMENTATION.md",
    )

    def __init__(
        self,
        git: Optional[TicketGit] = None,
        states: Optional[TicketStates] = None,
        reader: Optional[PlanReader] = None,
        plans: Optional[TicketPlans] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the judgement.

        Args:
            git (Optional[TicketGit]): Runs git. Defaults to a new one.
            states (Optional[TicketStates]): Reads the states. Defaults to new ones on ``git``.
            reader (Optional[PlanReader]): Reads the task graph. Defaults to a new one.
            plans (Optional[TicketPlans]): The files the open tickets hold. Defaults to new ones, when first needed.
            logger (Optional[Logger]): Logger instance.
        """
        self.git = git if git else TicketGit()
        self.states = states if states else TicketStates(self.git)
        self.reader = reader if reader else PlanReader()
        self.plans = plans
        self.mergeable = MergeableFiles()
        self.guards = GuardTests(self.git)
        self.paths = RepositoryPath()
        self.tests = WeakeningFinder()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _files(self, task: JsonTypes.Object) -> List[str]:
        """Return the files a task of the plan lists, each as the repository names it.

        Args:
            task (JsonTypes.Object): The task.

        Returns:
            List[str]: The files and folders, without ``./``.
        """
        self.logger.debug("Files.")
        files = task.get("files")
        return (
            [str(name).strip().removeprefix("./") for name in files or [] if str(name).strip()]
            if isinstance(files, list)
            else []
        )

    def _covers(self, entry: str, name: str) -> bool:
        """Tell whether a file of a plan is the path ``name``, or a folder that holds it.

        Args:
            entry (str): A file or a folder of a task.
            name (str): A path.

        Returns:
            bool: True when ``entry`` covers ``name``.
        """
        self.logger.debug("Covers: entry %s, name %s.", entry, name)
        folder = entry.rstrip("/")
        return bool(folder) and (name == folder or name.startswith(folder + "/"))

    def _folders(self, task: JsonTypes.Object) -> Set[str]:
        """Return the folders a task owns: the folder of each of its files, and each folder it lists.

        Args:
            task (JsonTypes.Object): The task.

        Returns:
            Set[str]: The folders, without a trailing slash, the repository root left out.
        """
        self.logger.debug("Folders.")
        found: Set[str] = set()
        for entry in self._files(task):
            folder = entry.rstrip("/") if entry.endswith("/") else str(PurePosixPath(entry).parent)
            if folder not in ("", "."):
                found.add(folder)
        return found

    def _existing_folders(self, top: Path, tree: str) -> Set[str]:
        """Return every folder of a tree.

        Args:
            top (Path): A checkout of the repository.
            tree (str): The tree the worker started from.

        Returns:
            Set[str]: The folders, relative to the repository, empty when the tree cannot be read.
        """
        self.logger.debug("Existing folders: top %s, tree %s.", top, tree)
        code, listed = self.git.command(top, "ls-tree", "-r", "-d", "--name-only", tree, check=False)
        return set(listed.splitlines()) if code == 0 else set()

    def _deepest_existing(self, name: str, existing: Set[str]) -> str:
        """Return the deepest folder above a path that exists in the tree the worker started from.

        Args:
            name (str): The new path.
            existing (Set[str]): The folders of that tree.

        Returns:
            str: The folder, or ``""`` for the repository root.
        """
        self.logger.debug("Deepest existing: name %s, %d existing.", name, len(existing))
        for parent in PurePosixPath(name).parents:
            if str(parent) in existing:
                return str(parent)
        return ""

    def _marks(self, name: str, existing: Set[str], task: JsonTypes.Object, below: bool) -> bool:
        """Tell whether a path is the package marker of a new folder that holds a file of a task.

        Args:
            name (str): The new path.
            existing (Set[str]): The folders of the tree the worker started from.
            task (JsonTypes.Object): The task.
            below (bool): Whether a file in a folder below the marker's counts too.

        Returns:
            bool: True when ``name`` is an ``__init__.py`` whose folder is new, and that folder, or with ``below`` one
                of its sub-folders, is a folder of ``task``.
        """
        self.logger.debug("Marks: name %s, below %s.", name, below)
        path = PurePosixPath(name)
        folder = str(path.parent)
        if path.name != self.MARKER or folder in ("", ".") or folder in existing:
            return False
        folders = self._folders(task)
        return folder in folders or (below and any(entry.startswith(folder + "/") for entry in folders))

    def _marker_task(
        self, name: str, existing: Set[str], mine: List[JsonTypes.Object], others: List[JsonTypes.Object]
    ) -> Optional[JsonTypes.Object]:
        """Return the task of the plan a new package marker belongs to, when it is the marker of a new folder.

        Args:
            name (str): The new path.
            existing (Set[str]): The folders of the tree the worker started from.
            mine (List[JsonTypes.Object]): The tasks the hand-off is for.
            others (List[JsonTypes.Object]): The other tasks of the plan.

        Returns:
            Optional[JsonTypes.Object]: A task of ``mine`` with a file in the marker's folder, else a task of
                ``others`` with one there, else a task of ``mine`` with a file in a folder below it, else none.
        """
        found = next(
            (
                item
                for group, below in ((mine, False), (others, False), (mine, True))
                for item in group
                if self._marks(name, existing, item, below)
            ),
            None,
        )
        self.logger.debug("Marker task of %s: %s.", name, found.get("id") if found else "none")
        return found

    def _guard_reason(self, kind: str, task: str) -> str:
        """Return why a guard test no task owns is not given to a task, nor changed by its hand-off.

        Args:
            kind (str): What kind of guard it is.
            task (str): The task.

        Returns:
            str: The reason, which names the only two fixes.
        """
        self.logger.info("A guard test is refused to %s: %s.", task, kind)
        return (
            f"{kind}, which no task of the plan owns: never given to {task} nor changed by it. "
            "The fix is a design change of the ticket's own code, or a plan change the person approves (TKT-11), "
            "never an exemption (TKT-19)"
        )

    def _document_reason(self, document: str, ticket: str, task: str) -> str:
        """Return why a document of the ticket is not given to a task, nor changed by its hand-off.

        Args:
            document (str): The document, such as ``PLAN.md``.
            ticket (str): The ticket ID.
            task (str): The task.

        Returns:
            str: The reason, which names the only fix.
        """
        self.logger.info("The document %s of %s is refused to %s.", document, ticket, task)
        return (
            f"{document}, a document of the ticket {ticket} that no task of the plan lists: never given to {task} "
            "nor changed by it. A change to it is a plan change the person approves (TKT-3, TKT-11), never a worker's"
        )

    def _behind_reason(self, name: str, ticket: str, task: str) -> str:
        """Return why a file ``origin/develop`` changed after the shared branch's base is not given to a task.

        Args:
            name (str): The path.
            ticket (str): The ticket ID.
            task (str): The task.

        Returns:
            str: The reason, which names the only fix.
        """
        self.logger.info("%s changed on develop after the shared branch's base: not given to %s.", name, task)
        return (
            f"origin/develop changed it after the base of the shared branch, which lacks that change: never given to "
            f"{task}, whose work would rewrite develop's version. Refresh the shared branch onto develop with "
            f"python3 .claude/scripts/tickets/ticket_tree.py refresh --ticket {ticket}, then run the ticket again "
            "(TKT-16, TKT-19)"
        )

    def _writers(self, name: str, others: List[JsonTypes.Object]) -> List[str]:
        """Return the tasks that write code or documents whose folder is the deepest one holding a path.

        Args:
            name (str): The path.
            others (List[JsonTypes.Object]): The other tasks of the plan.

        Returns:
            List[str]: Their IDs, sorted, none when no such task's folder holds the path.
        """
        writers = [item for item in others if item.get("agent") != self.TEST_AGENT]
        for parent in PurePosixPath(name).parents:
            found = sorted(str(item.get("id")) for item in writers if str(parent) in self._folders(item))
            if found:
                self.logger.debug("Writers of %s: %s.", name, ", ".join(found))
                return found
        self.logger.debug("No task that writes code holds %s.", name)
        return []

    def _tests_only_reason(self, name: str, task: str, writers: List[str]) -> str:
        """Return why a file that is no test is not given to a test-writer.

        Args:
            name (str): The path.
            task (str): The test-writer task.
            writers (List[str]): The coding tasks whose folder holds it.

        Returns:
            str: The reason, which names the plan change.
        """
        self.logger.info("%s is no test: not given to the test-writer %s.", name, task)
        owner = f"{', '.join(writers)}, whose folder holds it" if writers else "an implementer or a doc-writer task"
        return (
            f"no test, and {task} is a test-writer, which writes tests only: never given to it. The plan change gives "
            f"it to {owner}, approved by the person (TKT-4, TKT-11)"
        )

    def _holder(self, top: Path, ticket: str, name: str) -> str:
        """Return another open ticket that holds a new path: in its folder, its tasks' files or its plan (TKT-16).

        Args:
            top (Path): The ticket's home.
            ticket (str): The ticket the path would be added to.
            name (str): The path.

        Returns:
            str: The other ticket, or ``""``.
        """
        self.logger.debug("Holder: top %s, ticket %s.", top, ticket)
        if self.plans is None:
            self.plans = TicketPlans()
        main = self.git.main_checkout(top)
        mine = self.plans.with_lock_files({name})
        for other in self.plans.ledger.open_tickets(main):
            if other == ticket:
                continue
            held = self.plans.held_files(main, other) | {self.states.ticket_folder(other)}
            names = set(self.mergeable.locking(mine)) if self.plans.ledger.home_of(main, other) != top else mine
            if any(self._covers(a, b) or self._covers(b, a) for a in names for b in held):
                return other
        return ""

    def _failure_task(self, top: Path, task: str, graph: List[JsonTypes.Object]) -> Optional[JsonTypes.Object]:
        """Return the fix task the workflow made for a failing file no task of the plan owns, as ``adopt`` judges it.

        Args:
            top (Path): The ticket's home.
            task (str): The task ID, such as ``FIX-tests/x/test_a.py``.
            graph (List[JsonTypes.Object]): The tasks of the plan.

        Returns:
            Optional[JsonTypes.Object]: The fix task, with its ``id``, the failing file as its one file and the
                test-writer as its ``agent`` when that file is a test; ``None`` for a task of the plan, an ID that is
                no fix task, one of task IDs (``FIX-K09``), one merged with others, or a file outside the repository.

        Notes:
            - ``ticket-run.js`` names such a fix task ``FIX-<file>`` (``ownersOf``) and gives it to the test-writer
              when the file is in a test folder (``agentFor``). ``WeakeningFinder.is_test_file`` reads every such file
              as a test, and a few more, so that a test-writer's fix task is never taken for a coding one: at worst a
              coding fixer is refused a file that is no test, the conservative side (TKT-8).
            - **A merged ID is never read as a file** (``FIX-FIX-<file>+K02``): ``+`` joins tasks, and such a fix task
              gets nothing, as before.
        """
        rest = task[len(self.FIX_PREFIX) :] if task.startswith(self.FIX_PREFIX) else ""
        if (
            not rest
            or any(str(item.get("id")) == task for item in graph)
            or rest.startswith(self.FIX_PREFIX)
            or self.FIX_JOIN in rest
            or PlanGraph.TASK_ID_PATTERN.match(rest)
        ):
            self.logger.debug("%s is no fix task of a failing file.", task)
            return None
        failing = self.paths.relative(top, rest)
        if failing is None:
            self.logger.info("%s names no file of the repository: no fix task of a failing file (TKT-19).", task)
            return None
        agent = self.TEST_AGENT if self.tests.is_test_file(failing) else ""
        self.logger.debug("%s is the fix task of %s, a test-writer: %s.", task, failing, bool(agent))
        return {"id": task, "agent": agent, "files": [failing]}

    ############################
    # Publicly Exposed Methods #
    ############################

    def plan_tasks(self, top: Path, ticket: str) -> List[JsonTypes.Object]:
        """Return the tasks of the ticket's ``PLAN.md``.

        Args:
            top (Path): The ticket's home.
            ticket (str): The ticket ID.

        Returns:
            List[JsonTypes.Object]: The tasks, none when the plan is missing or cannot be read.
        """
        path = top / self.states.ticket_folder(ticket) / "PLAN.md"
        if not path.is_file():
            return []
        try:
            return self.reader.read_graph(path.read_text(encoding="utf-8"))[1]
        except SEPlanError as error:
            self.logger.debug("The plan of %s cannot be read (%s): no task is judged.", ticket, error)
            return []

    def document_of(self, ticket: str, name: str) -> str:
        """Return the document of the ticket a path is, or ``""`` when it is none (TKT-11).

        Args:
            ticket (str): The ticket ID.
            name (str): The path, relative to the repository.

        Returns:
            str: The document's name, one of ``DOCUMENTS``, or ``""``.
        """
        path = name.strip().removeprefix("./")
        folder = self.states.ticket_folder(ticket)
        found = path.removeprefix(folder) if path.startswith(folder) else ""
        self.logger.debug("Document of %s: %s.", path, found if found in self.DOCUMENTS else "none")
        return found if found in self.DOCUMENTS else ""

    def changed_on_develop(self, top: Path, names: List[str]) -> List[str]:
        """Return the paths ``origin/develop`` changed after the base of the home's branch (TKT-16).

        Args:
            top (Path): The ticket's home.
            names (List[str]): The paths, relative to the repository.

        Returns:
            List[str]: Those that ``origin/develop`` holds otherwise than the merge base of ``HEAD`` and it, a file new
                there included, sorted; none when ``origin/develop`` is unknown or the merge base cannot be read.

        Notes:
            - **Without ``origin/develop``, or in a shallow checkout without the merge base, nothing is behind**
              (TKT-24): the adoption goes on as before.
        """
        develop = f"{self.git.REMOTE}/{self.git.DEVELOP}"
        if not names:
            return []
        if self.git.command(top, "rev-parse", "--verify", "--quiet", f"{develop}^{{commit}}", check=False)[0] != 0:
            self.logger.debug("No %s: no path is behind it.", develop)
            return []
        code, base = self.git.command(top, "merge-base", "HEAD", develop, check=False)
        if code != 0 or not base:
            self.logger.warning("The merge base of HEAD and %s cannot be read: no path is judged behind it.", develop)
            return []
        changed = self.git.command(top, "diff", "--name-only", base, develop, "--", *names, check=False)[1]
        listed = set(changed.splitlines())
        found = sorted(name for name in names if any(c == name or c.startswith(name.rstrip("/") + "/") for c in listed))
        self.logger.info("%d of %d paths changed on %s after the base of HEAD.", len(found), len(names), develop)
        return found

    def tasks_of(self, task: str, graph: List[JsonTypes.Object]) -> List[JsonTypes.Object]:
        """Return the tasks of the plan a hand-off is for: the task itself, or each task a fix task is made of.

        Args:
            task (str): The task ID of the hand-off, such as ``K01`` or ``FIX-K01+K02``.
            graph (List[JsonTypes.Object]): The tasks of the plan.

        Returns:
            List[JsonTypes.Object]: The tasks, in the order of the ID, none when one of them is not in the plan.
        """
        self.logger.debug("Tasks of: task %s, %d graph.", task, len(graph))
        by_id = {str(item.get("id")): item for item in graph}
        if task in by_id:
            return [by_id[task]]
        if not task.startswith(self.FIX_PREFIX):
            return []
        parts = task[len(self.FIX_PREFIX) :].split(self.FIX_JOIN)
        return [by_id[part] for part in parts] if parts and all(part in by_id for part in parts) else []

    def judge(
        self, top: Path, ticket: str, task: str, lines: List[List[str]], skipped: Set[str], base_tree: str
    ) -> ScopeVerdict:
        """Judge the files of one hand-off that its task does not list.

        Args:
            top (Path): The ticket's home.
            ticket (str): The ticket ID.
            task (str): The task ID of the hand-off.
            lines (List[List[str]]): The hand-off's ``git diff --name-status`` lines, each split on its tabs.
            skipped (Set[str]): The paths already left out: another open ticket's files, and the derived files.
            base_tree (str): The tree the worker started from.

        Returns:
            ScopeVerdict: The paths added to the task, and those refused with their owner and reason.
        """
        graph = self.plan_tasks(top, ticket)
        mine = self.tasks_of(task, graph)
        verdict = ScopeVerdict()
        if not mine:
            self.logger.debug("The plan of %s does not know %s: its files are not judged.", ticket, task)
            return verdict
        own = [entry for item in mine for entry in self._files(item)]
        others = [item for item in graph if item not in mine]
        new = {line[-1] for line in lines if len(line) > 1 and line[0][:1] in self.NEW_STATUSES}
        folder_of_ticket = self.states.ticket_folder(ticket)
        names = sorted(
            name
            for name in {name for line in lines for name in line[1:]} - skipped
            if not self._covers(folder_of_ticket, name) or self.document_of(ticket, name)
        )
        existing: Optional[Set[str]] = None
        for name in names:
            document = self.document_of(ticket, name)
            if document and name not in own and not any(name in self._files(o) for o in others):
                verdict.refused[name] = ""
                verdict.reasons[name] = self._document_reason(document, ticket, task)
                continue
            if any(self._covers(entry, name) for entry in own):
                continue
            owner = next((str(o.get("id")) for o in others if any(self._covers(e, name) for e in self._files(o))), "")
            if owner and name not in new:
                verdict.sent[name] = owner
                verdict.reasons[name] = f"owned by {owner}, not by {task}: sent to {owner} (TKT-19)"
                continue
            if owner:
                verdict.refused[name] = owner
                verdict.reasons[name] = f"owned by {owner}, not by {task} (TKT-19)"
                continue
            if name not in new:
                guard = self.guards.kind(top, name)
                if guard:
                    verdict.refused[name] = ""
                    verdict.reasons[name] = self._guard_reason(guard, task)
                continue
            if existing is None:
                existing = self._existing_folders(top, base_tree)
            folder = self._deepest_existing(name, existing)
            home = next((item for item in mine if folder in self._folders(item)), None)
            if home is None:
                home = self._marker_task(name, existing, mine, others)
            if home is not None and home not in mine:
                keeper = str(home.get("id"))
                verdict.refused[name] = keeper
                verdict.reasons[name] = f"the package marker of a new folder of {keeper}, not of {task} (TKT-19)"
                continue
            if home is None:
                verdict.refused[name] = ""
                verdict.reasons[name] = f"a new path outside the folders of {task} (TKT-19)"
                continue
            holder = self._holder(top, ticket, name)
            if holder:
                verdict.refused[name] = holder
                verdict.reasons[name] = f"held by the open ticket {holder} (TKT-16)"
                continue
            verdict.added[name] = str(home.get("id"))
        self.logger.info(
            "Judged %s of %s: %d paths added, %d sent to their owner, %d refused.",
            task,
            ticket,
            len(verdict.added),
            len(verdict.sent),
            len(verdict.refused),
        )
        return verdict

    def adopt(self, top: Path, ticket: str, task: str, paths: List[str]) -> ScopeVerdict:
        """Judge the files a task needs that no task of the plan owns, to give them to it (LV-P0-02).

        Args:
            top (Path): The ticket's home.
            ticket (str): The ticket ID.
            task (str): The task that needs them, a fix task of several tasks included (``FIX-K01+K02``), or the fix
                task of a failing file no task owns (``FIX-tests/x/test_a.py``).
            paths (List[str]): The files, relative to the repository, absolute under the home or in a worker worktree.

        Returns:
            ScopeVerdict: Under ``added``, each path given to the task (the first of a fix task's, the fix task itself
                for a failing file's), as the repository names it; under ``refused``, each path another task of the
                plan or another open ticket holds, with it, each guard test no task owns, each document of the ticket
                no task lists, each path outside the repository, as given, each path ``origin/develop`` changed after
                the base of ``HEAD`` (also under ``behind``), each path that is no test for a task that only writes
                tests (also under ``tests_only``), or every path when the plan does not know the task. A path the task
                already lists is in neither. A path another open ticket holds is also under ``held``.

        Notes:
            - **Another open ticket's hold is judged before any guard** (TKT-16, TKT-19, L-221): T9.68's K10 named
              T9.71's new convention test, which failed in the shared checkout on T9.71's unfinished work, and it was
              refused as T9.68's own guard test, which stopped the run for a plan change T9.68 never needed.
        """
        graph = self.plan_tasks(top, ticket)
        mine = self.tasks_of(task, graph)
        failure = None if mine else self._failure_task(top, task, graph)
        if failure is not None:
            self.logger.info("%s is the fix task of a failing file no task owns: its files are judged (TKT-19).", task)
            mine = [failure]
        verdict = ScopeVerdict()
        own = [entry for item in mine for entry in self._files(item)]
        others = [item for item in graph if item not in mine]
        names: Set[str] = set()
        for given in sorted({path.strip() for path in paths if path.strip()}):
            name = self.paths.relative(top, given)
            if name is None:
                verdict.refused[given] = ""
                verdict.reasons[given] = f"outside the repository of {ticket}: no file of it to give to {task} (TKT-19)"
                continue
            names.add(name)
        behind = set(self.changed_on_develop(top, sorted(names))) if mine else set()
        for name in sorted(names):
            if not mine:
                verdict.refused[name] = ""
                verdict.reasons[name] = f"{task} is no task of the plan of {ticket}"
                continue
            document = self.document_of(ticket, name)
            if document and name not in own and not any(name in self._files(o) for o in others):
                verdict.refused[name] = ""
                verdict.reasons[name] = self._document_reason(document, ticket, task)
                continue
            if any(self._covers(entry, name) for entry in own):
                continue
            owner = next((str(o.get("id")) for o in others if any(self._covers(e, name) for e in self._files(o))), "")
            if owner:
                verdict.refused[name] = owner
                verdict.reasons[name] = f"owned by {owner}, which a fix round sends it to (TKT-19)"
                continue
            if name in behind:
                verdict.refused[name] = ""
                verdict.behind[name] = f"{self.git.REMOTE}/{self.git.DEVELOP}"
                verdict.reasons[name] = self._behind_reason(name, ticket, task)
                continue
            holder = self._holder(top, ticket, name)
            if holder:
                verdict.refused[name] = holder
                verdict.held[name] = holder
                verdict.reasons[name] = f"held by the open ticket {holder} (TKT-16)"
                continue
            guard = self.guards.kind(top, name)
            if guard:
                verdict.refused[name] = ""
                verdict.reasons[name] = self._guard_reason(guard, task)
                continue
            writer = (
                mine[0]
                if self.tests.is_test_file(name)
                else next((item for item in mine if item.get("agent") != self.TEST_AGENT), None)
            )
            if writer is None:
                writers = self._writers(name, others)
                verdict.refused[name] = ""
                verdict.tests_only[name] = ", ".join(writers)
                verdict.reasons[name] = self._tests_only_reason(name, task, writers)
                continue
            verdict.added[name] = str(writer.get("id"))
        self.logger.info(
            "Adoption for %s of %s: %d paths given, %d refused.", task, ticket, len(verdict.added), len(verdict.refused)
        )
        return verdict
