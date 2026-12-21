from __future__ import annotations

# Standard library imports
import json
from logging import Logger, getLogger
from typing import ClassVar, Optional, Sequence

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.progress.enums import StepState
from hscaffold.core.terminal.progress.progress import ProgressTracker
from hscaffold.model.module.lifecycle.root.roots import ScopeRoots
from hscaffold.model.module.spec.check.enums import SpecReportFormat
from hscaffold.model.module.spec.clarification.question.question import ClarificationQuestion
from hscaffold.module.spec.clarification.clarification import SpecClarification
from hscaffold.module.spec.contradiction.contradiction import ContradictionCheck
from hscaffold.module.spec.exception import SESpecFolderMissing, SESpecPageUnreadable
from hscaffold.module.spec.flow import SpecFlow
from hscaffold.module.spec.tree.tree import SpecTree


class ContradictionSearch(SpecFlow):
    """Search the whole corpus for contradictions, the flow behind ``hscaffold spec contradictions``.

    Attributes:
        COMMAND (ClassVar[str]): The name of the command.
        MISSING_ACTION (ClassVar[str]): What to do when the folder does not exist.
        report_format (SpecReportFormat): The format of the report.
        check (ContradictionCheck): The check that finds the contradictions.
        logger (Logger): Logger instance.

    Notes:
        - **The search asks and never changes a page or the behaviour the pages state** (BR-F4-08, D47).
        - The exit code is always ``SUCCESS`` once the pages are read.
        - In the JSON format the report is one object, and no question is asked.
    """

    COMMAND: ClassVar[str] = "spec contradictions"
    MISSING_ACTION: ClassVar[str] = "Run hscaffold spec init, or name another folder with --folder."

    def __init__(
        self,
        roots: ScopeRoots,
        folder: Optional[str] = None,
        console: Optional[TerminalConsole] = None,
        report_format: SpecReportFormat = SpecReportFormat.TEXT,
        check: Optional[ContradictionCheck] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the flow.

        Args:
            roots (ScopeRoots): The root folder of each scope, the project one is used.
            folder (Optional[str]): The specifications folder, ``DEFAULT_FOLDER`` when ``None``.
            console (Optional[TerminalConsole]): The console to use, a new one when ``None``.
            report_format (SpecReportFormat): The format of the report.
            check (Optional[ContradictionCheck]): The check to run, a new one when ``None``.
            logger (Optional[Logger]): Logger to use, a module logger when ``None``.
        """
        super().__init__(roots, folder, console)
        self.report_format = report_format
        self.check = check if check else ContradictionCheck()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def read(self) -> SpecTree:
        """Read every page of the folder, with a progress line on a rich terminal in the text format only.

        Returns:
            SpecTree: The tree with every page added.

        Raises:
            SESpecFolderInvalid: When the folder is not a folder below the project root.
            SESpecFolderMissing: When the folder does not exist.
            SESpecPageUnreadable: When a page cannot be read as UTF-8 text.
        """
        self.folder = self._normalised_folder(self.folder)
        base = self.root / self.folder
        if not base.is_dir():
            self.logger.error("The specifications folder %s does not exist.", self.folder)
            raise SESpecFolderMissing(
                f"Cannot search: {self.folder} does not exist.",
                self.MISSING_ACTION,
            )
        tree = SpecTree(base)
        paths = tree.paths()
        tracker: Optional[ProgressTracker] = None
        if self.report_format == SpecReportFormat.TEXT and not self.console.probe.is_plain():
            tracker = ProgressTracker(self.console, 1)
            tracker.begin_step(f"Reading {self.folder}", len(paths), "pages")
        try:
            for path in paths:
                tree.add(path)
                if tracker:
                    tracker.advance()
        except SESpecPageUnreadable:
            self.logger.error("A page of %s cannot be read.", self.folder)
            if tracker:
                tracker.end_step(StepState.FAILED)
            raise
        if tracker:
            tracker.end_step()
        self.logger.info("Read %d pages of %s.", len(paths), self.folder)
        return tree

    def write_json(self, questions: Sequence[ClarificationQuestion]) -> None:
        """Write the questions as one JSON object.

        Args:
            questions (Sequence[ClarificationQuestion]): The questions the search raised.
        """
        report = {"questions": [question.model_dump(mode="json", by_alias=True) for question in questions]}
        self.logger.info("Writing %d questions as JSON.", len(questions))
        self.console.write(json.dumps(report, sort_keys=True, indent=2, ensure_ascii=True))

    def search(self) -> ExitCode:
        """Search the corpus, raise the questions and print them.

        Returns:
            ExitCode: ``SUCCESS`` once the pages are read, whatever the search found.

        Raises:
            SELifecycleConfigRefused: When ``harness.yaml`` cannot be used.
            SESpecModuleOff: When ``modules.specs`` is false.
            SESpecFolderInvalid: When the folder is not a folder below the project root.
            SESpecFolderMissing: When the folder does not exist.
            SESpecPageUnreadable: When a page cannot be read as UTF-8 text.
        """
        config = self._spec_config()
        tree = self.read()
        as_text = self.report_format == SpecReportFormat.TEXT
        clarification = SpecClarification(self.root, tree, self.console)
        questions = clarification.raise_all([self.check], config, asking=as_text)
        if as_text:
            clarification.settle(questions, 0, ExitCode.SUCCESS)
        else:
            self.write_json(questions)
        self.logger.info("Searched %s, raised %d questions.", self.folder, len(questions))
        return ExitCode.SUCCESS
