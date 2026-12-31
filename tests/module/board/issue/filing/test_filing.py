from __future__ import annotations

import asyncio
import logging
from typing import Callable

import pytest

from hscaffold.model.extension.adapter.git.enums import GitCaller
from hscaffold.model.extension.adapter.git.exception import (
    SEGitHostError,
    SEGitHostRefusedError,
    SEGitHostUnreachableError,
)
from hscaffold.model.extension.adapter.pm.enums import TicketState
from hscaffold.model.extension.adapter.pm.exception import (
    SEProjectToolRefusedError,
    SEProjectToolUnreachableError,
)
from hscaffold.model.module.board.issue.enums import CustomerIssueKind
from hscaffold.model.module.board.issue.label.label import IssueLabels
from hscaffold.module.board.issue.exception import SEIssueFilingFailed, SEIssueFilingUnavailable
from hscaffold.module.board.issue.filing.filing import CustomerIssueFiling
from tests.module.board.issue.filing.stand_in_host import HostStandIn
from tests.module.board.issue.filing.stand_in_tool import ToolStandIn

LABELS = IssueLabels()


class TestCustomerIssueFiling:
    def test_an_agents_issue_gets_the_kind_and_approval_labels_ensured_with_their_colours(
        self, make_host: Callable[..., HostStandIn]
    ) -> None:
        host = make_host()

        filed = asyncio.run(CustomerIssueFiling(host, labels=LABELS).file("Title", "Body", CustomerIssueKind.BUG))

        assert host.labels == [("USER-REPORTED-BUG", "d73a4a"), ("needs-maintainer-approval", "b60205")]
        assert host.issues == [("Title", "Body", ["USER-REPORTED-BUG", "needs-maintainer-approval"])]
        assert filed.labels == ["USER-REPORTED-BUG", "needs-maintainer-approval"]
        assert filed.issue.number == 7
        assert filed.kind == CustomerIssueKind.BUG

    def test_a_feature_request_carries_the_feature_label(self, make_host: Callable[..., HostStandIn]) -> None:
        host = make_host()

        filed = asyncio.run(CustomerIssueFiling(host, labels=LABELS).file("Title", "Body", CustomerIssueKind.FEATURE))

        assert filed.labels[0] == "USER-FEATURE-REQUEST"
        assert host.labels[0] == ("USER-FEATURE-REQUEST", "a2eeef")

    def test_an_agents_issue_awaits_approval_and_goes_to_the_first_column(
        self, make_host: Callable[..., HostStandIn]
    ) -> None:
        tool = ToolStandIn()

        filed = asyncio.run(CustomerIssueFiling(make_host(), tool, LABELS).file("Title", "Body", CustomerIssueKind.BUG))

        assert filed.awaiting_approval is True
        assert filed.on_board is True
        assert filed.board_problem is None
        assert tool.moves == [(HostStandIn.ISSUE_ADDRESS, TicketState.BACKLOG)]

    def test_a_persons_issue_carries_no_approval_label(self, make_host: Callable[..., HostStandIn]) -> None:
        host = make_host(GitCaller.PERSON)

        filed = asyncio.run(CustomerIssueFiling(host, labels=LABELS).file("Title", "Body", CustomerIssueKind.BUG))

        assert filed.labels == ["USER-REPORTED-BUG"]
        assert filed.awaiting_approval is False
        assert host.labels == [("USER-REPORTED-BUG", "d73a4a")]

    @pytest.mark.parametrize(
        "tool",
        [
            ToolStandIn(degrade_move=True),
            ToolStandIn(move_error=SEProjectToolRefusedError),
            ToolStandIn(move_error=SEProjectToolUnreachableError),
        ],
    )
    def test_a_tool_that_is_down_still_gives_the_issue_and_warns(
        self,
        make_host: Callable[..., HostStandIn],
        tool: ToolStandIn,
        caplog: pytest.LogCaptureFixture,
    ) -> None:
        with caplog.at_level(logging.WARNING, logger="hscaffold"):
            filed = asyncio.run(
                CustomerIssueFiling(make_host(), tool, LABELS).file("Title", "Body", CustomerIssueKind.BUG)
            )

        assert filed.issue.number == 7
        assert filed.on_board is False
        assert filed.board_problem
        assert [record for record in caplog.records if record.levelno == logging.WARNING]

    def test_with_no_tool_the_issue_is_not_on_the_board_and_has_no_board_problem(
        self, make_host: Callable[..., HostStandIn]
    ) -> None:
        filed = asyncio.run(
            CustomerIssueFiling(make_host(), labels=LABELS).file("Title", "Body", CustomerIssueKind.BUG)
        )

        assert filed.on_board is False
        assert filed.board_problem is None

    def test_a_label_the_host_cannot_make_is_logged_and_the_filing_goes_on(
        self, make_host: Callable[..., HostStandIn], caplog: pytest.LogCaptureFixture
    ) -> None:
        host = make_host(label_degradation=True)

        with caplog.at_level(logging.WARNING, logger="hscaffold"):
            filed = asyncio.run(CustomerIssueFiling(host, labels=LABELS).file("Title", "Body", CustomerIssueKind.BUG))

        assert filed.issue.number == 7
        assert [record for record in caplog.records if record.levelno == logging.WARNING]

    def test_the_created_issue_is_logged_with_its_number(
        self, make_host: Callable[..., HostStandIn], caplog: pytest.LogCaptureFixture
    ) -> None:
        with caplog.at_level(logging.INFO, logger="hscaffold"):
            asyncio.run(CustomerIssueFiling(make_host(), labels=LABELS).file("Title", "Body", CustomerIssueKind.BUG))

        assert any(record.levelno == logging.INFO and "7" in record.getMessage() for record in caplog.records)

    def test_a_host_that_degrades_raises_unavailable(self, make_host: Callable[..., HostStandIn]) -> None:
        host = make_host(issue_degradation=True)

        with pytest.raises(SEIssueFilingUnavailable):
            asyncio.run(CustomerIssueFiling(host, labels=LABELS).file("Title", "Body", CustomerIssueKind.BUG))

    @pytest.mark.parametrize(
        "cause",
        [
            SEGitHostRefusedError("plain", "create_issue", "The host refuses.", "Check the token."),
            SEGitHostUnreachableError("plain", "create_issue", "The host does not answer.", "Try again later."),
        ],
    )
    def test_a_refused_or_unreachable_host_raises_failed_with_the_cause_kept(
        self, make_host: Callable[..., HostStandIn], cause: SEGitHostError
    ) -> None:
        host = make_host(issue_error=cause)

        with pytest.raises(SEIssueFilingFailed) as caught:
            asyncio.run(CustomerIssueFiling(host, labels=LABELS).file("Title", "Body", CustomerIssueKind.BUG))

        assert caught.value.__cause__ is cause
