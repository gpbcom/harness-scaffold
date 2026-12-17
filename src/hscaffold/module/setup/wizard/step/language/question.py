from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import List, Optional

# First-party imports
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.prompt.choice.choice import ChoicePrompt
from hscaffold.extension.pack.pack import LanguagePack
from hscaffold.model.module.setup.language.choice.choice import LanguageChoice
from hscaffold.module.setup.exception import SESetupToolchainUnknownError


class ToolchainQuestion:
    """Ask which toolchain a language pack uses, when it declares several.

    Attributes:
        console (TerminalConsole): The console to write and read through.
        logger (Logger): The logger of the question.

    Notes:
        - **The first toolchain a pack declares is its default**, held as no toolchain at all in the choice.
    """

    def __init__(self, console: TerminalConsole, logger: Optional[Logger] = None) -> None:
        """Create the question.

        Args:
            console (TerminalConsole): The console to write and read through.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.console = console
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def tools(self, pack: LanguagePack, toolchain: str) -> List[str]:
        """List the programs a toolchain runs.

        Args:
            pack (LanguagePack): The pack.
            toolchain (str): The toolchain, declared by the pack.

        Returns:
            List[str]: The distinct first arguments of the toolchain's commands, in order.
        """
        found: List[str] = []
        for command in pack.commands(toolchain):
            program = command.arguments[0]
            if program not in found:
                found.append(program)
        self.logger.debug("The toolchain %s runs %d programs.", toolchain, len(found))
        return found

    def validate(self, pack: LanguagePack, toolchain: str) -> str:
        """Check that a toolchain is one the pack declares.

        Args:
            pack (LanguagePack): The pack.
            toolchain (str): The toolchain to check.

        Returns:
            str: The toolchain, unchanged.

        Raises:
            SESetupToolchainUnknownError: If the pack does not declare the toolchain.
        """
        description = pack.describe()
        if toolchain in description.toolchains:
            self.logger.debug("The toolchain %s is declared by %s.", toolchain, description.id)
            return toolchain
        self.logger.error("The toolchain %s is not declared by %s.", toolchain, description.id)
        raise SESetupToolchainUnknownError(
            f"The pack {description.id} declares no toolchain {toolchain!r}, only {', '.join(description.toolchains)}.",
            "Choose one of the declared toolchains.",
        )

    def choose(self, pack: LanguagePack) -> LanguageChoice:
        """Ask the toolchain of a pack, unless it declares only one.

        Args:
            pack (LanguagePack): The pack.

        Returns:
            LanguageChoice: The pack with no toolchain for its first one, else with the toolchain named.
        """
        description = pack.describe()
        names = list(description.toolchains)
        if len(names) <= 1:
            self.logger.debug("The pack %s has one toolchain, not asked.", description.id)
            return LanguageChoice(id=description.id)
        self.console.write(f"Which toolchain should the {description.name} pack use?")
        width = max(len(name) for name in names)
        for position, name in enumerate(names):
            mark = "(o)" if position == 0 else "( )"
            self.console.text(f"{mark} {name.ljust(width)}   {', '.join(self.tools(pack, name))}")
        answer = ChoicePrompt(self.console, "Toolchain", "languages", choices=names, default=names[0]).ask()
        self.logger.info("The toolchain %s was chosen for %s.", answer, description.id)
        if answer == names[0]:
            return LanguageChoice(id=description.id)
        return LanguageChoice(id=description.id, toolchain=answer)
