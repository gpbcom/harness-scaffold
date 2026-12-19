from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, FrozenSet, List, Optional

# First-party imports
from hscaffold.model.core.config.rule.hook.config import RuleHooksConfig
from hscaffold.model.module.rule.hook.decision.decision import HookDecision
from hscaffold.model.module.rule.hook.enums import HookName
from hscaffold.model.module.rule.hook.event.event import HookEvent
from hscaffold.module.rule.hook.guard.guard import GuardHook
from hscaffold.module.rule.hook.guard.shell.shell import ShellCommandReader


class GuardConfirmHook(GuardHook):
    """Refuse an agent's ``--yes`` on any command of ``hscaffold``.

    Attributes:
        NAME (ClassVar[HookName]): The name the hook answers to.
        MODULE (ClassVar[str]): The module that switches the hook.
        RULE (ClassVar[str]): The rule a refusal cites.
        ALLOWED (ClassVar[str]): What the agent may do instead.
        PROGRAM (ClassVar[str]): The base name of the program whose confirmation is guarded.
        YES_FLAGS (ClassVar[FrozenSet[str]]): The options that confirm a write.
        reader (ShellCommandReader): Reads the command as simple commands.
        logger (Logger): The logger of the guard.

    Notes:
        - **The text of a command is never logged or repeated.**
        - **A command that cannot be read is refused.**
        - The guard starts no process: it reads the words of the command only.
    """

    NAME: ClassVar[HookName] = HookName.GUARD_CONFIRM
    MODULE: ClassVar[str] = "tickets"
    RULE: ClassVar[str] = "BR-F3-08 and REQ-T08-07, an agent never confirms a write for the person."
    ALLOWED: ClassVar[str] = "Run the command without --yes, show the person its preview and let the person confirm."
    PROGRAM: ClassVar[str] = "hscaffold"
    YES_FLAGS: ClassVar[FrozenSet[str]] = frozenset({"--yes", "-y"})

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the guard.

        Args:
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        super().__init__()
        self.reader = ShellCommandReader()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _program(self, word: str) -> str:
        """Find the base name of a program.

        Args:
            word (str): The program word.

        Returns:
            str: The base name, lower case, without ``.exe``.
        """
        name = Path(word.replace("\\", "/")).name.lower()
        self.logger.debug("Read the base name of a program of %d characters.", len(name))
        return name[:-4] if name.endswith(".exe") else name

    def _confirms(self, words: List[str]) -> bool:
        """Tell whether a simple command passes ``--yes`` to the program.

        Args:
            words (List[str]): The words of the command.

        Returns:
            bool: True when a word after the program is a confirming option.
        """
        for index, word in enumerate(words):
            if self._program(word) == self.PROGRAM:
                later = words[index + 1 :]
                found = any(arg in self.YES_FLAGS or arg.startswith("--yes=") for arg in later)
                self.logger.debug("Judged %d words after the program.", len(later))
                return found
        return False

    ############################
    # Publicly Exposed Methods #
    ############################

    async def decide(self, event: HookEvent, settings: RuleHooksConfig) -> HookDecision:
        """Decide whether a shell command may run.

        Args:
            event (HookEvent): The event of the tool, read for its command only.
            settings (RuleHooksConfig): The hook settings of ``harness.yaml``, not used.

        Returns:
            HookDecision: The refusal, naming its rule, or the allowance with no message.
        """
        if event.command is None:
            self.logger.debug("The event holds no command.")
            return self._allowed()
        commands = self.reader.commands(event.command)
        if commands is None:
            self.logger.warning("A command could not be read.")
            return self._refusal("Refused: the command cannot be read.", self.RULE, self.ALLOWED)
        for words in commands:
            if self._confirms(words):
                return self._refusal(
                    "Refused: an agent passed --yes to hscaffold, which confirms a write for the person.",
                    self.RULE,
                    self.ALLOWED,
                )
        self.logger.debug("The command is allowed.")
        return self._allowed()
