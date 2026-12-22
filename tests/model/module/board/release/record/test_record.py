from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.board.release.change.change import ReleaseChange
from hscaffold.model.module.board.release.enums import ChangeKind, ReleaseOutcome, ReleaseState
from hscaffold.model.module.board.release.record.exception import (
    SEInvalidReleaseRecordException,
    SEReleaseRecordInvalidBranch,
    SEReleaseRecordInvalidCommit,
    SEReleaseRecordInvalidPath,
    SEReleaseRecordInvalidSuites,
    SEReleaseRecordInvalidTag,
    SEReleaseRecordInvalidVerdict,
    SEReleaseRecordInvalidVersion,
)
from hscaffold.model.module.board.release.record.record import ReleaseRecord
from hscaffold.model.module.board.release.suite.suite import SuiteResult


def a_suite(failed: int = 0) -> SuiteResult:
    return SuiteResult(name="unit", passed=10, failed=failed, skipped=1, time_s=2.0)


def a_data() -> Dict[str, JsonValue]:
    return {
        "version": "1.2.3",
        "tag": "v1.2.3",
        "branch": "release/1.2.3",
        "from_commit": "abc1234",
        "suites": [a_suite().model_dump()],
        "verdict": "passed",
        "notes_path": "docs/releases/1.2.3/notes.md",
        "report_path": "docs/releases/1.2.3/report.md",
        "raw_reports_dir": "docs/releases/1.2.3/raw",
    }


