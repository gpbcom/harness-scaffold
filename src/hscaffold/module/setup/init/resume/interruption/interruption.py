from __future__ import annotations

# Standard library imports
import time
from logging import Logger, getLogger
from typing import Callable, ClassVar, List, Optional, Tuple

# First-party imports
from hscaffold.core.config.exception import SEHarnessFileError
from hscaffold.core.config.file import HarnessConfigFile
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.theme.enums import LineKind
from hscaffold.core.terminal.progress.progress import ProgressTracker
from hscaffold.core.terminal.version.version import PackageVersion
from hscaffold.extension.adapter.lookup.lookup import AdapterLookup
from hscaffold.model.core.config.harness.config.exception import SEInvalidHarnessConfigException
from hscaffold.model.module.lifecycle.root.roots import ScopeRoots
from hscaffold.module.setup.check.verification.exception import SESetupVerificationProblems
from hscaffold.module.setup.generation.generation import SetupGeneration
from hscaffold.module.setup.generation.pack.set import PackSet
from hscaffold.module.setup.generation.sequence.exception import SESetupSequenceStepFailed
from hscaffold.module.setup.generation.sequence.plan.plan import SetupPlan
from hscaffold.module.setup.generation.sequence.state.state import SetupStateFile
from hscaffold.module.setup.generation.step.performer.performer import StepPerformer
from hscaffold.module.setup.generation.step.run.performed.factory.factory import PerformedStepFactory
from hscaffold.module.setup.init.resume.enums import ResumeOutcome
from hscaffold.module.setup.init.resume.exception import SESetupResumeConfigChanged
from hscaffold.module.setup.init.resume.resume import SetupResume


class SetupInterruption:
    """Find an interrupted setup in the folder and resume it, ending with the done screen.

    Attributes:
        COMMAND (ClassVar[str]): The command that shows the screens.
        CONFIG_FILE (ClassVar[str]): The name of the configuration file read from the project.
        CONFIG_ACTION (ClassVar[str]): The action offered when the configuration cannot be used.
        STOPPED_LINE (ClassVar[str]): The line shown when the person stops the steps.
        roots (ScopeRoots): The project and home folders.
        engine_version (str): The version of the engine that generates the files.
        config_given (bool): Whether ``--config`` was given, which means no question is asked.
        packs (PackSet): The language packs.
        lookup (AdapterLookup): The adapters.
        console (TerminalConsole): The writer of the screens.
        clock (Callable[[], float]): Gives the time in seconds.
        state_file (SetupStateFile): The file that holds the setup state.
        config_file (HarnessConfigFile): The reader of ``harness.yaml``.
        logger (Logger): The logger of the interruption.

    Notes:
        - The entry method is ``resume``, which returns ``None`` when there is nothing to resume.
        - **A refusal of the configuration is raised before anything is printed or written.**
    """

    COMMAND: ClassVar[str] = "init"
    CONFIG_FILE: ClassVar[str] = "harness.yaml"
    CONFIG_ACTION: ClassVar[str] = "Restore harness.yaml, or remove .hscaffold/setup.json to start the setup over."
    STOPPED_LINE: ClassVar[str] = "Stopped: finished steps are kept and `hscaffold init` resumes."

    def __init__(
        self,
        roots: ScopeRoots,
        engine_version: Optional[str] = None,
        config_given: bool = False,
        packs: Optional[PackSet] = None,
        lookup: Optional[AdapterLookup] = None,
        console: Optional[TerminalConsole] = None,
        clock: Optional[Callable[[], float]] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the interruption.

        Args:
            roots (ScopeRoots): The project and home folders.
            engine_version (Optional[str]): The engine version, the installed one when ``None``.
            config_given (bool): Whether ``--config`` was given.
            packs (Optional[PackSet]): The language packs, ``PackSet()`` when ``None``.
            lookup (Optional[AdapterLookup]): The adapters, ``AdapterLookup()`` when ``None``.
            console (Optional[TerminalConsole]): The writer, ``TerminalConsole()`` when ``None``.
            clock (Optional[Callable[[], float]]): The time source, ``time.monotonic`` when ``None``.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.roots = roots
        self.engine_version = engine_version if engine_version else PackageVersion().read()
        self.config_given = config_given
        self.packs = packs if packs else PackSet()
        self.lookup = lookup if lookup else AdapterLookup()
        self.console = console if console else TerminalConsole()
        self.clock = clock if clock else time.monotonic
        self.state_file = SetupStateFile()
        self.config_file = HarnessConfigFile()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def pending(self) -> bool:
        """Tell whether the project holds a setup state.

        Returns:
            bool: ``True`` when the setup state file exists.
        """
        return self.state_file.exists(self.roots.project)

    async def resume(self) -> Optional[ExitCode]:
        """Resume the interrupted setup of the project, if there is one.

        Returns:
            Optional[ExitCode]: ``None`` when there is no setup to resume, else the exit code.

        Raises:
            SESetupResumeConfigChanged: When ``harness.yaml`` is missing or no longer valid.
            SESetupSequenceStepFailed: When a step failed for another reason than verification problems.
        """
        if not self.pending():
            self.logger.debug("No setup state in %s.", self.roots.project)
            return None
        path = self.roots.project / self.CONFIG_FILE
        try:
            config = self.config_file.load(path)
        except (SEHarnessFileError, SEInvalidHarnessConfigException) as error:
            self.logger.error("The configuration %s cannot be used: %s.", path, type(error).__name__)
            raise SESetupResumeConfigChanged(
                f"Cannot resume: {path} is missing or no longer valid.",
                self.CONFIG_ACTION,
            ) from error
        steps = SetupPlan(self.packs, self.lookup).steps(config)
        self.console.header(self.COMMAND, f"Generating {config.project.name}")
        tracker = ProgressTracker(self.console, len(steps), self.clock)
        performer = StepPerformer(config, self.roots, self.engine_version, tracker, self.packs, self.lookup)
        started = self.clock()
        generation = SetupGeneration(
            self.roots,
            engine_version=self.engine_version,
            packs=self.packs,
            lookup=self.lookup,
            console=self.console,
            clock=self.clock,
        )
        try:
            factory = PerformedStepFactory(performer)
            outcome = await SetupResume(self.roots.project, factory, self.config_given, self.console).resume()
            match outcome:
                case ResumeOutcome.DECLINED:
                    return ExitCode.SUCCESS
                case ResumeOutcome.NO_SETUP:
                    return None
                case ResumeOutcome.RESUMED:
                    problems: List[Tuple[str, str]] = []
                    if performer.diagnostic is not None:
                        problems = performer.verification.problems(performer.diagnostic)
                    return generation.finish(config, performer, started, problems)
        except SESetupSequenceStepFailed as error:
            if not isinstance(error.__cause__, SESetupVerificationProblems):
                self.logger.error("A setup step failed: %s.", type(error).__name__)
                raise
            self.logger.warning("The verification found problems.")
            found: List[Tuple[str, str]] = []
            if performer.diagnostic is not None:
                found = performer.verification.problems(performer.diagnostic)
            return generation.finish(config, performer, started, found)
        except KeyboardInterrupt:
            self.logger.warning("The setup was stopped by the person.")
            self.console.line(LineKind.INFORMATION, self.STOPPED_LINE)
            return ExitCode.CANCELLED
        return None
