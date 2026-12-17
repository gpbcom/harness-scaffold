from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Optional

# First-party imports
from hscaffold.core.terminal.exception import SETerminalNonInteractiveError
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.theme.enums import LineKind
from hscaffold.core.terminal.prompt.confirm import ConfirmPrompt
from hscaffold.core.terminal.prompt.enums import ConfirmAnswer
from hscaffold.engine.managed.file.manifest.manifest import ManifestFile
from hscaffold.model.module.setup.state.state import SetupState
from hscaffold.model.module.setup.step.enums import SetupStepState
from hscaffold.module.setup.generation.sequence.exception import SESetupSequenceConfigUnreadable
from hscaffold.module.setup.generation.sequence.sequence import SetupSequence
from hscaffold.module.setup.generation.sequence.state.exception import SESetupStateFileError
from hscaffold.module.setup.generation.sequence.state.state import SetupStateFile
from hscaffold.module.setup.generation.step.run.factory.factory import StepRunFactory
from hscaffold.module.setup.init.resume.enums import ResumeOutcome
from hscaffold.module.setup.init.resume.exception import (
    SESetupResumeConfigChanged,
    SESetupResumeFinished,
    SESetupResumeStateDamaged,
)


class SetupResume:
    """Resume an interrupted setup: check its state, show its steps, ask, then play the steps not done.

    Attributes:
        CONFIG_FILE (str): The name of the configuration file whose hash the state keeps.
        CONFIG_OPTION (str): The option that answers the question without a terminal.
        QUESTION (str): The question asked before the resume.
        project_root (Path): The project folder.
        factory (StepRunFactory): The factory that builds the run of each step.
        config_given (bool): Whether ``--config`` was given, which means no question is asked.
        console (TerminalConsole): The console that shows the steps and asks.
        state_file (SetupStateFile): The file that holds the state.
        manifest_file (ManifestFile): The manifest file, whose presence means a finished setup.
        sequence (SetupSequence): The sequence that plays the steps.
        logger (Logger): The logger of the resume.

    Notes:
        - **No refusal writes a file**: the checks run before the sequence plays.
    """

    CONFIG_FILE: ClassVar[str] = "harness.yaml"
    CONFIG_OPTION: ClassVar[str] = "--config"
    QUESTION: ClassVar[str] = "Resume the setup?"

    def __init__(
        self,
        project_root: Path,
        factory: StepRunFactory,
        config_given: bool = False,
        console: Optional[TerminalConsole] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the resume.

        Args:
            project_root (Path): The project folder.
            factory (StepRunFactory): The factory that builds the run of each step.
            config_given (bool): Whether ``--config`` was given.
            console (Optional[TerminalConsole]): The console to use, a terminal console by default.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.project_root = project_root
        self.factory = factory
        self.config_given = config_given
        self.console = console if console else TerminalConsole()
        self.state_file = SetupStateFile()
        self.manifest_file = ManifestFile()
        self.sequence = SetupSequence(project_root, factory)
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def find(self) -> Optional[SetupState]:
        """Find the setup state of the project.

        Returns:
            Optional[SetupState]: The state, or ``None`` when there is none.

        Raises:
            SESetupResumeStateDamaged: If the state file cannot be read or is invalid.
        """
        try:
            return self.state_file.read(self.project_root)
        except SESetupStateFileError as error:
            self.logger.error("The setup state is damaged: %s.", type(error).__name__)
            raise SESetupResumeStateDamaged(
                error.cause,
                f"Remove {self.state_file.location(self.project_root)} to start the setup over.",
            ) from error

    def check_config(self, state: SetupState) -> None:
        """Check that harness.yaml is the one the setup began with.

        Args:
            state (SetupState): The state to resume.

        Raises:
            SESetupResumeConfigChanged: If the file is missing or its hash differs from the state's.
        """
        path = self.project_root / self.CONFIG_FILE
        action = f"Restore {path} as it was, or remove {self.state_file.location(self.project_root)} to start over."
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

    async def resume(self) -> ResumeOutcome:
        """Resume the interrupted setup of the project, if there is one.

        Returns:
            ResumeOutcome: How the resume ended.

        Raises:
            SESetupResumeFinished: If there is no state but a manifest.
        """
        state = self.find()
        if state is None:
            manifest = self.manifest_file.location(self.project_root)
            if manifest.exists():
                self.logger.error("The setup of %s is finished.", self.project_root)
                raise SESetupResumeFinished(
                    f"The setup of {self.project_root} is finished.",
                    "Run the setup in an empty folder, or remove the project's files to start over.",
                )
            self.logger.info("No setup to resume in %s.", self.project_root)
            return ResumeOutcome.NO_SETUP
        self.check_config(state)
        self.show(state)
        if not self.confirm():
            self.console.line(LineKind.INFORMATION, "Nothing was changed.")
            return ResumeOutcome.DECLINED
        await self.sequence.play(state)
        self.logger.info("Resumed the setup of %s.", self.project_root)
        return ResumeOutcome.RESUMED
