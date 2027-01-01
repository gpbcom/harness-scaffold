from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.ticket.verdict.check.check import VerdictCheck
from hscaffold.model.module.ticket.verdict.record.exception import (
    SEInvalidVerdictRecordException,
    SEVerdictRecordInvalidBaseCommit,
    SEVerdictRecordInvalidChecks,
    SEVerdictRecordInvalidCode,
    SEVerdictRecordInvalidFiles,
    SEVerdictRecordInvalidPassed,
    SEVerdictRecordInvalidReuse,
    SEVerdictRecordInvalidRun,
    SEVerdictRecordInvalidSuite,
    SEVerdictRecordInvalidTicket,
    SEVerdictRecordPassedMismatch,
)
from hscaffold.model.module.ticket.verdict.record.record import VerdictRecord
from hscaffold.model.module.ticket.verdict.reuse.reuse import VerdictReuse


def check_data(name: str = "lint", status: str = "passed") -> Dict[str, JsonValue]:
    return {"name": name, "status": status}


def valid_data() -> Dict[str, JsonValue]:
    return {"ticket": "T5.24", "passed": True, "checks": [check_data()]}


CODE = "0123456789abcdef" * 4
SHA1_COMMIT = "0123456789" * 4
SHA256_COMMIT = "fedcba9876543210" * 4
SUITE = "fedcba9876543210" * 4
RUN = "20270101T120000123456Z"
REUSED_RUN = "20261231T235959000001Z"


