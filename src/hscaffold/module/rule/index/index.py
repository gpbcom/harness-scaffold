from __future__ import annotations

# Standard library imports
import os
import re
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Match, NoReturn, Optional, Sequence

# Third-party imports
from pydantic import ValidationError

# First-party imports
from hscaffold.core.exception import SEException
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.file.text.exception import SETextFileError
from hscaffold.core.file.text.text import TextFile
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.theme.enums import LineKind
from hscaffold.model.module.rule.entry.entry import RuleEntry
from hscaffold.model.module.rule.page.page import RulePage
from hscaffold.module.rule.exception import (
    SERuleError,
    SERuleIndexMalformedError,
    SERuleInputMissingError,
    SERuleStatementTooLongError,
)
from hscaffold.module.rule.flow import RulesFlow
from hscaffold.module.rule.index.page.page import RulePageFile


class RuleIndexFile(RulesFlow):
    """The index of the rules of a project: its entries read and appended, and its rules created.

    Attributes:
        COMMAND (ClassVar[str]): The command that creates a rule.
        NEXT_STEP (ClassVar[str]): The step printed once the rule exists, as a new rule has no enforcer yet.
        HEADER (ClassVar[str]): The first line of a new index.
        ENTRY_PATTERN (ClassVar[str]): The regular expression of the first line of an entry.
        CONTINUATION (ClassVar[str]): What starts each further line of a statement.
        RETIRED_MARK (ClassVar[str]): The mark of a retired entry, after its title.
        ENTRY_START (ClassVar[str]): What a line starting an entry begins with.
        root (Path): The project root.
        console (TerminalConsole): The console everything is printed and asked through.
        pages (RulePageFile): The writer of the pages.
        text (TextFile): The reader and writer of the files.
        logger (Logger): The logger of the class.

    Notes:
        - **No rule text is logged**, only paths, IDs, lines and counts.
        - **A refused creation changes no file**, and a failed append removes the page just written.
        - Any line that is no entry or continuation is ignored, so the index may hold headings and prose.
        - A line starting with ``- `` is an entry and is refused when it is not valid, so the index holds no bullets.
        - The retired mark is read before or after the title, and written after it.
    """

    COMMAND: ClassVar[str] = "rule new"
    NEXT_STEP: ClassVar[str] = "hscaffold rule enforce {rule_id} --kind <kind> --path <path> --what <text>"
    HEADER: ClassVar[str] = "# Rules\n"
    ENTRY_PATTERN: ClassVar[str] = (
        r'^- <a id="(?P<anchor>[^"]*)"></a>\[\*\*(?P<id>[^*]+)\*\*\]\((?P<link>[^)]*)\)'
        r"(?P<early> \*Retired\.\*)? \*\*(?P<title>.+?)\*\*(?P<retired> \*Retired\.\*)?(?: (?P<statement>.*))?$"
    )
    CONTINUATION: ClassVar[str] = "  "
    RETIRED_MARK: ClassVar[str] = "*Retired.*"
    ENTRY_START: ClassVar[str] = "- "

    def __init__(
        self,
        root: Path,
        console: Optional[TerminalConsole] = None,
        pages: Optional[RulePageFile] = None,
        text: Optional[TextFile] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the index file.

        Args:
            root (Path): The project root.
            console (Optional[TerminalConsole]): The console to use, a new one when ``None``.
            pages (Optional[RulePageFile]): The page file to use, a new one when ``None``.
            text (Optional[TextFile]): The reader and writer to use, a new one when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        super().__init__(root, console)
        self.text = text if text else TextFile()
        self.pages = pages if pages else RulePageFile(self.text)
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _refuse(self, source: str, line: int, reason: str, cause: Optional[BaseException] = None) -> NoReturn:
        """Log a malformed index and raise its error.

        Args:
            source (str): The index, named in the cause.
            line (int): The 1-based line at fault.
            reason (str): What is wrong.
            cause (Optional[BaseException]): The error that led to the refusal.

        Raises:
            SERuleIndexMalformedError: Always.
        """
        self.logger.error("The index %s is malformed at line %d.", source, line)
        raise SERuleIndexMalformedError(
            f"The index {source} is malformed at line {line}: {reason}.",
            "Fix the entry of the index.",
        ) from cause

    def _build(self, match: Match[str], lines: List[str], number: int, source: str) -> RuleEntry:
        """Build an entry from its first line and its continuation lines.

        Args:
            match (Match[str]): The match of the first line.
            lines (List[str]): The statement lines.
            number (int): The 1-based line of the entry.
            source (str): The index, named in a refusal.

        Returns:
            RuleEntry: The entry.

        Raises:
            SERuleIndexMalformedError: If the anchor is not the ID in lower case, the statement is empty or the model
                refuses a field.
        """
        rule_id = match.group("id")
        self.logger.debug("Building the entry %s of line %d.", rule_id, number)
        if match.group("anchor") != rule_id.lower():
            self._refuse(source, number, "the anchor is not the ID in lower case")
        if not lines:
            self._refuse(source, number, "the entry has no statement")
        try:
            return RuleEntry(
                id=rule_id,
                title=match.group("title"),
                statement="\n".join(lines),
                retired=match.group("retired") is not None or match.group("early") is not None,
                line=number,
            )
        except (SEException, ValidationError) as error:
            self._refuse(source, number, f"the entry is invalid ({type(error).__name__})", error)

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

    ############################
    # Publicly Exposed Methods #
    ############################

    def check_length(self, statement: str, lines_max: int) -> None:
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

    def parse_entries(self, text: str, source: str) -> List[RuleEntry]:
        """Parse the entries of an index.

        Args:
            text (str): The text of the index.
            source (str): The index, named in a refusal.

        Returns:
            List[RuleEntry]: The entries, in order.

        Raises:
            SERuleIndexMalformedError: If an entry is malformed or an ID is seen twice.
        """
        entries: List[RuleEntry] = []
        seen: List[str] = []
        current: Optional[Match[str]] = None
        current_line = 0
        statement: List[str] = []
        pattern = re.compile(self.ENTRY_PATTERN)
        rows = [*text.split("\n"), ""]
        for number, row in enumerate(rows, start=1):
            if current is not None and row.startswith(self.CONTINUATION) and row.strip():
                statement.append(row[len(self.CONTINUATION) :].rstrip())
                continue
            if current is not None:
                entries.append(self._build(current, statement, current_line, source))
                current = None
            if not row.startswith(self.ENTRY_START):
                continue
            match = pattern.match(row.rstrip())
            if match is None:
                self._refuse(source, number, "the line is no valid entry")
            if match.group("id") in seen:
                self._refuse(source, number, "the ID is already in the index")
            seen.append(match.group("id"))
            current, current_line = match, number
            statement = [match.group("statement")] if match.group("statement") else []
        self.logger.debug("Parsed %d entries of %s.", len(entries), source)
        return entries

    def without(self, text: str, rule_id: str, source: str) -> str:
        """Remove one entry from the text of an index.

        Args:
            text (str): The text of the index.
            rule_id (str): The ID of the rule to remove.
            source (str): The index, named in a refusal.

        Returns:
            str: The text without the entry and its continuation lines, the text itself when the entry is absent.

        Raises:
            SERuleIndexMalformedError: If the index is malformed.
        """
        entry = next((item for item in self.parse_entries(text, source) if item.id == rule_id), None)
        if entry is None or entry.line is None:
            self.logger.debug("The index %s holds no entry %s.", source, rule_id)
            return text
        rows = text.split("\n")
        first = entry.line - 1
        last = first + 1
        while last < len(rows) and rows[last].startswith(self.CONTINUATION) and rows[last].strip():
            last += 1
        self.logger.info("Removed the entry %s of %s, %d lines.", rule_id, source, last - first)
        return "\n".join(rows[:first] + rows[last:])

    def entries(self, path: Path) -> List[RuleEntry]:
        """Read the entries of the index file.

        Args:
            path (Path): The index file.

        Returns:
            List[RuleEntry]: The entries, empty when the file does not exist.

        Raises:
            SETextFileUnreadable: If the file cannot be read.
            SERuleIndexMalformedError: If an entry is malformed.
        """
        if not path.exists():
            self.logger.debug("The index %s does not exist.", path)
            return []
        return self.parse_entries(self.text.read(path), str(path))

    def render_entry(self, entry: RuleEntry, link: str) -> str:
        """Render an entry.

        Args:
            entry (RuleEntry): The entry.
            link (str): The link to the page of the rule.

        Returns:
            str: The lines of the entry, each ending with a line end.
        """
        self.logger.debug("Rendering the entry %s.", entry.id)
        first, *others = entry.statement.split("\n")
        mark = f" {self.RETIRED_MARK}" if entry.retired else ""
        head = f'- <a id="{entry.anchor}"></a>[**{entry.id}**]({link}) **{entry.title}.**{mark} {first}\n'
        return head + "".join(f"{self.CONTINUATION}{line}\n" for line in others)

    def link(self, index_path: Path, page_path: Path) -> str:
        """Give the link from the index to a page.

        Args:
            index_path (Path): The index file.
            page_path (Path): The page file.

        Returns:
            str: The POSIX path of the page relative to the folder of the index.
        """
        return Path(os.path.relpath(page_path, index_path.parent)).as_posix()

    def next_id(self, entries: Sequence[RuleEntry], prefix: str) -> str:
        """Give the next free ID of a prefix.

        Args:
            entries (Sequence[RuleEntry]): The entries of the index, retired ones included.
            prefix (str): The prefix of the IDs.

        Returns:
            str: The prefix, a dash and one more than the highest number of that prefix, or 1.
        """
        numbers = [entry.number for entry in entries if entry.prefix == prefix]
        next_id = f"{prefix}-{max(numbers, default=0) + 1}"
        self.logger.debug("The next ID is %s.", next_id)
        return next_id

    def append_text(self, path: Path, entry: RuleEntry, link: str) -> str:
        """Give the text of the index once an entry is added, without writing it.

        Args:
            path (Path): The index file.
            entry (RuleEntry): The entry to add.
            link (str): The link to the page of the rule.

        Returns:
            str: The whole text, the header and an empty line first when the file does not exist.

        Raises:
            SETextFileUnreadable: If the index cannot be read.
            SERuleIndexMalformedError: If the index is malformed or already holds the ID.
        """
        existing = self.entries(path)
        if any(item.id == entry.id for item in existing):
            self.logger.error("The index %s already holds %s.", path, entry.id)
            raise SERuleIndexMalformedError(
                f"The index {path} already holds {entry.id}.",
                "Use the next free ID of the index.",
            )
        rendered = self.render_entry(entry, link)
        if not path.exists():
            return self.HEADER + "\n" + rendered
        current = self.text.read(path)
        if not current.endswith("\n"):
            current += "\n"
        return current + rendered

    def append(self, path: Path, entry: RuleEntry, link: str) -> bool:
        """Append an entry to the index, creating the index when it does not exist.

        Args:
            path (Path): The index file.
            entry (RuleEntry): The entry to add.
            link (str): The link to the page of the rule.

        Returns:
            bool: ``True`` when the file was written.

        Raises:
            SETextFileUnreadable: If the index cannot be read.
            SETextFileUnwritable: If the index cannot be written.
            SERuleIndexMalformedError: If the index is malformed or already holds the ID.
        """
        return self.text.replace_text(path, self.append_text(path, entry, link))

    def create(
        self,
        title: str,
        statement: Optional[str] = None,
        why: Optional[str] = None,
        check: Optional[str] = None,
        non_interactive: bool = False,
    ) -> ExitCode:
        """Create a rule, its index entry and its page, for ``hscaffold rule new``.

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
        entries = self.entries(index_path)
        rule_id = self.next_id(entries, settings.id_prefix)
        self.check_length(statement_text, settings.statement_lines_max)
        entry = RuleEntry(id=rule_id, title=title, statement=statement_text)
        page_path = self.pages.page_path(self.project_path(settings.pages_dir), rule_id)
        page = RulePage(id=rule_id, title=entry.title, rule=statement_text, why=why_text, check=check_text)
        self.pages.add(page_path, page)
        try:
            self.append(index_path, entry, self.link(index_path, page_path))
        except (SERuleError, SETextFileError):
            self.logger.error("Removing the page of %s, as the index was not written.", rule_id)
            self.text.remove(page_path)
            raise
        self.logger.info("Created the rule %s.", rule_id)
        self.console.header(self.COMMAND, f"{rule_id}: {entry.title}")
        self.console.line(LineKind.DONE, f"Created {rule_id}: {entry.title}.")
        self.console.line(LineKind.INFORMATION, f"Page: {page_path}")
        self.console.line(LineKind.NEXT_STEP, self.NEXT_STEP.format(rule_id=rule_id))
        return ExitCode.SUCCESS
