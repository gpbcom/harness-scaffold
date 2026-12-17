from __future__ import annotations

# Standard library imports
import time
from logging import Logger, getLogger
from typing import Callable, ClassVar, List, Optional, Sequence, Tuple

# First-party imports
from hscaffold.core.config.file import HarnessConfigFile
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.progress.progress import ProgressTracker
from hscaffold.core.terminal.version.version import PackageVersion
from hscaffold.extension.adapter.lookup.lookup import AdapterLookup
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.config.pm.enums import ProjectManagementTool
from hscaffold.model.extension.adapter.ai.enums import FileKind
from hscaffold.model.module.lifecycle.root.roots import ScopeRoots
from hscaffold.module.setup.check.verification.exception import SESetupVerificationProblems
from hscaffold.module.setup.generation.completion.screen import CompletionScreen
from hscaffold.module.setup.generation.pack.set import PackSet
from hscaffold.module.setup.generation.sequence.exception import SESetupSequenceStepFailed
from hscaffold.module.setup.generation.sequence.plan.plan import SetupPlan
from hscaffold.module.setup.generation.sequence.sequence import SetupSequence
from hscaffold.module.setup.generation.step.performer.performer import StepPerformer
from hscaffold.module.setup.generation.step.run.performed.factory.factory import PerformedStepFactory


