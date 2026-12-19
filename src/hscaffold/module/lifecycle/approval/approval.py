from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, Optional

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.theme.enums import LineKind
from hscaffold.core.terminal.prompt.confirm import ConfirmPrompt
from hscaffold.core.terminal.prompt.enums import ConfirmAnswer


class WriteApproval:
    """The person's approval of a write: nothing is written without it (D49).

    Attributes:
        YES_OPTION (ClassVar[str]): The option that approves the write without a question.
        UNATTENDED (ClassVar[str]): The line printed when there is no terminal and no ``--yes``.
        DECLINED (ClassVar[str]): The line printed when the person declines.
        console (TerminalConsole): The console to ask and print through.
        assume_yes (bool): Whether ``--yes`` was given.
        logger (Logger): Logger instance.
    """

    YES_OPTION: ClassVar[str] = "--yes"
    UNATTENDED: ClassVar[str] = (
        "Nothing written: no terminal to confirm. Run hscaffold {command} --yes to write the changes."
    )
    DECLINED: ClassVar[str] = "Nothing written."

    def __init__(self, console: TerminalConsole, assume_yes: bool = False, logger: Optional[Logger] = None) -> None:
        """Create the approval.

        Args:
            console (TerminalConsole): The console to ask and print through.
            assume_yes (bool): Whether ``--yes`` was given.
            logger (Optional[Logger]): Logger to use. A logger named after the module is created when omitted.
        """
        self.console = console
        self.assume_yes = assume_yes
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def confirm(self, question: str) -> ConfirmAnswer:
        """Ask whether to write, unless ``--yes`` was given.

        Args:
            question (str): The question to ask.

        Returns:
            ConfirmAnswer: ``YES`` at once with ``--yes``, otherwise the answer, ``UNATTENDED`` with no terminal.
        """
        if self.assume_yes:
            self.logger.debug("The write is approved by --yes.")
            return ConfirmAnswer.YES
        answer = ConfirmPrompt(self.console, question, self.YES_OPTION, default=False).ask()
        self.logger.info("The write was answered %s.", answer.value)
        return answer

    def settle(self, answer: ConfirmAnswer, command: str) -> Optional[ExitCode]:
        """Turn an answer that does not approve the write into the exit code of the command.

        Args:
            answer (ConfirmAnswer): The answer given.
            command (str): The command named in the unattended line.

        Returns:
            Optional[ExitCode]: ``FAILURE`` with no terminal, ``SUCCESS`` when declined, ``None`` when approved.
        """
        match answer:
            case ConfirmAnswer.UNATTENDED:
                self.logger.warning("Nothing written for %s: no terminal.", command)
                self.console.line(LineKind.WARNING, self.UNATTENDED.format(command=command))
                return ExitCode.FAILURE
            case ConfirmAnswer.NO:
                self.logger.info("Nothing written for %s: declined.", command)
                self.console.line(LineKind.INFORMATION, self.DECLINED)
                return ExitCode.SUCCESS
            case _:
                self.logger.debug("The write of %s goes ahead.", command)
                return None
