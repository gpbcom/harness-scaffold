from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Optional

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.file.text.exception import SETextFileError
from hscaffold.core.file.text.text import TextFile
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.theme.enums import LineKind
from hscaffold.model.module.rule.entry.entry import RuleEntry
from hscaffold.model.module.rule.page.page import RulePage
from hscaffold.module.rule.exception import (
    SERuleError,
    SERuleInputMissingError,
    SERuleStatementTooLongError,
)
from hscaffold.module.rule.flow import RulesFlow
from hscaffold.module.rule.index.index import RuleIndexFile
from hscaffold.module.rule.index.page.page import RulePageFile


class RuleCreation(RulesFlow):
    """The flow of ``hscaffold rule new``: one rule, its page and its index entry.

    Attributes:
        COMMAND (ClassVar[str]): The command the flow serves.
        NEXT_STEP (ClassVar[str]): The step printed once the rule exists, as a new rule has no enforcer yet.
        index (RuleIndexFile): The reader and writer of the index.
        pages (RulePageFile): The writer of the pages.
        logger (Logger): The logger of the flow.

    Notes:
        - **A refusal changes no file**, and a failed append removes the page just written.
        - **No rule text is logged**, only IDs and paths.
    """

    COMMAND: ClassVar[str] = "rule new"
    NEXT_STEP: ClassVar[str] = "hscaffold rule enforce {rule_id} --kind <kind> --path <path> --what <text>"

    def __init__(
        self,
        root: Path,
        console: Optional[TerminalConsole] = None,
        index: Optional[RuleIndexFile] = None,
        pages: Optional[RulePageFile] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the flow.

        Args:
            root (Path): The project root.
            console (Optional[TerminalConsole]): The console to use, a new one when ``None``.
            index (Optional[RuleIndexFile]): The index file to use, a new one when ``None``.
            pages (Optional[RulePageFile]): The page file to use, a new one when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        super().__init__(root, console)
        self.index = index if index else RuleIndexFile()
        self.pages = pages if pages else RulePageFile()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _input(self, name: str, flag: str, value: Optional[str], non_interactive: bool) -> str:
        """Give one input, asking for it when it is missing and the run is interactive.

        Args:
            name (str): The question, such as ``Statement``.
            flag (str): The option that gives the input, such as ``--statement``.
            value (Optional[str]): The value given on the command line.
            non_interactive (bool): Whether nothing may be asked.

        Returns:
            str: The stripped input.

        Raises:
            SERuleInputMissingError: When the input is missing, or the answer is blank.
        """
        if value is not None and value.strip():
            return value.strip()
        if non_interactive:
            self.logger.error("The option %s is missing.", flag)
            raise SERuleInputMissingError(
                f"The option {flag} is missing.",
                f"Give {flag}, or run the command without --non-interactive.",
            )
        self.logger.debug("Asking for the %s.", name.lower())
        answer = self.console.read(name)
        if answer is None or not answer.strip():
            self.logger.error("The answer for %s is blank.", name.lower())
            raise SERuleInputMissingError(
                f"The answer for {name.lower()} is blank.",
                f"Answer the question, or give {flag}.",
            )
        return answer.strip()

    def _limit(self, statement: str, lines_max: int) -> None:
        """Check the number of lines of a statement.

        Args:
            statement (str): The statement.
            lines_max (int): The most lines allowed.

        Raises:
            SERuleStatementTooLongError: When the statement has more lines than the limit.
        """
        count = len(statement.splitlines())
        if count > lines_max:
            self.logger.error("The statement has %d lines, over the limit of %d.", count, lines_max)
            raise SERuleStatementTooLongError(
                f"The statement has {count} lines, and the limit is {lines_max}.",
                "Shorten the statement, and put the detail in the Why part.",
            )

    ############################
    # Publicly Exposed Methods #
    ############################

    def create(
        self,
        title: str,
        statement: Optional[str] = None,
        why: Optional[str] = None,
        check: Optional[str] = None,
        non_interactive: bool = False,
    ) -> ExitCode:
        """Create a rule: its index entry and its page.

        Args:
            title (str): The title of the rule.
            statement (Optional[str]): The statement, asked for when missing.
            why (Optional[str]): The reason, asked for when missing.
            check (Optional[str]): How the rule is checked, asked for when missing.
            non_interactive (bool): Whether nothing may be asked.

        Returns:
            ExitCode: ``ExitCode.SUCCESS`` once the rule is written.

        Raises:
            SERuleError: When the configuration, an input, the index, the statement or the page is refused.
            SETextFileError: When the index or the page cannot be read or written.
            SEInvalidRuleEntryException: When the title or the statement is invalid.
        """
        config = self.harness()
        settings = self.settings(config)
        statement_text = self._input("Statement", "--statement", statement, non_interactive)
        why_text = self._input("Why", "--why", why, non_interactive)
        check_text = self._input("Check", "--check", check, non_interactive)
        index_path = self.project_path(settings.index_path)
        entries = self.index.entries(index_path)
        rule_id = self.index.next_id(entries, settings.id_prefix)
        self._limit(statement_text, settings.statement_lines_max)
        entry = RuleEntry(id=rule_id, title=title, statement=statement_text)
        page_path = self.pages.page_path(self.project_path(settings.pages_dir), rule_id)
        page = RulePage(id=rule_id, title=entry.title, rule=statement_text, why=why_text, check=check_text)
        self.pages.add(page_path, page)
        try:
            self.index.append(index_path, entry, self.index.link(index_path, page_path))
        except (SERuleError, SETextFileError):
            self.logger.error("Removing the page of %s, as the index was not written.", rule_id)
            TextFile().remove(page_path)
            raise
        self.logger.info("Created the rule %s.", rule_id)
        self.console.header(self.COMMAND, f"{rule_id}: {entry.title}")
        self.console.line(LineKind.DONE, f"Created {rule_id}: {entry.title}.")
        self.console.line(LineKind.INFORMATION, f"Page: {page_path}")
        self.console.line(LineKind.NEXT_STEP, self.NEXT_STEP.format(rule_id=rule_id))
        return ExitCode.SUCCESS