class SetupGeneration:
    """The generation ``hscaffold init`` runs once the summary is confirmed and ``harness.yaml`` is saved.

    Attributes:
        COMMAND (ClassVar[str]): The command that shows the screens.
        CONFIG_FILE (ClassVar[str]): The name of the configuration file read from the project.
        roots (ScopeRoots): The project and home folders.
        engine_version (str): The version of the engine that generates the files.
        packs (PackSet): The language packs.
        lookup (AdapterLookup): The adapters.
        console (TerminalConsole): The writer of the screens.
        clock (Callable[[], float]): Gives the time in seconds.
        logger (Logger): The logger of the generation.

    Notes:
        - ``harness.yaml`` is read first: without it, nothing is written or printed (BR-F1-01).
        - ``KeyboardInterrupt`` is never caught, so that the setup state stays for a resume.
    """

    COMMAND: ClassVar[str] = "init"
    CONFIG_FILE: ClassVar[str] = "harness.yaml"

    def __init__(
        self,
        roots: ScopeRoots,
        engine_version: Optional[str] = None,
        packs: Optional[PackSet] = None,
        lookup: Optional[AdapterLookup] = None,
        console: Optional[TerminalConsole] = None,
        clock: Optional[Callable[[], float]] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the generation.

        Args:
            roots (ScopeRoots): The project and home folders.
            engine_version (Optional[str]): The engine version, the installed one when ``None``.
            packs (Optional[PackSet]): The language packs, ``PackSet()`` when ``None``.
            lookup (Optional[AdapterLookup]): The adapters, ``AdapterLookup()`` when ``None``.
            console (Optional[TerminalConsole]): The writer, ``TerminalConsole()`` when ``None``.
            clock (Optional[Callable[[], float]]): The time source, ``time.monotonic`` when ``None``.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.roots = roots
        self.engine_version = engine_version if engine_version else PackageVersion().read()
        self.packs = packs if packs else PackSet()
        self.lookup = lookup if lookup else AdapterLookup()
        self.console = console if console else TerminalConsole()
        self.clock = clock if clock else time.monotonic
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def next_commands(self, config: HarnessConfig) -> List[Tuple[str, str]]:
        """List the install-and-test command of each pack, with its purpose.

        Args:
            config (HarnessConfig): The validated ``harness.yaml``.

        Returns:
            List[Tuple[str, str]]: The command and its purpose, a pack lacking ``install`` or ``test`` left out.
        """
        rows: List[Tuple[str, str]] = []
        for pack in self.packs.packs(config):
            commands = {item.name: item for item in pack.commands(self.packs.toolchain(config, pack))}
            install = commands.get("install")
            test = commands.get("test")
            if install is None or test is None:
                self.logger.debug("Pack %s has no install and test commands.", pack.describe().name)
                continue
            line = " ".join(install.arguments) + " && " + " ".join(test.arguments)
            rows.append((line, f"check the {pack.describe().name} skeleton"))
        return rows

    def key_files(self, config: HarnessConfig) -> List[Tuple[str, str]]:
        """List the key files and folders of each AI tool.

        Args:
            config (HarnessConfig): The validated ``harness.yaml``.

        Returns:
            List[Tuple[str, str]]: The names and the purpose, one row per AI tool.
        """
        rows: List[Tuple[str, str]] = []
        for entry in config.ai_tools:
            scope = entry.scope
            adapters = self.lookup.ai_tools(config, scope, None)
            adapter = next(item for item in adapters if entry.id.value == item.ID)
            names = [spec.path for spec in adapter.files(config, scope) if spec.kind == FileKind.INSTRUCTIONS]
            names.extend(f"{folder}/" for folder in adapter.tool_folders(scope))
            rows.append((", ".join(names), f"the harness of {adapter.DISPLAY_NAME} ({scope.value} scope)"))
        self.logger.debug("Listed the key files of %d AI tools.", len(rows))
        return rows

    def finish(
        self,
        config: HarnessConfig,
        performer: StepPerformer,
        started: float,
        problems: Sequence[Tuple[str, str]],
    ) -> ExitCode:
        """Show the done screen of a generation, fresh or resumed.

        Args:
            config (HarnessConfig): The validated ``harness.yaml``.
            performer (StepPerformer): The performer that ran the steps.
            started (float): The time the generation started, from ``clock``.
            problems (Sequence[Tuple[str, str]]): The problems the verification found.

        Returns:
            ExitCode: ``SUCCESS``, or ``FAILURE`` when there are problems.
        """
        skipped = list(performer.skipped)
        if config.project_management.tool != ProjectManagementTool.NONE:
            skipped.append((config.project_management.tool.value, StepPerformer.ADAPTER_UNAVAILABLE))
        code = CompletionScreen(self.console).show(
            project=config.project.name,
            project_root=self.roots.project,
            written=performer.written,
            seconds=self.clock() - started,
            skipped=skipped,
            files=self.key_files(config),
            commands=self.next_commands(config),
            problems=list(problems),
        )
        self.logger.debug("Showed the done screen of %s.", config.project.name)
        return code

    async def generate(self) -> ExitCode:
        """Generate the project and show the done screen.

        Returns:
            ExitCode: ``SUCCESS``, or ``FAILURE`` when the verification found problems.

        Raises:
            SEHarnessFileMissing: When ``harness.yaml`` is missing, before anything is written.
            SESetupSequenceStepFailed: When a step failed for another reason than verification problems.
        """
        config = HarnessConfigFile().load(self.roots.project / self.CONFIG_FILE)
        steps = SetupPlan(self.packs, self.lookup).steps(config)
        start = self.clock()
        self.console.header(self.COMMAND, f"Generating {config.project.name}")
        tracker = ProgressTracker(self.console, len(steps), self.clock)
        performer = StepPerformer(config, self.roots, self.engine_version, tracker, self.packs, self.lookup)
        sequence = SetupSequence(self.roots.project, PerformedStepFactory(performer))
        try:
            await sequence.play(sequence.begin(steps, self.engine_version))
        except SESetupSequenceStepFailed as error:
            if not isinstance(error.__cause__, SESetupVerificationProblems):
                self.logger.error("A setup step failed: %s.", type(error).__name__)
                raise
            self.logger.warning("The verification found problems.")
        problems: List[Tuple[str, str]] = []
        if performer.diagnostic is not None:
            problems = performer.verification.problems(performer.diagnostic)
        code = self.finish(config, performer, start, problems)
        self.logger.info("Generated the project %s.", config.project.name)
        return code
