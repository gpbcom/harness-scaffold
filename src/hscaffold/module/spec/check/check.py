from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, Dict, List, Optional

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.progress.enums import StepState
from hscaffold.core.terminal.progress.progress import ProgressTracker
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.module.lifecycle.root.roots import ScopeRoots
from hscaffold.model.module.spec.check.finding.finding import SpecFinding
from hscaffold.module.spec.check.report.report import SpecCheckReport
from hscaffold.module.spec.check.structure.page.flowchart import SpecFlowchartCheck
from hscaffold.module.spec.check.structure.page.navigation import SpecNavigationCheck
from hscaffold.module.spec.check.structure.page.section import SpecSectionCheck
from hscaffold.module.spec.check.structure.reference.id import SpecIdCheck
from hscaffold.module.spec.check.structure.reference.link import SpecLinkCheck
from hscaffold.module.spec.exception import SESpecFolderMissing, SESpecPageUnreadable
from hscaffold.module.spec.flow import SpecFlow
from hscaffold.module.spec.page.template.section.check import TemplateSectionCheck
from hscaffold.module.spec.page.template.set import SpecTemplateSet
from hscaffold.module.spec.page.template.template import PageTemplateSource
from hscaffold.module.spec.tree.tree import SpecTree


class SpecCheck(SpecFlow):
    """Check the specifications folder, the flow behind ``hscaffold spec check``.

    Attributes:
        COMMAND (ClassVar[str]): The name of the command.
        FOLDER_KEY (ClassVar[str]): The key of the configuration that names the folder.
        MISSING_ACTION (ClassVar[str]): What to do when the folder does not exist.
        logger (Logger): Logger instance.

    Notes:
        - The run writes no file.
        - Step 8 of the use case, the semantic checks, is not run here.
    """

    COMMAND: ClassVar[str] = "spec check"
    FOLDER_KEY: ClassVar[str] = "specs.folder"
    MISSING_ACTION: ClassVar[str] = "Run hscaffold spec init, or name another folder with --folder."

    def __init__(
        self,
        roots: ScopeRoots,
        folder: Optional[str] = None,
        console: Optional[TerminalConsole] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the flow.

        Args:
            roots (ScopeRoots): The root folder of each scope, the project one is used.
            folder (Optional[str]): The specifications folder, ``DEFAULT_FOLDER`` when ``None``.
            console (Optional[TerminalConsole]): The console to use, a new one when ``None``.
            logger (Optional[Logger]): Logger to use, a module logger when ``None``.
        """
        super().__init__(roots, folder, console)
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _templates(self, tree: SpecTree, config: HarnessConfig) -> Dict[str, List[str]]:
        """Read the sections of the template of each kind.

        Args:
            tree (SpecTree): The tree, whose kinds are listed.
            config (HarnessConfig): The validated ``harness.yaml``.

        Returns:
            Dict[str, List[str]]: The headings of each kind code whose template is shipped.
        """
        shipped = {entry.id for entry in SpecTemplateSet().entries()}
        source = PageTemplateSource(self.root, self.folder)
        reader = TemplateSectionCheck()
        templates: Dict[str, List[str]] = {}
        for kind in tree.kinds:
            if kind.template in shipped:
                templates[kind.code] = reader.sections(source.text(kind, config))
        self.logger.debug("Read the sections of %d kinds.", len(templates))
        return templates

    ############################
    # Publicly Exposed Methods #
    ############################

    def read(self) -> SpecTree:
        """Read every page of the folder, with a progress line on a rich terminal only.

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
                f"Cannot check: {self.folder} does not exist, the folder of {self.FOLDER_KEY}.",
                self.MISSING_ACTION,
            )
        tree = SpecTree(base)
        paths = tree.paths()
        tracker: Optional[ProgressTracker] = None
        if not self.console.probe.is_plain():
            tracker = ProgressTracker(self.console, 1)
            tracker.begin_step(f"Checking {self.folder}", len(paths), "pages")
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

    def findings(self, tree: SpecTree, config: HarnessConfig) -> List[SpecFinding]:
        """Run the five checks.

        Args:
            tree (SpecTree): The tree read.
            config (HarnessConfig): The validated ``harness.yaml``.

        Returns:
            List[SpecFinding]: The findings, sorted by page, line, check in report order and message.
        """
        found: List[SpecFinding] = []
        found.extend(SpecSectionCheck(self._templates(tree, config)).check(tree))
        found.extend(SpecIdCheck().check(tree))
        found.extend(SpecLinkCheck().check(tree))
        found.extend(SpecNavigationCheck().check(tree))
        found.extend(SpecFlowchartCheck().check(tree))
        order = SpecCheckReport.ORDER
        found.sort(key=lambda item: (item.page, item.line, order.index(item.check), item.message))
        self.logger.debug("The checks found %d breaches.", len(found))
        return found

    def check(self) -> ExitCode:
        """Check the folder and print the report.

        Returns:
            ExitCode: ``SUCCESS`` with no finding, ``FAILURE`` with one or more.

        Raises:
            SELifecycleConfigRefused: When ``harness.yaml`` cannot be used.
            SESpecModuleOff: When ``modules.specs`` is false.
            SESpecFolderInvalid: When the folder is not a folder below the project root.
            SESpecFolderMissing: When the folder does not exist.
            SESpecPageUnreadable: When a page cannot be read as UTF-8 text.
        """
        config = self._spec_config()
        tree = self.read()
        found = self.findings(tree, config)
        kinds = {kind.code for kind in map(tree.kind_of, tree.pages()) if kind is not None}
        SpecCheckReport(self.console).write_report(self.folder, len(tree.pages()), len(kinds), found)
        self.logger.info("Checked %s, found %d breaches.", self.folder, len(found))
        return ExitCode.FAILURE if found else ExitCode.SUCCESS
