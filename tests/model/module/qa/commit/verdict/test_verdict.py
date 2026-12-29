from __future__ import annotations

# Standard library imports
from typing import Dict, List, Optional, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.qa.commit.enums import CommitVerdictReason
from hscaffold.model.module.qa.commit.verdict.exception import (
    SECommitVerdictInvalidBuild,
    SECommitVerdictInvalidCommit,
    SECommitVerdictInvalidNewFingerprints,
    SECommitVerdictInvalidPassed,
    SECommitVerdictInvalidReason,
    SECommitVerdictInvalidReleaseStatus,
    SECommitVerdictInvalidRunId,
    SECommitVerdictMismatch,
    SEInvalidCommitVerdictException,
)
from hscaffold.model.module.qa.commit.verdict.verdict import CommitVerdict
from hscaffold.model.module.qa.enums import ReleaseStatus
from hscaffold.model.module.qa.model import QaModel

COMMIT = "8dccdc2c9"
RUN_ID = "1.4-7c21e0a94b1f-a1"
BUILD = "build-42"
FIRST = "bug-0123456789abcdef"
SECOND = "ux-fedcba9876543210"

VALID: Dict[str, Dict[str, JsonValue]] = {
    "pass": {"passed": True, "release-status": "pass"},
    "known-findings": {"passed": True, "release-status": "pass-with-findings"},
    "new-finding": {"passed": False, "release-status": "pass-with-findings", "new-fingerprints": [FIRST]},
    "degraded": {"passed": False, "release-status": "pass-with-findings"},
    "blocked": {"passed": False, "release-status": "blocked"},
    "aborted": {"passed": False, "release-status": "aborted"},
    "not-set-up": {"passed": False},
}


def a_verdict(reason: str = "pass", changes: Optional[Dict[str, JsonValue]] = None) -> CommitVerdict:
    data: Dict[str, JsonValue] = {"commit": COMMIT, "reason": reason}
    if reason != "not-set-up":
        data.update({"run-id": RUN_ID, "build": BUILD})
    data.update(VALID[reason])
    data.update(changes or {})
    return CommitVerdict.model_validate(data)


