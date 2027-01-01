from __future__ import annotations

# Standard library imports
from datetime import UTC, datetime, timedelta, timezone
from typing import Dict, List, Sequence, Type, Union

# Third-party imports
import pytest
from pydantic import BaseModel, JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.core.entry.count.count import CountEntry
from hscaffold.model.module.adoption.report.backup.backup import ReportBackup
from hscaffold.model.module.adoption.report.count.count import ReportCount
from hscaffold.model.module.adoption.report.doctor.doctor import ReportDoctor
from hscaffold.model.module.adoption.report.enums import ReportOutcome
from hscaffold.model.module.adoption.report.exception import (
    SEAdoptionReportHoldsSecret,
    SEAdoptionReportInvalidBackups,
    SEAdoptionReportInvalidClashes,
    SEAdoptionReportInvalidCounts,
    SEAdoptionReportInvalidDoctor,
    SEAdoptionReportInvalidFailure,
    SEAdoptionReportInvalidFinishedAt,
    SEAdoptionReportInvalidInstalled,
    SEAdoptionReportInvalidNotRead,
    SEAdoptionReportInvalidOutcome,
    SEAdoptionReportInvalidProjectRoot,
    SEAdoptionReportInvalidRules,
    SEAdoptionReportInvalidRunId,
    SEAdoptionReportInvalidScan,
    SEAdoptionReportInvalidStartedAt,
    SEAdoptionReportInvalidTeamOwned,
    SEAdoptionReportInvalidToolVersion,
    SEAdoptionReportInvalidUnenforced,
    SEInvalidAdoptionReportException,
)
from hscaffold.model.module.adoption.report.report import AdoptionReport
from hscaffold.model.module.adoption.report.scan.scan import ReportScan
from hscaffold.model.module.adoption.rule.enums import ExtractedRuleStatus
from hscaffold.model.module.adoption.rule.rule import ExtractedRule
from hscaffold.model.module.adoption.rule.source.source import RuleSource
from hscaffold.model.module.adoption.scan.gap.gap import ScanGap
from hscaffold.model.module.lifecycle.own.clash.clash import NameClash
from hscaffold.model.module.lifecycle.own.clash.enums import ClashChoice

SECRET = "ghp_abc123def456"


def a_data(
    **changes: Union[
        JsonValue, datetime, BaseModel, Sequence[BaseModel], Sequence[str], Sequence[Dict[str, JsonValue]]
    ],
) -> Dict[
    str, Union[JsonValue, datetime, BaseModel, Sequence[BaseModel], Sequence[str], Sequence[Dict[str, JsonValue]]]
]:
    data: Dict[
        str, Union[JsonValue, datetime, BaseModel, Sequence[BaseModel], Sequence[str], Sequence[Dict[str, JsonValue]]]
    ] = {
        "run-id": "2026-12-03T10-15-02Z",
        "started-at": "2026-12-03T10:15:02Z",
        "finished-at": "2026-12-03T10:17:40Z",
        "project-root": "/work/acme-api",
        "tool-version": "0.8.0",
        "outcome": "installed",
    }
    data.update({key.replace("_", "-"): value for key, value in changes.items()})
    return data


def a_report(
    **changes: Union[
        JsonValue, datetime, BaseModel, Sequence[BaseModel], Sequence[str], Sequence[Dict[str, JsonValue]]
    ],
) -> AdoptionReport:
    return AdoptionReport.model_validate(a_data(**changes))


def a_source() -> RuleSource:
    return RuleSource.model_validate(
        {"kind": "ai-instruction", "path": "CLAUDE.md", "line-start": 3, "excerpt": "Use uv.", "read-by": "claude"}
    )


def a_rule(status: str = "confirmed", number: int = 4) -> ExtractedRule:
    return ExtractedRule.model_validate(
        {
            "id": f"AR-{number:02d}",
            "statement": "Use uv for every command.",
            "origin": "instruction",
            "status": status,
            "sources": [a_source().model_dump(mode="json")],
        }
    )


def a_gap(reason: str = "No token.") -> ScanGap:
    return ScanGap.model_validate(
        {"kind": "not-read", "part": "git-host", "subject": "branch protection", "reason": reason}
    )


