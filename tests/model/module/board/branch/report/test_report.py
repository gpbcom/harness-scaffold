from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.board.branch.enums import BranchAction, BranchLocation, BranchReason, BranchVerdictKind
from hscaffold.model.module.board.branch.report.exception import (
    SEBranchReportInvalidBase,
    SEBranchReportInvalidBaseReference,
    SEBranchReportInvalidNotes,
    SEBranchReportInvalidRemote,
    SEBranchReportInvalidVerdicts,
    SEInvalidBranchReportException,
)
from hscaffold.model.module.board.branch.report.report import BranchReport
from hscaffold.model.module.board.branch.verdict.verdict import BranchVerdict


def a_verdict(
    branch: str = "feature/a",
    verdict: BranchVerdictKind = BranchVerdictKind.LIVE,
    action: BranchAction = BranchAction.REBASE,
) -> BranchVerdict:
    return BranchVerdict(
        branch=branch,
        location=BranchLocation.LOCAL,
        verdict=verdict,
        reason=BranchReason.OWN_COMMITS,
        base="develop",
        action=action,
    )


def a_doomed(branch: str = "feature/gone") -> BranchVerdict:
    return a_verdict(branch, BranchVerdictKind.MERGED, BranchAction.DELETE)


def a_kept(branch: str = "develop") -> BranchVerdict:
    return a_verdict(branch, BranchVerdictKind.KEEP, BranchAction.NONE)


def a_data() -> Dict[str, JsonValue]:
    return {"base": "develop", "base_reference": "refs/remotes/origin/develop"}


class TestBranchReport:
    def test_defaults(self) -> None:
        report = BranchReport(base="develop", base_reference="refs/remotes/origin/develop")

        assert report.base == "develop"
        assert report.base_reference == "refs/remotes/origin/develop"
        assert report.remote is None
        assert report.notes == []
        assert report.verdicts == []

    def test_full_valid_construction(self) -> None:
        report = BranchReport(
            base="  develop  ",
            base_reference="  refs/remotes/origin/develop  ",
            remote=" origin ",
            notes=["No remote branch was read."],
            verdicts=[a_kept(), a_doomed(), a_verdict()],
        )

        assert report.base == "develop"
        assert report.base_reference == "refs/remotes/origin/develop"
        assert report.remote == "origin"
        assert report.notes == ["No remote branch was read."]
        assert [verdict.branch for verdict in report.verdicts] == ["develop", "feature/gone", "feature/a"]

    def test_none_becomes_the_default(self) -> None:
        report = BranchReport.model_validate({**a_data(), "remote": None, "notes": None, "verdicts": None})

        assert report.remote is None
        assert report.notes == []
        assert report.verdicts == []

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("base", None, SEBranchReportInvalidBase),
            ("base", "", SEBranchReportInvalidBase),
            ("base", "   ", SEBranchReportInvalidBase),
            ("base", 5, SEBranchReportInvalidBase),
            ("base", True, SEBranchReportInvalidBase),
            ("base_reference", None, SEBranchReportInvalidBaseReference),
            ("base_reference", "", SEBranchReportInvalidBaseReference),
            ("base_reference", "   ", SEBranchReportInvalidBaseReference),
            ("base_reference", 5, SEBranchReportInvalidBaseReference),
            ("base_reference", True, SEBranchReportInvalidBaseReference),
            ("remote", "", SEBranchReportInvalidRemote),
            ("remote", "   ", SEBranchReportInvalidRemote),
            ("remote", 5, SEBranchReportInvalidRemote),
            ("remote", True, SEBranchReportInvalidRemote),
            ("notes", "x", SEBranchReportInvalidNotes),
            ("notes", 5, SEBranchReportInvalidNotes),
            ("notes", [5], SEBranchReportInvalidNotes),
            ("notes", [""], SEBranchReportInvalidNotes),
            ("notes", ["   "], SEBranchReportInvalidNotes),
            ("verdicts", "x", SEBranchReportInvalidVerdicts),
            ("verdicts", 5, SEBranchReportInvalidVerdicts),
            ("verdicts", [5], SEBranchReportInvalidVerdicts),
            ("verdicts", [{"branch": "feature/a"}], SEBranchReportInvalidVerdicts),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        data = a_data()
        data[field] = value

        with pytest.raises(exception):
            BranchReport.model_validate(data)

    @pytest.mark.parametrize(
        ("missing", "exception"),
        [("base", SEBranchReportInvalidBase), ("base_reference", SEBranchReportInvalidBaseReference)],
    )
    def test_a_required_field_is_refused_when_missing(self, missing: str, exception: Type[Exception]) -> None:
        data = a_data()
        del data[missing]

        with pytest.raises(exception):
            BranchReport.model_validate(data)

    @pytest.mark.parametrize(
        "exception",
        [
            SEBranchReportInvalidBase,
            SEBranchReportInvalidBaseReference,
            SEBranchReportInvalidNotes,
            SEBranchReportInvalidRemote,
            SEBranchReportInvalidVerdicts,
        ],
    )
    def test_every_field_exception_is_an_invalid_model_exception(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidBranchReportException)
        assert issubclass(SEInvalidBranchReportException, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            BranchReport.model_validate({**a_data(), "colour": "red"})

    def test_the_model_is_frozen(self) -> None:
        report = BranchReport.model_validate(a_data())

        with pytest.raises(ValidationError):
            report.base = "main"

    def test_verdicts_are_read_from_mappings(self) -> None:
        report = BranchReport.model_validate({**a_data(), "verdicts": [a_doomed("feature/x").model_dump()]})

        assert report.verdicts == [a_doomed("feature/x")]

    def test_round_trip(self) -> None:
        report = BranchReport(
            base="develop",
            base_reference="refs/remotes/origin/develop",
            remote="origin",
            notes=["One note.", "Another note."],
            verdicts=[a_kept(), a_doomed(), a_verdict()],
        )

        assert BranchReport.model_validate(report.model_dump()) == report
        assert BranchReport.model_validate_json(report.model_dump_json()) == report

    def test_doomed_holds_the_verdicts_to_delete_in_order(self) -> None:
        first = a_doomed("feature/one")
        second = a_verdict("feature/two", BranchVerdictKind.ABANDONED, BranchAction.DELETE)
        report = BranchReport(
            base="develop",
            base_reference="r",
            verdicts=[first, a_kept(), a_verdict(), second],
        )

        assert report.doomed() == [first, second]

    def test_live_holds_the_verdicts_to_rebase_in_order(self) -> None:
        first = a_verdict("feature/one")
        second = a_verdict("feature/two")
        report = BranchReport(
            base="develop",
            base_reference="r",
            verdicts=[first, a_doomed(), a_verdict("feature/idle", action=BranchAction.NONE), second],
        )

        assert report.live() == [first, second]

    def test_a_report_without_verdicts_has_nothing_to_delete_or_rebase(self) -> None:
        report = BranchReport.model_validate(a_data())

        assert report.doomed() == []
        assert report.live() == []
