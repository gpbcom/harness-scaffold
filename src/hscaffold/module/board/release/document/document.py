from __future__ import annotations

# Standard library imports
import re
from logging import Logger, getLogger
from pathlib import Path, PurePosixPath
from typing import ClassVar, Dict, List, Optional, Sequence, Tuple

# First-party imports
from hscaffold.core.config.app.file import AppConfigFile
from hscaffold.core.file.text.exception import SETextFileUnreadable
from hscaffold.core.file.text.text import TextFile
from hscaffold.engine.managed.file.template.template import TemplateRenderer
from hscaffold.model.module.board.record.record import BoardRecord
from hscaffold.model.module.board.release.definition.definition import ReleaseDefinition
from hscaffold.model.module.board.release.enums import ChangeKind, ReleaseOutcome
from hscaffold.model.module.board.release.record.record import ReleaseRecord
from hscaffold.module.board.release.document.note.note import ReleaseNote
from hscaffold.module.board.release.exception import SEReleaseReportMissing, SEReleaseSuiteFailed


class ReleaseDocuments:
    """Write the changelog, notes, test report, raw reports and artefact list of a release (UC-F6-06, UC-F6-11).

    Attributes:
        CHANGELOG_FILE (ClassVar[str]): The changelog, at the root of the project.
        CHANGELOG_TITLE (ClassVar[str]): The first line of the changelog.
        NOTES_FOLDER (ClassVar[str]): The folder that holds a folder per release.
        NOTES_FILE (ClassVar[str]): The release notes of a release.
        REPORT_FILE (ClassVar[str]): The test report of a release.
        RAW_FOLDER (ClassVar[str]): The folder of the raw reports of a release.
        ARTEFACTS_FILE (ClassVar[str]): The artefact list of a release.
        TEMPLATE_OWNER (ClassVar[Tuple[str, ...]]): The folders of the templates below the templates folder.
        SECTION_START (ClassVar[str]): The pattern of the start of a changelog section.
        root (Path): The root of the project.
        logger (Logger): The logger of the writer.

    Notes:
        - **Everything is checked and rendered before the first byte is written.**
        - Every text is UTF-8 with LF only, so that the bytes are the same on every system.
        - Only paths and counts are logged, never a text.
    """

    CHANGELOG_FILE: ClassVar[str] = "CHANGELOG.md"
    CHANGELOG_TITLE: ClassVar[str] = "# Changelog"
    NOTES_FOLDER: ClassVar[str] = "docs/releases"
    NOTES_FILE: ClassVar[str] = "RELEASE_NOTES.md"
    REPORT_FILE: ClassVar[str] = "TEST_REPORT.md"
    RAW_FOLDER: ClassVar[str] = "tests"
    ARTEFACTS_FILE: ClassVar[str] = "ARTEFACTS.md"
    TEMPLATE_OWNER: ClassVar[Tuple[str, ...]] = ("board", "release")
    SECTION_START: ClassVar[str] = r"(?m)^(?=## )"

    def __init__(self, root: Path, logger: Optional[Logger] = None) -> None:
        """Create the writer.

        Args:
            root (Path): The root of the project.
            logger (Optional[Logger]): Logger to use, a module logger when ``None``.
        """
        self.root = root
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _fill(self, name: str, values: Dict[str, str]) -> str:
        """Fill one template of the release templates.

        Args:
            name (str): The file name of the template.
            values (Dict[str, str]): The value of each placeholder.

        Returns:
            str: The filled text.
        """
        path = AppConfigFile().templates(*self.TEMPLATE_OWNER) / name
        self.logger.debug("Filling the template %s.", name)
        return TemplateRenderer().fill(path, values)

    def _raw(self, record: ReleaseRecord, reports: Path) -> Dict[str, str]:
        """Read the raw report of each suite, which must all exist.

        Args:
            record (ReleaseRecord): The release.
            reports (Path): The folder of the reports.

        Returns:
            Dict[str, str]: The text of each report, by its file name.

        Raises:
            SEReleaseReportMissing: If a report is missing or is not UTF-8.
        """
        texts: Dict[str, str] = {}
        for suite in record.suites:
            name = f"{suite.name}.xml"
            try:
                texts[name] = (reports / name).read_bytes().decode("utf-8")
            except (OSError, UnicodeDecodeError) as error:
                self.logger.error("The report of the suite %s is unusable: %s.", suite.name, type(error).__name__)
                raise SEReleaseReportMissing(
                    f"The report of the suite {suite.name} is missing or unreadable.",
                    "Run the suites again, then release again.",
                ) from error
        self.logger.debug("Read %d raw reports.", len(texts))
        return texts

    def _changelog(self, record: ReleaseRecord) -> str:
        """Build the new text of the changelog.

        Args:
            record (ReleaseRecord): The release.

        Returns:
            str: The title, the new section, then the older sections, none of them doubled.
        """
        path = self.root / self.CHANGELOG_FILE
        existing = ""
        if path.is_file():
            try:
                existing = TextFile().read(path)
            except SETextFileUnreadable:
                self.logger.warning("The changelog cannot be read, so it is written again.")
        if existing.startswith(self.CHANGELOG_TITLE):
            existing = existing[len(self.CHANGELOG_TITLE) :]
        blocks = [block.strip() for block in re.split(self.SECTION_START, existing) if block.strip()]
        heading = f"## v{record.version}"
        kept = [block for block in blocks if block.splitlines()[0].strip() != heading]
        sections = "\n\n".join([self.changelog_section(record).strip(), *kept])
        return self._fill("changelog.md", {"title": self.CHANGELOG_TITLE, "sections": sections})

    def _changes(self, record: ReleaseRecord) -> str:
        """List the changes of a release, one per line.

        Args:
            record (ReleaseRecord): The release.

        Returns:
            str: The lines, ``No change.`` when there is none.
        """
        lines = [self._line(change.title, change.number) for change in record.changes]
        self.logger.debug("Listed %d changes.", len(lines))
        return "\n".join(lines) if lines else "No change."

    def _line(self, title: str, number: Optional[int]) -> str:
        """Write one change.

        Args:
            title (str): The title of the change.
            number (Optional[int]): The pull request number, if any.

        Returns:
            str: ``- <title> (#<number>)``, or ``- <title>`` without a number.
        """
        return f"- {title} (#{number})" if number is not None else f"- {title}"

    def _summary(self, record: ReleaseRecord) -> str:
        """Summarise the tests of a release.

        Args:
            record (ReleaseRecord): The release.

        Returns:
            str: The totals of the suites and the verdict.
        """
        passed = sum(suite.passed for suite in record.suites)
        failed = sum(suite.failed for suite in record.suites)
        skipped = sum(suite.skipped for suite in record.suites)
        self.logger.debug("Summed %d suites.", len(record.suites))
        return (
            f"{len(record.suites)} suites: {passed} passed, {failed} failed, {skipped} skipped. "
            f"Verdict: {record.verdict.value}."
        )

    def _rows(self, record: ReleaseRecord) -> str:
        """Write one table row per suite.

        Args:
            record (ReleaseRecord): The release.

        Returns:
            str: The rows.
        """
        return "\n".join(
            f"| {suite.name} | {suite.passed} | {suite.failed} | {suite.skipped} | {suite.time_s:.1f} |"
            for suite in record.suites
        )

    ############################
    # Publicly Exposed Methods #
    ############################

    def paths(self, version: str) -> Tuple[str, str, str]:
        """Give the relative paths of the documents of a release.

        Args:
            version (str): The version, with no leading ``v``.

        Returns:
            Tuple[str, str, str]: The release notes, the test report and the folder of the raw reports, in POSIX form.
        """
        base = PurePosixPath(self.NOTES_FOLDER, f"v{version}")
        self.logger.debug("Giving the paths of the release %s.", version)
        return (
            (base / self.NOTES_FILE).as_posix(),
            (base / self.REPORT_FILE).as_posix(),
            (base / self.RAW_FOLDER).as_posix() + "/",
        )

    def artefacts_path(self, version: str) -> str:
        """Give the relative path of the artefact list of a release.

        Args:
            version (str): The version, with no leading ``v``.

        Returns:
            str: The path, in POSIX form.
        """
        self.logger.debug("Giving the artefact list of the release %s.", version)
        return PurePosixPath(self.NOTES_FOLDER, f"v{version}", self.ARTEFACTS_FILE).as_posix()

    def changelog_section(self, record: ReleaseRecord) -> str:
        """Build the changelog section of a release.

        Args:
            record (ReleaseRecord): The release.

        Returns:
            str: ``## v<version>``, then one heading per kind present, in the order of the kinds.
        """
        parts = [f"## v{record.version}"]
        for kind in ChangeKind:
            lines = [self._line(change.title, change.number) for change in record.changes if change.kind == kind]
            if lines:
                parts.append(f"### {kind.value}\n\n" + "\n".join(lines))
        self.logger.debug("Built a changelog section of %d parts.", len(parts))
        return "\n\n".join(parts) + "\n"

    def write(
        self,
        record: ReleaseRecord,
        reports: Path,
        definition: Optional[ReleaseDefinition] = None,
        tickets: Sequence[BoardRecord] = (),
    ) -> List[str]:
        """Write the documents of a release.

        Args:
            record (ReleaseRecord): The release.
            reports (Path): The folder of the JUnit reports, one file per suite.
            definition (Optional[ReleaseDefinition]): The definition the release is made from, if any.
            tickets (Sequence[BoardRecord]): The tickets of the release, listed in its notes.

        Returns:
            List[str]: The relative POSIX paths written, sorted.

        Raises:
            SEReleaseReportMissing: If a suite has no report, and nothing is written.
            SEReleaseSuiteFailed: If the verdict is ``FAILED``, and nothing is written.

        Notes:
            - With no definition and no artefact, the tickets are not used and no artefact list is written (D47).
        """
        raw = self._raw(record, reports)
        if record.verdict == ReleaseOutcome.FAILED:
            self.logger.error("The release %s has a failed suite.", record.version)
            raise SEReleaseSuiteFailed(
                f"A suite of the release {record.version} failed.",
                "Fix the failing tests, then release again.",
            )
        notes, report, folder = self.paths(record.version)
        values = {
            "version": record.version,
            "tag": record.tag,
            "last-tag": record.last_tag if record.last_tag else "none",
            "changes": self._changes(record),
            "summary": self._summary(record),
            "rows": self._rows(record),
            "verdict": record.verdict.value,
        }
        template = "notes.md"
        extras: Dict[str, str] = {}
        if definition is not None or record.artefacts:
            note = ReleaseNote()
            template = "definition-notes.md"
            values["heading"] = note.heading(definition)
            values["tickets"] = note.tickets(tickets)
            values["artefacts"] = note.artefacts(record.artefacts)
            extras[self.artefacts_path(record.version)] = note.artefact_list(record.version, record.artefacts)
        texts: Dict[str, str] = {
            self.CHANGELOG_FILE: TextFile().normalise(self._changelog(record)),
            notes: TextFile().normalise(self._fill(template, values)),
            report: TextFile().normalise(self._fill("report.md", values)),
            **extras,
        }
        for name, text in raw.items():
            texts[folder + name] = text
        files = {self.root / relative: text for relative, text in texts.items()}
        for path in files:
            path.parent.mkdir(parents=True, exist_ok=True)
        TextFile().replace_all(files)
        self.logger.info("Wrote %d release documents.", len(files))
        return sorted(texts)