def a_clash(choice: str = "rename") -> NameClash:
    return NameClash.model_validate(
        {
            "path": ".claude/skills/review/SKILL.md",
            "renamed-to": ".claude/skills/team-review/SKILL.md",
            "choice": choice,
        }
    )


class TestAdoptionReport:
    def test_defaults(self) -> None:
        report = a_report()
        assert report.outcome is ReportOutcome.INSTALLED
        assert report.scan == ReportScan()
        assert report.rules == []
        assert report.counts == ReportCount()
        assert report.unenforced == []
        assert report.not_read == []
        assert report.backups == []
        assert report.installed == []
        assert report.doctor is None
        assert report.failure is None

    def test_full_valid_construction(self) -> None:
        backup = ReportBackup(original="CLAUDE.md", backup=".hscaffold/adoption/backups/run/CLAUDE.md", sha256="a" * 64)
        report = AdoptionReport(
            run_id="2026-12-03T10-15-02Z",
            started_at=datetime(2026, 12, 3, 10, 15, 2, tzinfo=UTC),
            finished_at=datetime(2026, 12, 3, 10, 17, 40, tzinfo=UTC),
            project_root="/work/acme-api",
            tool_version=" 0.8.0 ",
            outcome=ReportOutcome.FAILED,
            scan=ReportScan(),
            rules=[a_rule()],
            counts=ReportCount(
                by_status=[CountEntry(key="confirmed", count=1)], by_origin=[CountEntry(key="instruction", count=1)]
            ),
            unenforced=["AR-04"],
            not_read=[a_gap()],
            backups=[backup],
            installed=[".claude/rules/index.md"],
            doctor=ReportDoctor(passed=False, problems=1, failing=["rules: add the index"]),
            failure="  The file could not be written.  ",
        )
        assert report.tool_version == "0.8.0"
        assert report.failure == "The file could not be written."
        assert report.rules == [a_rule()]
        assert report.backups == [backup]
        assert report.not_read == [a_gap()]
        assert report.counts.found == 1

    def test_none_becomes_the_default(self) -> None:
        report = a_report(
            scan=None,
            rules=None,
            counts=None,
            unenforced=None,
            not_read=None,
            backups=None,
            installed=None,
            doctor=None,
            failure=None,
        )
        assert report == a_report()

    @pytest.mark.parametrize(
        ("field", "bad", "exception"),
        [
            ("run_id", "2026-12-03", SEAdoptionReportInvalidRunId),
            ("run_id", "2026-12-03T10:15:02Z", SEAdoptionReportInvalidRunId),
            ("run_id", 3, SEAdoptionReportInvalidRunId),
            ("run_id", None, SEAdoptionReportInvalidRunId),
            ("started_at", "yesterday", SEAdoptionReportInvalidStartedAt),
            ("started_at", "2026-12-03T10:15:02", SEAdoptionReportInvalidStartedAt),
            ("started_at", None, SEAdoptionReportInvalidStartedAt),
            ("finished_at", "2026-12-03T10:17:40", SEAdoptionReportInvalidFinishedAt),
            ("finished_at", None, SEAdoptionReportInvalidFinishedAt),
            ("project_root", "work/acme-api", SEAdoptionReportInvalidProjectRoot),
            ("project_root", "/work\\acme-api", SEAdoptionReportInvalidProjectRoot),
            ("project_root", "", SEAdoptionReportInvalidProjectRoot),
            ("project_root", 3, SEAdoptionReportInvalidProjectRoot),
            ("tool_version", "   ", SEAdoptionReportInvalidToolVersion),
            ("tool_version", 3, SEAdoptionReportInvalidToolVersion),
            ("outcome", "done", SEAdoptionReportInvalidOutcome),
            ("outcome", None, SEAdoptionReportInvalidOutcome),
            ("scan", "python", SEAdoptionReportInvalidScan),
            ("rules", "AR-04", SEAdoptionReportInvalidRules),
            ("counts", "confirmed", SEAdoptionReportInvalidCounts),
            ("unenforced", "AR-04", SEAdoptionReportInvalidUnenforced),
            ("unenforced", [3], SEAdoptionReportInvalidUnenforced),
            ("not_read", "branch protection", SEAdoptionReportInvalidNotRead),
            ("backups", "CLAUDE.md", SEAdoptionReportInvalidBackups),
            ("installed", "CLAUDE.md", SEAdoptionReportInvalidInstalled),
            ("installed", ["/etc/passwd"], SEAdoptionReportInvalidInstalled),
            ("installed", [".claude\\rules.md"], SEAdoptionReportInvalidInstalled),
            ("doctor", "passed", SEAdoptionReportInvalidDoctor),
            ("failure", "   ", SEAdoptionReportInvalidFailure),
            ("failure", 3, SEAdoptionReportInvalidFailure),
        ],
    )
    def test_rejects_bad_values(self, field: str, bad: JsonValue, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception) as caught:
            a_report(**{field: bad})
        assert isinstance(caught.value, SEInvalidAdoptionReportException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            a_report(inference="ran")

    def test_round_trip(self) -> None:
        rules: List[JsonValue] = [a_rule().model_dump(mode="json")]
        gaps: List[JsonValue] = [a_gap().model_dump(mode="json")]
        report = a_report(rules=rules, not_read=gaps, doctor={"passed": True})
        assert AdoptionReport.model_validate(report.model_dump(mode="json")) == report

    def test_the_json_dump_has_kebab_case_keys(self) -> None:
        assert set(a_report().model_dump(mode="json")) == {
            "run-id",
            "started-at",
            "finished-at",
            "project-root",
            "tool-version",
            "outcome",
            "scan",
            "rules",
            "counts",
            "unenforced",
            "not-read",
            "backups",
            "installed",
            "doctor",
            "failure",
            "clashes",
            "team-owned",
        }

    def test_the_clashes_and_the_team_owned_files_default_to_empty_lists(self) -> None:
        report = a_report()
        assert report.clashes == []
        assert report.team_owned == []

    def test_the_clashes_and_the_team_owned_files_accept_none_as_empty_lists(self) -> None:
        report = a_report(clashes=None, team_owned=None)
        assert report.clashes == []
        assert report.team_owned == []

    def test_each_clash_is_listed_with_its_choice_and_the_team_owned_files(self) -> None:
        team_owned: List[JsonValue] = ["CLAUDE.md"]
        report = a_report(clashes=[a_clash("override"), a_clash("replace")], team_owned=team_owned)
        assert [clash.choice for clash in report.clashes] == [ClashChoice.OVERRIDE, ClashChoice.REPLACE]
        assert report.team_owned == ["CLAUDE.md"]

    def test_the_clashes_and_the_team_owned_files_round_trip(self) -> None:
        clashes: List[JsonValue] = [a_clash().model_dump(mode="json")]
        team_owned: List[JsonValue] = ["CLAUDE.md", ".claude/a.md"]
        report = a_report(clashes=clashes, team_owned=team_owned)
        dumped = report.model_dump(mode="json")
        assert dumped["clashes"] == [a_clash().model_dump(mode="json")]
        assert dumped["team-owned"] == ["CLAUDE.md", ".claude/a.md"]
        assert AdoptionReport.model_validate(dumped) == report

    @pytest.mark.parametrize(
        ("field", "bad", "exception"),
        [
            ("clashes", "CLAUDE.md", SEAdoptionReportInvalidClashes),
            ("clashes", 3, SEAdoptionReportInvalidClashes),
            ("clashes", {"path": "CLAUDE.md"}, SEAdoptionReportInvalidClashes),
            ("team_owned", "CLAUDE.md", SEAdoptionReportInvalidTeamOwned),
            ("team_owned", 3, SEAdoptionReportInvalidTeamOwned),
            ("team_owned", [3], SEAdoptionReportInvalidTeamOwned),
            ("team_owned", [None], SEAdoptionReportInvalidTeamOwned),
            ("team_owned", [""], SEAdoptionReportInvalidTeamOwned),
            ("team_owned", ["   "], SEAdoptionReportInvalidTeamOwned),
            ("team_owned", [".claude\\rules.md"], SEAdoptionReportInvalidTeamOwned),
        ],
    )
    def test_bad_clashes_and_team_owned_files_are_refused(
        self, field: str, bad: JsonValue, exception: Type[SEInvalidModelException]
    ) -> None:
        with pytest.raises(exception) as caught:
            a_report(**{field: bad})
        assert isinstance(caught.value, SEInvalidAdoptionReportException)

    def test_a_timestamp_is_converted_to_utc(self) -> None:
        report = a_report(started_at="2026-12-03T12:15:02+02:00")
        assert report.started_at.utcoffset() == timedelta(0)
        assert report.started_at == datetime(2026, 12, 3, 12, 15, 2, tzinfo=timezone(timedelta(hours=2)))
        assert report.started_at.hour == 10

    @pytest.mark.parametrize(
        ("field", "exception"),
        [("started_at", SEAdoptionReportInvalidStartedAt), ("finished_at", SEAdoptionReportInvalidFinishedAt)],
    )
    def test_a_naive_datetime_is_refused(self, field: str, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            a_report(**{field: datetime(2026, 12, 3, 10, 16)})

    def test_a_run_that_finishes_before_it_starts_is_refused(self) -> None:
        with pytest.raises(SEAdoptionReportInvalidFinishedAt):
            a_report(finished_at="2026-12-03T10:15:01Z")

    def test_a_failed_run_without_a_failure_is_refused(self) -> None:
        with pytest.raises(SEAdoptionReportInvalidFailure):
            a_report(outcome="failed")

    @pytest.mark.parametrize("outcome", ["installed", "partial", "unchanged"])
    def test_a_failure_on_a_run_that_did_not_fail_is_refused(self, outcome: str) -> None:
        with pytest.raises(SEAdoptionReportInvalidFailure):
            a_report(outcome=outcome, failure="The file could not be written.")

    @pytest.mark.parametrize("field", ["statement", "original_statement"])
    def test_a_secret_in_a_rule_statement_is_refused(self, field: str) -> None:
        rule = a_rule().model_copy(update={field: f"Push with {SECRET}."})
        with pytest.raises(SEAdoptionReportHoldsSecret):
            a_report(rules=[rule])

    def test_a_secret_in_a_source_excerpt_is_refused(self) -> None:
        source = a_source().model_copy(update={"excerpt": f"token: {SECRET}"})
        rule = a_rule().model_copy(update={"sources": [source]})
        with pytest.raises(SEAdoptionReportHoldsSecret):
            a_report(rules=[rule])

    def test_a_secret_in_a_not_read_reason_is_refused(self) -> None:
        with pytest.raises(SEAdoptionReportHoldsSecret):
            a_report(not_read=[a_gap(f"Refused {SECRET}")])

    def test_a_secret_in_a_failing_doctor_check_is_refused(self) -> None:
        doctor = ReportDoctor(passed=False, problems=1).model_copy(update={"failing": [f"git: remove {SECRET}"]})
        with pytest.raises(SEAdoptionReportHoldsSecret):
            a_report(doctor=doctor)

    def test_a_secret_in_the_failure_is_refused(self) -> None:
        with pytest.raises(SEAdoptionReportHoldsSecret):
            a_report(outcome="failed", failure=f"Refused {SECRET}")

    @pytest.mark.parametrize(
        ("statuses", "empty"),
        [
            ([], True),
            ([ExtractedRuleStatus.EXTRACTED, ExtractedRuleStatus.PROPOSED, ExtractedRuleStatus.REJECTED], True),
            ([ExtractedRuleStatus.CONFIRMED], False),
            ([ExtractedRuleStatus.EDITED], False),
            ([ExtractedRuleStatus.REJECTED, ExtractedRuleStatus.EDITED], False),
        ],
    )
    def test_a_report_with_no_confirmed_or_edited_rule_is_empty(
        self, statuses: List[ExtractedRuleStatus], empty: bool
    ) -> None:
        rules = [a_rule(status.value, number) for number, status in enumerate(statuses, start=1)]
        assert a_report(rules=rules).is_empty is empty
