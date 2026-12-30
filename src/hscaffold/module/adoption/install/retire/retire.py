from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, List, Optional, Sequence

# First-party imports
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.prompt.confirm import ConfirmPrompt
from hscaffold.core.terminal.prompt.enums import ConfirmAnswer
from hscaffold.model.module.adoption.rule.rule import ExtractedRule
from hscaffold.module.adoption.install.rule.rule import AdoptedRuleFiles


class RuleFileRetirement:
    """The offer to remove a team rule file whose rules were all adopted (UC-F2-07).

    Attributes:
        QUESTION (ClassVar[str]): The question asked for one file, ``{path}`` being the file.
        ANSWER_FROM (ClassVar[str]): The option named by the prompt for a run without a terminal.
        console (TerminalConsole): The console the question is asked through.
        logger (Logger): The logger of the offer.

    Notes:
        - **Keep comes first**: only a typed yes removes a file, and nothing else does.
        - **Nothing is removed here**: the caller removes the files chosen, after their backup (BR-F2-01).
    """

    QUESTION: ClassVar[str] = "Remove {path}? Every rule of it is now a harness rule, and a backup is saved first."
    ANSWER_FROM: ClassVar[str] = "--yes"

    def __init__(self, console: TerminalConsole, logger: Optional[Logger] = None) -> None:
        """Create the offer.

        Args:
            console (TerminalConsole): The console the question is asked through.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.console = console
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def candidates(self, team_paths: Sequence[str], rules: Sequence[ExtractedRule]) -> List[str]:
        """List the team files whose rules were all adopted.

        Args:
            team_paths (Sequence[str]): The team's files, relative to the project root.
            rules (Sequence[ExtractedRule]): The extracted rules, with their sources and statuses.

        Returns:
            List[str]: The files that at least one rule comes from and whose rules are all kept, sorted.
        """
        sourced = {source.path for rule in rules for source in rule.sources}
        dropped = {source.path for rule in rules if rule.status not in AdoptedRuleFiles.KEPT for source in rule.sources}
        found = sorted(path for path in set(team_paths) if path in sourced and path not in dropped)
        self.logger.debug("%d of %d team files can be retired.", len(found), len(team_paths))
        return found

    def ask(self, candidates: Sequence[str], assume_yes: bool) -> List[str]:
        """Ask, file by file, whether to remove it.

        Args:
            candidates (Sequence[str]): The files that can be retired.
            assume_yes (bool): Whether ``--yes`` was given, which keeps every file without asking.

        Returns:
            List[str]: The files to remove, in the order given.
        """
        if assume_yes:
            self.logger.info("Kept %d rule files without asking.", len(candidates))
            return []
        chosen: List[str] = []
        for path in candidates:
            question = self.QUESTION.format(path=path)
            if ConfirmPrompt(self.console, question, self.ANSWER_FROM, default=False).ask() == ConfirmAnswer.YES:
                chosen.append(path)
        self.logger.info("Chose to remove %d of %d rule files.", len(chosen), len(candidates))
        return chosen
