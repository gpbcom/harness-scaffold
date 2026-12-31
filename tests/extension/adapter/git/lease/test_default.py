from __future__ import annotations

# Standard library imports
import asyncio
from datetime import UTC, datetime, tzinfo
from typing import Optional

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.core.config.git.config import GitConfig
from hscaffold.model.extension.adapter.git.degradation.degradation import Degradation
from hscaffold.model.extension.adapter.git.enums import GitCaller
from hscaffold.model.extension.adapter.git.exception import SEGitHostReservedError
from hscaffold.model.extension.adapter.git.review.comment.comment import ReviewComment
from tests.contract.git.host.fake.limited_git_host import LimitedGitHost


class TestDefaultLease:
    def _comment(self, identifier: str, posted_at: datetime, changed_at: Optional[datetime] = None) -> ReviewComment:
        return ReviewComment(
            id=identifier,
            author="someone",
            thread=identifier,
            posted_at=posted_at,
            edited=changed_at is not None,
            changed_at=changed_at,
        )

    def _moment(self, day: int) -> datetime:
        return datetime(2026, 1, day, tzinfo=UTC)

    def test_a_push_with_a_lease_degrades_push_branch_and_pushes_nothing(self, git_config: GitConfig) -> None:
        adapter = LimitedGitHost(git_config)

        result = asyncio.run(adapter.push_branch("feature/x", "c0ffee"))

        assert isinstance(result, Degradation)
        assert result.operation == "push_branch"
        assert "limited" in result.reason
        assert adapter.branches == {}

    def test_a_push_without_a_lease_still_pushes(self, git_config: GitConfig) -> None:
        adapter = LimitedGitHost(git_config)

        asyncio.run(adapter.push_branch("feature/x"))

        assert list(adapter.branches) == ["feature/x"]

    @pytest.mark.parametrize("caller", [GitCaller.AGENT, GitCaller.PERSON])
    @pytest.mark.parametrize("branch", ["main", "develop"])
    def test_a_push_with_a_lease_to_a_long_lived_branch_is_refused(
        self, caller: GitCaller, branch: str, git_config: GitConfig
    ) -> None:
        with pytest.raises(SEGitHostReservedError) as caught:
            asyncio.run(LimitedGitHost(git_config, caller).push_branch(branch, "c0ffee"))

        assert caught.value.operation == "push_branch"

    @pytest.mark.parametrize("since", [None, datetime(2026, 1, 1, tzinfo=UTC)])
    def test_review_comments_degrade_by_default_and_raise_nothing(
        self, since: Optional[datetime], git_config: GitConfig
    ) -> None:
        result = asyncio.run(LimitedGitHost(git_config).review_comments(1, since))

        assert isinstance(result, Degradation)
        assert result.operation == "review_comments"

    def test_reply_to_comment_degrades_by_default_and_raises_nothing(self, git_config: GitConfig) -> None:
        comment = self._comment("1", self._moment(1))

        result = asyncio.run(LimitedGitHost(git_config).reply_to_comment(1, comment, "Done."))

        assert isinstance(result, Degradation)
        assert result.operation == "reply_to_comment"

    def test_without_since_every_comment_is_kept_sorted_by_posting_then_id(self, git_config: GitConfig) -> None:
        late = self._comment("a", self._moment(3))
        second = self._comment("c", self._moment(1))
        first = self._comment("b", self._moment(1))

        kept = LimitedGitHost(git_config)._comments_since([late, second, first], None)

        assert kept == [first, second, late]

    def test_since_keeps_the_comments_posted_or_changed_at_or_after_it(self, git_config: GitConfig) -> None:
        old = self._comment("old", self._moment(1))
        edited = self._comment("edited", self._moment(2), self._moment(6))
        edited_before = self._comment("edited-before", self._moment(2), self._moment(3))
        at_since = self._comment("at-since", self._moment(4))
        new = self._comment("new", self._moment(5))

        kept = LimitedGitHost(git_config)._comments_since([new, at_since, edited_before, edited, old], self._moment(4))

        assert kept == [edited, at_since, new]

    @pytest.mark.parametrize(
        ("zone_of_comments", "zone_of_since"),
        [(None, UTC), (UTC, None), (None, None)],
    )
    def test_a_naive_datetime_on_either_side_is_read_as_utc(
        self, zone_of_comments: Optional[tzinfo], zone_of_since: Optional[tzinfo], git_config: GitConfig
    ) -> None:
        before = self._comment("before", datetime(2026, 1, 1, 11, 59, tzinfo=zone_of_comments))
        at_since = self._comment("at-since", datetime(2026, 1, 1, 12, 0, tzinfo=zone_of_comments))
        since = datetime(2026, 1, 1, 12, 0, tzinfo=zone_of_since)

        kept = LimitedGitHost(git_config)._comments_since([at_since, before], since)

        assert kept == [at_since]