class TestVerdictRecord:
    def test_defaults(self) -> None:
        record = VerdictRecord.model_validate(valid_data())

        assert record.passed is True
        assert VerdictRecord.TICKET_PATTERN == r"^T\d+\.\d{2}$"
        for field in ("ticket", "passed", "checks"):
            assert VerdictRecord.model_fields[field].is_required()
        assert record.code is None
        assert record.files == []
        assert record.base_commit is None
        assert record.suite is None
        assert record.run is None
        assert record.reuse is None
        assert VerdictRecord.CODE_PATTERN == r"^[0-9a-f]{64}$"
        assert VerdictRecord.COMMIT_PATTERN == r"^[0-9a-f]{40}([0-9a-f]{24})?$"

    def test_full_valid_construction(self) -> None:
        check = VerdictCheck.model_validate(check_data("tests", "skipped"))

        record = VerdictRecord.model_validate(
            {
                "ticket": " T5.24 ",
                "passed": True,
                "checks": [check, check_data("lint")],
                "code": f" {CODE} ",
                "files": [" src/b.py ", "docs/", "a..b/c.py"],
                "base-commit": f" {SHA1_COMMIT} ",
                "suite": f" {SUITE} ",
                "run": f" {RUN} ",
                "reuse": {"run": f" {REUSED_RUN} ", "merge-commit": f" {SHA256_COMMIT} "},
            }
        )

        assert record.ticket == "T5.24"
        assert record.checks[0] == check
        assert isinstance(record.checks[1], VerdictCheck)
        assert record.code == CODE
        assert record.files == ["src/b.py", "docs/", "a..b/c.py"]
        assert record.base_commit == SHA1_COMMIT
        assert record.suite == SUITE
        assert record.run == RUN
        assert record.reuse == VerdictReuse(run=REUSED_RUN, merge_commit=SHA256_COMMIT)

    def test_none_becomes_the_default(self) -> None:
        data = valid_data()
        data["checks"] = None

        with pytest.raises(SEVerdictRecordInvalidChecks):
            VerdictRecord.model_validate(data)

        record = VerdictRecord.model_validate(
            {
                **valid_data(),
                "code": None,
                "files": None,
                "base-commit": None,
                "suite": None,
                "run": None,
                "reuse": None,
            }
        )

        assert record.code is None
        assert record.files == []
        assert record.base_commit is None
        assert record.suite is None
        assert record.run is None
        assert record.reuse is None

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("ticket", "", SEVerdictRecordInvalidTicket),
            ("ticket", None, SEVerdictRecordInvalidTicket),
            ("ticket", 5, SEVerdictRecordInvalidTicket),
            ("ticket", "T5", SEVerdictRecordInvalidTicket),
            ("ticket", "T5.5", SEVerdictRecordInvalidTicket),
            ("ticket", "t5.24", SEVerdictRecordInvalidTicket),
            ("ticket", "T5.244", SEVerdictRecordInvalidTicket),
            ("passed", None, SEVerdictRecordInvalidPassed),
            ("passed", "true", SEVerdictRecordInvalidPassed),
            ("passed", 1, SEVerdictRecordInvalidPassed),
            ("checks", [], SEVerdictRecordInvalidChecks),
            ("checks", None, SEVerdictRecordInvalidChecks),
            ("checks", "lint", SEVerdictRecordInvalidChecks),
            ("checks", [5], SEVerdictRecordInvalidChecks),
            ("checks", [{"name": "lint"}], SEVerdictRecordInvalidChecks),
            ("code", "", SEVerdictRecordInvalidCode),
            ("code", CODE[:-1], SEVerdictRecordInvalidCode),
            ("code", f"{CODE}0", SEVerdictRecordInvalidCode),
            ("code", CODE.upper(), SEVerdictRecordInvalidCode),
            ("code", "g" * 64, SEVerdictRecordInvalidCode),
            ("code", 5, SEVerdictRecordInvalidCode),
            ("files", "src/a.py", SEVerdictRecordInvalidFiles),
            ("files", 5, SEVerdictRecordInvalidFiles),
            ("files", [5], SEVerdictRecordInvalidFiles),
            ("files", [None], SEVerdictRecordInvalidFiles),
            ("files", [""], SEVerdictRecordInvalidFiles),
            ("files", ["   "], SEVerdictRecordInvalidFiles),
            ("files", ["src\\a.py"], SEVerdictRecordInvalidFiles),
            ("files", ["/src/a.py"], SEVerdictRecordInvalidFiles),
            ("files", [" /src/a.py"], SEVerdictRecordInvalidFiles),
            ("files", [".."], SEVerdictRecordInvalidFiles),
            ("files", ["../a.py"], SEVerdictRecordInvalidFiles),
            ("files", ["src/../a.py"], SEVerdictRecordInvalidFiles),
            ("files", ["src/a.py", "src/.."], SEVerdictRecordInvalidFiles),
            ("base_commit", "", SEVerdictRecordInvalidBaseCommit),
            ("base_commit", SHA1_COMMIT[:-1], SEVerdictRecordInvalidBaseCommit),
            ("base_commit", f"{SHA1_COMMIT}0", SEVerdictRecordInvalidBaseCommit),
            ("base_commit", SHA256_COMMIT[:-1], SEVerdictRecordInvalidBaseCommit),
            ("base_commit", f"{SHA256_COMMIT}0", SEVerdictRecordInvalidBaseCommit),
            ("base_commit", SHA256_COMMIT.upper(), SEVerdictRecordInvalidBaseCommit),
            ("base_commit", "g" * 40, SEVerdictRecordInvalidBaseCommit),
            ("base_commit", 5, SEVerdictRecordInvalidBaseCommit),
            ("suite", "", SEVerdictRecordInvalidSuite),
            ("suite", SUITE[:-1], SEVerdictRecordInvalidSuite),
            ("suite", f"{SUITE}0", SEVerdictRecordInvalidSuite),
            ("suite", SUITE.upper(), SEVerdictRecordInvalidSuite),
            ("suite", "g" * 64, SEVerdictRecordInvalidSuite),
            ("suite", 5, SEVerdictRecordInvalidSuite),
            ("suite", True, SEVerdictRecordInvalidSuite),
            ("run", "", SEVerdictRecordInvalidRun),
            ("run", "20270101T120000Z", SEVerdictRecordInvalidRun),
            ("run", "20270101T120000123456", SEVerdictRecordInvalidRun),
            ("run", "2027-01-01T12:00:00Z", SEVerdictRecordInvalidRun),
            ("run", 5, SEVerdictRecordInvalidRun),
            ("run", True, SEVerdictRecordInvalidRun),
            ("reuse", "", SEVerdictRecordInvalidReuse),
            ("reuse", RUN, SEVerdictRecordInvalidReuse),
            ("reuse", 5, SEVerdictRecordInvalidReuse),
            ("reuse", True, SEVerdictRecordInvalidReuse),
            ("reuse", [], SEVerdictRecordInvalidReuse),
            ("reuse", {}, SEVerdictRecordInvalidReuse),
            ("reuse", {"run": RUN}, SEVerdictRecordInvalidReuse),
            ("reuse", {"merge-commit": SHA1_COMMIT}, SEVerdictRecordInvalidReuse),
            ("reuse", {"run": "yesterday", "merge-commit": SHA1_COMMIT}, SEVerdictRecordInvalidReuse),
            ("reuse", {"run": RUN, "merge-commit": "abc"}, SEVerdictRecordInvalidReuse),
            ("reuse", {"run": RUN, "merge-commit": SHA1_COMMIT, "colour": "red"}, SEVerdictRecordInvalidReuse),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        data = valid_data()
        data[field] = value

        with pytest.raises(exception):
            VerdictRecord.model_validate(data)

    def test_rejects_unknown_keys(self) -> None:
        data = valid_data()
        data["colour"] = "red"

        with pytest.raises(ValidationError):
            VerdictRecord.model_validate(data)

    def test_round_trip(self) -> None:
        record = VerdictRecord.model_validate(
            {
                "ticket": "T5.24",
                "passed": False,
                "checks": [
                    {"name": "lint", "status": "passed", "exit-code": 0},
                    {"name": "tests", "status": "timed-out", "output": "out/tests.txt"},
                ],
                "code": CODE,
                "files": ["src/b.py", "docs/", "src/a.py"],
                "base-commit": SHA256_COMMIT,
                "suite": SUITE,
                "run": RUN,
                "reuse": {"run": REUSED_RUN, "merge-commit": SHA1_COMMIT},
            }
        )

        dumped = record.model_dump(by_alias=True, mode="json")

        assert dumped["checks"][1]["status"] == "timed-out"
        assert dumped["code"] == CODE
        assert dumped["files"] == ["src/b.py", "docs/", "src/a.py"]
        assert dumped["base-commit"] == SHA256_COMMIT
        assert "base_commit" not in dumped
        assert dumped["suite"] == SUITE
        assert dumped["run"] == RUN
        assert dumped["reuse"] == {"run": REUSED_RUN, "merge-commit": SHA1_COMMIT}
        assert VerdictRecord.model_validate(dumped) == record
        assert VerdictRecord.model_validate_json(record.model_dump_json()) == record

    @pytest.mark.parametrize("status", ["failed", "timed-out"])
    def test_a_passed_record_holding_a_failing_check_is_refused(self, status: str) -> None:
        with pytest.raises(SEVerdictRecordPassedMismatch):
            VerdictRecord.model_validate(
                {"ticket": "T5.24", "passed": True, "checks": [check_data(), check_data("tests", status)]}
            )

    def test_a_record_that_did_not_pass_may_hold_only_passing_checks(self) -> None:
        record = VerdictRecord.model_validate({"ticket": "T5.24", "passed": False, "checks": [check_data()]})

        assert record.failing == []

    def test_a_passed_record_may_hold_skipped_checks(self) -> None:
        record = VerdictRecord.model_validate(
            {"ticket": "T5.24", "passed": True, "checks": [check_data("ui", "skipped")]}
        )

        assert record.failing == []

    def test_failing_keeps_the_order_of_the_checks(self) -> None:
        record = VerdictRecord.model_validate(
            {
                "ticket": "T5.24",
                "passed": False,
                "checks": [
                    check_data("zeta", "failed"),
                    check_data("lint"),
                    check_data("skip", "skipped"),
                    check_data("alpha", "timed-out"),
                ],
            }
        )

        assert [check.name for check in record.failing] == ["zeta", "alpha"]

    @pytest.mark.parametrize(
        "exception",
        [
            SEVerdictRecordInvalidBaseCommit,
            SEVerdictRecordInvalidChecks,
            SEVerdictRecordInvalidCode,
            SEVerdictRecordInvalidFiles,
            SEVerdictRecordInvalidPassed,
            SEVerdictRecordInvalidReuse,
            SEVerdictRecordInvalidRun,
            SEVerdictRecordInvalidSuite,
            SEVerdictRecordInvalidTicket,
            SEVerdictRecordPassedMismatch,
        ],
    )
    def test_every_exception_is_an_invalid_model_exception(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidVerdictRecordException)
        assert issubclass(SEInvalidVerdictRecordException, SEInvalidModelException)

    def test_a_verdict_reuse_is_kept_as_it_is(self) -> None:
        reuse = VerdictReuse.model_validate({"run": REUSED_RUN, "merge-commit": SHA1_COMMIT})

        record = VerdictRecord.model_validate({**valid_data(), "reuse": reuse})

        assert record.reuse == reuse

    def test_the_model_is_frozen(self) -> None:
        record = VerdictRecord.model_validate(valid_data())

        with pytest.raises(ValidationError):
            record.passed = False
