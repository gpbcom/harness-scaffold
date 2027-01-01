from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, Dict, List, Optional, Tuple

# First-party imports
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.theme.enums import LineKind
from hscaffold.core.terminal.output.view.view import TerminalView
from hscaffold.model.module.adoption.report.enums import ReportOutcome
from hscaffold.model.module.adoption.report.report import AdoptionReport
from hscaffold.model.module.adoption.rule.enums import ExtractedRuleOrigin, ExtractedRuleStatus
from hscaffold.model.module.adoption.rule.rule import ExtractedRule
from hscaffold.model.module.lifecycle.own.clash.clash import NameClash
from hscaffold.model.module.lifecycle.own.clash.enums import ClashChoice


class InstallView(TerminalView[AdoptionReport]):
    """The adoption report on the terminal, in each of its states (S-F2-03).

    Attributes:
        DONE_LINE (ClassVar[str]): The line of a finished adoption.
        EMPTY_LINE (ClassVar[str]): The line of an adoption that kept no rule.
        PARTIAL_LINE (ClassVar[str]): The line of an installation whose doctor failed.
        ERROR_LINE (ClassVar[str]): The line of a failed installation.
        RESTORED_LINE (ClassVar[str]): The line of the files restored after a failure.
        UNCHANGED_LINE (ClassVar[str]): The line of a run with nothing to change.
        RULES_LABEL (ClassVar[str]): The label of the row of the rules.
        SOURCE_LABEL (ClassVar[str]): The label of the row of the sources.
        UNENFORCED_LABEL (ClassVar[str]): The label of the rows of the unenforced rules.
        BACKUPS_LABEL (ClassVar[str]): The label of the rows of the backups.
        INSTALLED_LABEL (ClassVar[str]): The label of the row of the installed files.
        TEAM_LABEL (ClassVar[str]): The label of the row of the files kept team-owned.
        CLASHES_LABEL (ClassVar[str]): The label of the rows of the name clashes.
        NOT_READ_LABEL (ClassVar[str]): The label of the rows of what was not read.
        REPORT_LABEL (ClassVar[str]): The label of the row of the report path.
        NEXT_STEPS_TITLE (ClassVar[str]): The title of the next steps.
        COMMIT_STEP (ClassVar[str]): The step that commits the changes.
        ENFORCER_STEP (ClassVar[str]): The step that adds the missing enforcers.
        SPEC_STEP (ClassVar[str]): The step that specifies the existing code.
        GUI_STEP (ClassVar[str]): The step that maps the screens of a GUI.
        UNENFORCED_SHOWN_MAX (ClassVar[int]): The most unenforced rules listed on the screen.
        REPORT_PATH (ClassVar[str]): The report for people, relative to the project root.
        SOURCE_GROUPS (ClassVar[Dict[str, Tuple[ExtractedRuleOrigin, ...]]]): The origins counted under each name
            of the row of the sources.
        LABEL_WIDTH_COLS (ClassVar[int]): The columns of a label on a wide terminal.
        NARROW_INDENT_COLS (ClassVar[int]): The indent of a value under its label.
        WIDTH_COLS_MIN (ClassVar[int]): The width below which each label sits above its value.
        console (TerminalConsole): The console everything is printed through.
        logger (Logger): The logger of the view.
    """

    DONE_LINE: ClassVar[str] = "Adoption finished in {duration}. Doctor: {doctor}."
    EMPTY_LINE: ClassVar[str] = "No rule was adopted. The harness was installed with the rules of its language packs."
    PARTIAL_LINE: ClassVar[str] = "Doctor: {count} checks failed. The installation was kept. See the report."
    ERROR_LINE: ClassVar[str] = "Installation failed: {failure}"
    RESTORED_LINE: ClassVar[str] = "All {count} replaced files were restored from their backups."
    UNCHANGED_LINE: ClassVar[str] = "Nothing to change. The project is already adopted."
    RULES_LABEL: ClassVar[str] = "Rules"
    SOURCE_LABEL: ClassVar[str] = "By source"
    UNENFORCED_LABEL: ClassVar[str] = "Unenforced"
    BACKUPS_LABEL: ClassVar[str] = "Backups"
    INSTALLED_LABEL: ClassVar[str] = "Installed"
    TEAM_LABEL: ClassVar[str] = "Team-owned"
    CLASHES_LABEL: ClassVar[str] = "Clashes"
    NOT_READ_LABEL: ClassVar[str] = "Not read"
    REPORT_LABEL: ClassVar[str] = "Report"
    NEXT_STEPS_TITLE: ClassVar[str] = "Next steps"
    COMMIT_STEP: ClassVar[str] = "Review the changes and commit them."
    ENFORCER_STEP: ClassVar[str] = "Add an enforcer to the {count} unenforced rules: hscaffold rule check"
    SPEC_STEP: ClassVar[str] = "Specify the existing code: hscaffold spec retro"
    GUI_STEP: ClassVar[str] = "This project has a GUI: map its screens (F10, UC-F10-06)."
    UNENFORCED_SHOWN_MAX: ClassVar[int] = 2
    REPORT_PATH: ClassVar[str] = ".hscaffold/adoption/report.md"
    SOURCE_GROUPS: ClassVar[Dict[str, Tuple[ExtractedRuleOrigin, ...]]] = {
        "AI tool files": (ExtractedRuleOrigin.INSTRUCTION,),
        "linter": (ExtractedRuleOrigin.LINTER,),
        "CI and hooks": (ExtractedRuleOrigin.CI, ExtractedRuleOrigin.HOOK),
        "CODEOWNERS": (ExtractedRuleOrigin.CODEOWNERS,),
        "branch protection": (ExtractedRuleOrigin.BRANCH_PROTECTION,),
        "inferred": (ExtractedRuleOrigin.INFERRED,),
    }
    LABEL_WIDTH_COLS: ClassVar[int] = 17
    NARROW_INDENT_COLS: ClassVar[int] = 2
    WIDTH_COLS_MIN: ClassVar[int] = 80

    def __init__(self, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None:
        """Create the view.

        Args:
            console (Optional[TerminalConsole]): The console, a new one by default.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        super().__init__(console)
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _duration(self, report: AdoptionReport) -> str:
        """Write how long the run took.

        Args:
            report (AdoptionReport): The report.

        Returns:
            str: The minutes and seconds, or the seconds alone under a minute.
        """
        minutes, seconds = divmod(int((report.finished_at - report.started_at).total_seconds()), 60)
        self.logger.debug("The run took %d min %d s.", minutes, seconds)
        return f"{minutes} min {seconds} s" if minutes else f"{seconds} s"

    def _rules(self, report: AdoptionReport) -> str:
        """Count the rules by status.

        Args:
            report (AdoptionReport): The report.

        Returns:
            str: The value of the row of the rules.
        """
        by_status = {entry.key: entry.count for entry in report.counts.by_status}
        confirmed = by_status.get(ExtractedRuleStatus.CONFIRMED.value, 0)
        edited = by_status.get(ExtractedRuleStatus.EDITED.value, 0)
        rejected = by_status.get(ExtractedRuleStatus.REJECTED.value, 0)
        waiting = by_status.get(ExtractedRuleStatus.EXTRACTED.value, 0) + by_status.get(
            ExtractedRuleStatus.PROPOSED.value, 0
        )
        self.logger.debug("Counted %d rules.", report.counts.found)
        return (
            f"{report.counts.found} found: {confirmed + edited} installed ({confirmed} confirmed, {edited} edited), "
            f"{rejected} rejected, {waiting} waiting"
        )

    def _sources(self, report: AdoptionReport) -> str:
        """Count the rules by the kind of place they come from.

        Args:
            report (AdoptionReport): The report.

        Returns:
            str: The value of the row of the sources, ``none`` with no rule.
        """
        kept = (ExtractedRuleStatus.CONFIRMED, ExtractedRuleStatus.EDITED)
        by_origin = {entry.key: entry.count for entry in report.counts.by_origin}
        parts: List[str] = []
        for name, origins in self.SOURCE_GROUPS.items():
            count = sum(by_origin.get(origin.value, 0) for origin in origins)
            if not count:
                continue
            part = f"{name} {count}"
            if ExtractedRuleOrigin.INFERRED in origins:
                confirmed = sum(1 for rule in report.rules if rule.origin in origins and rule.status in kept)
                part += f" ({confirmed} confirmed)"
            parts.append(part)
        self.logger.debug("Counted %d kinds of source.", len(parts))
        return ", ".join(parts) or "none"

    def _unenforced_rule(self, identifier: str, rule: Optional[ExtractedRule]) -> str:
        """Describe one unenforced rule with where it comes from.

        Args:
            identifier (str): The id of the rule.
            rule (Optional[ExtractedRule]): The rule, ``None`` when the report does not hold it.

        Returns:
            str: The id, the statement and the first source, or ``Proposed`` for an inferred rule.
        """
        if rule is None:
            self.logger.debug("The report does not hold rule %s.", identifier)
            return identifier
        source = rule.sources[0]
        place = f"{source.path}:{source.line_start}" if source.line_start else source.path
        if rule.origin is ExtractedRuleOrigin.INFERRED:
            place = "Proposed"
        self.logger.debug("Described the unenforced rule %s.", identifier)
        return f"{identifier} {rule.statement} ({place})"

    def _unenforced(self, report: AdoptionReport) -> List[Tuple[str, str]]:
        """Build the rows of the unenforced rules (BR-F2-04).

        Args:
            report (AdoptionReport): The report.

        Returns:
            List[Tuple[str, str]]: The count, then one row for each rule shown.
        """
        total = len(report.unenforced)
        rules = {rule.id: rule for rule in report.rules}
        rows = [(self.UNENFORCED_LABEL, f"{total} rules installed without an enforcer")]
        shown = report.unenforced[: self.UNENFORCED_SHOWN_MAX]
        rows.extend(("", self._unenforced_rule(identifier, rules.get(identifier))) for identifier in shown)
        if total > len(shown):
            rows.append(("", f"... {total - len(shown)} more in the report"))
        self.logger.debug("Listed %d of %d unenforced rules.", len(shown), total)
        return rows

    def _backups(self, report: AdoptionReport) -> List[Tuple[str, str]]:
        """Build the rows of the replaced files.

        Args:
            report (AdoptionReport): The report.

        Returns:
            List[Tuple[str, str]]: The count and the folder of the copies, then the replaced files.
        """
        if not report.backups:
            self.logger.debug("No file was replaced.")
            return [(self.BACKUPS_LABEL, "0 files replaced")]
        first = report.backups[0]
        folder = first.backup.removesuffix(first.original)
        originals = ", ".join(backup.original for backup in report.backups)
        self.logger.debug("Listed %d backups.", len(report.backups))
        return [
            (self.BACKUPS_LABEL, f"{len(report.backups)} files replaced, copies in {folder}"),
            ("", originals),
        ]

    def _team_owned(self, report: AdoptionReport) -> List[Tuple[str, str]]:
        """Build the row of the files kept team-owned (BR-F2-08).

        Args:
            report (AdoptionReport): The report.

        Returns:
            List[Tuple[str, str]]: The row that counts them, none when there is no such file.
        """
        total = len(report.team_owned)
        self.logger.debug("Counted %d team-owned files.", total)
        return [(self.TEAM_LABEL, f"{total} files kept, listed in the manifest")] if total else []

    def _clash(self, clash: NameClash) -> str:
        """Describe one name clash with its choice and what follows from it (BR-F2-07).

        Args:
            clash (NameClash): The clash.

        Returns:
            str: The path and the choice, with the final name of a rename or the command an override hides.
        """
        value = f"{clash.path}: {clash.choice.value}"
        match clash.choice:
            case ClashChoice.RENAME:
                value += f", final name {clash.renamed_to}"
            case ClashChoice.OVERRIDE if clash.hidden_command:
                value += f", hides the harness command {clash.hidden_command}"
        self.logger.debug("Described the clash of %s.", clash.path)
        return value

    def _clashes(self, report: AdoptionReport) -> List[Tuple[str, str]]:
        """Build the rows of the name clashes.

        Args:
            report (AdoptionReport): The report.

        Returns:
            List[Tuple[str, str]]: One row for each clash, the first one labelled, none when there is no clash.
        """
        values = [self._clash(clash) for clash in report.clashes]
        self.logger.debug("Listed %d clashes.", len(values))
        return [(self.CLASHES_LABEL if index == 0 else "", value) for index, value in enumerate(values)]

    def _not_read(self, report: AdoptionReport) -> List[Tuple[str, str]]:
        """Build the rows of what was not read.

        Args:
            report (AdoptionReport): The report.

        Returns:
            List[Tuple[str, str]]: One row for each part not read, or one that says ``none``.
        """
        values = [f"{gap.subject}: {gap.reason}" for gap in report.not_read] or ["none"]
        self.logger.debug("Listed %d parts not read.", len(report.not_read))
        return [(self.NOT_READ_LABEL if index == 0 else "", value) for index, value in enumerate(values)]

    def _write(self, head: str, value: str) -> None:
        """Print a value behind its head, wrapped under itself when the width is known.

        Args:
            head (str): The label or number before the value, kept as it is.
            value (str): The value.
        """
        width = self.console.probe.width()
        lines = self.console.wrap(value, None if width is None else width - len(head))
        for index, line in enumerate(lines):
            self.console.write((head if index == 0 else " " * len(head)) + line)
        self.logger.debug("Printed a value on %d lines.", len(lines))

    def _show_rows(self, report: AdoptionReport) -> None:
        """Print the rows, each label above its value on a narrow terminal.

        Args:
            report (AdoptionReport): The report.
        """
        width = self.console.probe.width()
        narrow = width is not None and width < self.WIDTH_COLS_MIN
        rows = self.rows(report)
        for label, value in rows:
            if narrow:
                if label:
                    self.console.write(label)
                self._write(" " * self.NARROW_INDENT_COLS, value)
            else:
                self._write(label.ljust(self.LABEL_WIDTH_COLS), value)
        self.logger.debug("Printed %d rows.", len(rows))

    def _show_result(self, kind: LineKind, headline: str, report: AdoptionReport) -> None:
        """Print the screen of an installation that was kept.

        Args:
            kind (LineKind): The badge of the headline.
            headline (str): The first line.
            report (AdoptionReport): The report.
        """
        self.console.line(kind, headline)
        if report.is_empty:
            self.console.line(LineKind.INFORMATION, self.EMPTY_LINE)
        self.console.write("")
        self._show_rows(report)
        self.console.write("")
        self.console.line(LineKind.NEXT_STEP, self.NEXT_STEPS_TITLE)
        steps = self.next_steps(report)
        for number, step in enumerate(steps, start=1):
            self._write(f"  {number}. ", step)
        self.logger.info("Showed the report of run %s with %d next steps.", report.run_id, len(steps))

    ############################
    # Publicly Exposed Methods #
    ############################

    def next_steps(self, report: AdoptionReport) -> List[str]:
        """List what to do after the adoption.

        Args:
            report (AdoptionReport): The report.

        Returns:
            List[str]: The steps, in order.
        """
        steps = [self.COMMIT_STEP]
        if report.unenforced:
            steps.append(self.ENFORCER_STEP.format(count=len(report.unenforced)))
        steps.append(self.SPEC_STEP)
        if report.scan.front_ends:
            steps.append(self.GUI_STEP)
        self.logger.debug("Listed %d next steps.", len(steps))
        return steps

    def rows(self, report: AdoptionReport) -> List[Tuple[str, str]]:
        """Build the rows of the screen.

        Args:
            report (AdoptionReport): The report.

        Returns:
            List[Tuple[str, str]]: The label and value of each row, the label empty on a continuation row.
        """
        rows = [
            (self.RULES_LABEL, self._rules(report)),
            (self.SOURCE_LABEL, self._sources(report)),
            *self._unenforced(report),
            *self._backups(report),
            (self.INSTALLED_LABEL, f"{len(report.installed)} managed files, listed in the manifest"),
            *self._team_owned(report),
            *self._clashes(report),
            *self._not_read(report),
            (self.REPORT_LABEL, self.REPORT_PATH),
        ]
        self.logger.debug("Built %d rows.", len(rows))
        return rows

    def display(self, report: AdoptionReport) -> None:
        """Print the screen of the report, in the state of its outcome.

        Args:
            report (AdoptionReport): The report.
        """
        match report.outcome:
            case ReportOutcome.INSTALLED:
                doctor = "passed" if report.doctor and report.doctor.passed else "failed"
                headline = self.DONE_LINE.format(duration=self._duration(report), doctor=doctor)
                self._show_result(LineKind.DONE, headline, report)
            case ReportOutcome.PARTIAL:
                count = len(report.doctor.failing) if report.doctor else 0
                self._show_result(LineKind.WARNING, self.PARTIAL_LINE.format(count=count), report)
            case ReportOutcome.FAILED:
                self.console.line(LineKind.FAILED, self.ERROR_LINE.format(failure=report.failure))
                self.console.line(LineKind.INFORMATION, self.RESTORED_LINE.format(count=len(report.backups)))
                self.logger.info("Showed the failure of run %s.", report.run_id)
            case ReportOutcome.UNCHANGED:
                self.show_unchanged()

    def show_unchanged(self) -> None:
        """Print that there is nothing to change."""
        self.console.line(LineKind.INFORMATION, self.UNCHANGED_LINE)
        self.logger.info("Showed an unchanged adoption.")
