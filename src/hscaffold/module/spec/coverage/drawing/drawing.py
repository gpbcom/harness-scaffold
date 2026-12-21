from __future__ import annotations

# Standard library imports
import json
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional

# Third-party imports
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.file.text.exception import SETextFileUnreadable
from hscaffold.core.file.text.text import TextFile
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.model.module.lifecycle.root.roots import ScopeRoots
from hscaffold.model.module.spec.drawing.fact.exception import SEInvalidDrawnFactException
from hscaffold.model.module.spec.drawing.fact.fact import DrawnFact
from hscaffold.model.module.spec.kind.kind import SpecKind
from hscaffold.model.module.spec.page.exception import SEInvalidSpecPageRequestException
from hscaffold.model.module.spec.page.request import SpecPageRequest
from hscaffold.module.document.heading.heading import DocumentHeading
from hscaffold.module.document.icon.icon import DocumentIcons
from hscaffold.module.spec.exception import SESpecFactsInvalid, SESpecPageRequestInvalid
from hscaffold.module.spec.flow import SpecFlow
from hscaffold.module.spec.page.creation import SpecPageCreation
from hscaffold.module.spec.page.id.id import SpecIdAllocator
from hscaffold.module.spec.page.template.template import SpecPageTemplate
from hscaffold.module.spec.tree.tree import SpecTree


