from __future__ import annotations

# Standard library imports
from fnmatch import fnmatchcase
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Tuple

# First-party imports
from hscaffold.core.config.app.file import AppConfigFile
from hscaffold.engine.orchestrator.run.graph.graph import TaskGraph
from hscaffold.model.engine.orchestrator.run.graph.enums import AgentRole
from hscaffold.model.engine.orchestrator.run.graph.task.task import PlanTask
from hscaffold.model.module.ticket.plan.catalog.catalog import PlanQuestionCatalog
from hscaffold.model.module.ticket.plan.question.enums import PlanQuestionAnswer, PlanQuestionKind
from hscaffold.model.module.ticket.plan.question.question import PlanQuestion
from hscaffold.module.document.heading.heading import DocumentHeading
from hscaffold.module.ticket.flow import TicketFlow
from hscaffold.module.ticket.opening.check.check import TicketCheck
from hscaffold.module.ticket.plan.arrangement.arrangement import PlanArrangement


class PlanQuestionDetection:
    """Find the questions a plan raises: what it seems to miss, never a refusal (BR-F5-14, D47).

    Attributes:
        SECTION (ClassVar[str]): The section of ``app.yaml`` that holds the patterns.
        DOCS_FOLDER (ClassVar[str]): The folder where the existing data model pages are looked for.
        LEFT_OUT (ClassVar[Tuple[str, ...]]): The sections of ``TICKET.md`` that state no requirement.
        OPTIONS (ClassVar[Dict[PlanQuestionKind, List[PlanQuestionAnswer]]]): The answers offered for each kind.
        FINDINGS (ClassVar[Dict[PlanQuestionKind, str]]): The sentence of each kind.
        root (Path): The project root.
        app_config (AppConfigFile): The reader of ``app.yaml``.
        heading (DocumentHeading): Compares headings by their words.
        catalog(PlanQuestionCatalog): The patterns to match the files against.
        logger (Logger): The logger of the class.

    Notes:
        - It only reads, and it refuses nothing.
        - The patterns are matched against ``/`` and the path, in lower case, with ``/`` for every backslash.
    """

    SECTION: ClassVar[str] = "plan-questions"
    DOCS_FOLDER: ClassVar[str] = "docs"
    LEFT_OUT: ClassVar[Tuple[str, ...]] = ("## Out of scope", "## Assumptions")
    OPTIONS: ClassVar[Dict[PlanQuestionKind, List[PlanQuestionAnswer]]] = {
        PlanQuestionKind.REQUIREMENT: [
            PlanQuestionAnswer.ADD_TASK,
            PlanQuestionAnswer.ADD_COVERS,
            PlanQuestionAnswer.KEEP,
            PlanQuestionAnswer.OTHER,
        ],
        PlanQuestionKind.DATA_MODEL: [
            PlanQuestionAnswer.CHANGE_FILE,
            PlanQuestionAnswer.KEEP,
            PlanQuestionAnswer.OTHER,
        ],
        PlanQuestionKind.COMPOSE_FILE: [
            PlanQuestionAnswer.CHANGE_FILE,
            PlanQuestionAnswer.KEEP,
            PlanQuestionAnswer.OTHER,
        ],
    }
    FINDINGS: ClassVar[Dict[PlanQuestionKind, str]] = {
        PlanQuestionKind.REQUIREMENT: "No task covers {subject}.",
        PlanQuestionKind.DATA_MODEL: "{tasks} changes storage ({subject}) and no task changes the data model page.",
        PlanQuestionKind.COMPOSE_FILE: (
            "{tasks} changes an image or a chart ({subject}) and no task changes the Compose file."
        ),
    }

    def __init__(
        self,
        root: Path,
        catalog: Optional[PlanQuestionCatalog] = None,
        app_config: Optional[AppConfigFile] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the detection.

        Args:
            root (Path): The project root.
            catalog(Optional[PlanQuestionCatalog]): The patterns, read from ``app.yaml`` when ``None``.
            app_config (Optional[AppConfigFile]): The reader of ``app.yaml``, a new one when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        self.root = root
        self.logger = logger if logger else getLogger(__name__)
        self.app_config = app_config if app_config else AppConfigFile()
        self.heading = DocumentHeading()
        self.catalog = catalog if catalog else self.read_catalog()

    ############################
    # Internal Helpers Methods #
    ############################

    def _left_out(self, text: str) -> str:
        """Drop the sections that state no requirement.

        Args:
            text (str): The text of ``TICKET.md``.

        Returns:
            str: The text without those sections, each from its heading to the next ``## `` heading.
        """
        kept: List[str] = []
        skipping = False
        for line in text.splitlines():
            if line.startswith("## "):
                skipping = any(self.heading.same(line, left) for left in self.LEFT_OUT)
            if not skipping:
                kept.append(line)
        self.logger.debug("Kept %d of the lines of the ticket.", len(kept))
        return "\n".join(kept)

    def _changed(self, tasks: List[PlanTask], patterns: List[str]) -> Tuple[List[str], List[str]]:
        """Find the paths that code tasks change among the patterns, and the tasks that own them.

        Args:
            tasks (List[PlanTask]): The tasks of the plan.
            patterns (List[str]): The patterns to match.

        Returns:
            Tuple[List[str], List[str]]: The matching paths, sorted, and the task ids, in plan order.
        """
        paths: List[str] = []
        task_ids: List[str] = []
        for task in tasks:
            if PlanArrangement.AGENT_ROLES.get(task.agent) != AgentRole.CODE:
                continue
            found = [path for path in task.files if self.matches(path, patterns)]
            if found:
                task_ids.append(task.id)
                paths.extend(path for path in found if path not in paths)
        self.logger.debug("%d tasks change %d matching paths.", len(task_ids), len(paths))
        return sorted(paths), task_ids

    def _in_any_task(self, tasks: List[PlanTask], patterns: List[str]) -> bool:
        """Tell whether a file of any task matches.

        Args:
            tasks (List[PlanTask]): The tasks of the plan.
            patterns (List[str]): The patterns to match.

        Returns:
            bool: ``True`` when one file of one task matches.
        """
        return any(self.matches(path, patterns) for task in tasks for path in task.files)

    def _only(self, found: List[str]) -> Optional[str]:
        """Give the only path of a list.

        Args:
            found (List[str]): The paths.

        Returns:
            Optional[str]: The path, or ``None`` when there are none or several.
        """
        if len(found) != 1:
            self.logger.debug("Found %d candidate files, so no target.", len(found))
            return None
        return found[0]

    def _pages(self) -> List[str]:
        """List the Markdown pages below the docs folder that are data model pages.

        Returns:
            List[str]: The pages, relative to the root, written with ``/``, sorted.
        """
        folder = self.root / self.DOCS_FOLDER
        if not folder.is_dir():
            return []
        found = [path.relative_to(self.root).as_posix() for path in sorted(folder.rglob("*.md")) if path.is_file()]
        pages = [page for page in found if self.matches(page, self.catalog.data_model)]
        self.logger.debug("Found %d data model pages.", len(pages))
        return pages

    def _compose_files(self) -> List[str]:
        """List the files directly in the root that are Compose files.

        Returns:
            List[str]: The names, sorted.
        """
        if not self.root.is_dir():
            return []
        names = [path.name for path in sorted(self.root.iterdir()) if path.is_file()]
        files = [name for name in names if self.matches(name, self.catalog.compose)]
        self.logger.debug("Found %d Compose files.", len(files))
        return files

    def _question(
        self,
        kind: PlanQuestionKind,
        subject: str,
        task_ids: List[str],
        target: Optional[str],
    ) -> PlanQuestion:
        """Build one question.

        Args:
            kind (PlanQuestionKind): What the plan seems to miss.
            subject (str): The requirement ID, or the paths joined with a comma.
            task_ids (List[str]): The tasks the question is about.
            target (Optional[str]): The path proposed for the edit.

        Returns:
            PlanQuestion: The question.
        """
        finding = self.FINDINGS[kind].format(subject=subject, tasks=", ".join(task_ids))
        self.logger.debug("Raised a %s question.", kind.value)
        return PlanQuestion(
            kind=kind,
            subject=subject,
            finding=finding,
            options=list(self.OPTIONS[kind]),
            task_ids=task_ids,
            target=target,
        )

    ############################
    # Publicly Exposed Methods #
    ############################

    def read_catalog(self) -> PlanQuestionCatalog:
        """Read the patterns from ``app.yaml``.

        Returns:
            PlanQuestionCatalog: The section, validated.

        Raises:
            SEAppConfigUnreadable: If ``app.yaml`` cannot be read.
            SEAppConfigSectionMissing: If the section is missing.
        """
        catalog = PlanQuestionCatalog.model_validate(self.app_config.section(self.SECTION))
        self.logger.debug("Read the %s section.", self.SECTION)
        return catalog

    def matches(self, path: str, patterns: List[str]) -> bool:
        """Tell whether a path matches a pattern.

        Args:
            path (str): The path.
            patterns (List[str]): The patterns, in lower case.

        Returns:
            bool: ``True`` when one pattern matches ``/`` and the path, in lower case, with ``/`` for backslashes.
        """
        text = "/" + path.replace("\\", "/").lower()
        self.logger.debug("Matching a path against %d patterns.", len(patterns))
        return any(fnmatchcase(text, pattern) for pattern in patterns)

    def requirements(self, ticket: str) -> List[str]:
        """Find the requirements a ticket states.

        Args:
            ticket (str): The text of ``TICKET.md``.

        Returns:
            List[str]: The IDs it cites outside its left-out sections whose prefix is a requirement, in order of
                first citation.
        """
        check = TicketCheck(self.root / TicketFlow.SPECS_FOLDER)
        cited = check.cited(self._left_out(ticket))
        found = [item for item in cited if item.split("-", 1)[0] in self.catalog.requirements]
        self.logger.debug("A ticket states %d requirements.", len(found))
        return found

    def questions(self, ticket: str, tasks: List[PlanTask]) -> List[PlanQuestion]:
        """Find the questions a plan raises.

        Args:
            ticket (str): The text of ``TICKET.md``.
            tasks (List[PlanTask]): The tasks of the plan.

        Returns:
            List[PlanQuestion]: One per uncovered requirement, then at most one about the data model page, then at
                most one about the Compose file.
        """
        graph = TaskGraph(tasks, PlanArrangement.AGENT_ROLES)
        questions = [
            self._question(PlanQuestionKind.REQUIREMENT, item, [], None)
            for item in graph.uncovered(self.requirements(ticket))
        ]
        pages = self._pages()
        paths, task_ids = self._changed(tasks, self.catalog.storage)
        if paths and pages and not self._in_any_task(tasks, self.catalog.data_model):
            questions.append(self._question(PlanQuestionKind.DATA_MODEL, ", ".join(paths), task_ids, self._only(pages)))
        paths, task_ids = self._changed(tasks, self.catalog.image)
        if paths and not self._in_any_task(tasks, self.catalog.compose):
            questions.append(
                self._question(
                    PlanQuestionKind.COMPOSE_FILE, ", ".join(paths), task_ids, self._only(self._compose_files())
                )
            )
        self.logger.info("The plan raises %d questions.", len(questions))
        return questions
