from __future__ import annotations

# Standard library imports
import time
from logging import Logger, getLogger
from typing import Callable, ClassVar, List, Optional, Tuple

# First-party imports
from hscaffold.core.config.exception import SEHarnessFileError
from hscaffold.core.config.file import HarnessConfigFile
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.exception import SETerminalNonInteractiveError
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.theme.enums import LineKind
from hscaffold.core.terminal.progress.progress import ProgressTracker
from hscaffold.core.terminal.prompt.confirm import ConfirmPrompt
from hscaffold.core.terminal.prompt.enums import ConfirmAnswer
from hscaffold.core.terminal.version.version import PackageVersion
from hscaffold.engine.managed.file.manifest.manifest import ManifestFile
from hscaffold.extension.adapter.lookup.lookup import AdapterLookup
from hscaffold.model.core.config.harness.config.exception import SEInvalidHarnessConfigException
from hscaffold.model.module.lifecycle.root.roots import ScopeRoots
from hscaffold.model.module.setup.state.state import SetupState
from hscaffold.model.module.setup.step.enums import SetupStepState
from hscaffold.module.setup.check.verification.exception import SESetupVerificationProblems
from hscaffold.module.setup.generation.generation import SetupGeneration
from hscaffold.module.setup.generation.pack.set import PackSet
from hscaffold.module.setup.generation.sequence.exception import (
    SESetupSequenceConfigUnreadable,
    SESetupSequenceStepFailed,
)
from hscaffold.module.setup.generation.sequence.sequence import SetupSequence
from hscaffold.module.setup.generation.sequence.state.exception import SESetupStateFileError
from hscaffold.module.setup.generation.sequence.state.state import SetupStateFile
from hscaffold.module.setup.generation.step.performer.performer import StepPerformer
from hscaffold.module.setup.generation.step.run.factory.factory import StepRunFactory
from hscaffold.module.setup.generation.step.run.performed.factory.factory import PerformedStepFactory
from hscaffold.module.setup.init.resume.enums import ResumeOutcome
from hscaffold.module.setup.init.resume.exception import (
    SESetupResumeConfigChanged,
    SESetupResumeFinished,
    SESetupResumeStateDamaged,
)