class TestCommitVerdict:
    def test_defaults(self) -> None:
        verdict = CommitVerdict(commit=COMMIT, passed=False, reason=CommitVerdictReason.NOT_SET_UP)
        assert (verdict.release_status, verdict.run_id, verdict.build, verdict.new_fingerprints) == (
            None,
            None,
            None,
            [],
        )

    def test_full_valid_construction(self) -> None:
        verdict = CommitVerdict(
            commit=COMMIT,
            passed=False,
            reason=CommitVerdictReason.NEW_FINDING,
            release_status=ReleaseStatus.PASS_WITH_FINDINGS,
            run_id=RUN_ID,
            build=BUILD,
            new_fingerprints=[FIRST],
        )
        assert (verdict.commit, verdict.passed, verdict.reason) == (COMMIT, False, CommitVerdictReason.NEW_FINDING)
        assert verdict.release_status is ReleaseStatus.PASS_WITH_FINDINGS
        assert (verdict.run_id, verdict.build, verdict.new_fingerprints) == (RUN_ID, BUILD, [FIRST])

    def test_none_becomes_the_default(self) -> None:
        verdict = a_verdict(
            "not-set-up", {"release-status": None, "run-id": None, "build": None, "new-fingerprints": None}
        )
        assert (verdict.release_status, verdict.run_id, verdict.build, verdict.new_fingerprints) == (
            None,
            None,
            None,
            [],
        )

    @pytest.mark.parametrize("reason", list(VALID))
    def test_each_reason_has_a_consistent_verdict(self, reason: str) -> None:
        assert a_verdict(reason).reason is CommitVerdictReason(reason)

    def test_an_aborted_verdict_may_have_read_no_release_status(self) -> None:
        assert a_verdict("aborted", {"release-status": None}).release_status is None

    @pytest.mark.parametrize("commit", ["8dccdc2", "0123456789abcdef0123456789abcdef01234567"])
    def test_a_commit_of_seven_to_forty_hexadecimal_characters_is_accepted(self, commit: str) -> None:
        assert a_verdict(changes={"commit": commit}).commit == commit

    def test_the_new_fingerprints_are_sorted(self) -> None:
        verdict = a_verdict("new-finding", {"new-fingerprints": [SECOND, FIRST]})
        assert verdict.new_fingerprints == [FIRST, SECOND]

    def test_a_duplicate_new_fingerprint_is_refused(self) -> None:
        with pytest.raises(SECommitVerdictInvalidNewFingerprints):
            a_verdict("new-finding", {"new-fingerprints": [FIRST, FIRST]})

    @pytest.mark.parametrize(
        ("field", "bad", "exception"),
        [
            ("commit", None, SECommitVerdictInvalidCommit),
            ("commit", "", SECommitVerdictInvalidCommit),
            ("commit", 12345678, SECommitVerdictInvalidCommit),
            ("commit", "8dccdc", SECommitVerdictInvalidCommit),
            ("commit", "a" * 41, SECommitVerdictInvalidCommit),
            ("commit", "8DCCDC2C9", SECommitVerdictInvalidCommit),
            ("commit", "zzzzzzzzz", SECommitVerdictInvalidCommit),
            ("passed", None, SECommitVerdictInvalidPassed),
            ("passed", 1, SECommitVerdictInvalidPassed),
            ("passed", 0, SECommitVerdictInvalidPassed),
            ("passed", "true", SECommitVerdictInvalidPassed),
            ("reason", None, SECommitVerdictInvalidReason),
            ("reason", "", SECommitVerdictInvalidReason),
            ("reason", "PASS", SECommitVerdictInvalidReason),
            ("reason", "new_finding", SECommitVerdictInvalidReason),
            ("release-status", "", SECommitVerdictInvalidReleaseStatus),
            ("release-status", "passed", SECommitVerdictInvalidReleaseStatus),
            ("release-status", 1, SECommitVerdictInvalidReleaseStatus),
            ("run-id", "", SECommitVerdictInvalidRunId),
            ("run-id", 1, SECommitVerdictInvalidRunId),
            ("run-id", "1.4-7c21e0a94b1f", SECommitVerdictInvalidRunId),
            ("run-id", "1.4-7c21e0a94b1f-a0", SECommitVerdictInvalidRunId),
            ("build", "", SECommitVerdictInvalidBuild),
            ("build", 42, SECommitVerdictInvalidBuild),
            ("build", "build 42", SECommitVerdictInvalidBuild),
            ("new-fingerprints", FIRST, SECommitVerdictInvalidNewFingerprints),
            ("new-fingerprints", [3], SECommitVerdictInvalidNewFingerprints),
            ("new-fingerprints", ["bug-0123"], SECommitVerdictInvalidNewFingerprints),
            ("new-fingerprints", ["fix-0123456789abcdef"], SECommitVerdictInvalidNewFingerprints),
            ("new-fingerprints", ["bug-0123456789ABCDEF"], SECommitVerdictInvalidNewFingerprints),
        ],
    )
    def test_rejects_bad_values(self, field: str, bad: JsonValue, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            a_verdict(changes={field: bad})

    @pytest.mark.parametrize("field", ["commit", "passed", "reason"])
    def test_a_missing_required_key_is_refused(self, field: str) -> None:
        data: Dict[str, JsonValue] = {"commit": COMMIT, "passed": False, "reason": "not-set-up"}
        del data[field]
        with pytest.raises(ValidationError) as caught:
            CommitVerdict.model_validate(data)
        assert caught.value.errors()[0]["loc"] == (field,)

    @pytest.mark.parametrize("reason", list(VALID))
    def test_a_passed_that_disagrees_with_the_reason_is_refused(self, reason: str) -> None:
        with pytest.raises(SECommitVerdictMismatch):
            a_verdict(reason, {"passed": not VALID[reason]["passed"]})

    @pytest.mark.parametrize(
        ("field", "value"),
        [("release-status", "aborted"), ("run-id", RUN_ID), ("build", BUILD)],
    )
    def test_a_fleet_not_set_up_with_a_trace_of_a_run_is_refused(self, field: str, value: str) -> None:
        with pytest.raises(SECommitVerdictMismatch):
            a_verdict("not-set-up", {field: value})

    @pytest.mark.parametrize("fingerprints", [[], None])
    def test_a_new_finding_without_a_new_fingerprint_is_refused(self, fingerprints: Optional[List[JsonValue]]) -> None:
        with pytest.raises(SECommitVerdictMismatch):
            a_verdict("new-finding", {"new-fingerprints": fingerprints})

    @pytest.mark.parametrize("reason", [reason for reason in VALID if reason != "new-finding"])
    def test_new_fingerprints_with_another_reason_are_refused(self, reason: str) -> None:
        with pytest.raises(SECommitVerdictMismatch):
            a_verdict(reason, {"new-fingerprints": [FIRST]})

    @pytest.mark.parametrize(
        ("reason", "status"),
        [
            ("pass", None),
            ("pass", "pass-with-findings"),
            ("pass", "blocked"),
            ("pass", "aborted"),
            ("known-findings", None),
            ("known-findings", "pass"),
            ("known-findings", "blocked"),
            ("known-findings", "aborted"),
            ("new-finding", None),
            ("new-finding", "pass"),
            ("new-finding", "blocked"),
            ("new-finding", "aborted"),
            ("degraded", None),
            ("degraded", "pass"),
            ("degraded", "blocked"),
            ("degraded", "aborted"),
            ("blocked", None),
            ("blocked", "pass"),
            ("blocked", "pass-with-findings"),
            ("blocked", "aborted"),
            ("aborted", "pass"),
            ("aborted", "pass-with-findings"),
            ("aborted", "blocked"),
        ],
    )
    def test_a_release_status_that_disagrees_with_the_reason_is_refused(
        self, reason: str, status: Optional[str]
    ) -> None:
        with pytest.raises(SECommitVerdictMismatch):
            a_verdict(reason, {"release-status": status})

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            a_verdict(changes={"colour": "red"})

    def test_the_model_is_frozen(self) -> None:
        with pytest.raises(ValidationError):
            a_verdict().passed = False

    def test_a_commit_verdict_is_a_qa_model(self) -> None:
        assert issubclass(CommitVerdict, QaModel)

    @pytest.mark.parametrize(
        "exception",
        [
            SECommitVerdictInvalidBuild,
            SECommitVerdictInvalidCommit,
            SECommitVerdictInvalidNewFingerprints,
            SECommitVerdictInvalidPassed,
            SECommitVerdictInvalidReason,
            SECommitVerdictInvalidReleaseStatus,
            SECommitVerdictInvalidRunId,
            SECommitVerdictMismatch,
        ],
    )
    def test_each_exception_derives_from_the_model_base(self, exception: Type[SEInvalidModelException]) -> None:
        assert issubclass(exception, SEInvalidCommitVerdictException)
        assert issubclass(SEInvalidCommitVerdictException, SEInvalidModelException)

    @pytest.mark.parametrize("reason", list(VALID))
    def test_round_trip(self, reason: str) -> None:
        verdict = a_verdict(reason)
        dumped = verdict.model_dump(by_alias=True)
        assert "new-fingerprints" in dumped
        assert CommitVerdict.model_validate(dumped) == verdict
        assert CommitVerdict.model_validate_json(verdict.model_dump_json(by_alias=True)) == verdict
