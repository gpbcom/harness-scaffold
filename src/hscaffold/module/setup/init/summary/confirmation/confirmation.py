from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, Mapping, Optional, Sequence, Tuple

# First-party imports
from hscaffold.core.config.exception import SEHarnessFileUnwritable
from hscaffold.core.config.file import HarnessConfigFile
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.theme.enums import LineKind
from hscaffold.core.terminal.prompt.choice.choice import ChoicePrompt
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.config.harness.config.exception import SEHarnessConfigCredential
from hscaffold.model.core.config.language.exception import SELanguageConfigUnknownToolchain
from hscaffold.model.module.setup.summary.enums import SummaryChoice, SummaryStep
from hscaffold.model.module.setup.summary.summary import SetupSummary
from hscaffold.module.setup.init.summary.screen.screen import SummaryScreen


class SummaryConfirmation:
    """Ask whether to write the files of the summary (UC-F1-06) and save ``harness.yaml`` on yes.

    Attributes:
        HARNESS_FILE (ClassVar[str]): The name of the file that holds the answers.
        QUESTION (ClassVar[str]): The question asked after the summary.
        STEP_QUESTION (ClassVar[str]): The question asked to choose a step to change.
        ANSWER_FROM (ClassVar[str]): The option that answers the questions without a terminal.
        NOTHING_WRITTEN (ClassVar[str]): The line printed on no.
        KEYS (ClassVar[Dict[str, SummaryChoice]]): The choice of each key.
        console (TerminalConsole): The console everything is printed and asked through.
        screen (SummaryScreen): The screen that shows the summary.
        config_file (HarnessConfigFile): The file that writes ``harness.yaml``.
        logger (Logger): The logger of the confirmation.

    Notes:
        - Nothing is written before a yes (BR-F1-01).
        - **No answer, value or YAML text is ever logged**: only paths, choices and exception type names.
    """

    HARNESS_FILE: ClassVar[str] = "harness.yaml"
    QUESTION: ClassVar[str] = "Write these files? y yes, n no, e edit an answer, default n"
    STEP_QUESTION: ClassVar[str] = "Which step do you want to change?"
    ANSWER_FROM: ClassVar[str] = "--config harness.yaml"
    NOTHING_WRITTEN: ClassVar[str] = "Nothing was written."
    KEYS: ClassVar[Dict[str, SummaryChoice]] = {"y": SummaryChoice.YES, "n": SummaryChoice.NO, "e": SummaryChoice.EDIT}

    def __init__(
        self,
        console: Optional[TerminalConsole] = None,
        screen: Optional[SummaryScreen] = None,
        config_file: Optional[HarnessConfigFile] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the confirmation.

        Args:
            console (Optional[TerminalConsole]): The console, a new one by default.
            screen (Optional[SummaryScreen]): The screen, one on the console by default.
            config_file (Optional[HarnessConfigFile]): The file writer, a new one by default.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.console = console if console else TerminalConsole()
        self.screen = screen if screen else SummaryScreen(self.console)
        self.config_file = config_file if config_file else HarnessConfigFile()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _check(self, config: HarnessConfig, toolchains: Mapping[str, Sequence[str]]) -> None:
        """Check the chosen toolchains before anything is shown.

        Args:
            config (HarnessConfig): The answers.
            toolchains (Mapping[str, Sequence[str]]): The declared toolchains by pack id.

        Raises:
            SELanguageConfigUnknownToolchain: If a toolchain is not declared by its pack.
        """
        try:
            config.check_toolchains(toolchains)
        except SELanguageConfigUnknownToolchain as error:
            self.logger.error("Refused a toolchain: %s.", type(error).__name__)
            raise

    def _save(self, summary: SetupSummary, config: HarnessConfig, toolchains: Mapping[str, Sequence[str]]) -> None:
        """Write ``harness.yaml`` in the folder of the summary.

        Args:
            summary (SetupSummary): The summary, which names the folder.
            config (HarnessConfig): The answers.
            toolchains (Mapping[str, Sequence[str]]): The declared toolchains by pack id.

        Raises:
            SEHarnessFileUnwritable: If the file cannot be written.
            SEHarnessConfigCredential: If the answers hold a credential.
        """
        path = Path(summary.folder) / self.HARNESS_FILE
        try:
            self.config_file.write(config.without_default_toolchains(toolchains), path)
        except (SEHarnessFileUnwritable, SEHarnessConfigCredential) as error:
            self.logger.error("Could not write %s: %s.", path, type(error).__name__)
            raise
        self.console.line(LineKind.DONE, f"Wrote {path}.")
        self.logger.info("Wrote %s.", path)

    ############################
    # Publicly Exposed Methods #
    ############################

    def ask(self) -> SummaryChoice:
        """Ask whether to write the files.

        Returns:
            SummaryChoice: The choice, no for an empty line.

        Raises:
            SETerminalNonInteractiveError: If nobody can answer.
        """
        key = ChoicePrompt(self.console, self.QUESTION, self.ANSWER_FROM, list(self.KEYS), default="n").ask()
        choice = self.KEYS[key]
        self.logger.debug("Chose %s.", choice.value)
        return choice

    def ask_step(self) -> SummaryStep:
        """Ask which step to change.

        Returns:
            SummaryStep: The step chosen.

        Raises:
            SETerminalNonInteractiveError: If nobody can answer.
        """
        choices = [step.value for step in SummaryStep]
        value = ChoicePrompt(self.console, self.STEP_QUESTION, self.ANSWER_FROM, choices).ask()
        step = SummaryStep(value)
        self.logger.debug("Chose the step %s.", step.value)
        return step

    def confirm(
        self, summary: SetupSummary, config: HarnessConfig, toolchains: Mapping[str, Sequence[str]]
    ) -> Tuple[SummaryChoice, Optional[SummaryStep]]:
        """Show the summary, ask for the confirmation and act on the answer.

        Args:
            summary (SetupSummary): The summary to show.
            config (HarnessConfig): The answers to save on yes.
            toolchains (Mapping[str, Sequence[str]]): The declared toolchains by pack id.

        Returns:
            Tuple[SummaryChoice, Optional[SummaryStep]]: The choice and, for edit, the step to go back to.

        Raises:
            SELanguageConfigUnknownToolchain: If a toolchain is not declared by its pack.
            SEHarnessFileUnwritable: If ``harness.yaml`` cannot be written.
            SEHarnessConfigCredential: If the answers hold a credential.
            SETerminalNonInteractiveError: If nobody can answer.
        """
        self._check(config, toolchains)
        self.screen.display(summary)
        if summary.is_clashing:
            step = summary.clashes[0].steps[0]
            self.logger.warning("Files clash, back to the step %s.", step.value)
            return SummaryChoice.EDIT, step
        choice = self.ask()
        if choice == SummaryChoice.NO:
            self.console.line(LineKind.INFORMATION, self.NOTHING_WRITTEN)
            self.logger.info("Wrote nothing.")
            return SummaryChoice.NO, None
        if choice == SummaryChoice.EDIT:
            return SummaryChoice.EDIT, self.ask_step()
        self._save(summary, config, toolchains)
        return SummaryChoice.YES, None
