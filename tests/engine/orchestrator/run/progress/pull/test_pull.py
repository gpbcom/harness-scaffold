from __future__ import annotations

# Standard library imports
import logging
from typing import List

# Third-party imports
import pytest

# First-party imports
from hscaffold.engine.orchestrator.run.progress.exception import SEProgressSourceError
from hscaffold.engine.orchestrator.run.progress.pull.pull import PullRequestCounter
from hscaffold.model.engine.orchestrator.run.progress.pull.line.line import PullRequestLine
from hscaffold.model.extension.adapter.git.enums import CheckState
from hscaffold.model.extension.adapter.git.pull.request.request import PullRequest
from hscaffold.model.extension.adapter.git.run.check.run import CheckRun
from tests.engine.orchestrator.run.progress.pull.host_stand_in import PullRequestSourceStandIn


def a_request(states: List[CheckState]) -> PullRequest:
    return PullRequest(
        number=7,
        address="https://example.org/pull/7",
        head="feature/T9.54",
        base="develop",
        checks=[CheckRun(name=f"check-{index}", state=state) for index, state in enumerate(states)],
    )


class TestPullRequestCounter:
    @pytest.mark.parametrize(
        ("state", "passed", "failed", "pending"),
        [
            (CheckState.SUCCESS, 1, 0, 0),
            (CheckState.PENDING, 0, 0, 1),
            (CheckState.FAILURE, 0, 1, 0),
        ],
    )
    def test_each_check_state_is_counted_in_its_own_column(
        self, state: CheckState, passed: int, failed: int, pending: int
    ) -> None:
        line = PullRequestCounter().count("T9.54", a_request([state]))

        assert (line.passed, line.failed, line.pending) == (passed, failed, pending)

    def test_a_cancelled_or_timed_out_check_counts_as_failed_never_passed_or_pending(self) -> None:
        # The GitHub reader maps both conclusions of a completed run to FAILURE.
        request = a_request([CheckState.FAILURE, CheckState.FAILURE, CheckState.SUCCESS])

        line = PullRequestCounter().count("T9.54", request)

        assert (line.passed, line.failed, line.pending) == (1, 2, 0)

    def test_the_line_names_the_ticket_and_the_pull_request(self) -> None:
        line = PullRequestCounter().count("T9.54", a_request([]))

        assert (line.ticket_id, line.number, line.base) == ("T9.54", 7, "develop")
        assert (line.passed, line.failed, line.pending, line.conflicts) == (0, 0, 0, False)

    def test_a_conflict_is_kept_on_the_line(self) -> None:
        line = PullRequestCounter().count("T9.54", a_request([CheckState.SUCCESS]), conflicts=True)

        assert line.conflicts is True

    def test_the_counts_are_logged_at_debug(self, caplog: pytest.LogCaptureFixture) -> None:
        states = [CheckState.SUCCESS] * 3 + [CheckState.FAILURE] * 2 + [CheckState.PENDING]
        logger = logging.getLogger("tests.pull.counter")

        with caplog.at_level(logging.DEBUG, logger=logger.name):
            PullRequestCounter(logger).count("T9.54", a_request(states))

        messages = [record.getMessage() for record in caplog.records if record.levelno == logging.DEBUG]
        assert any(all(number in message for number in ("3", "2", "1")) for message in messages)

    def test_a_conflicting_line_says_so_even_when_every_check_passed(self) -> None:
        counter = PullRequestCounter()
        line = counter.count("T9.54", a_request([CheckState.SUCCESS, CheckState.SUCCESS]), conflicts=True)

        assert counter.text(line) == "PR #7 of T9.54: conflicts with develop"

    def test_a_clean_line_gives_the_three_counts(self) -> None:
        counter = PullRequestCounter()
        states = [CheckState.SUCCESS] * 3 + [CheckState.FAILURE] * 2 + [CheckState.PENDING]
        line = counter.count("T9.54", a_request(states))

        assert counter.text(line) == "PR #7 of T9.54: 3 passed, 2 failed, 1 pending"

    def test_the_stand_in_source_returns_its_lines(self) -> None:
        lines = [PullRequestLine(ticket_id="T9.54", number=7, base="develop", passed=1)]

        assert PullRequestSourceStandIn(lines).read() == lines

    def test_a_host_that_cannot_be_read_raises_the_source_error(self) -> None:
        with pytest.raises(SEProgressSourceError):
            PullRequestSourceStandIn(fail=True).read()
