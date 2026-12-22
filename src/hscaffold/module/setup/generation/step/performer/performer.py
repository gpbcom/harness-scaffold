from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Tuple

# First-party imports
from hscaffold.core.exception import SEException
from hscaffold.core.terminal.progress.enums import StepState
from hscaffold.core.terminal.progress.progress import ProgressTracker
from hscaffold.extension.adapter.lookup.lookup import AdapterLookup
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.module.lifecycle.doctor.diagnostic.diagnostic import Diagnostic
from hscaffold.model.module.lifecycle.root.roots import ScopeRoots
from hscaffold.model.module.setup.step.enums import SetupStepKind
from hscaffold.model.module.setup.step.step import SetupStep
from hscaffold.module.setup.check.verification.verification import SetupVerification
from hscaffold.module.setup.generation.pack.set import PackSet
from hscaffold.module.setup.generation.repository.factory.factory import RepositoryInitFactory
from hscaffold.module.setup.generation.step.file.file import StepFiles


class StepPerformer:
    """Perform each step of the generation by its kind, with a progress bar, keeping the state the steps share.

    Attributes:
        MODULE_UNAVAILABLE (str): The reason a module step is skipped.
        ADAPTER_UNAVAILABLE (str): The reason a project-management tool whose adapter is not built is skipped.
        NO_PIPELINE (str): The reason the CI step is skipped when the host or the packs give no pipeline file.
        config (HarnessConfig): The validated ``harness.yaml`` the project is generated from.
        roots (ScopeRoots): The project and home folders.
        engine_version (str): The version of the engine that generates the files.
        tracker (ProgressTracker): Shows the progress of each step.
        packs (PackSet): The language packs of the configuration.
        lookup (AdapterLookup): The AI tool adapters.
        files (StepFiles): Renders the files of a step, writes them and lists them in the manifest.
        verification (SetupVerification): Verifies the generated project.
        written (int): The number of files written so far.
        skipped (List[Tuple[str, str]]): The title and the reason of each step skipped.
        diagnostic (Optional[Diagnostic]): The diagnostic of the verify step, ``None`` before it.
        logger (Logger): Logger of the performer.

    Notes:
        - The bar advances once per file written.
        - Each step is run by a ``PerformedStep``, which awaits ``perform``: the performer is no runnable, it is the
          service every run of one generation shares.
        - ``git init`` runs through a ``RepositoryInit`` built by its factory, one per step.
        - **``KeyboardInterrupt`` is not caught**: an interrupted step stays running for the next run.
    """

    MODULE_UNAVAILABLE: ClassVar[str] = "module not available yet"
    ADAPTER_UNAVAILABLE: ClassVar[str] = "adapter not available yet"
    NO_PIPELINE: ClassVar[str] = "no pipeline for this Git host"

    def __init__(
        self,
        config: HarnessConfig,
        roots: ScopeRoots,
        engine_version: str,
        tracker: ProgressTracker,
        packs: Optional[PackSet] = None,
        lookup: Optional[AdapterLookup] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the performer.

        Args:
            config (HarnessConfig): The validated ``harness.yaml``.
            roots (ScopeRoots): The project and home folders.
            engine_version (str): The version of the engine that generates the files.
            tracker (ProgressTracker): Shows the progress of each step.
            packs (Optional[PackSet]): The language packs, ``PackSet()`` when ``None``.
            lookup (Optional[AdapterLookup]): The adapters, ``AdapterLookup()`` when ``None``.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.config = config
        self.roots = roots
        self.engine_version = engine_version
        self.tracker = tracker
        self.packs = packs if packs else PackSet()
        self.lookup = lookup if lookup else AdapterLookup()
        self.files = StepFiles(engine_version, self.lookup, packs=self.packs)
        self.verification = SetupVerification(roots, engine_version, self.lookup)
        self.written = 0
        self.skipped: List[Tuple[str, str]] = []
        self.diagnostic: Optional[Diagnostic] = None
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _on_file(self, path: str) -> None:
        """Count one file written and advance the bar.

        Args:
            path (str): The relative path written.
        """
        self.written += 1
        self.tracker.advance(1)
        self.logger.debug("Wrote %s.", path)

    def _skeleton(self, name: str, project_root: Path) -> None:
        """Write the skeleton of one language pack.

        Args:
            name (str): The pack ID.
            project_root (Path): The project folder.
        """
        self.logger.debug("Writing the skeleton of pack %s.", name)
        pack = self.packs.pack(self.config, name)
        files = self.files.render_skeleton(self.config, pack, self.packs.folders(self.config, pack), project_root)
        self.files.write(project_root, AiToolScope.PROJECT, files, self._on_file)

    def _harness(self, name: str, project_root: Path) -> None:
        """Write the files of one AI tool at one scope.

        Args:
            name (str): The tool ID, a colon and the scope.
            project_root (Path): The project folder.
        """
        tool, _, scope_name = name.rpartition(":")
        scope = AiToolScope(scope_name)
        adapters = self.lookup.ai_tools(self.config, scope, None)
        adapter = next(item for item in adapters if tool == item.ID)
        self.logger.debug("Writing the files of %s at scope %s.", tool, scope.value)
        root = project_root if scope == AiToolScope.PROJECT else self.roots.of(scope)
        files = self.files.render_harness(self.config, adapter, scope, root)
        self.files.write(root, scope, files, self._on_file)

    def _pipeline(self, project_root: Path) -> Optional[str]:
        """Write the CI pipeline of the Git host.

        Args:
            project_root (Path): The project folder.

        Returns:
            Optional[str]: ``NO_PIPELINE`` when there is no file to write, or ``None``.
        """
        files = self.files.render_pipeline(self.config, project_root)
        if not files:
            self.logger.debug("The host gives no pipeline file.")
            return self.NO_PIPELINE
        self.logger.debug("Writing %d pipeline files.", len(files))
        self.files.write(project_root, AiToolScope.PROJECT, files, self._on_file)
        return None

    def _issue_forms(self, project_root: Path) -> None:
        """Write the issue forms of the Git host, when it has some.

        Args:
            project_root (Path): The project folder.
        """
        files = self.files.render_issue_forms(self.config, project_root)
        if not files:
            self.logger.debug("The host gives no issue form.")
            return
        self.logger.debug("Writing %d issue forms.", len(files))
        self.files.write(project_root, AiToolScope.PROJECT, files, self._on_file)

    async def _dispatch(self, step: SetupStep, project_root: Path) -> Optional[str]:
        """Do the work of a step by its kind.

        Args:
            step (SetupStep): The step to perform.
            project_root (Path): The project folder.

        Returns:
            Optional[str]: The reason the step is skipped, or ``None``.
        """
        name = step.id.partition(":")[2]
        self.logger.debug("Dispatching step %s of kind %s.", step.id, step.kind.value)
        reason: Optional[str] = None
        match step.kind:
            case SetupStepKind.GIT_INIT:
                repository = RepositoryInitFactory(project_root).create()
                await repository.execute()
                reason = repository.reason
            case SetupStepKind.SKELETON:
                self._skeleton(name, project_root)
            case SetupStepKind.MODULE:
                reason = self.MODULE_UNAVAILABLE
            case SetupStepKind.HARNESS:
                self._harness(name, project_root)
            case SetupStepKind.CI:
                reason = self._pipeline(project_root)
                self._issue_forms(project_root)
            case SetupStepKind.VERIFY:
                await self._verify()
        return reason

    async def _verify(self) -> None:
        """Verify the generated project and keep the diagnostic."""
        self.logger.debug("Verifying the generated project.")
        self.diagnostic = await self.verification.verify()
        self.verification.check(self.diagnostic)

    ############################
    # Publicly Exposed Methods #
    ############################

    async def perform(self, step: SetupStep, project_root: Path) -> Optional[str]:
        """Perform one step and show its progress.

        Args:
            step (SetupStep): The step to perform.
            project_root (Path): The project folder.

        Returns:
            Optional[str]: ``None`` when the step is done, or the reason when it is skipped.

        Raises:
            SEException: If the step fails, after the bar ended as failed.
        """
        self.tracker.begin_step(step.title, len(step.files) or None, "files")
        try:
            reason = await self._dispatch(step, project_root)
        except SEException as error:
            self.tracker.end_step(StepState.FAILED, error.cause)
            self.logger.error("Step %s failed: %s", step.id, type(error).__name__)
            raise
        if reason:
            self.skipped.append((step.title, reason))
            self.tracker.end_step(StepState.SKIPPED, reason)
            self.logger.info("Skipped step %s: %s.", step.id, reason)
            return reason
        self.tracker.end_step(StepState.DONE)
        self.logger.info("Performed step %s.", step.id)
        return None
