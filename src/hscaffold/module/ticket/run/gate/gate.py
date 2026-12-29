from __future__ import annotations

# Standard library imports
import re
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Pattern

# First-party imports
from hscaffold.core.git.process.process import GitProcess
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.extension.adapter.ai.tool import AiToolAdapter
from hscaffold.model.engine.orchestrator.run.graph.task.task import PlanTask
from hscaffold.module.ticket.agent.agent import TicketAgent
from hscaffold.module.ticket.exception import SETicketToolMissing
from hscaffold.module.ticket.flow import TicketFlow
from hscaffold.module.ticket.plan.approval.gate import PlanApprovalGate
from hscaffold.module.ticket.plan.document.document import TicketPlanFile
from hscaffold.module.ticket.run.document.document import TicketDocumentGuard
from hscaffold.module.ticket.run.exception import SETicketRunPathMissing


class TicketRunGate(TicketFlow):
    """What a run meets before any agent starts: the approval, paths, documents and tool (UC-F5-04, BR-F5-01).

    Attributes:
        CODE_SPAN (ClassVar[Pattern[str]]): An inline Markdown code span, its text in the first group.
        FILE_NAME (ClassVar[Pattern[str]]): The last segment of a cited file: a name, a dot and a suffix.
        NO_PATH (ClassVar[Pattern[str]]): A character no cited path holds, whitespace included.
        LINK (ClassVar[Pattern[str]]): A Markdown link, its target in the first group.
        SCHEME (ClassVar[Pattern[str]]): The start of a web address or a mail link.
        adapter (Optional[AiToolAdapter]): The adapter given, or ``None`` to load the first configured tool.
        logger (Logger): The logger of the gate.

    Notes:
        - The steps run in order and the first failure stops the run, with an error that names the step.
        - A path is read from the links of a brief and from its code spans, so a path cited without a link is
          checked too.
        - A path is found when it is in the tree, a task creates it or builds a file below it, or it is the trailing
          part of a task's file, as a path written from a package. A test task may also cite the data its fixtures make.
        - The check drops the paths git ignores, since they are made where the work runs and never committed.
        - No task may be given a document of the ticket its plan entry does not list (REQ-T06-30 criterion 6).
        - The approval gate already refuses a graph in which two tasks of one wave own one file: it is not checked
          again here.
        - **The start rule (T5.11) and the verified assignee (T5.23) are other tickets and are not checked here.**
        - Nothing is written by the paths, the documents and the tool steps.
    """

    CODE_SPAN: ClassVar[Pattern[str]] = re.compile(r"`+([^`]+)`+")
    FILE_NAME: ClassVar[Pattern[str]] = re.compile(r"[^/]+\.[A-Za-z0-9]+")
    NO_PATH: ClassVar[Pattern[str]] = re.compile(r"""[\s*?<>|"'(){}\[\]$=,;]""")
    LINK: ClassVar[Pattern[str]] = re.compile(r"\[[^\]]*\]\(\s*<?([^)\s>]+)>?(?:\s+[\"'][^)]*[\"'])?\s*\)")
    SCHEME: ClassVar[Pattern[str]] = re.compile(r"^[A-Za-z][A-Za-z0-9+.-]*:")

    def __init__(
        self,
        root: Path,
        console: Optional[TerminalConsole] = None,
        adapter: Optional[AiToolAdapter] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the gate.

        Args:
            root (Path): The project root.
            console (Optional[TerminalConsole]): The console to use, a new one when ``None``.
            adapter (Optional[AiToolAdapter]): The adapter that runs the agents, the first configured tool when
                ``None``.
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        super().__init__(root, console)
        self.adapter = adapter
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _target(self, link: str) -> str:
        """Read the path a link target points to.

        Args:
            link (str): The target of a Markdown link.

        Returns:
            str: The path with its fragment and query removed, empty for a web address, a mail link or a bare
                fragment.
        """
        if self.SCHEME.match(link):
            self.logger.debug("Left out the link to a web address or a mail address.")
            return ""
        return link.partition("#")[0].partition("?")[0].strip()

    def _reads_as_path(self, span: str) -> bool:
        """Say whether the text of a code span reads as a path.

        Args:
            span (str): The text of the code span.

        Returns:
            bool: ``True`` when it holds a ``/``, no character of ``NO_PATH`` and no scheme, and ends with ``/`` or
                with a file name.
        """
        if "/" not in span or self.NO_PATH.search(span) or self.SCHEME.match(span):
            self.logger.debug("Left out a code span that reads as no path.")
            return False
        return span.endswith("/") or self.FILE_NAME.fullmatch(span.rpartition("/")[2]) is not None

    def _builds(self, folder: str, tasks: List[PlanTask]) -> bool:
        """Say whether a task of the plan builds a file below a folder.

        Args:
            folder (str): The folder, with no leading ``./`` and no trailing ``/``.
            tasks (List[PlanTask]): The tasks of the plan.

        Returns:
            bool: ``True`` when a task's file sits below it, a ``README.md`` and a file of a ``.graphify/`` folder
                left aside.
        """
        self.logger.debug("Looking for a file built below %s.", folder)
        for task in tasks:
            for file in task.files:
                built = file.removeprefix("./")
                parts = built.split("/")
                if built.startswith(f"{folder}/") and parts[-1] != "README.md" and ".graphify" not in parts[:-1]:
                    return True
        return False

    def _trails(self, wanted: str, tasks: List[PlanTask]) -> bool:
        """Say whether a path is written from a package: a trailing part of a task's file, or below one.

        Args:
            wanted (str): The path, with no leading ``./`` and no trailing ``/``.
            tasks (List[PlanTask]): The tasks of the plan.

        Returns:
            bool: ``True`` when it is a whole trailing part of a file of a task, or below such a part.
        """
        self.logger.debug("Looking for %s among the trailing parts of the task files.", wanted)
        for task in tasks:
            for file in task.files:
                parts = file.removeprefix("./").rstrip("/").split("/")
                for start in range(1, len(parts)):
                    trailing = "/".join(parts[start:])
                    if wanted == trailing or wanted.startswith(f"{trailing}/"):
                        return True
        return False

    def _fixture(self, task: PlanTask, target: str, folder: Path, tasks: List[PlanTask]) -> bool:
        """Say whether a cited path reads as data that the fixtures of a test task make.

        Args:
            task (PlanTask): The task that cites the path.
            target (str): The cited path.
            folder (Path): The folder of the ticket.
            tasks (List[PlanTask]): The tasks of the plan.

        Returns:
            bool: ``True`` when every file of the task sits below a ``tests`` folder, and its brief or interface names
                ``tmp_path``, or the parent folder of the path is not in the tree and no task builds in it.
        """
        if not task.files or not all("tests" in file.split("/")[:-1] for file in task.files):
            self.logger.debug("The task %s is no test task.", task.id)
            return False
        if "tmp_path" in task.brief or "tmp_path" in task.interface:
            self.logger.debug("The task %s makes its data in tmp_path.", task.id)
            return True
        parent = target.removeprefix("./").rstrip("/").rpartition("/")[0]
        return not ((self.root / parent).is_dir() or (folder / parent).is_dir() or self._builds(parent, tasks))

    def _owned(self, target: str, tasks: List[PlanTask]) -> bool:
        """Say whether the tasks of the plan account for a path.

        Args:
            target (str): The path.
            tasks (List[PlanTask]): The tasks of the plan.

        Returns:
            bool: ``True`` when it is a file of a task or below one, a folder a task builds a file in, or a path
                written from a package of a task's file.
        """
        wanted = target.removeprefix("./").rstrip("/")
        self.logger.debug("Looking for %s among the files of %d tasks.", wanted, len(tasks))
        for task in tasks:
            for file in task.files:
                owned = file.removeprefix("./").rstrip("/")
                if wanted == owned or wanted.startswith(owned + "/"):
                    return True
        return self._builds(wanted, tasks) or self._trails(wanted, tasks)

    ############################
    # Publicly Exposed Methods #
    ############################

    def cited_paths(self, brief: str) -> List[str]:
        """List the paths a brief cites in its code spans.

        Args:
            brief (str): The brief of a task.

        Returns:
            List[str]: The code spans that read as a path, in the order of the brief and once each.
        """
        spans = [span for span in self.CODE_SPAN.findall(brief) if self._reads_as_path(span)]
        cited = list(dict.fromkeys(spans))
        self.logger.debug("Found %d cited paths in a brief.", len(cited))
        return cited

    def missing_paths(self, ticket_id: str, tasks: List[PlanTask]) -> List[str]:
        """List the paths the briefs link to or cite that are not in the tree and that the tasks do not account for.

        Args:
            ticket_id (str): The ID of the ticket.
            tasks (List[PlanTask]): The tasks of the plan.

        Returns:
            List[str]: One ``<task id>: <path>`` per missing path, once each, the links of a task before its cited
                paths, a path being found from the project root or from the folder of the ticket.

        Notes:
            - A path the tasks account for is left out, and so is a cited, unlinked path that reads as data of a test
              task's fixtures.
        """
        folder = self.folder(ticket_id)
        missing: List[str] = []
        for task in tasks:
            links = [self._target(link) for link in self.LINK.findall(task.brief)]
            cited = [
                path
                for path in self.cited_paths(task.brief)
                if path not in links and not self._fixture(task, path, folder, tasks)
            ]
            for target in links + cited:
                if not target:
                    continue
                if (self.root / target).exists() or (folder / target).exists() or self._owned(target, tasks):
                    continue
                text = f"{task.id}: {target}"
                if text not in missing:
                    missing.append(text)
        self.logger.debug("Found %d missing paths in the briefs of %s.", len(missing), ticket_id)
        return missing

    async def ignored(self, paths: List[str]) -> List[str]:
        """List the paths that git ignores.

        Args:
            paths (List[str]): The paths, from the project root.

        Returns:
            List[str]: The ignored paths, in their order.

        Raises:
            SEGitError: When git is missing, cannot start or times out.

        Notes:
            - Any exit code of ``git check-ignore`` but 0 means not ignored, outside a repository too.
        """
        git = GitProcess()
        ignored: List[str] = []
        for path in paths:
            exit_code, _ = await git.probe(["check-ignore", "-q", "--", path], self.root)
            if exit_code == 0:
                ignored.append(path)
        self.logger.debug("Git ignores %d of %d paths.", len(ignored), len(paths))
        return ignored

    async def check(self, ticket_id: str) -> AiToolAdapter:
        """Pass the approval, the paths, the documents and the tool, in that order.

        Args:
            ticket_id (str): The ID of the ticket.

        Returns:
            AiToolAdapter: The adapter that runs the agents.

        Raises:
            SETicketIdInvalid: When the ID is not valid.
            SETicketConfigRefused: When ``harness.yaml`` cannot be used.
            SETicketModuleOff: When the tickets module is off.
            SETicketPlanMissing: When the ticket has no plan.
            SETicketPlanNotApproved: When the person has not approved the plan.
            SETicketPlanStale: When the plan changed after its view.
            SETicketPlanUnreadable: When the plan cannot be read.
            SETicketRunPathMissing: When a brief links or cites a path that does not exist, that the tasks do not
                account for and that git does not ignore.
            SEGitError: When git is missing, cannot start or times out while a missing path is asked about.
            SETicketRunDocumentClaimed: When the files of a task would give it a document of the ticket its plan
                entry does not list.
            SETicketToolMissing: When no tool is configured, or the tool is not installed or has no headless mode.
        """
        identifier = self.ticket_id(ticket_id)
        await PlanApprovalGate(self.root, self.console).check(identifier)
        tasks = TicketPlanFile(self.folder(identifier)).tasks()
        missing = self.missing_paths(identifier, tasks)
        ignored = await self.ignored([entry.partition(": ")[2] for entry in missing])
        missing = [entry for entry in missing if entry.partition(": ")[2] not in ignored]
        if missing:
            self.logger.error("The plan of %s names %d paths that do not exist.", identifier, len(missing))
            raise SETicketRunPathMissing(
                f"The plan of {identifier} links or cites paths that do not exist: {', '.join(missing)}.",
                "Correct the plan, then approve it again.",
            )
        guard = TicketDocumentGuard(identifier, self.relative(self.folder(identifier)))
        for task in tasks:
            guard.check(task, task.files)
        self.logger.debug("Checked the documents of %s against the files of %d tasks.", identifier, len(tasks))
        config = self.harness()
        adapter = self.adapter if self.adapter is not None else TicketAgent(self.root).adapter_for(config)
        availability = await adapter.check_available()
        if not availability.installed:
            self.logger.error("The tool %s is not installed.", adapter.ID)
            raise SETicketToolMissing(
                f"The tool {adapter.ID} is not installed.",
                "Install it, or list another tool in ai-tools of harness.yaml.",
            )
        if not availability.headless:
            self.logger.error("The tool %s has no headless mode.", adapter.ID)
            raise SETicketToolMissing(
                f"The tool {adapter.ID} has no headless mode.",
                "Use a tool that runs without a person, and list it in ai-tools of harness.yaml.",
            )
        self.logger.info("The run of %s passed its gate with the tool %s.", identifier, adapter.ID)
        return adapter
