from __future__ import annotations

# Standard library imports
import re
from datetime import date
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Mapping, Optional, Tuple

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.spec.change.enums import SpecChangeState
from hscaffold.model.module.spec.change.item.item import SpecChangeItem
from hscaffold.model.module.spec.change.proposal.proposal import SpecChangeProposal
from hscaffold.module.spec.change.exception import SESpecChangeProposalInvalid
from hscaffold.module.spec.change.page.page import SpecChangePage
from hscaffold.module.spec.tree.document.document import SpecDocument


class SpecChangeProposalFile:
    """The text of a change proposal, written for a new one, parsed, and edited for its state.

    Attributes:
        TITLE (ClassVar[str]): The start of the heading of a proposal.
        INTRO (ClassVar[str]): The paragraph on how to fill a proposal in.
        ADDED (ClassVar[str]): The name of the section of the new pages.
        MODIFIED (ClassVar[str]): The name of the section of the changed pages.
        REMOVED (ClassVar[str]): The name of the section of the withdrawn pages.
        BASE (ClassVar[str]): The name of the section of the digests.
        ADDED_RULE (ClassVar[str]): The rule line below the table of the new pages.
        MODIFIED_RULE (ClassVar[str]): The rule line below the table of the changed pages.
        REMOVED_RULE (ClassVar[str]): The rule line below the table of the withdrawn pages.
        BASE_SUMMARY (ClassVar[str]): The summary of the details element of the base.
        TEXT_HEADER (ClassVar[str]): The header and rule lines of a table of items.
        DIGEST_HEADER (ClassVar[str]): The header and rule lines of the table of the base.
        FIELD (ClassVar[str]): The pattern of a line of the list at the top.
        ROW (ClassVar[str]): The pattern of a row of a table.
        STATE_LINE (ClassVar[str]): The pattern of the state line and its line end.
        SECTION_START (ClassVar[str]): The pattern of the start of a section.
        MERGED_LINE (ClassVar[str]): The pattern of the merged-at line.
        LANGUAGE (ClassVar[str]): The language of the fence of an item.
        logger (Logger): The logger of the proposal file.

    Notes:
        - **A state change edits its lines only**, so that the person's text is kept as written.
    """

    TITLE: ClassVar[str] = "# Change proposal"
    INTRO: ClassVar[str] = (
        "Fill in the three tables, then give each added or modified page its block below the tables:"
        " a heading with its ID and one fence of language `markdown` holding the whole page,"
        " from its `# ` heading to its last section."
    )
    ADDED: ClassVar[str] = "Added"
    MODIFIED: ClassVar[str] = "Modified"
    REMOVED: ClassVar[str] = "Removed"
    BASE: ClassVar[str] = "Base"
    ADDED_RULE: ClassVar[str] = "One row per new page: `| <ID> | [text](#<anchor>) |`, with its block below."
    MODIFIED_RULE: ClassVar[str] = "One row per changed page: `| <ID> | [text](#<anchor>) |`, with its block below."
    REMOVED_RULE: ClassVar[str] = "One row per withdrawn page: `| <ID> | <reason> |`, the reason being free text."
    BASE_SUMMARY: ClassVar[str] = "The digest of each page when this proposal was written"
    TEXT_HEADER: ClassVar[str] = "| ID | Text |\n| --- | --- |"
    DIGEST_HEADER: ClassVar[str] = "| ID | Digest |\n| --- | --- |"
    FIELD: ClassVar[str] = r"^- (ticket|state|merged-at):[ \t]*(.*?)[ \t]*$"
    ROW: ClassVar[str] = r"^\|[ \t]*([^|\s]+)[ \t]*\|(.*)\|[ \t]*$"
    STATE_LINE: ClassVar[str] = r"^- state:[^\r\n]*(\r?\n)?"
    SECTION_START: ClassVar[str] = r"^## "
    MERGED_LINE: ClassVar[str] = r"^- merged-at:[^\r\n]*"
    LANGUAGE: ClassVar[str] = "markdown"

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the proposal file operations.

        Args:
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _refusal(self, name: str, cause: str, action: str) -> SESpecChangeProposalInvalid:
        """Build the error of a proposal that is refused.

        Args:
            name (str): The name of the file.
            cause (str): What is wrong.
            action (str): What to do.

        Returns:
            SESpecChangeProposalInvalid: The error, to raise.
        """
        self.logger.debug("Built the refusal of %s.", name)
        return SESpecChangeProposalInvalid(f"Invalid proposal {name}: {cause}", action)

    def _fields(self, document: SpecDocument) -> Dict[str, str]:
        """Read the list at the top of the proposal.

        Args:
            document (SpecDocument): The proposal.

        Returns:
            Dict[str, str]: The value of each of ``ticket``, ``state`` and ``merged-at`` that the list holds.
        """
        sections = [line for line, level, _ in document.headings() if level == 2]
        end = sections[0] - 1 if sections else len(document.structural_lines)
        found: Dict[str, str] = {}
        for line in document.structural_lines[:end]:
            matched = re.match(self.FIELD, line)
            if matched:
                found.setdefault(matched.group(1), matched.group(2))
        self.logger.debug("Read %d fields of the list.", len(found))
        return found

    def _section_rows(self, document: SpecDocument, name: str) -> Optional[List[Tuple[str, str]]]:
        """Read the rows of the table of a section.

        Args:
            document (SpecDocument): The proposal.
            name (str): The name of the section.

        Returns:
            Optional[List[Tuple[str, str]]]: The first and the last cell of each row, or ``None`` when the section is
                missing.
        """
        level_two = [(line, text) for line, level, text in document.headings() if level == 2]
        starts = [index for index, (_, text) in enumerate(level_two) if text == name]
        if not starts:
            return None
        first = level_two[starts[0]][0]
        last = level_two[starts[0] + 1][0] - 1 if starts[0] + 1 < len(level_two) else len(document.structural_lines)
        rows: List[Tuple[str, str]] = []
        for line in document.structural_lines[first:last]:
            matched = re.match(self.ROW, line)
            if matched and matched.group(1) != "ID" and not set(matched.group(1)) <= set("-:"):
                rows.append((matched.group(1), matched.group(2).rsplit("|", 1)[-1].strip()))
        self.logger.debug("Read %d rows of the section %s.", len(rows), name)
        return rows

    def _blocks(self, document: SpecDocument, name: str) -> Dict[str, str]:
        """Read the block of each item.

        Args:
            document (SpecDocument): The proposal.
            name (str): The name of the file.

        Returns:
            Dict[str, str]: The text of the fence below each ``### <ID>`` heading, by ID.

        Raises:
            SESpecChangeProposalInvalid: If an ID has two blocks or a block has no fence of language ``markdown``.
        """
        headings = [(line, level, text) for line, level, text in document.headings() if level <= 3]
        found: Dict[str, str] = {}
        for index, (line, level, spec_id) in enumerate(headings):
            if level != 3:
                continue
            bound = headings[index + 1][0] if index + 1 < len(headings) else len(document.lines) + 2
            fences = [block for block in document.blocks if line < block[0] < bound]
            if not fences or fences[0][2] != self.LANGUAGE:
                self.logger.error("Refused the proposal %s.", name)
                raise self._refusal(
                    name, f"The block of {spec_id} has no fence of language {self.LANGUAGE}.", "Add the fence."
                )
            if spec_id in found:
                self.logger.error("Refused the proposal %s.", name)
                raise self._refusal(name, f"The block of {spec_id} is written twice.", "Keep one block per ID.")
            first, last, _ = fences[0]
            inner = "\n".join(document.lines[first : last - 1])
            found[spec_id] = SpecChangePage().body(SpecDocument(Path(name), name, inner))
        self.logger.debug("Read %d blocks of %s.", len(found), name)
        return found

    def _items(self, rows: List[Tuple[str, str]], blocks: Dict[str, str], name: str) -> List[SpecChangeItem]:
        """Build the items of the rows of a section.

        Args:
            rows (List[Tuple[str, str]]): The rows of the section.
            blocks (Dict[str, str]): The text of each block.
            name (str): The name of the file.

        Returns:
            List[SpecChangeItem]: One item per row.

        Raises:
            SESpecChangeProposalInvalid: If a row has no block or a model refuses an item.
        """
        items: List[SpecChangeItem] = []
        for spec_id, _ in rows:
            if spec_id not in blocks:
                self.logger.error("Refused the proposal %s.", name)
                raise self._refusal(name, f"The row of {spec_id} has no block.", f"Add a block '### {spec_id}'.")
            try:
                items.append(SpecChangeItem(id=spec_id, text=blocks[spec_id]))
            except SEInvalidModelException as error:
                self.logger.error("Refused the proposal %s.", name)
                raise self._refusal(name, f"The text of {spec_id} is refused. {error.cause}", error.action) from error
        self.logger.debug("Built %d items for %s.", len(items), name)
        return items

    ############################
    # Publicly Exposed Methods #
    ############################

    def new_text(self, ticket: str, base: Mapping[str, str]) -> str:
        """Write the text of a new proposal.

        Args:
            ticket (str): The ticket of the proposal.
            base (Mapping[str, str]): The digest of each living page, by ID.

        Returns:
            str: An open proposal with no item and one base row per entry.
        """
        rules = ((self.ADDED, self.ADDED_RULE), (self.MODIFIED, self.MODIFIED_RULE), (self.REMOVED, self.REMOVED_RULE))
        parts = [
            f"{self.TITLE} {ticket}\n\n- ticket: {ticket}\n- state: {SpecChangeState.OPEN.value}\n\n{self.INTRO}\n"
        ]
        parts.extend(f"## {name}\n\n{self.TEXT_HEADER}\n\n{rule}\n" for name, rule in rules)
        rows = "".join(f"| {spec_id} | {base[spec_id]} |\n" for spec_id in sorted(base))
        parts.append(
            f"## {self.BASE}\n\n<details>\n<summary>{self.BASE_SUMMARY}</summary>\n\n{self.DIGEST_HEADER}\n{rows}\n"
            "</details>\n"
        )
        self.logger.info("Wrote a new proposal for %s with %d base rows.", ticket, len(base))
        return "\n".join(parts)

    def parse(self, text: str, name: str) -> SpecChangeProposal:
        """Read a proposal.

        Args:
            text (str): The text of the file.
            name (str): The name of the file, for the messages.

        Returns:
            SpecChangeProposal: The proposal.

        Raises:
            SESpecChangeProposalInvalid: If a section is missing, a row and its block do not match, or a model refuses
                the values.
        """
        document = SpecDocument(Path(name), name, text)
        sections: Dict[str, List[Tuple[str, str]]] = {}
        for section in (self.ADDED, self.MODIFIED, self.REMOVED, self.BASE):
            rows = self._section_rows(document, section)
            if rows is None:
                self.logger.error("Refused the proposal %s.", name)
                raise self._refusal(name, f"The section {section} is missing.", f"Add the section '## {section}'.")
            sections[section] = rows
        fields = self._fields(document)
        if "state" not in fields:
            self.logger.error("Refused the proposal %s.", name)
            raise self._refusal(name, "The state line is missing.", "Add the line '- state: open'.")
        blocks = self._blocks(document, name)
        listed = {spec_id for section in (self.ADDED, self.MODIFIED) for spec_id, _ in sections[section]}
        for spec_id in blocks:
            if spec_id not in listed:
                self.logger.error("Refused the proposal %s.", name)
                raise self._refusal(name, f"The block of {spec_id} has no row.", "Add its row or remove the block.")
        try:
            proposal = SpecChangeProposal.model_validate(
                {
                    "ticket": fields.get("ticket", ""),
                    "added": self._items(sections[self.ADDED], blocks, name),
                    "modified": self._items(sections[self.MODIFIED], blocks, name),
                    "removed": [spec_id for spec_id, _ in sections[self.REMOVED]],
                    "state": fields["state"],
                    "merged_at": fields.get("merged-at"),
                    "base": dict(sections[self.BASE]),
                }
            )
        except SEInvalidModelException as error:
            self.logger.error("Refused the proposal %s.", name)
            raise self._refusal(name, error.cause, error.action) from error
        self.logger.info("Parsed the proposal %s.", name)
        return proposal

    def with_state(self, text: str, state: SpecChangeState, merged_at: Optional[date] = None) -> str:
        """Change the state of a proposal, editing its lines only.

        Args:
            text (str): The text of the file.
            state (SpecChangeState): The new state.
            merged_at (Optional[date]): The date of the merge, or ``None`` to keep an existing line.

        Returns:
            str: The text with its ``state`` line, and its ``merged-at`` line when a date is given, set.

        Raises:
            SESpecChangeProposalInvalid: If the list at the top has no state line.
        """
        boundary = re.search(self.SECTION_START, text, flags=re.MULTILINE)
        cut = boundary.start() if boundary else len(text)
        head, rest = text[:cut], text[cut:]
        found = re.search(self.STATE_LINE, head, flags=re.MULTILINE)
        if found is None:
            self.logger.error("Refused the text of a proposal with no state line.")
            raise self._refusal("text", "The state line is missing.", "Add the line '- state: open'.")
        ending = found.group(1) or ""
        replacement = f"- state: {state.value}{ending}"
        if merged_at is not None:
            line = f"- merged-at: {merged_at.isoformat()}"
            if re.search(self.MERGED_LINE, head, flags=re.MULTILINE):
                head = re.sub(self.MERGED_LINE, line, head, count=1, flags=re.MULTILINE)
            else:
                replacement = f"- state: {state.value}{ending or chr(10)}{line}{ending}"
        head = head[: found.start()] + replacement + head[found.end() :]
        self.logger.info("Set the state of a proposal to %s.", state.value)
        return head + rest

    def read(self, path: Path) -> SpecChangeProposal:
        """Read and parse the proposal file.

        Args:
            path (Path): The file.

        Returns:
            SpecChangeProposal: The proposal.

        Raises:
            SESpecChangeProposalInvalid: If the file cannot be read as UTF-8 or is refused.
        """
        try:
            text = path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as error:
            self.logger.error("Refused the proposal %s.", path.name)
            raise self._refusal(path.name, "The file cannot be read as UTF-8.", "Fix the file.") from error
        self.logger.debug("Read %s.", path.name)
        return self.parse(text, path.name)
