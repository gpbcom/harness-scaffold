from __future__ import annotations

from typing import List

import pytest

from hscaffold.model.module.ticket.done.enums import DoneStatus
from hscaffold.model.module.ticket.done.report.report import DoneReport
from hscaffold.model.module.ticket.done.verdict.verdict import DoneVerdict
from hscaffold.model.module.ticket.verdict.enums import CheckStatus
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