class TestReleaseRecord:
    def test_defaults(self) -> None:
        record = ReleaseRecord.model_validate(a_data())

        assert record.version == "1.2.3"
        assert record.tag == "v1.2.3"
        assert record.branch == "release/1.2.3"
        assert record.from_commit == "abc1234"
        assert record.last_tag is None
        assert record.started_by is None
        assert record.suites == [a_suite()]
        assert record.verdict == ReleaseOutcome.PASSED
        assert record.changes == []
        assert record.pull_requests == []
        assert record.state == ReleaseState.REQUESTED

    def test_full_valid_construction(self) -> None:
        change = ReleaseChange(number=9, title="Add it", branch="feature/it", kind=ChangeKind.FEATURE)
        record = ReleaseRecord(
            version="2.0.0",
            tag="v2.0.0",
            branch="release/2.0.0",
            from_commit="def5678",
            last_tag="v1.9.0",
            started_by="alice",
            suites=[a_suite(), a_suite()],
            verdict=ReleaseOutcome.PASSED,
            changes=[change],
            notes_path="docs/releases/2.0.0/notes.md",
            report_path="docs/releases/2.0.0/report.md",
            raw_reports_dir="docs/releases/2.0.0/raw",
            pull_requests=[9, 10],
            state=ReleaseState.TESTING,
        )

        assert record.last_tag == "v1.9.0"
        assert record.started_by == "alice"
        assert len(record.suites) == 2
        assert record.changes == [change]
        assert record.pull_requests == [9, 10]
        assert record.state == ReleaseState.TESTING

    def test_the_fields_are_read_from_their_aliases(self) -> None:
        record = ReleaseRecord.model_validate(
            {
                "version": "1.2.3",
                "tag": "v1.2.3",
                "branch": "release/1.2.3",
                "from-commit": "abc1234",
                "last-tag": "v1.2.2",
                "started-by": "alice",
                "suites": [{"name": "unit", "passed": 3, "time-s": 1.0}],
                "verdict": "passed",
                "notes-path": "notes.md",
                "report-path": "report.md",
                "raw-reports-dir": "raw",
                "pull-requests": [4],
            }
        )

        assert record.from_commit == "abc1234"
        assert record.last_tag == "v1.2.2"
        assert record.started_by == "alice"
        assert record.suites[0].time_s == 1.0
        assert record.notes_path == "notes.md"
        assert record.report_path == "report.md"
        assert record.raw_reports_dir == "raw"
        assert record.pull_requests == [4]

    def test_none_becomes_the_default(self) -> None:
        record = ReleaseRecord.model_validate(
            {**a_data(), "last_tag": None, "started_by": None, "changes": None, "pull_requests": None, "state": None}
        )

        assert record.last_tag is None
        assert record.started_by is None
        assert record.changes == []
        assert record.pull_requests == []
        assert record.state == ReleaseState.REQUESTED

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("version", "", SEReleaseRecordInvalidVersion),
            ("version", "1.2", SEReleaseRecordInvalidVersion),
            ("version", "1.2.3.4", SEReleaseRecordInvalidVersion),
            ("version", "v1.2.3", SEReleaseRecordInvalidVersion),
            ("version", "1.2.x", SEReleaseRecordInvalidVersion),
            ("version", 123, SEReleaseRecordInvalidVersion),
            ("version", True, SEReleaseRecordInvalidVersion),
            ("version", None, SEReleaseRecordInvalidVersion),
            ("tag", "1.2.3", SEReleaseRecordInvalidTag),
            ("tag", "v1.2.4", SEReleaseRecordInvalidTag),
            ("tag", "release/1.2.3", SEReleaseRecordInvalidTag),
            ("tag", "", SEReleaseRecordInvalidTag),
            ("tag", 5, SEReleaseRecordInvalidTag),
            ("branch", "1.2.3", SEReleaseRecordInvalidBranch),
            ("branch", "release/1.2.4", SEReleaseRecordInvalidBranch),
            ("branch", "feature/1.2.3", SEReleaseRecordInvalidBranch),
            ("branch", "", SEReleaseRecordInvalidBranch),
            ("branch", 5, SEReleaseRecordInvalidBranch),
            ("from_commit", "", SEReleaseRecordInvalidCommit),
            ("from_commit", "   ", SEReleaseRecordInvalidCommit),
            ("from_commit", 5, SEReleaseRecordInvalidCommit),
            ("from_commit", None, SEReleaseRecordInvalidCommit),
            ("notes_path", "", SEReleaseRecordInvalidPath),
            ("notes_path", "/abs/notes.md", SEReleaseRecordInvalidPath),
            ("notes_path", 5, SEReleaseRecordInvalidPath),
            ("report_path", "", SEReleaseRecordInvalidPath),
            ("report_path", "/abs/report.md", SEReleaseRecordInvalidPath),
            ("report_path", 5, SEReleaseRecordInvalidPath),
            ("raw_reports_dir", "", SEReleaseRecordInvalidPath),
            ("raw_reports_dir", "/abs/raw", SEReleaseRecordInvalidPath),
            ("raw_reports_dir", 5, SEReleaseRecordInvalidPath),
            ("suites", [], SEReleaseRecordInvalidSuites),
            ("suites", "x", SEReleaseRecordInvalidSuites),
            ("suites", None, SEReleaseRecordInvalidSuites),
            ("suites", [5], SEReleaseRecordInvalidSuites),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        data = a_data()
        data[field] = value

        with pytest.raises(exception):
            ReleaseRecord.model_validate(data)

    def test_a_passed_verdict_with_a_failing_suite_is_refused(self) -> None:
        data = a_data()
        data["suites"] = [a_suite().model_dump(), a_suite(failed=1).model_dump()]

        with pytest.raises(SEReleaseRecordInvalidVerdict):
            ReleaseRecord.model_validate(data)

    def test_a_failed_verdict_is_accepted_with_a_failing_suite(self) -> None:
        data = a_data()
        data["suites"] = [a_suite(failed=2).model_dump()]
        data["verdict"] = "failed"

        assert ReleaseRecord.model_validate(data).verdict == ReleaseOutcome.FAILED

    def test_a_missing_suites_field_is_refused(self) -> None:
        data = a_data()
        del data["suites"]

        with pytest.raises(SEReleaseRecordInvalidSuites):
            ReleaseRecord.model_validate(data)

    @pytest.mark.parametrize(
        "exception",
        [
            SEReleaseRecordInvalidBranch,
            SEReleaseRecordInvalidCommit,
            SEReleaseRecordInvalidPath,
            SEReleaseRecordInvalidSuites,
            SEReleaseRecordInvalidTag,
            SEReleaseRecordInvalidVerdict,
            SEReleaseRecordInvalidVersion,
        ],
    )
    def test_every_field_exception_is_an_invalid_model_exception(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidReleaseRecordException)
        assert issubclass(SEInvalidReleaseRecordException, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            ReleaseRecord.model_validate({**a_data(), "colour": "red"})

    def test_the_model_is_frozen(self) -> None:
        record = ReleaseRecord.model_validate(a_data())

        with pytest.raises(ValidationError):
            record.state = ReleaseState.MERGED

    def test_round_trip(self) -> None:
        record = ReleaseRecord(
            version="1.2.3",
            tag="v1.2.3",
            branch="release/1.2.3",
            from_commit="abc1234",
            last_tag="v1.2.2",
            started_by="alice",
            suites=[a_suite(), a_suite()],
            verdict=ReleaseOutcome.PASSED,
            changes=[ReleaseChange(number=3, title="Fix", kind=ChangeKind.BUGFIX)],
            notes_path="notes.md",
            report_path="report.md",
            raw_reports_dir="raw",
            pull_requests=[3],
            state=ReleaseState.TAGGED,
        )

        dumped = record.model_dump(by_alias=True)

        assert dumped["from-commit"] == "abc1234"
        assert ReleaseRecord.model_validate(dumped) == record
        assert ReleaseRecord.model_validate_json(record.model_dump_json(by_alias=True)) == record