class SpecPageDrawing(SpecFlow):
    """The creation of a page drawn from the code: its status, its facts marked as proposed and its sections.

    Attributes:
        STATUS (ClassVar[str]): The status of a drawn page, built from the document icon list.
        PROPOSED (ClassVar[str]): The mark of a fact no page states.
        RULE (ClassVar[str]): The line that closes the body of a page.
        MERMAID (ClassVar[str]): The start of a Mermaid block.
        roots (ScopeRoots): The root folder of each scope.
        heading (DocumentHeading): The comparer of headings by their words.
        logger (Logger): Logger instance.

    Notes:
        - **The facts are all validated before the first write.**
        - **A fact with a source ends with that source's ID, never with the mark of a proposal.**
        - The text of the page is never logged, only paths and counts.
    """

    STATUS: ClassVar[str] = DocumentIcons().badge("running", "drawn from the code")
    PROPOSED: ClassVar[str] = "(Proposed)"
    RULE: ClassVar[str] = "---"
    MERMAID: ClassVar[str] = "```mermaid"

    def __init__(
        self,
        roots: ScopeRoots,
        folder: Optional[str] = None,
        console: Optional[TerminalConsole] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the flow.

        Args:
            roots (ScopeRoots): The root folder of each scope, the project one is used.
            folder (Optional[str]): The specifications folder, ``DEFAULT_FOLDER`` when ``None``.
            console (Optional[TerminalConsole]): The console to use, a new one when ``None``.
            logger (Optional[Logger]): Logger to use, a module logger when ``None``.
        """
        super().__init__(roots, folder, console)
        self.logger = logger if logger else getLogger(__name__)
        self.roots = roots
        self.heading = DocumentHeading()

    ############################
    # Internal Helpers Methods #
    ############################

    def _refused(self, cause: str, action: str) -> SESpecFactsInvalid:
        """Build the exception of refused facts.

        Args:
            cause (str): The sentence that says what is wrong.
            action (str): The sentence that says what to do.

        Returns:
            SESpecFactsInvalid: The exception to raise.
        """
        return SESpecFactsInvalid(cause, action)

    def _items(self, facts: str) -> List[JsonValue]:
        """Read the raw objects of a facts file.

        Args:
            facts (str): The path of the file, relative to the project root or absolute.

        Returns:
            List[JsonValue]: The list the file holds, which may be empty.

        Raises:
            SESpecFactsInvalid: If the file cannot be read, is not JSON or is no list.
        """
        path = Path(facts)
        if not path.is_absolute():
            path = self.root / path
        try:
            text = TextFile().read(path)
        except SETextFileUnreadable as error:
            self.logger.error("The facts are refused.")
            raise self._refused(f"The facts file {path} cannot be read.", "Give a readable UTF-8 file.") from error
        try:
            data: JsonValue = json.loads(text)
        except ValueError as error:
            self.logger.error("The facts are refused.")
            raise self._refused(f"The facts file {path} is not valid JSON.", "Fix the JSON syntax.") from error
        if not isinstance(data, list):
            self.logger.error("The facts are refused.")
            raise self._refused(f"The facts file {path} is not a list.", "Write one object per fact in a JSON list.")
        self.logger.debug("Read %d facts from %s.", len(data), path)
        return data

    def _drawn_facts(self, facts: Optional[str]) -> List[DrawnFact]:
        """Read and validate the facts of a file.

        Args:
            facts (Optional[str]): The path of the facts file, or ``None`` for no fact.

        Returns:
            List[DrawnFact]: The facts, in file order.

        Raises:
            SESpecFactsInvalid: If the file or one of its facts is refused.
        """
        if facts is None:
            self.logger.debug("No facts file was given.")
            return []
        drawn: List[DrawnFact] = []
        for index, item in enumerate(self._items(facts)):
            try:
                drawn.append(DrawnFact.model_validate(item))
            except (SEInvalidDrawnFactException, ValidationError, ValueError) as error:
                self.logger.error("The facts are refused.")
                raise self._refused(f"Fact {index} is refused: {error}", "Fix the fact.") from error
        return drawn

    def _check_facts(self, drawn: List[DrawnFact], sections: List[str]) -> None:
        """Refuse a fact whose section is not the kind's or whose source no page holds.

        Args:
            drawn (List[DrawnFact]): The facts.
            sections (List[str]): The headings of the template, without ``## ``.

        Raises:
            SESpecFactsInvalid: If a section or a source is unknown.
        """
        tree = SpecTree(self.root / self.folder)
        for path in tree.paths():
            tree.add(path)
        for fact in drawn:
            if fact.section not in sections:
                self.logger.error("The facts are refused.")
                raise self._refused(
                    f"The section {fact.section!r} is not in the template of the kind.",
                    "Name a section of the template.",
                )
            if fact.source is not None and not tree.holders(fact.source.upper()):
                self.logger.error("The facts are refused.")
                raise self._refused(f"No page holds the source {fact.source}.", "Cite the ID of an existing page.")
        self.logger.debug("Checked %d facts.", len(drawn))

    def _line(self, fact: DrawnFact) -> str:
        """Write one fact as a bullet.

        Args:
            fact (DrawnFact): The fact.

        Returns:
            str: ``- <text> (<source>)``, or the text marked as proposed when it has no source.
        """
        self.logger.debug("Writing a fact of the section %s.", fact.section)
        if fact.source is not None:
            return f"- {fact.text} ({fact.source})"
        if fact.text.endswith(self.PROPOSED):
            return f"- {fact.text}"
        return f"- {fact.text} {self.PROPOSED}"

    def _kept(self, body: List[str]) -> List[str]:
        """Keep the Mermaid blocks of a section body.

        Args:
            body (List[str]): The lines of the body.

        Returns:
            List[str]: The lines of every Mermaid block, in order, and nothing else.
        """
        kept: List[str] = []
        inside = False
        fenced = False
        for line in body:
            if line.lstrip().startswith(SpecPageTemplate.FENCE):
                if fenced:
                    fenced = False
                    if inside:
                        kept.append(line)
                        inside = False
                    continue
                fenced = True
                inside = line.lstrip().startswith(self.MERMAID)
            if inside:
                kept.append(line)
        self.logger.debug("Kept %d lines of Mermaid blocks.", len(kept))
        return kept

    def _drawn_page(self, page: str, drawn: List[DrawnFact]) -> str:
        """Put the status and the facts in a page made from its template.

        Args:
            page (str): The text of the new page.
            drawn (List[DrawnFact]): The facts.

        Returns:
            str: The page, its sections in their order.
        """
        by_section: Dict[str, List[str]] = {}
        for fact in drawn:
            by_section.setdefault(fact.section, []).append(self._line(fact))
        lines = page.splitlines()
        status = f"{SpecPageTemplate.STATUS_PREFIX} {SpecPageTemplate().status()}"
        end = max((index for index, line in enumerate(lines) if line == self.RULE), default=len(lines))
        out: List[str] = []
        index = 0
        while index < len(lines):
            line = lines[index]
            heading = (
                self.heading.words(line)[len(SpecPageTemplate.SECTION_PREFIX) :] if line.startswith("## ") else None
            )
            if heading is None or heading not in by_section:
                out.append(f"{SpecPageTemplate.STATUS_PREFIX} {self.STATUS}" if line == status else line)
                index += 1
                continue
            stop = index + 1
            fenced = False
            while stop < end:
                if lines[stop].lstrip().startswith(SpecPageTemplate.FENCE):
                    fenced = not fenced
                elif not fenced and lines[stop].startswith("## "):
                    break
                stop += 1
            kept = self._kept(lines[index + 1 : stop])
            out.extend([line, ""])
            if kept:
                out.extend(kept)
                out.append("")
            out.extend(by_section[heading])
            out.append("")
            index = stop
        self.logger.debug("Drew a page of %d lines.", len(out))
        return "\n".join(out) + "\n"

    def _existing(self, kind: SpecKind, request: SpecPageRequest, folder: Path) -> Optional[str]:
        """Find the page of the owner with the kind and the title of the request.

        Args:
            kind (SpecKind): The kind of the page.
            request (SpecPageRequest): The page asked for.
            folder (Path): The owner folder.

        Returns:
            Optional[str]: ``<ID> <path>`` of the page, or ``None`` when there is none.
        """
        allocator = SpecIdAllocator()
        for path in sorted(folder.glob("*.md")):
            found = allocator.parse(path.name, kind, request.owner)
            if found is None:
                continue
            try:
                heading = next(line for line in TextFile().read(path).splitlines() if line.startswith("# "))
            except (SETextFileUnreadable, StopIteration):
                continue
            if heading.endswith(f" {found.text} {request.title}"):
                self.logger.info("The page %s already exists at %s.", found.text, path)
                return f"{found.text} {path.relative_to(self.root).as_posix()}"
        return None

    def _request(self, kind: str, owner: Optional[str], title: str) -> SpecPageRequest:
        """Build the request of the page.

        Args:
            kind (str): The kind code.
            owner (Optional[str]): The owner.
            title (str): The title.

        Returns:
            SpecPageRequest: The request.

        Raises:
            SESpecPageRequestInvalid: When the model refuses the request.
        """
        try:
            return SpecPageRequest(kind=kind, owner=owner, title=title)
        except (SEInvalidSpecPageRequestException, ValidationError) as error:
            self.logger.error("The page request is refused: %s.", type(error).__name__)
            raise SESpecPageRequestInvalid(
                f"The page request is invalid: {type(error).__name__}.",
                "Give a kind, an optional owner and a one-line title.",
            ) from error

    ############################
    # Publicly Exposed Methods #
    ############################

    def new(self, kind: str, owner: Optional[str], title: str, facts: Optional[str] = None) -> ExitCode:
        """Create a page drawn from the code and print its ID and path.

        Args:
            kind (str): The kind code, such as ``br``.
            owner (Optional[str]): The owner, such as ``F4``.
            title (str): The title of the page.
            facts (Optional[str]): The JSON file of the facts, relative to the project root or absolute.

        Returns:
            ExitCode: ``SUCCESS``.

        Raises:
            SESpecFactsInvalid: When the facts are refused.
            SESpecPageRequestInvalid: When the request is refused.
            SESpecKindUnknown: When the kind is unknown.
            SESpecOwnerInvalid: When the owner does not fit the kind.
            SESpecOwnerFolderMissing: When the owner folder is missing.
            SETextFileUnwritable: When a file cannot be written.
        """
        config = self._spec_config()
        self.folder = self._normalised_folder(self.folder)
        creation = SpecPageCreation(self.roots, self.folder, console=self.console)
        request = self._request(kind, owner, title)
        spec_kind = creation.catalog.find(request.kind)
        folder = creation.owner_folder(spec_kind, request.owner)
        existing = self._existing(spec_kind, request, folder)
        if existing is not None:
            self.console.write(existing)
            return ExitCode.SUCCESS
        template = SpecPageTemplate()
        sections = [
            self.heading.words(line)[len(template.SECTION_PREFIX) :]
            for line in template.sections(template.text(self.root, self.folder, spec_kind, config))
        ]
        drawn = self._drawn_facts(facts)
        self._check_facts(drawn, sections)
        spec_id, relative = creation.create_all([request])[0]
        path = self.root / relative
        files = TextFile()
        files.write(path, self._drawn_page(files.read(path), drawn))
        self.logger.info("Drew the page %s at %s from %d facts.", spec_id, relative, len(drawn))
        self.console.write(f"{spec_id} {relative}")
        return ExitCode.SUCCESS
