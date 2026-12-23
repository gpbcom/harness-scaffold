from __future__ import annotations

# Standard library imports
import json
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Set, Tuple

# First-party imports
from bootstrap_harness.models.json_types import JsonTypes
from bootstrap_harness.plans.models.exceptions import SEPlanError
from bootstrap_harness.plans.models.path_reference import PathReference
from bootstrap_harness.plans.paths.plan_file_globs import PlanFileGlobs
from bootstrap_harness.plans.paths.plan_path_references import PlanPathReferences
from bootstrap_harness.plans.paths.repository_paths import RepositoryPaths
from bootstrap_harness.plans.rendering.plan_reader import PlanReader
from bootstrap_harness.tickets.tree.models.exceptions import SETicketTreeError
from bootstrap_harness.tickets.tree.state.ticket_states import TicketStates


class StalePlanPaths:
    """The check, at the run gate, that an approved plan names no path its prerequisites did not build (TKT-3, TKT-11).

    Attributes:
        DESCRIBING_FILE (str): The file that describes its folder.
        DESCRIBING_FOLDER (str): The folder of the graph that describes its parent folder.
        TICKETS_FOLDER (str): The folder of the tickets' documents, which the workflow writes itself.
        STATE_INTEGRATED (str): The key of a ticket's state that lists its integrated tasks.
        HARNESS_AREAS (Tuple[str, ...]): The folders of the harness and of its tests.
        GENERATED_AREAS (Tuple[str, ...]): The folders of the harness that the product writes into a project it
            scaffolds.
        DESCRIBING_FIELDS (Tuple[str, ...]): The fields of a task that describe its work, rather than run commands
            in the repository.
        PACKAGE_FOLDERS (Tuple[str, ...]): The folders every package holds, which a path relative to its package
            starts with.
        TESTS_FOLDER (str): The folder a test file sits in, at the root or in a package.
        TMP_FIXTURE (str): The pytest fixture of a temporary folder, which a test task that writes its files there
            names in its ``brief`` or its ``interface``.
        reader (PlanReader): Reads the task graph.
        references (PlanPathReferences): Reads the paths a task cites.
        states (TicketStates): Reads the tasks already integrated.
        globs (PlanFileGlobs): Expands the brace groups of a task's files and tells what a glob covers.
        logger (Logger): Logger instance.

    Notes:
        A plan is approved before its prerequisite tickets merge. When ``/ticket-run`` starts it, every prerequisite is
        merged, and a path the plan reads as existing must be in the tree. Four readings of a plan are refused:

        1. A path cited in a task's ``brief``, ``interface`` or ``done_when`` that is not in the tree and that no task
           of the plan creates (none of its ``files`` is it, holds it, or builds under it).
        2. A path the text attributes to another ticket (``T1.06's <path>``) that is not in the tree, even when a task
           of the plan owns it: the prerequisite built something else.
        3. A ``--folder <dir>`` of a ``done_when`` whose folder is not in the tree and in which no task builds anything.
        4. A ``README.md`` or a ``.graphify/`` graph a task owns for a folder that is not in the tree and in which no
           task builds anything: the description of code nobody writes.

        - A task's ``files`` are read through ``PlanFileGlobs``: a brace group is expanded, and a path that a glob of
          the files covers is planned, so it is no stale path (REQ-T06-10). A plan with no glob and no brace is read
          as before (D47).
        - **It runs at the gate only, never when the plan is approved**: at approval the prerequisites' paths
          legitimately do not exist yet.
        - The tasks already integrated (TKT-11) are not read again: their work is in the tree, and a path they
          deleted on purpose is no stale path.
        - The paths of ``docs/tickets/<ID>/`` are the workflow's own documents, written later in the run.
        - A path relative to its package (``tests/api/test_openapi.py`` of a service) counts when a path of the tree
          or of the plan ends with it, and a path git ignores (a build output, a log, a secret) is never refused.
          A path that starts with a folder of ``PACKAGE_FOLDERS`` is read from the root only when its first two
          folders are there (``tests/harness/...``): ``tests/locales`` of a front end is relative to it.
        - **A task of the harness reads the product's paths as the data of its fixtures** (``backend/services/x``
          built in ``tmp_path``): when every file of a task is in ``HARNESS_AREAS``, only the paths it cites in those
          areas are read.
        - **A task of the product reads the harness paths as the files it generates** (the ``FileSpec`` of an
          adapter, ``path=".claude/rules/index.md"``): when no file of a task is in ``HARNESS_AREAS``, a path it
          cites in ``GENERATED_AREAS`` in its ``brief`` or its ``interface`` is not read. Its ``done_when`` still is,
          since a command runs in this repository (T1.06, 2026-12-06).
        - **A task of the product reads the quoted candidates of a collection in its code as data** (the folders the
          engine looks for in a project it scans, ``("docs/specs", "docs/specifications", "specs")``): when no file
          of a task is in ``HARNESS_AREAS``, a path its ``brief`` or its ``interface`` quotes as one of several strings
          of a bracketed collection is not read (T7.01 K10 and K27, 2026-12-19). A path quoted alone
          (``open("docs/x.md")``), cited outside quotes, quoted in a ``done_when`` or quoted by a task of the harness
          is still read.
        - **A task of the product reads the targets of include lines as data** (the parser of ``@path`` lines of an
          AI tool's instruction files, ``See @docs/rules.md.`` gives ``docs/rules.md``): when no file of a task is in
          ``HARNESS_AREAS``, a path its ``brief`` or its ``interface`` writes right after an ``@`` (``@docs/x.md``,
          ``@./docs/x.md``), and the same path written bare in the same text, is not read (T7.02 K10, 2026-12-21).
          A path the text never writes after an ``@``, any path of a ``done_when`` and every path of a task of the
          harness are still read.
        - **A test task of the product reads made-up paths as the data of its fixtures** (a path matcher fed
          ``docs/technical/data/data-model.md``): when every file of a task sits in a ``TESTS_FOLDER`` and none in
          ``HARNESS_AREAS``, a path it cites in its ``brief`` or its ``interface`` is not refused when its parent folder
          is not in the tree and no task of the plan builds anything in it (T5.22 K04, 2026-12-18).
        - **A test task of the product that writes its files in ``tmp_path`` reads every path as its fixtures' data**
          (a kind of file fed ``docs/guide.md``): when such a task names ``TMP_FIXTURE`` in its ``brief`` or its
          ``interface``, a path it cites there is not refused, whatever its parent folder, unless it is the target of
          a Markdown link (``[UC-F4-10](docs/specs/...)``), which cites a page (T3.35 K05, 2026-12-18).
        - **A task of the product reads the files of a layout its code reads as that project's data** (a reader of
          BMAD projects, ``class BmadReader: FOLDER = "docs"; marker: docs/prd.md is a file``): when no file of a task
          is in ``HARNESS_AREAS``, a path its ``brief`` or its ``interface`` cites after a constant of code assigned
          the path's first folder, as one quoted name, in the same paragraph, is not read, unless that folder is one of
          ``PACKAGE_FOLDERS``, where the product's own code lives, or the path is attributed to another ticket
          (T7.11 K07 and K08, 2026-12-22). A page cited in another paragraph or before the assignment, any path of a
          ``done_when`` and every path of a task of the harness are still read.
        - **A test task of the product reads the items of an inline list of inputs as data** (the cases of a path
          predicate, ``these are not: `graphify.py`, `src/graphify/x.py`, `docs/.graphify-notes.md` ``): when every file
          of a task sits in a ``TESTS_FOLDER`` and none in ``HARNESS_AREAS``, a path its ``brief`` or its ``interface``
          writes as a whole item of an ``enumerated`` list, which mixes it with a bare name, is not read (T5.12 K08,
          2026-12-22). A list of paths only, a ``done_when`` and a task that owns code are still read.
        - Those readings are kept narrow, so that a real stale citation is still refused: a missing page of a folder
          that exists (a renamed page), cited by a test task that writes nothing in ``tmp_path`` or cited as a link,
          a path attributed to another ticket, a ``--folder`` of a ``done_when``, any path of the ``done_when`` (its
          commands run in this repository) and every path of a task that owns a file outside the tests. A
          prerequisite that built something else leaves its folder in the tree, or a task of the plan builds in it;
          sample data names folders that nobody builds, or sits in ``tmp_path``.
    """

    DESCRIBING_FILE: ClassVar[str] = "README.md"
    DESCRIBING_FOLDER: ClassVar[str] = ".graphify"
    TICKETS_FOLDER: ClassVar[str] = "docs/tickets"
    STATE_INTEGRATED: ClassVar[str] = "integrated"
    HARNESS_AREAS: ClassVar[Tuple[str, ...]] = (".claude", ".github", "tests/harness", "tests/ci", "tests/convention")
    GENERATED_AREAS: ClassVar[Tuple[str, ...]] = (".claude", ".github")
    DESCRIBING_FIELDS: ClassVar[Tuple[str, ...]] = ("brief", "interface")
    PACKAGE_FOLDERS: ClassVar[Tuple[str, ...]] = ("conf", "src", "tests", "e2e")
    TESTS_FOLDER: ClassVar[str] = "tests"
    TMP_FIXTURE: ClassVar[str] = "tmp_path"

    def __init__(
        self,
        reader: Optional[PlanReader] = None,
        references: Optional[PlanPathReferences] = None,
        states: Optional[TicketStates] = None,
        globs: Optional[PlanFileGlobs] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the check.

        Args:
            reader (Optional[PlanReader]): Reads the task graph. Defaults to a new one.
            references (Optional[PlanPathReferences]): Reads the paths a task cites. Defaults to a new one.
            states (Optional[TicketStates]): Reads the tasks already integrated. Defaults to a new one.
            globs (Optional[PlanFileGlobs]): Reads the globs of a task's files. Defaults to a new one.
            logger (Optional[Logger]): Logger instance.
        """
        self.reader = reader if reader else PlanReader()
        self.references = references if references else PlanPathReferences()
        self.states = states if states else TicketStates()
        self.globs = globs if globs else PlanFileGlobs()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _entries(self, task: JsonTypes.Object) -> List[str]:
        """Return the paths a task owns, without their trailing slash.

        Args:
            task (JsonTypes.Object): The task.

        Returns:
            List[str]: The paths.
        """
        files = task.get("files")
        if not isinstance(files, list):
            self.logger.debug("Task %s lists no files.", task.get("id", "?"))
            return []
        entries = [
            expanded.strip().rstrip("/")
            for name in files
            if isinstance(name, str)
            for expanded in self.globs.expand(name.strip())
            if expanded.strip().rstrip("/")
        ]
        self.logger.debug("Task %s owns %d paths.", task.get("id", "?"), len(entries))
        return entries

    def _described_folder(self, entry: str) -> Optional[str]:
        """Return the folder a ``README.md`` or a ``.graphify`` graph describes, or ``None`` for another path.

        Args:
            entry (str): A path a task owns.

        Returns:
            Optional[str]: The folder described, ``""`` for the root.
        """
        parts = entry.split("/")
        if parts[-1] == self.DESCRIBING_FILE:
            self.logger.debug("%s describes a folder: its own.", entry)
            return "/".join(parts[:-1])
        if self.DESCRIBING_FOLDER in parts:
            self.logger.debug("%s is in a folder of graphs.", entry)
            return "/".join(parts[: parts.index(self.DESCRIBING_FOLDER)])
        return None

    def _tails(self, entry: str) -> List[str]:
        """Return a path and each of its trailing parts (``a/b/c``, ``b/c``, ``c``).

        Args:
            entry (str): The path.

        Returns:
            List[str]: The path, then its trailing parts.
        """
        parts = entry.split("/")
        tails = ["/".join(parts[start:]) for start in range(len(parts))]
        self.logger.debug("%s has %d trailing parts.", entry, len(tails))
        return tails

    def _builds_in(self, folder: str, entries: List[str]) -> bool:
        """Tell whether a task of the plan builds something in a folder: a path under it that describes nothing.

        Args:
            folder (str): The folder.
            entries (List[str]): Every path the plan's tasks own.

        Returns:
            bool: ``True`` when a path under the folder is code, data or a folder of them.
        """
        return any(
            self._described_folder(entry) is None and (entry == folder or entry.startswith(folder + "/"))
            for entry in entries
        )

    def _planned(self, path: str, entries: List[str]) -> bool:
        """Tell whether the plan creates a path: a task owns it or a folder that holds it, or builds under it.

        Args:
            path (str): The path, from the root or relative to a package.
            entries (List[str]): Every path the plan's tasks own.

        Returns:
            bool: ``True`` when a task of the plan creates it.
        """
        for entry in entries:
            if self.globs.covers(entry, path):
                self.logger.debug("%s is planned: a glob of a task covers it.", path)
                return True
            for tail in self._tails(entry):
                if tail == path or path.startswith(tail + "/"):
                    self.logger.debug("%s is planned: a task owns it.", path)
                    return True
                if tail.startswith(path + "/") and self._described_folder(entry) is None:
                    self.logger.debug("%s is planned: a task builds under it.", path)
                    return True
        self.logger.debug("%s is planned by no task.", path)
        return False

    def _in_harness(self, path: str) -> bool:
        """Tell whether a path is in the harness or in its tests.

        Args:
            path (str): The path.

        Returns:
            bool: ``True`` when it is in one of ``HARNESS_AREAS``.
        """
        return any(path == area or path.startswith(area + "/") for area in self.HARNESS_AREAS)

    def _generated(self, reference: PathReference, product: bool) -> bool:
        """Tell whether a product task cites a path as a file the product writes into a project it scaffolds.

        Args:
            reference (PathReference): The cited path.
            product (bool): Whether no file of the task is in the harness.

        Returns:
            bool: ``True`` when the path is in ``GENERATED_AREAS`` and cited in a field of ``DESCRIBING_FIELDS``.
        """
        generated = (
            product
            and reference.field in self.DESCRIBING_FIELDS
            and any(reference.path == area or reference.path.startswith(area + "/") for area in self.GENERATED_AREAS)
        )
        if generated:
            self.logger.debug("%s is a file the product writes: not read.", reference.path)
        return generated

    def _candidate(self, reference: PathReference, product: bool) -> bool:
        """Tell whether a product task quotes a path as one candidate of a collection in its code.

        Args:
            reference (PathReference): The cited path.
            product (bool): Whether no file of the task is in the harness.

        Returns:
            bool: ``True`` when the path is ``listed`` and cited in a field of ``DESCRIBING_FIELDS``.
        """
        candidate = product and reference.listed and reference.field in self.DESCRIBING_FIELDS
        if candidate:
            self.logger.debug("%s is one quoted candidate of a collection in code: not read.", reference.path)
        return candidate

    def _include_target(self, reference: PathReference, product: bool) -> bool:
        """Tell whether a product task cites a path as the target of an include line, data of the parser it specifies.

        Args:
            reference (PathReference): The cited path.
            product (bool): Whether no file of the task is in the harness.

        Returns:
            bool: ``True`` when the path is ``included`` and cited in a field of ``DESCRIBING_FIELDS``.
        """
        target = product and reference.included and reference.field in self.DESCRIBING_FIELDS
        if target:
            self.logger.debug("%s is the target of an include line, data of a parser: not read.", reference.path)
        return target

    def _layout_file(self, reference: PathReference, product: bool) -> bool:
        """Tell whether a product task cites a path as a file of the layout of a project its code reads.

        Args:
            reference (PathReference): The cited path.
            product (bool): Whether no file of the task is in the harness.

        Returns:
            bool: ``True`` when the path is ``layout``, cited in a field of ``DESCRIBING_FIELDS``, attributed to no
            ticket, and its first folder is none of ``PACKAGE_FOLDERS``.
        """
        layout = (
            product
            and reference.layout
            and reference.field in self.DESCRIBING_FIELDS
            and not reference.attributed_to
            and reference.path.split("/", 1)[0] not in self.PACKAGE_FOLDERS
        )
        if layout:
            self.logger.debug("%s is a file of a layout the code reads in a project: not read.", reference.path)
        return layout

    def _example_input(self, reference: PathReference, test_task: bool) -> bool:
        """Tell whether a test task of the product writes a path as one input of an inline list of its cases.

        Args:
            reference (PathReference): The cited path.
            test_task (bool): Whether every file of the task is a test file of the product.

        Returns:
            bool: ``True`` when the path is ``enumerated``, cited in a field of ``DESCRIBING_FIELDS`` and attributed to
            no ticket.
        """
        example = (
            test_task
            and reference.enumerated
            and reference.field in self.DESCRIBING_FIELDS
            and not reference.attributed_to
        )
        if example:
            self.logger.debug("%s is one input of a test's inline list of cases: not read.", reference.path)
        return example

    def _in_tests(self, entry: str) -> bool:
        """Tell whether a path a task owns is a test file: one of its folders is ``TESTS_FOLDER``.

        Args:
            entry (str): A path a task owns.

        Returns:
            bool: ``True`` when it sits in a folder of tests, at the root or in a package.
        """
        return self.TESTS_FOLDER in entry.split("/")[:-1]

    def _writes_in_tmp_path(self, task: JsonTypes.Object) -> bool:
        """Tell whether a task says it writes its files in ``tmp_path``: its ``brief`` or ``interface`` names it.

        Args:
            task (JsonTypes.Object): The task.

        Returns:
            bool: ``True`` when a field of ``DESCRIBING_FIELDS`` holds ``TMP_FIXTURE``.
        """
        writes = any(self.TMP_FIXTURE in json.dumps(task.get(field, "")) for field in self.DESCRIBING_FIELDS)
        self.logger.debug("Task %s writes its files in %s: %s.", task.get("id", "?"), self.TMP_FIXTURE, writes)
        return writes

    def _fixture_data(
        self,
        reference: PathReference,
        test_task: bool,
        entries: List[str],
        paths: RepositoryPaths,
        in_tmp_path: bool = False,
    ) -> bool:
        """Tell whether a test task of the product cites a made-up path as the data of its fixtures.

        Args:
            reference (PathReference): The cited path, not in the tree and planned by no task.
            test_task (bool): Whether every file of the task is a test file of the product.
            entries (List[str]): Every path the plan's tasks own.
            paths (RepositoryPaths): The tree.
            in_tmp_path (bool): Whether the task says it writes its files in ``tmp_path``.

        Returns:
            bool: ``True`` when the path is cited in a field of ``DESCRIBING_FIELDS`` and either the task writes in
            ``tmp_path`` and the path is the target of no link, or its parent folder is not in the tree and no task
            of the plan builds anything in it.
        """
        if not test_task or reference.field not in self.DESCRIBING_FIELDS:
            return False
        if in_tmp_path and not reference.linked:
            self.logger.debug("%s is cited by a test task writing in tmp_path: its fixtures' data.", reference.path)
            return True
        parent = reference.path.rsplit("/", 1)[0]
        fixture = not paths.exists(parent) and not self._builds_in(parent, entries)
        if fixture:
            self.logger.debug("%s names a folder nobody builds: the data of a test task's fixtures.", reference.path)
        return fixture

    def _relative_to_a_package(self, path: str, paths: RepositoryPaths) -> bool:
        """Tell whether a path reads as relative to a package rather than to the root (``tests/locales``).

        Args:
            path (str): The path.
            paths (RepositoryPaths): The tree.

        Returns:
            bool: ``True`` when it starts with a folder of ``PACKAGE_FOLDERS`` and its first two folders are not at
            the root.
        """
        parts = path.split("/")
        relative = parts[0] in self.PACKAGE_FOLDERS and not paths.exists("/".join(parts[:2]))
        self.logger.debug("%s is relative to a package: %s.", path, relative)
        return relative

    def _integrated(self, root: Path, ticket: str) -> Set[str]:
        """Return the tasks of the ticket already integrated, or none when no state can be read.

        Args:
            root (Path): The checkout.
            ticket (str): The ticket ID.

        Returns:
            Set[str]: The task IDs.
        """
        try:
            state = self.states.load_state(root, ticket)
        except (SETicketTreeError, OSError, ValueError) as error:
            self.logger.debug("No state of %s to read: %s.", ticket, type(error).__name__)
            return set()
        return set(self.states.current_ids(root, ticket, state)) if self.STATE_INTEGRATED in state else set()

    def _reference_problem(
        self,
        reference: PathReference,
        entries: List[str],
        paths: RepositoryPaths,
        own_folder: str,
        test_task: bool = False,
        in_tmp_path: bool = False,
    ) -> Optional[str]:
        """Return why one cited path is stale, or ``None`` when the plan may read it as it does.

        Args:
            reference (PathReference): The cited path.
            entries (List[str]): Every path the plan's tasks own.
            paths (RepositoryPaths): The tree.
            own_folder (str): The ticket's own folder of documents.
            test_task (bool): Whether every file of the citing task is a test file of the product.
            in_tmp_path (bool): Whether the citing task says it writes its files in ``tmp_path``.

        Returns:
            Optional[str]: The problem, without the task.
        """
        path = reference.path
        if path == own_folder or path.startswith(own_folder + "/") or paths.exists(path) or paths.ends_a_path(path):
            return None
        if self._relative_to_a_package(path, paths) or paths.ignored(path):
            return None
        where = f"its {reference.field}"
        self.logger.debug("%s is cited by %s and does not exist.", path, where)
        if reference.folder_argument:
            if self._builds_in(path, entries):
                return None
            return (
                f"{where} runs a command on the folder {path}, which does not exist and in which no task of the "
                "plan builds anything."
            )
        if reference.attributed_to:
            self.logger.debug("%s is attributed to another ticket.", path)
            return (
                f"{where} reads {path} as {reference.attributed_to}'s, but it does not exist: "
                f"{reference.attributed_to} built something else."
            )
        if self._planned(path, entries) or self._fixture_data(reference, test_task, entries, paths, in_tmp_path):
            return None
        self.logger.debug("%s is stale: no task creates it.", path)
        return f"{where} cites {path}, which does not exist and which no task of the plan creates."

    ############################
    # Publicly Exposed Methods #
    ############################

    def check_tasks(
        self, tasks: List[JsonTypes.Object], ticket: str, paths: RepositoryPaths, skipped: Set[str]
    ) -> List[str]:
        """Return the stale paths of a task graph, one problem per task and path.

        Args:
            tasks (List[JsonTypes.Object]): The tasks of the plan.
            ticket (str): The plan's ticket.
            paths (RepositoryPaths): The tree the plan is read against.
            skipped (Set[str]): The tasks not to read, already integrated.

        Returns:
            List[str]: The problems, each starting with its task, in the order of the tasks.
        """
        entries = [entry for task in tasks for entry in self._entries(task)]
        roots = paths.roots() | {entry.split("/", 1)[0] for entry in entries}
        own_folder = f"{self.TICKETS_FOLDER}/{ticket}"
        problems: List[str] = []
        for task in tasks:
            task_id = str(task.get("id", "?"))
            if task_id in skipped:
                continue
            seen: Set[Tuple[str, str]] = set()
            owned = self._entries(task)
            harness = bool(owned) and all(self._in_harness(entry) for entry in owned)
            product = bool(owned) and not any(self._in_harness(entry) for entry in owned)
            test_task = product and all(self._in_tests(entry) for entry in owned)
            in_tmp_path = test_task and self._writes_in_tmp_path(task)
            for reference in self.references.references(task, ticket, roots):
                if harness and not self._in_harness(reference.path):
                    continue
                if (
                    self._generated(reference, product)
                    or self._candidate(reference, product)
                    or self._include_target(reference, product)
                    or self._layout_file(reference, product)
                    or self._example_input(reference, test_task)
                ):
                    continue
                problem = self._reference_problem(reference, entries, paths, own_folder, test_task, in_tmp_path)
                if problem and (reference.path, reference.field) not in seen:
                    seen.add((reference.path, reference.field))
                    problems.append(f"{task_id}: {problem}")
            for entry in self._entries(task):
                folder = self._described_folder(entry)
                if not folder or paths.exists(folder) or self._builds_in(folder, entries):
                    continue
                problems.append(
                    f"{task_id}: owns {entry}, which describes the folder {folder}, but that folder does not exist "
                    "and no task of the plan builds anything in it."
                )
        self.logger.info("Read %d tasks of %s against the tree: %d stale paths.", len(tasks), ticket, len(problems))
        return problems

    def check_plan(self, root: Path, ticket: str) -> List[str]:
        """Return the stale paths of a ticket's ``PLAN.md`` against the checkout it lives in.

        Args:
            root (Path): The root of the checkout.
            ticket (str): The ticket ID.

        Returns:
            List[str]: The problems, each starting with its task, or the one problem that the plan cannot be read.
        """
        path = root / self.TICKETS_FOLDER / ticket / "PLAN.md"
        if not path.is_file():
            self.logger.info("No plan at %s.", path)
            return [f"file not found: {path.name!r}."]
        try:
            _, tasks = self.reader.read_graph(path.read_text(encoding="utf-8"))
        except SEPlanError as error:
            self.logger.info("The plan of %s cannot be read.", ticket)
            return [f"the plan cannot be read: {error}."]
        skipped = self._integrated(root, ticket)
        if skipped:
            self.logger.debug("Tasks of %s already integrated, not read: %s.", ticket, json.dumps(sorted(skipped)))
        return self.check_tasks(tasks, ticket, RepositoryPaths(root), skipped)