class SetupResume:
    """Find an interrupted setup in the folder, check it, show its steps, ask, then play the steps not done.

    Attributes:
        COMMAND (ClassVar[str]): The command that shows the screens.
        CONFIG_FILE (ClassVar[str]): The configuration file read from the project, whose hash the state keeps.
        CONFIG_ACTION (ClassVar[str]): The action offered when the configuration cannot be used.
        STOPPED_LINE (ClassVar[str]): The line shown when the person stops the steps.
        CONFIG_OPTION (ClassVar[str]): The option that answers the question without a terminal.
        QUESTION (ClassVar[str]): The question asked before the resume.
        roots (ScopeRoots): The project and home folders.
        engine_version (str): The version of the engine that generates the files.
        config_given (bool): Whether ``--config`` was given, which means no question is asked.
        packs (PackSet): The language packs.
        lookup (AdapterLookup): The adapters.
        console (TerminalConsole): The writer of the screens.
        clock (Callable[[], float]): Gives the time in seconds.
        state_file (SetupStateFile): The file that holds the setup state.
        manifest_file (ManifestFile): The manifest file, whose presence means a finished setup.
        config_file (HarnessConfigFile): The reader of ``harness.yaml``.
        sequence (SetupSequence): The sequence that plans and plays the steps.
        logger (Logger): The logger of the resume.

    Notes:
        - The entry method is ``resume``, which returns ``None`` when there is nothing to resume.
        - **No refusal writes a file**: the checks run before the sequence plays.
        - **A refusal of the configuration is raised before anything is printed.**
    """

    COMMAND: ClassVar[str] = "init"
    CONFIG_FILE: ClassVar[str] = "harness.yaml"
    CONFIG_ACTION: ClassVar[str] = "Restore harness.yaml, or remove .hscaffold/setup.json to start the setup over."
    STOPPED_LINE: ClassVar[str] = "Stopped: finished steps are kept and `hscaffold init` resumes."
    CONFIG_OPTION: ClassVar[str] = "--config"
    QUESTION: ClassVar[str] = "Resume the setup?"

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
        """Create the resume.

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
        self.manifest_file = ManifestFile()
        self.config_file = HarnessConfigFile()
        self.sequence = SetupSequence(roots.project, self.packs, self.lookup)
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

    def find(self) -> Optional[SetupState]:
        """Find the setup state of the project.

        Returns:
            Optional[SetupState]: The state, or ``None`` when there is none.

        Raises:
            SESetupResumeStateDamaged: If the state file cannot be read or is invalid.
        """
        try:
            return self.state_file.read(self.roots.project)
        except SESetupStateFileError as error:
            self.logger.error("The setup state is damaged: %s.", type(error).__name__)
            raise SESetupResumeStateDamaged(
                error.cause,
                f"Remove {self.state_file.location(self.roots.project)} to start the setup over.",
            ) from error

    def check_config(self, state: SetupState) -> None:
        """Check that harness.yaml is the one the setup began with.

        Args:
            state (SetupState): The state to resume.

        Raises:
            SESetupResumeConfigChanged: If the file is missing or its hash differs from the state's.
        """
        path = self.roots.project / self.CONFIG_FILE
        action = f"Restore {path} as it was, or remove {self.state_file.location(self.roots.project)} to start over."
        try:
            current = self.sequence.config_hash()
        except SESetupSequenceConfigUnreadable as error:
            self.logger.error("The configuration %s cannot be read.", path)
            raise SESetupResumeConfigChanged(f"{path} is missing or cannot be read.", action) from error
        if current != state.config_hash:
            self.logger.error("The configuration %s changed since the setup began.", path)
            raise SESetupResumeConfigChanged(f"{path} changed since the setup began.", action)
        self.logger.debug("The configuration %s is unchanged.", path)

    def show(self, state: SetupState) -> None:
        """Show the steps, the done ones marked as skipped.

        Args:
            state (SetupState): The state to resume.
        """
        first = state.first_to_run()
        number = first.order if first else len(state.steps)
        self.console.line(LineKind.INFORMATION, f"Resuming a setup that stopped at step {number}.")
        for step in state.ordered_steps():
            match step.state:
                case SetupStepState.DONE:
                    self.console.line(LineKind.DONE, f"{step.order} {step.title}: already done, skipped.")
                case SetupStepState.SKIPPED:
                    self.console.line(LineKind.SKIPPED, f"{step.order} {step.title}: skipped.")
                case _:
                    self.console.line(LineKind.WAITING, f"{step.order} {step.title}: will run.")
        self.logger.debug("Showed %d steps.", len(state.steps))

    def confirm(self) -> bool:
        """Ask whether to resume, only in a terminal and without ``--config``.

        Returns:
            bool: ``True`` to resume, ``False`` when the person refused.
        """
        if self.config_given:
            self.logger.debug("No question: %s was given.", self.CONFIG_OPTION)
            return True
        try:
            answer = ConfirmPrompt(self.console, self.QUESTION, self.CONFIG_OPTION, default=True).ask()
        except SETerminalNonInteractiveError as error:
            self.logger.warning("The input ended before an answer: %s.", type(error).__name__)
            answer = ConfirmAnswer.UNATTENDED
        match answer:
            case ConfirmAnswer.NO:
                self.logger.info("The person declined to resume.")
                return False
            case _:
                return True

    async def play(self, factory: StepRunFactory) -> ResumeOutcome:
        """Check the state, show its steps, ask, then play the steps not done.

        Args:
            factory (StepRunFactory): The factory that builds the run of each step.

        Returns:
            ResumeOutcome: How the resume ended.

        Raises:
            SESetupResumeFinished: If there is no state but a manifest.
        """
        state = self.find()
        if state is None:
            manifest = self.manifest_file.location(self.roots.project)
            if manifest.exists():
                self.logger.error("The setup of %s is finished.", self.roots.project)
                raise SESetupResumeFinished(
                    f"The setup of {self.roots.project} is finished.",
                    "Run the setup in an empty folder, or remove the project's files to start over.",
                )
            self.logger.info("No setup to resume in %s.", self.roots.project)
            return ResumeOutcome.NO_SETUP
        self.check_config(state)
        self.show(state)
        if not self.confirm():
            self.console.line(LineKind.INFORMATION, "Nothing was changed.")
            return ResumeOutcome.DECLINED
        await self.sequence.play(state, factory)
        self.logger.info("Resumed the setup of %s.", self.roots.project)
        return ResumeOutcome.RESUMED

    async def resume(self) -> Optional[ExitCode]:
        """Resume the interrupted setup of the project, if there is one, and end with the done screen.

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
        steps = self.sequence.steps(config)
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
            outcome = await self.play(PerformedStepFactory(performer))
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
