from __future__ import annotations

# Standard library imports
import re
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Sequence, Tuple

# Third-party imports
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.model.module.qa.bug.bug import BugReport
from hscaffold.model.module.qa.bug.enums import BugState
from hscaffold.model.module.qa.bug.exception import SEInvalidBugReportException
from hscaffold.model.module.qa.bug.filing.entry.entry import FilingEntry
from hscaffold.model.module.qa.bug.filing.enums import FilingStatus
from hscaffold.model.module.qa.bug.filing.summary.summary import FilingSummary
from hscaffold.model.module.qa.bug.occurrence.occurrence import BugOccurrence
from hscaffold.model.module.qa.enums import FindingKind, Impact, Severity
from hscaffold.model.module.qa.model import QaModel
from hscaffold.module.qa.bug.body.body import BugBody
from hscaffold.module.qa.bug.exception import SEBugSinkRefused, SEBugToolUnreachable
from hscaffold.module.qa.bug.ledger.ledger import BugLedger
from hscaffold.module.qa.bug.redaction.redaction import SecretRedaction
from hscaffold.module.qa.bug.sink.file.file import FileBugSink
from hscaffold.module.qa.bug.sink.sink import BugSink
from hscaffold.module.qa.bug.sink.tool.tool import ToolBugSink


class BugFiling:
    """Files the findings of one run through one sink, once per fingerprint, redacted, under the cap.

    Attributes:
        NEW_ITEMS_MAX (ClassVar[int]): The default most new items one filing files.
        SEVERITY_ORDER (ClassVar[Tuple[Severity, ...]]): The severities, the most severe first.
        IMPACT_ORDER (ClassVar[Tuple[Impact, ...]]): The impacts, the highest first.
        UNFILED_KINDS (ClassVar[Tuple[FindingKind, ...]]): The kinds of finding that are never filed.
        sink (BugSink): Where the items are filed.
        ledger (BugLedger): The ledger of the reports.
        folder (Path): The run folder, against which a relative evidence path is read.
        new_items_max (int): The most new items this filing files.
        known_ids (Optional[Sequence[str]]): The specification IDs that exist, when they are checked.
        dry_run (bool): Whether no ledger file is written.
        redaction (SecretRedaction): The redaction of the secrets.
        body (BugBody): The renderer of the items.
        logger (Logger): The logger of the filing.

    Notes:
        - UC-F8-05, BR-F8-05 and BR-F8-03.
        - **Never logs a finding's text, an evidence file's content or a credential**, only fingerprints, counts and
          paths.
    """

    NEW_ITEMS_MAX: ClassVar[int] = 50
    SEVERITY_ORDER: ClassVar[Tuple[Severity, ...]] = (Severity.S1, Severity.S2, Severity.S3, Severity.S4)
    IMPACT_ORDER: ClassVar[Tuple[Impact, ...]] = (Impact.HIGH, Impact.MEDIUM, Impact.LOW)
    UNFILED_KINDS: ClassVar[Tuple[FindingKind, ...]] = (FindingKind.TEST_DEFECT, FindingKind.NOT_YET_DELIVERED)

    def __init__(
        self,
        sink: BugSink,
        ledger: BugLedger,
        folder: Path,
        new_items_max: Optional[int] = None,
        known_ids: Optional[Sequence[str]] = None,
        dry_run: bool = False,
        redaction: Optional[SecretRedaction] = None,
        body: Optional[BugBody] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the filing.

        Args:
            sink (BugSink): Where to file, a tool sink or a file sink.
            ledger (BugLedger): The ledger of the reports.
            folder (Path): The run folder.
            new_items_max (Optional[int]): The most new items to file, ``NEW_ITEMS_MAX`` by default.
            known_ids (Optional[Sequence[str]]): The specification IDs that exist, not checked by default.
            dry_run (bool): Whether to write no ledger file.
            redaction (Optional[SecretRedaction]): The redaction, a new one by default.
            body (Optional[BugBody]): The renderer of the items, a new one by default.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.sink = sink
        self.ledger = ledger
        self.folder = folder
        self.new_items_max = self.NEW_ITEMS_MAX if new_items_max is None else new_items_max
        self.known_ids = known_ids
        self.dry_run = dry_run
        self.redaction = redaction if redaction else SecretRedaction()
        self.body = body if body else BugBody()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _label(self, finding: Dict[str, JsonValue], index: int) -> str:
        """Name a refused finding without quoting its text.

        Args:
            finding (Dict[str, JsonValue]): The raw finding.
            index (int): Its position in the findings.

        Returns:
            str: Its fingerprint when it has the form of one, else ``#<index>``.
        """
        fingerprint = finding.get("fingerprint")
        if isinstance(fingerprint, str) and re.fullmatch(BugReport.FINGERPRINT_PATTERN, fingerprint):
            return fingerprint
        self.logger.debug("The finding %d has no usable fingerprint.", index)
        return f"#{index}"

    def _merged(self, base: BugReport, occurrences: Sequence[BugOccurrence]) -> BugReport:
        """Add to a report the occurrences of the runs it does not list yet.

        Args:
            base (BugReport): The report.
            occurrences (Sequence[BugOccurrence]): The occurrences to add.

        Returns:
            BugReport: The report with one occurrence per run.
        """
        kept = list(base.occurrences)
        runs = {occurrence.run for occurrence in kept}
        for occurrence in occurrences:
            if occurrence.run not in runs:
                runs.add(occurrence.run)
                kept.append(occurrence)
        self.logger.debug("Merged %d occurrences of %s.", len(kept), base.fingerprint)
        return base.model_copy(update={"occurrences": kept})

    def _validate(self, findings: Sequence[Dict[str, JsonValue]]) -> Tuple[List[BugReport], List[str]]:
        """Read the findings, one report per fingerprint.

        Args:
            findings (Sequence[Dict[str, JsonValue]]): The raw findings.

        Returns:
            Tuple[List[BugReport], List[str]]: The reports, and the refused findings with the class of their refusal.
        """
        context = None if self.known_ids is None else {QaModel.KNOWN_IDS: list(self.known_ids)}
        reports: Dict[str, BugReport] = {}
        unclassified: List[str] = []
        for index, finding in enumerate(findings):
            try:
                report = BugReport.model_validate(finding, context=context)
            except (SEInvalidBugReportException, ValidationError) as error:
                label = self._label(finding, index)
                self.logger.warning("Refused the finding %s: %s.", label, type(error).__name__)
                unclassified.append(f"{label}: {type(error).__name__}")
                continue
            first = reports.get(report.fingerprint)
            reports[report.fingerprint] = self._merged(first, report.occurrences) if first else report
        self.logger.debug("Read %d reports of %d findings.", len(reports), len(findings))
        return list(reports.values()), unclassified

    def _record(self, report: BugReport, state: BugState, remote: Optional[str]) -> None:
        """Write a report to the ledger, unless this is a dry run.

        Args:
            report (BugReport): The report.
            state (BugState): Its state.
            remote (Optional[str]): The reference of its item.
        """
        if self.dry_run:
            self.logger.debug("Dry run, the ledger of %s is not written.", report.fingerprint)
            return
        self.ledger.write(report.model_copy(update={"state": state, "remote": remote}))
        self.logger.debug("Recorded %s as %s.", report.fingerprint, state.value)

    def _entry(self, report: BugReport, status: FilingStatus, remote: Optional[str] = None) -> FilingEntry:
        """Build the entry of one finding.

        Args:
            report (BugReport): The report.
            status (FilingStatus): What the filing did with it.
            remote (Optional[str]): The reference of its item.

        Returns:
            FilingEntry: The entry, its title redacted.
        """
        self.logger.debug("The finding %s is %s.", report.fingerprint, status.value)
        return FilingEntry(
            fingerprint=report.fingerprint,
            kind=report.kind,
            status=status,
            severity=report.severity,
            spec_ref=report.spec_refs[0] if report.spec_refs else None,
            title=self.redaction.redact(self.body.title(report)),
            remote=remote,
            replay=report.replay,
        )

    def _rank(self, report: BugReport) -> Tuple[int, int, str]:
        """Give the sort key of a new report, the most severe first.

        Args:
            report (BugReport): The report.

        Returns:
            Tuple[int, int, str]: The ranks of its severity and impact, ``None`` last, and its fingerprint.
        """
        severities, impacts = self.SEVERITY_ORDER, self.IMPACT_ORDER
        severity = severities.index(report.severity) if report.severity else len(severities)
        impact = impacts.index(report.impact) if report.impact else len(impacts)
        self.logger.debug("Ranked %s.", report.fingerprint)
        return severity, impact, report.fingerprint

    def _attachments(self, report: BugReport) -> Tuple[Dict[str, str], List[str]]:
        """Read and redact the local evidence of a report.

        Args:
            report (BugReport): The report.

        Returns:
            Tuple[Dict[str, str], List[str]]: The redacted text by file name, and the paths left out.

        Notes:
            - A link that leads outside the run folder, or whose file name is already taken, is left out.
        """
        attachments: Dict[str, str] = {}
        left_out: List[str] = []
        root = self.folder.resolve()
        for link in report.evidence:
            if re.fullmatch(QaModel.URL_PATTERN, link):
                continue
            path = self.folder / link
            inside = path.resolve().is_relative_to(root)
            text = self.redaction.redact_file(path) if inside and path.name not in attachments else None
            if text is None:
                self.logger.warning("The evidence %s of %s is left out.", link, report.fingerprint)
                left_out.append(link)
            else:
                attachments[path.name] = text
        self.logger.debug("Read %d attachments of %s.", len(attachments), report.fingerprint)
        return attachments, left_out

    async def _check_sink(self) -> None:
        """Refuse a sink that is neither a tool sink nor a file sink, then check it.

        Raises:
            SEBugSinkRefused: If the sink is of another class.
        """
        if not isinstance(self.sink, (ToolBugSink, FileBugSink)):
            self.logger.error("The sink %s is refused.", type(self.sink).__name__)
            raise SEBugSinkRefused(
                f"Cannot file through {type(self.sink).__name__}.",
                "File through the project-management adapter or the file sink.",
            )
        await self.sink.check()
        self.logger.debug("The sink is checked.")

    async def _known(self, report: BugReport, stored: BugReport, reachable: bool) -> Optional[FilingEntry]:
        """Follow the ledger for a finding seen earlier, without filing anything.

        Args:
            report (BugReport): The report of this run.
            stored (BugReport): The report of the ledger.
            reachable (bool): Whether the sink may be asked for the state of the item.

        Returns:
            Optional[FilingEntry]: The entry, or ``None`` when the finding is still to be filed.

        Raises:
            SEBugToolUnreachable: If the tool failed every attempt to read the item.
        """
        state = stored.state
        match state:
            case BugState.WONT_FIX:
                status = FilingStatus.WONT_FIX
            case BugState.DUPLICATE:
                status = FilingStatus.DUPLICATE
            case BugState.CLOSED:
                status = FilingStatus.REOPENED
                state = BugState.REOPENED
            case _ if reachable and stored.remote is not None and await self.sink.closed(stored.remote):
                status = FilingStatus.REOPENED
                state = BugState.REOPENED
            case BugState.NEW:
                self.logger.debug("The finding %s is in the ledger and was never filed.", stored.fingerprint)
                return None
            case _:
                status = FilingStatus.SEEN_AGAIN
        merged = self._merged(stored, report.occurrences)
        self._record(merged, state, merged.remote)
        return self._entry(merged, status, merged.remote)

    async def _triage(self, reports: Sequence[BugReport]) -> Tuple[List[FilingEntry], List[BugReport], bool]:
        """Separate the findings that are settled from those to file.

        Args:
            reports (Sequence[BugReport]): The reports of this run.

        Returns:
            Tuple[List[FilingEntry], List[BugReport], bool]: The entries of the settled ones, the new reports, and
                whether the tool stopped answering.

        Notes:
            - Once the tool stops answering, it is not asked about any later finding: a known one is seen again.
        """
        entries: List[FilingEntry] = []
        new: List[BugReport] = []
        interrupted = False
        for report in reports:
            if report.kind in self.UNFILED_KINDS:
                entries.append(self._entry(report, FilingStatus.NOT_FILED))
                continue
            stored = self.ledger.read(report.fingerprint)
            if stored is None:
                new.append(report)
                continue
            try:
                entry = await self._known(report, stored, not interrupted)
            except SEBugToolUnreachable:
                self.logger.warning("The filing is interrupted at %s.", report.fingerprint)
                interrupted = True
                entry = await self._known(report, stored, False)
            if entry is None:
                new.append(
                    self._merged(report.model_copy(update={"occurrences": stored.occurrences}), report.occurrences)
                )
            else:
                entries.append(entry)
        self.logger.debug("Settled %d findings, %d are new.", len(entries), len(new))
        return entries, new, interrupted

    async def _send(self, report: BugReport) -> Optional[str]:
        """Redact one new report and file it through the sink.

        Args:
            report (BugReport): The report.

        Returns:
            Optional[str]: The reference of the item, or ``None`` when it was not filed.
        """
        attachments, left_out = self._attachments(report)
        title = self.redaction.redact(self.body.title(report))
        text = self.redaction.redact(self.body.body(report, left_out))
        self.logger.debug("Sending %s to the sink.", report.fingerprint)
        return await self.sink.file(report, title, text, self.body.labels(report), attachments)

    async def _file_new(self, reports: Sequence[BugReport], interrupted: bool) -> Tuple[List[FilingEntry], bool]:
        """File the new reports in order, up to the cap, recording each one right after its item.

        Args:
            reports (Sequence[BugReport]): The new reports.
            interrupted (bool): Whether the tool already stopped answering, so that nothing is sent.

        Returns:
            Tuple[List[FilingEntry], bool]: Their entries, and whether the tool stopped answering.
        """
        entries: List[FilingEntry] = []
        for position, report in enumerate(sorted(reports, key=self._rank)):
            remote: Optional[str] = None
            status = FilingStatus.UNFILED
            if not interrupted and position >= self.new_items_max:
                status = FilingStatus.HELD
            elif not interrupted:
                try:
                    remote = await self._send(report)
                except SEBugToolUnreachable:
                    self.logger.warning("The filing is interrupted at %s.", report.fingerprint)
                    interrupted = True
                status = FilingStatus.FILED if remote else FilingStatus.UNFILED
            self._record(report, BugState.REPORTED if remote else BugState.NEW, remote)
            entries.append(self._entry(report, status, remote))
        self.logger.debug("Went through %d new reports.", len(entries))
        return entries, interrupted

    ############################
    # Publicly Exposed Methods #
    ############################

    async def file(self, findings: Sequence[Dict[str, JsonValue]]) -> FilingSummary:
        """File the findings of one run.

        Args:
            findings (Sequence[Dict[str, JsonValue]]): The raw findings.

        Returns:
            FilingSummary: What the filing did, its entries sorted by fingerprint.

        Raises:
            SEBugSinkRefused: If the sink is neither a tool sink nor a file sink.
            SEBugToolUnauthorized: If the tool refuses the credential.
        """
        await self._check_sink()
        reports, unclassified = self._validate(findings)
        settled, new, interrupted = await self._triage(reports)
        filed, interrupted = await self._file_new(new, interrupted)
        entries = sorted(settled + filed, key=lambda entry: entry.fingerprint)
        summary = FilingSummary(
            sink=self.sink.KIND,
            tool=self.sink.describe(),
            cap=self.new_items_max,
            cap_reached=any(entry.status is FilingStatus.HELD for entry in entries),
            dry_run=self.dry_run,
            interrupted=interrupted,
            entries=entries,
            unclassified=unclassified,
        )
        self.logger.info(
            "Filed %d of %d findings, %d unclassified.", summary.filed_count, len(entries), len(unclassified)
        )
        return summary
