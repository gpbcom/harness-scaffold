from __future__ import annotations

from typing import List, Optional

import pytest

from hscaffold.model.module.ticket.done.enums import DoneStatus
from hscaffold.model.module.ticket.done.report.report import DoneReport
from hscaffold.model.module.ticket.done.verdict.verdict import DoneVerdict
from hscaffold.model.module.ticket.verdict.check.check import VerdictCheck
from hscaffold.model.module.ticket.verdict.enums import CheckStatus
from hscaffold.model.module.ticket.verdict.record.exception import (
    SEVerdictRecordInvalidRun,
    SEVerdictRecordInvalidSuite,
)
from hscaffold.module.ticket.verdict.record.record import VerdictRecordBuilder
from tests.module.ticket.verdict.verdict.helpers import (
    TICKET,
    a_failed,
    a_failure,
    sample_commands,
    sample_outputs,
    sample_report,
)


class TestVerdictRecordBuilder:
    def _report(self, verdicts: List[DoneVerdict]) -> DoneReport:
        return DoneReport(ticket=TICKET, verdicts=verdicts)

    @pytest.mark.parametrize(
        ("verdict", "expected"),
        [
            (DoneVerdict(name="a", status=DoneStatus.PASSED, exit_code=0), CheckStatus.PASSED),
            (DoneVerdict(name="a", status=DoneStatus.PASSED), CheckStatus.PASSED),
            (DoneVerdict(name="a", status=DoneStatus.NOT_APPLICABLE, reason="Nothing."), CheckStatus.SKIPPED),
            (DoneVerdict(name="a", status=DoneStatus.FAILED, exit_code=1), CheckStatus.FAILED),
            (DoneVerdict(name="a", status=DoneStatus.FAILED, exit_code=2, evidence="a.txt"), CheckStatus.FAILED),
            (DoneVerdict(name="a", status=DoneStatus.FAILED), CheckStatus.FAILED),
            (DoneVerdict(name="a", status=DoneStatus.FAILED, exit_code=None, evidence="a.txt"), CheckStatus.TIMED_OUT),
        ],
    )
    def test_the_status_of_each_verdict(self, verdict: DoneVerdict, expected: CheckStatus) -> None:
        assert VerdictRecordBuilder().status_of(verdict) == expected

    def test_build_gives_one_check_per_verdict_in_order(self) -> None:
        report = sample_report()

        record = VerdictRecordBuilder().build(report, sample_commands(), sample_outputs())

        assert record.ticket == report.ticket
        assert [check.name for check in record.checks] == [verdict.name for verdict in report.verdicts]

    def test_build_fills_the_command_and_the_output_from_the_mappings(self) -> None:
        record = VerdictRecordBuilder().build(sample_report(), sample_commands(), sample_outputs())

        lint = next(check for check in record.checks if check.name == "python-lint")
        assert lint.command == sample_commands()["python-lint"]
        assert lint.output == sample_outputs()["python-lint"]
        assert lint.exit_code == 1
        assert lint.status == CheckStatus.FAILED
        assert (lint.failures[0].file, lint.failures[0].line) == ("src/pkg/a.py", 3)

    def test_a_check_missing_from_the_mappings_has_no_command_and_no_output(self) -> None:
        record = VerdictRecordBuilder().build(sample_report(), {}, {})

        merge = record.checks[0]
        assert merge.command == []
        assert merge.output is None
        skipped = next(check for check in record.checks if check.name == "typescript")
        assert skipped.reason == "No TypeScript file changed."

    def test_build_keeps_passed_of_the_report(self) -> None:
        passing = self._report([DoneVerdict(name="a", status=DoneStatus.PASSED, exit_code=0)])
        failing = self._report([a_failed("a", [a_failure("src/a.py", 1, "Wrong")])])
        skipping = self._report([DoneVerdict(name="a", status=DoneStatus.NOT_APPLICABLE, reason="No.")])

        builder = VerdictRecordBuilder()

        assert builder.build(passing, {}, {}).passed is True
        assert builder.build(failing, {}, {}).passed is False
        assert builder.build(skipping, {}, {}).passed is passing.passed

    def test_build_copies_the_code_the_files_and_the_base_commit(self) -> None:
        record = VerdictRecordBuilder().build(
            sample_report(), {}, {}, code="a" * 64, files=("src/pkg/a.py", "tests/"), base_commit="b" * 40
        )

        assert record.code == "a" * 64
        assert record.files == ["src/pkg/a.py", "tests/"]
        assert record.base_commit == "b" * 40

    def test_build_without_a_code_has_no_file_and_no_base_commit(self) -> None:
        record = VerdictRecordBuilder().build(sample_report(), {}, {})

        assert record.code is None
        assert record.files == []
        assert record.base_commit is None

    def test_build_copies_the_suite_and_the_run_and_leaves_no_reuse(self) -> None:
        record = VerdictRecordBuilder().build(sample_report(), {}, {}, suite="c" * 64, run="20270101T120000123456Z")

        assert record.suite == "c" * 64
        assert record.run == "20270101T120000123456Z"
        assert record.reuse is None

    def test_build_without_a_suite_and_a_run_has_neither(self) -> None:
        record = VerdictRecordBuilder().build(sample_report(), {}, {})

        assert record.suite is None
        assert record.run is None
        assert record.reuse is None

    @pytest.mark.parametrize("suite", ["", "c" * 63, "c" * 65, "C" * 64, "g" * 64])
    def test_build_refuses_a_bad_suite(self, suite: str) -> None:
        with pytest.raises(SEVerdictRecordInvalidSuite):
            VerdictRecordBuilder().build(sample_report(), {}, {}, suite=suite)

    @pytest.mark.parametrize(
        "run",
        ["", "20270101", "20270101T120000Z", "20270101T120000123456", "2027-01-01T12:00:00.123456Z"],
    )
    def test_build_refuses_a_bad_run(self, run: str) -> None:
        with pytest.raises(SEVerdictRecordInvalidRun):
            VerdictRecordBuilder().build(sample_report(), {}, {}, run=run)

    @pytest.mark.parametrize("output", ["docs/tickets/T1.01/tests-evidences/lint.txt", None])
    def test_check_gives_one_check_of_a_verdict(self, output: Optional[str]) -> None:
        verdict = a_failed("lint", [a_failure("src/a.py", 1, "Wrong")])

        check = VerdictRecordBuilder().check(verdict, ("tool", "lint"), output)

        assert check.name == "lint"
        assert check.command == ["tool", "lint"]
        assert check.exit_code == 1
        assert check.status == CheckStatus.FAILED
        assert check.output == output
        assert check.reason == verdict.reason
        assert check.failures == verdict.failures

    @pytest.mark.parametrize(
        ("status", "exit_code", "expected"),
        [
            (CheckStatus.PASSED, 0, DoneStatus.PASSED),
            (CheckStatus.SKIPPED, None, DoneStatus.NOT_APPLICABLE),
            (CheckStatus.FAILED, 1, DoneStatus.FAILED),
            (CheckStatus.TIMED_OUT, None, DoneStatus.FAILED),
        ],
    )
    def test_the_verdict_of_each_check(
        self, status: CheckStatus, exit_code: Optional[int], expected: DoneStatus
    ) -> None:
        check = VerdictCheck(
            name="lint",
            command=["tool", "lint"],
            exit_code=exit_code,
            status=status,
            output="lint.txt",
            reason="Because.",
            failures=[a_failure("src/a.py", 1, "Wrong")],
        )

        verdict = VerdictRecordBuilder().verdict(check)

        assert verdict.status == expected
        assert verdict.name == check.name
        assert verdict.exit_code == exit_code
        assert verdict.reason == check.reason
        assert verdict.failures == check.failures
        assert verdict.evidence is None
