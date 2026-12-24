from __future__ import annotations

# Standard library imports
from typing import ClassVar, Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception.base_exceptions import SEInvalidModelException
from hscaffold.model.module.board.view.enums import PullRequestCell
from hscaffold.model.module.board.view.link.exception import (
    SEBoardLinkCellMismatch,
    SEBoardLinkInvalidBranch,
    SEBoardLinkInvalidCell,
    SEBoardLinkInvalidChecksFailed,
    SEBoardLinkInvalidPullRequest,
    SEBoardLinkInvalidWorktree,
    SEInvalidBoardLinkException,
)
from hscaffold.model.module.board.view.link.link import BoardLink


class TestBoardLink:
    VALID: ClassVar[Dict[str, JsonValue]] = {
        "worktree": "../p-tickets/T6.03",
        "branch": "feature/tickets",
        "pull_request": 212,
        "cell": "found",
        "checks_failed": 1,
    }

    def test_defaults(self) -> None:
        link = BoardLink()
        assert (link.worktree, link.branch, link.pull_request) == (None, None, None)
        assert (link.cell, link.checks_failed) == (PullRequestCell.NONE, 0)
        assert (BoardLink.PULL_REQUEST_MIN, BoardLink.CHECKS_FAILED_MIN) == (1, 0)

    def test_full_valid_construction(self) -> None:
        link = BoardLink(
            worktree=" ../p-tickets/T6.03 ",
            branch=" feature/tickets ",
            pull_request=1,
            cell=PullRequestCell.FOUND,
            checks_failed=0,
        )
        assert (link.worktree, link.branch) == ("../p-tickets/T6.03", "feature/tickets")
        assert (link.pull_request, link.cell, link.checks_failed) == (1, PullRequestCell.FOUND, 0)

    @pytest.mark.parametrize("field", ["worktree", "branch", "pull_request", "cell", "checks_failed"])
    def test_none_becomes_the_default(self, field: str) -> None:
        link = BoardLink.model_validate({field: None})
        assert link == BoardLink()

    @pytest.mark.parametrize(
        ("field", "bad", "exception"),
        [
            ("worktree", "", SEBoardLinkInvalidWorktree),
            ("worktree", "   ", SEBoardLinkInvalidWorktree),
            ("worktree", 3, SEBoardLinkInvalidWorktree),
            ("branch", "", SEBoardLinkInvalidBranch),
            ("branch", "   ", SEBoardLinkInvalidBranch),
            ("branch", 3, SEBoardLinkInvalidBranch),
            ("pull_request", 0, SEBoardLinkInvalidPullRequest),
            ("pull_request", -1, SEBoardLinkInvalidPullRequest),
            ("pull_request", True, SEBoardLinkInvalidPullRequest),
            ("pull_request", 1.5, SEBoardLinkInvalidPullRequest),
            ("pull_request", "twelve", SEBoardLinkInvalidPullRequest),
            ("cell", "lost", SEBoardLinkInvalidCell),
            ("cell", "FOUND", SEBoardLinkInvalidCell),
            ("cell", 3, SEBoardLinkInvalidCell),
            ("checks_failed", -1, SEBoardLinkInvalidChecksFailed),
            ("checks_failed", True, SEBoardLinkInvalidChecksFailed),
            ("checks_failed", 1.5, SEBoardLinkInvalidChecksFailed),
            ("checks_failed", "one", SEBoardLinkInvalidChecksFailed),
        ],
    )
    def test_rejects_bad_values(self, field: str, bad: JsonValue, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            BoardLink.model_validate({**self.VALID, field: bad})

    @pytest.mark.parametrize(
        "values",
        [
            {"cell": "found"},
            {"cell": "none", "pull_request": 212},
            {"cell": "unknown", "pull_request": 212},
            {"cell": "plain-git", "branch": "feature/x", "pull_request": 212},
            {"cell": "plain-git"},
        ],
    )
    def test_a_cell_that_does_not_match_its_pull_request_or_branch_is_refused(
        self, values: Dict[str, JsonValue]
    ) -> None:
        with pytest.raises(SEBoardLinkCellMismatch):
            BoardLink.model_validate(values)

    @pytest.mark.parametrize(
        "values",
        [
            {"cell": "none"},
            {"cell": "unknown"},
            {"cell": "plain-git", "branch": "feature/x"},
            {"cell": "found", "pull_request": 212},
        ],
    )
    def test_a_cell_that_matches_is_accepted(self, values: Dict[str, JsonValue]) -> None:
        assert BoardLink.model_validate(values).cell.value == values["cell"]

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            BoardLink.model_validate({**self.VALID, "colour": "red"})

    def test_the_model_is_frozen(self) -> None:
        link = BoardLink()
        with pytest.raises(ValidationError):
            link.branch = "develop"

    def test_round_trip(self) -> None:
        link = BoardLink.model_validate(self.VALID)
        dumped = link.model_dump(mode="json", by_alias=True)
        assert set(dumped) == {"worktree", "branch", "pull-request", "cell", "checks-failed"}
        assert BoardLink.model_validate(dumped) == link
        assert BoardLink.model_validate(link.model_dump()) == link

    @pytest.mark.parametrize(
        "exception",
        [
            SEBoardLinkCellMismatch,
            SEBoardLinkInvalidBranch,
            SEBoardLinkInvalidCell,
            SEBoardLinkInvalidChecksFailed,
            SEBoardLinkInvalidPullRequest,
            SEBoardLinkInvalidWorktree,
        ],
    )
    def test_each_exception_derives_from_the_model_base(self, exception: Type[SEInvalidModelException]) -> None:
        assert issubclass(exception, SEInvalidBoardLinkException)
        assert issubclass(SEInvalidBoardLinkException, SEInvalidModelException)
