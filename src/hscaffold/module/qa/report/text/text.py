from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, Dict, List, Optional, Tuple

# First-party imports
from hscaffold.model.module.qa.bug.filing.entry.entry import FilingEntry
from hscaffold.model.module.qa.bug.filing.enums import FilingStatus
from hscaffold.model.module.qa.bug.filing.summary.summary import FilingSummary
from hscaffold.model.module.qa.enums import FindingKind, PersonaVerdict, ReleaseStatus
from hscaffold.model.module.qa.verdict.verdict import RunVerdict


class RunReportText:
    """The plain text of the run report, the plain form of the screen S-F8-01.

    Attributes:
        STATUS_WORDS (ClassVar[Dict[ReleaseStatus, str]]): The word of each release status.
        VERDICT_WORDS (ClassVar[Dict[PersonaVerdict, str]]): The word of each persona verdict.
        KIND_WORDS (ClassVar[Dict[FindingKind, str]]): The word of each kind of finding.
        NEW_STATUSES (ClassVar[Tuple[FilingStatus, ...]]): The statuses of a new item.
        SEEN_STATUSES (ClassVar[Tuple[FilingStatus, ...]]): The statuses of an item seen again.
        NEVER_FILED_KINDS (ClassVar[Tuple[FindingKind, ...]]): The kinds that are counted new when not filed.
        LISTED_STATUSES (ClassVar[Tuple[FilingStatus, ...]]): The statuses listed with a replay line.
        TOKEN_UNIT (ClassVar[int]): The number of tokens in a thousand.
        logger (Logger): The logger of the text.

    Notes:
        - The text holds no Rich markup, no colour code and no box character, and its line ends are LF.
    """

    STATUS_WORDS: ClassVar[Dict[ReleaseStatus, str]] = {
        ReleaseStatus.PASS: "PASS",
        ReleaseStatus.PASS_WITH_FINDINGS: "PASS WITH FINDINGS",
        ReleaseStatus.BLOCKED: "BLOCKED",
        ReleaseStatus.ABORTED: "ABORTED",
    }
    VERDICT_WORDS: ClassVar[Dict[PersonaVerdict, str]] = {
        PersonaVerdict.USABLE: "USABLE",
        PersonaVerdict.USABLE_WITH_WORKAROUNDS: "USABLE WITH WORKAROUNDS",
        PersonaVerdict.NOT_USABLE: "NOT USABLE",
        PersonaVerdict.NOT_APPLICABLE: "NOT APPLICABLE",
    }
    KIND_WORDS: ClassVar[Dict[FindingKind, str]] = {
        FindingKind.BUG: "bug",
        FindingKind.USABILITY_ISSUE: "usability issue",
        FindingKind.AMBIGUITY: "ambiguity",
        FindingKind.TEST_DEFECT: "test defect (not filed)",
        FindingKind.NOT_YET_DELIVERED: "not yet delivered",
    }
    NEW_STATUSES: ClassVar[Tuple[FilingStatus, ...]] = (FilingStatus.FILED, FilingStatus.HELD, FilingStatus.UNFILED)
    SEEN_STATUSES: ClassVar[Tuple[FilingStatus, ...]] = (FilingStatus.SEEN_AGAIN, FilingStatus.REOPENED)
    NEVER_FILED_KINDS: ClassVar[Tuple[FindingKind, ...]] = (FindingKind.TEST_DEFECT, FindingKind.NOT_YET_DELIVERED)
    LISTED_STATUSES: ClassVar[Tuple[FilingStatus, ...]] = (
        FilingStatus.FILED,
        FilingStatus.SEEN_AGAIN,
        FilingStatus.REOPENED,
    )
    TOKEN_UNIT: ClassVar[int] = 1000

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the text.

        Args:
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _is_empty(self, verdict: RunVerdict) -> bool:
        """Tell whether the run had nothing to test.

        Args:
            verdict (RunVerdict): The verdict.

        Returns:
            bool: True when there is no script result and no persona verdict.
        """
        return not verdict.script_results and not verdict.persona_verdicts

    def _header(self, verdict: RunVerdict) -> List[str]:
        """Write the two first lines, the run and the release status.

        Args:
            verdict (RunVerdict): The verdict.

        Returns:
            List[str]: The lines.
        """
        degraded = "yes" if verdict.degraded else "no"
        status = f"Release status: {self.STATUS_WORDS[verdict.release_status]}"
        if verdict.provisional:
            status += " (verdicts provisional)"
        elif self._is_empty(verdict):
            status += " (nothing to test)"
        self.logger.debug("Wrote the header of the run %s.", verdict.run_id)
        return [f"QA run {verdict.run_id}  degraded: {degraded}", status]

    def _personas(self, verdict: RunVerdict) -> List[str]:
        """Write the personas section.

        Args:
            verdict (RunVerdict): The verdict.

        Returns:
            List[str]: The lines.
        """
        lines = ["Personas"]
        for entry in sorted(verdict.persona_verdicts, key=lambda item: item.persona_id):
            word = self.VERDICT_WORDS[entry.verdict]
            mark = " PROVISIONAL" if entry.persona_id in verdict.provisional else ""
            lines.append(f"  {entry.persona_id}  {word}{mark}")
        self.logger.debug("Wrote %d personas.", len(lines) - 1)
        return lines

    def _counts(self, kind: FindingKind, verdict: RunVerdict, summary: Optional[FilingSummary]) -> Tuple[int, int]:
        """Count the new items and the items seen again of one kind.

        Args:
            kind (FindingKind): The kind of finding.
            verdict (RunVerdict): The verdict.
            summary (Optional[FilingSummary]): The filing summary, if the run was filed.

        Returns:
            Tuple[int, int]: The new count, then the seen again count.
        """
        if summary is None:
            self.logger.debug("Counted %s from the verdict.", kind.value)
            return sum(entry.count for entry in verdict.counts.counts_for(kind)), 0
        new = 0
        seen = 0
        for entry in summary.entries:
            if entry.kind is not kind:
                continue
            never_filed = entry.status is FilingStatus.NOT_FILED and kind in self.NEVER_FILED_KINDS
            if entry.status in self.NEW_STATUSES or never_filed:
                new += 1
            elif entry.status in self.SEEN_STATUSES:
                seen += 1
        self.logger.debug("Counted %s from the entries.", kind.value)
        return new, seen

    def _findings(self, verdict: RunVerdict, summary: Optional[FilingSummary]) -> List[str]:
        """Write the findings section.

        Args:
            verdict (RunVerdict): The verdict.
            summary (Optional[FilingSummary]): The filing summary, if the run was filed.

        Returns:
            List[str]: The lines.
        """
        lines = ["Findings  new  seen again"]
        for kind in FindingKind:
            new, seen = self._counts(kind, verdict, summary)
            lines.append(f"  {self.KIND_WORDS[kind]}  {new}  {seen}")
        self.logger.debug("Wrote the findings section.")
        return lines

    def _coverage(self, verdict: RunVerdict) -> List[str]:
        """Write the coverage line.

        Args:
            verdict (RunVerdict): The verdict.

        Returns:
            List[str]: The line.
        """
        covered = verdict.coverage.covered
        delivered = verdict.coverage.delivered
        self.logger.debug("Wrote the coverage of %d of %d items.", covered, delivered)
        percent = covered * 100 // delivered if delivered else 0
        return [f"Coverage  specification {percent}% ({covered}/{delivered})"]

    def _filing(self, summary: FilingSummary) -> List[str]:
        """Write the filing lines.

        Args:
            summary (FilingSummary): The filing summary.

        Returns:
            List[str]: The lines.
        """
        lines: List[str] = []
        self.logger.debug("Wrote the filing lines of %s.", summary.tool)
        if summary.cap_reached:
            lines.append(
                f"Filed {summary.filed_count} of {summary.new_count} new items "
                "(cap reached): the rest are in the ledger"
            )
        else:
            lines.append(
                f"Filed through {summary.tool} (cap {summary.cap}, {summary.filed_count} filed, cap not reached)"
            )
        if summary.dry_run:
            lines.append("Dry run: the project-management tool was not called.")
        if summary.interrupted:
            lines.append("The filing stopped: the tool did not answer. Run the report again to file the rest.")
        return lines

    def _entry(self, entry: FilingEntry) -> List[str]:
        """Write the lines of one entry.

        Args:
            entry (FilingEntry): The entry.

        Returns:
            List[str]: The lines, empty for an entry that is not listed.
        """
        self.logger.debug("Wrote the entry %s.", entry.fingerprint)
        if entry.status in self.LISTED_STATUSES:
            severity = entry.severity.value if entry.severity else "-"
            spec_ref = entry.spec_ref or "-"
            remote = entry.remote or "-"
            return [
                f"  {entry.fingerprint}  {severity}  {spec_ref}  {entry.title}  {remote}",
                f"       replay: {entry.replay}",
            ]
        if entry.status is FilingStatus.WONT_FIX:
            return [f"  {entry.fingerprint}  won't fix: not reopened"]
        if entry.status is FilingStatus.DUPLICATE:
            return [f"  {entry.fingerprint}  duplicate: not reopened"]
        return []

    def _entries(self, summary: FilingSummary) -> List[str]:
        """Write the listed entries, then the unclassified items.

        Args:
            summary (FilingSummary): The filing summary.

        Returns:
            List[str]: The lines.
        """
        lines: List[str] = []
        self.logger.debug("Wrote %d entries.", len(summary.entries))
        for entry in sorted(summary.entries, key=lambda item: item.fingerprint):
            lines.extend(self._entry(entry))
        for item in summary.unclassified:
            lines.append(f"  Unclassified (refused): {item}")
        return lines

    def _cost(self, verdict: RunVerdict) -> List[str]:
        """Write the cost section.

        Args:
            verdict (RunVerdict): The verdict.

        Returns:
            List[str]: The lines.
        """
        self.logger.debug("Wrote the cost section.")
        if not verdict.cost:
            return ["Cost by stage: not recorded"]
        stages = {group.key: {entry.key: entry.count for entry in group.counts} for group in verdict.cost}
        models = sorted({model for stage in stages.values() for model in stage})
        lines = ["Cost by stage  tokens  " + "  ".join(models)]
        for stage in sorted(stages):
            tokens = stages[stage]
            cells = [self.tokens(tokens[model]) if model in tokens else "-" for model in models]
            lines.append(f"  {stage}  {self.tokens(sum(tokens.values()))}  " + "  ".join(cells))
        return lines

    ############################
    # Publicly Exposed Methods #
    ############################

    def tokens(self, count: int) -> str:
        """Write a token count, in thousands from one thousand.

        Args:
            count (int): The number of tokens.

        Returns:
            str: The count, such as ``12k``.
        """
        self.logger.debug("Wrote %d tokens.", count)
        if count >= self.TOKEN_UNIT:
            return str(count // self.TOKEN_UNIT) + "k"
        return str(count)

    def render(self, verdict: RunVerdict, summary: Optional[FilingSummary], report_path: str) -> str:
        """Render the plain form of the run report.

        Args:
            verdict (RunVerdict): The verdict of the run.
            summary (Optional[FilingSummary]): The filing summary, if the run was filed.
            report_path (str): The path of the full report.

        Returns:
            str: The lines joined by a line feed, without a final newline.
        """
        lines = self._header(verdict)
        last = f"Full report: {report_path}"
        match verdict.release_status:
            case ReleaseStatus.ABORTED:
                lines.append("No finding is listed.")
            case _ if self._is_empty(verdict):
                release = verdict.run_id.rsplit("-", 2)[0]
                lines.append(f"No scenario for release {release}: the manifest lists no new item.")
            case _:
                lines.extend(self._personas(verdict))
                lines.extend(self._findings(verdict, summary))
                lines.extend(self._coverage(verdict))
                if summary is not None:
                    lines.extend(self._filing(summary))
                    lines.extend(self._entries(summary))
                lines.extend(self._cost(verdict))
        lines.append(last)
        self.logger.info("Rendered the report of the run %s.", verdict.run_id)
        return "\n".join(lines)
