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
from hscaffold.core.file.text.rule.text import RuleText
from hscaffold.model.module.rule.entry.entry import RuleEntry
from hscaffold.module.rule.exception import SERuleIndexMalformedError


class RuleIndexFile:
    """The index of the rules: its entries read, its next free ID found and its new entries appended.

    Attributes:
        HEADER (ClassVar[str]): The first line of a new index.
        ENTRY_PATTERN (ClassVar[str]): The regular expression of the first line of an entry.
        CONTINUATION (ClassVar[str]): What starts each further line of a statement.
        RETIRED_MARK (ClassVar[str]): The mark of a retired entry, after its title.
        ENTRY_START (ClassVar[str]): What a line starting an entry begins with.
        text (RuleText): The reader and writer of the files.
        logger (Logger): The logger of the class.

    Notes:
        - **No rule text is logged**, only paths, IDs, lines and counts.
        - Any line that is no entry or continuation is ignored, so the index may hold headings and prose.
        - A line starting with ``- `` is an entry and is refused when it is not valid, so the index holds no bullets.
        - The retired mark is read before or after the title, and written after it.
    """

    HEADER: ClassVar[str] = "# Rules\n"
    ENTRY_PATTERN: ClassVar[str] = (
        r'^- <a id="(?P<anchor>[^"]*)"></a>\[\*\*(?P<id>[^*]+)\*\*\]\((?P<link>[^)]*)\)'
        r"(?P<early> \*Retired\.\*)? \*\*(?P<title>.+?)\*\*(?P<retired> \*Retired\.\*)?(?: (?P<statement>.*))?$"
    )
    CONTINUATION: ClassVar[str] = "  "
    RETIRED_MARK: ClassVar[str] = "*Retired.*"
    ENTRY_START: ClassVar[str] = "- "

    def __init__(self, text: Optional[RuleText] = None, logger: Optional[Logger] = None) -> None:
        """Create the index file.

        Args:
            text (Optional[RuleText]): The reader and writer to use, a new one when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        self.text = text if text else RuleText()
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

    ############################
    # Publicly Exposed Methods #
    ############################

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

    def entries(self, path: Path) -> List[RuleEntry]:
        """Read the entries of the index file.

        Args:
            path (Path): The index file.

        Returns:
            List[RuleEntry]: The entries, empty when the file does not exist.

        Raises:
            SERuleFileUnreadableError: If the file cannot be read.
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

    def append(self, path: Path, entry: RuleEntry, link: str) -> bool:
        """Append an entry to the index, creating the index when it does not exist.

        Args:
            path (Path): The index file.
            entry (RuleEntry): The entry to add.
            link (str): The link to the page of the rule.

        Returns:
            bool: ``True`` when the file was written.

        Raises:
            SERuleFileUnreadableError: If the index cannot be read.
            SERuleFileUnwritableError: If the index cannot be written.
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
            return self.text.write(path, self.HEADER + "\n" + rendered)
        current = self.text.read(path)
        if not current.endswith("\n"):
            current += "\n"
        return self.text.write(path, current + rendered)
