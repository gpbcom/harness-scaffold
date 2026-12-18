from __future__ import annotations

# Standard library imports
import json
import re
from datetime import date as calendar_date
from logging import Logger, getLogger
from pathlib import Path
from re import Pattern
from typing import ClassVar, Dict, List, Optional, Tuple

# Third-party imports
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception.base_exceptions import SEInvalidModelException
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.file.text.exception import SETextFileUnreadable, SETextFileUnwritable
from hscaffold.core.file.text.text import TextFile
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.config.spec.config import SpecsConfig
from hscaffold.model.module.lifecycle.root.roots import ScopeRoots
from hscaffold.model.module.spec.retro.report.report import RetroReport
from hscaffold.module.spec.exception import SESpecDateInvalid, SESpecFolderInvalid, SESpecJournalMissing
from hscaffold.module.spec.flow import SpecFlow


class SpecRetroFindings(SpecFlow):
    """Collect the findings of the agents of a retro-spec run into the dated page of the run.

    Attributes:
        KINDS (ClassVar[List[Tuple[str, str]]]): The lists of a report, as the name of its field and the heading of
            its section, in the order of the page.
        TITLE (ClassVar[str]): The start of the title of the page.
        NONE (ClassVar[str]): The text of a list that was reported empty.
        NOT_REPORTED (ClassVar[str]): The text of a list no report gave.
        RUNS (ClassVar[str]): The folder of the pages, below the retro-specs folder.
        DATE_PATTERN (ClassVar[str]): The pattern of a date.
        NOTE_LINE (ClassVar[Pattern[str]]): The shape of the line of a note.
        files (TextFile): The reader and writer of the texts.
        logger (Logger): The logger of the flow.
    """

    KINDS: ClassVar[List[Tuple[str, str]]] = [
        ("probable_bugs", "Probable bugs"),
        ("unsourced_facts", "Unsourced facts"),
        ("open_questions", "Open questions"),
        ("remaining", "Remaining"),
        ("harness_problems", "Harness problems"),
    ]
    TITLE: ClassVar[str] = "# Findings of the retro-spec run of "
    NONE: ClassVar[str] = "None."
    NOT_REPORTED: ClassVar[str] = "not reported"
    RUNS: ClassVar[str] = "runs"
    DATE_PATTERN: ClassVar[str] = r"^\d{4}-\d{2}-\d{2}$"
    NOTE_LINE: ClassVar[Pattern[str]] = re.compile(r"^- (?P<text>.*) \(source: (?P<source>.*?), journal: .*\)$")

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
            folder (Optional[str]): The specifications folder, the default one when ``None``.
            console (Optional[TerminalConsole]): The console to use, a new one when ``None``.
            logger (Optional[Logger]): Logger to use, a module logger when ``None``.
        """
        super().__init__(roots, folder, console)
        self.logger = logger if logger else getLogger(__name__)
        self.files = TextFile()

    ############################
    # Internal Helpers Methods #
    ############################

    def _valid_date(self, date: Optional[str]) -> str:
        """Give the date of the run.

        Args:
            date (Optional[str]): The date as given, today when ``None``.

        Returns:
            str: The date as ``YYYY-MM-DD``.

        Raises:
            SESpecDateInvalid: When the date is not a calendar date written ``YYYY-MM-DD``.
        """
        if date is None:
            today = calendar_date.today().isoformat()
            self.logger.debug("Using today, %s, as the date.", today)
            return today
        try:
            parsed = calendar_date.fromisoformat(date) if re.match(self.DATE_PATTERN, date) else None
        except ValueError:
            parsed = None
        if parsed is None:
            self.logger.error("The date %r is not usable.", date)
            raise SESpecDateInvalid(f"Invalid date: {date!r}.", "Give a date written YYYY-MM-DD.")
        return date

    def _page_path(self, config: HarnessConfig, date: str, out: Optional[str]) -> str:
        """Give the page of the run, relative to the project root.

        Args:
            config (HarnessConfig): The configuration.
            date (str): The date of the run.
            out (Optional[str]): The page as given, the dated page of the retro folder when ``None``.

        Returns:
            str: The page with ``/`` separators.

        Raises:
            SESpecFolderInvalid: When the page is empty, absolute or holds a ``.`` or ``..`` segment.
        """
        if out is None:
            specs = config.specs if config.specs else SpecsConfig()
            out = f"{specs.retro.folder}/{self.RUNS}/{date}.md"
        self.logger.debug("Writing the findings to %s.", out)
        try:
            return self._normalised_folder(out)
        except SESpecFolderInvalid as error:
            self.logger.error("The page %r is not below the project root.", out)
            raise SESpecFolderInvalid(f"Invalid page: {out!r}.", "Give a page below the project root.") from error

    def _read_journal(self, journal: str) -> Tuple[List[RetroReport], Optional[str]]:
        """Read the reports of one journal.

        Args:
            journal (str): The journal, relative to the project root or absolute.

        Returns:
            Tuple[List[RetroReport], Optional[str]]: The reports, and the reason the journal is skipped, which is
                ``None`` when it is used.
        """
        path = Path(journal)
        try:
            data: JsonValue = json.loads(self.files.read(path if path.is_absolute() else self.root / path))
        except SETextFileUnreadable:
            self.logger.warning("A journal cannot be read.")
            return [], "it cannot be read as UTF-8 text."
        except ValueError:
            self.logger.warning("A journal is not JSON.")
            return [], "it is not JSON."
        raw = data.get("reports") if isinstance(data, dict) else None
        if not isinstance(raw, list) or not raw:
            self.logger.warning("A journal holds no reports.")
            return [], "it holds no reports."
        try:
            reports = [RetroReport.model_validate(item) for item in raw]
        except (SEInvalidModelException, ValidationError, ValueError) as error:
            self.logger.warning("A report of a journal is refused: %s.", type(error).__name__)
            return [], "a report is refused."
        self.logger.debug("Read %d reports.", len(reports))
        return reports, None

    def _parse(self, text: str) -> Dict[str, Dict[str, List[str]]]:
        """Read the owners, sections and lines of an existing page.

        Args:
            text (str): The normalised text of the page.

        Returns:
            Dict[str, Dict[str, List[str]]]: The lines of each section of each owner. A section is there when its
                list was reported, the lines before the first owner are under the owner ``""``, and those between an
                owner and its first section under the section ``""``.
        """
        page: Dict[str, Dict[str, List[str]]] = {"": {}}
        owner, heading, titled = "", "", False
        for line in text.split("\n"):
            if line.startswith("# ") and not titled and not owner:
                titled = True
            elif line.startswith("## "):
                owner, heading = line[3:].strip(), ""
                page.setdefault(owner, {})
            elif line.startswith("### ") and owner:
                heading = line[4:].strip()
            elif line.strip() and line.strip() != self.NOT_REPORTED:
                titled = True
                section = page[owner].setdefault(heading, [])
                if line.strip() != self.NONE:
                    section.append(line)
        self.logger.debug("Parsed a page of %d owners.", len(page) - 1)
        return page

    def _note_keys(self, lines: List[str]) -> List[Tuple[str, str]]:
        """Read the text and source of the lines of notes.

        Args:
            lines (List[str]): The lines of a section.

        Returns:
            List[Tuple[str, str]]: The text and source of each line that has the shape of a note.
        """
        self.logger.debug("Reading the keys of %d lines.", len(lines))
        matches = [self.NOTE_LINE.match(line) for line in lines]
        return [(match.group("text"), match.group("source")) for match in matches if match]

    def _merge(
        self, page: Dict[str, Dict[str, List[str]]], reports: List[Tuple[RetroReport, str]]
    ) -> Dict[str, Dict[str, List[str]]]:
        """Add the notes of the reports to the lines of the page.

        Args:
            page (Dict[str, Dict[str, List[str]]]): The lines of the existing page, or none.
            reports (List[Tuple[RetroReport, str]]): Each report with the file name of its journal.

        Returns:
            Dict[str, Dict[str, List[str]]]: The same page, the new lines after the old ones.
        """
        for report, name in reports:
            sections = page.setdefault(report.owner, {})
            for field, heading in self.KINDS:
                notes = getattr(report, field)
                if notes is None:
                    continue
                lines = sections.setdefault(heading, [])
                known = self._note_keys(lines)
                for note in notes:
                    if (note.text, note.source) not in known:
                        known.append((note.text, note.source))
                        lines.append(f"- {note.text} (source: {note.source}, journal: {name})")
        self.logger.debug("Merged %d reports into %d owners.", len(reports), len(page) - 1)
        return page

    def _render(self, page: Dict[str, Dict[str, List[str]]], date: str) -> str:
        """Write the text of the page.

        Args:
            page (Dict[str, Dict[str, List[str]]]): The lines of each section of each owner.
            date (str): The date of the run.

        Returns:
            str: The text, with line feeds as line breaks and one at the end.
        """
        blocks: List[str] = [f"{self.TITLE}{date}"]
        if page[""].get(""):
            blocks.append("\n".join(page[""][""]))
        known = [heading for _, heading in self.KINDS]
        for owner in sorted(name for name in page if name):
            sections = page[owner]
            blocks.append(f"## {owner}")
            if sections.get(""):
                blocks.append("\n".join(sections[""]))
            for heading in [*known, *[name for name in sections if name and name not in known]]:
                lines = sections.get(heading)
                blocks.append(f"### {heading}")
                blocks.append("\n".join(lines) if lines else (self.NONE if lines is not None else self.NOT_REPORTED))
        self.logger.debug("Rendered %d blocks.", len(blocks))
        return "\n\n".join(blocks) + "\n"

    def _print_counts(self, page: Dict[str, Dict[str, List[str]]]) -> None:
        """Print the number of notes of each section of each owner.

        Args:
            page (Dict[str, Dict[str, List[str]]]): The lines of each section of each owner.
        """
        for owner in sorted(name for name in page if name):
            counts = [f"{len(page[owner].get(heading, []))} {heading.lower()}" for _, heading in self.KINDS]
            self.console.write("\t".join([owner, *counts]))

    ############################
    # Publicly Exposed Methods #
    ############################

    def findings(self, journals: List[str], date: Optional[str] = None, out: Optional[str] = None) -> ExitCode:
        """Write the findings of the journals into the page of the run.

        Args:
            journals (List[str]): The journals, relative to the project root or absolute.
            date (Optional[str]): The date of the run as ``YYYY-MM-DD``, today when ``None``.
            out (Optional[str]): The page relative to the project root, the dated page of the retro folder when
                ``None``.

        Returns:
            ExitCode: ``SUCCESS``, or ``FAILURE`` when the page cannot be written or merged.

        Raises:
            SELifecycleConfigRefused: When ``harness.yaml`` cannot be used.
            SESpecModuleOff: When ``modules.specs`` is false.
            SESpecDateInvalid: When the date is not a calendar date written ``YYYY-MM-DD``.
            SESpecFolderInvalid: When the page is not below the project root.
            SESpecJournalMissing: When no journal can be used.

        Notes:
            - The journals are never written, and the text of a note is never logged.
            - An existing page keeps its lines, and the new ones come after them.
        """
        config = self._spec_config()
        day = self._valid_date(date)
        relative = self._page_path(config, day, out)
        reports: List[Tuple[RetroReport, str]] = []
        for journal in journals:
            found, reason = self._read_journal(journal)
            if reason is not None:
                self.console.write(f"Skipped {journal}: {reason}")
            reports.extend((report, Path(journal).name) for report in found)
        if not reports:
            self.logger.error("No journal can be used.")
            raise SESpecJournalMissing("No journal can be used.", "Give at least one journal that holds reports.")
        path = self.root / relative
        existing: Dict[str, Dict[str, List[str]]] = {"": {}}
        failure: Optional[str] = None
        if path.exists():
            try:
                existing = self._parse(self.files.read(path))
            except SETextFileUnreadable as error:
                failure = error.cause
        page = self._merge(existing, reports)
        text = self._render(page, day)
        if failure is None:
            try:
                written = self.files.replace_text(path, text)
                self.logger.info("Findings of %d reports (written: %s).", len(reports), written)
            except SETextFileUnwritable as error:
                failure = error.cause
        if failure is not None:
            self.logger.warning("The page %s cannot be written.", relative)
            self.console.write(f"The page {relative} cannot be written: {failure}")
            self.console.write(text.rstrip("\n"))
            return ExitCode.FAILURE
        self.console.write(relative)
        self._print_counts(page)
        return ExitCode.SUCCESS
