from __future__ import annotations

# Standard library imports
from datetime import UTC, datetime
from typing import Dict

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.extension.adapter.git.enums import CheckState, ReviewState
from hscaffold.model.module.board.watch.comment.comment import WatchedComment
from hscaffold.model.module.board.watch.enums import MergeStatus, RoundGate
from hscaffold.model.module.board.watch.exception import (
    SEInvalidPullRequestWatchException,
    SEPullRequestWatchDuplicateComment,
    SEPullRequestWatchInvalidAutomerge,
    SEPullRequestWatchInvalidBase,
    SEPullRequestWatchInvalidChecks,
    SEPullRequestWatchInvalidComments,
    SEPullRequestWatchInvalidDraft,
    SEPullRequestWatchInvalidFailedChecks,
    SEPullRequestWatchInvalidHead,
    SEPullRequestWatchInvalidHeadSha,
    SEPullRequestWatchInvalidMerge,
    SEPullRequestWatchInvalidNumber,
    SEPullRequestWatchInvalidReadAt,
    SEPullRequestWatchInvalidReview,
    SEPullRequestWatchInvalidRound,
    SEPullRequestWatchInvalidTicket,
    SEPullRequestWatchInvalidTitle,
    SEPullRequestWatchInvalidUrl,
    SEPullRequestWatchRoundUnknownComment,
)
from hscaffold.model.module.board.watch.round.round import FixRound
from hscaffold.model.module.board.watch.watch import PullRequestWatch

COMMENT: Dict[str, JsonValue] = {"id": "1744120", "author": "ana-martin", "allowed": True, "body-sha": "b5" * 32}
ROUND: Dict[str, JsonValue] = {"id": "T6.03-r2", "comments": ["1744120"], "gate": "code-review"}
VALID: Dict[str, JsonValue] = {
    "number": 42,
    "url": "https://github.com/acme/shop/pull/42",
    "head": "feature/tickets",
    "base": "develop",
    "draft": False,
    "automerge": True,
    "checks": "failure",
    "review": "changes-requested",
    "merge": "waits-for-checks",
    "read-at": "2026-12-29T09:00:12Z",
}


class TestPullRequestWatch:
    def test_defaults(self) -> None:
        watch = PullRequestWatch.model_validate(VALID)
        assert watch.number == 42
        assert watch.checks == CheckState.FAILURE
        assert watch.review == ReviewState.CHANGES_REQUESTED
        assert watch.merge == MergeStatus.WAITS_FOR_CHECKS
        assert watch.read_at == datetime(2026, 12, 29, 9, 0, 12, tzinfo=UTC)
        assert watch.title is None
        assert watch.ticket is None
        assert watch.head_sha is None
        assert watch.failed_checks == []
        assert watch.comments == []
        assert watch.round is None

    def test_full_valid_construction(self) -> None:
        watch = PullRequestWatch.model_validate(
            {
                "number": 1,
                "url": " https://github.com/acme/shop/pull/1 ",
                "title": " T6.03: Board in the terminal ",
                "ticket": " T6.03 ",
                "head": " feature/tickets ",
                "base": " develop ",
                "head_sha": "9f2c41a",
                "draft": True,
                "automerge": False,
                "checks": CheckState.PENDING,
                "failed_checks": [" python / pytest "],
                "review": ReviewState.NONE,
                "merge": MergeStatus.NO_AUTOMERGE,
                "comments": [WatchedComment.model_validate(COMMENT)],
                "round": FixRound.model_validate(ROUND),
                "read_at": datetime(2026, 12, 29, 9, 0, tzinfo=UTC),
            }
        )
        assert watch.url == "https://github.com/acme/shop/pull/1"
        assert watch.title == "T6.03: Board in the terminal"
        assert watch.ticket == "T6.03"
        assert watch.head == "feature/tickets"
        assert watch.base == "develop"
        assert watch.head_sha == "9f2c41a"
        assert watch.draft is True
        assert watch.automerge is False
        assert watch.failed_checks == ["python / pytest"]
        assert [comment.id for comment in watch.comments] == ["1744120"]
        assert watch.round is not None
        assert watch.round.gate == RoundGate.CODE_REVIEW

    @pytest.mark.parametrize(
        ("field", "default"),
        [
            ("title", None),
            ("ticket", None),
            ("head-sha", None),
            ("failed-checks", []),
            ("comments", []),
            ("round", None),
        ],
    )
    def test_none_becomes_the_default(self, field: str, default: JsonValue) -> None:
        watch = PullRequestWatch.model_validate({**VALID, field: None})
        assert getattr(watch, field.replace("-", "_")) == default

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("number", 0, SEPullRequestWatchInvalidNumber),
            ("number", -1, SEPullRequestWatchInvalidNumber),
            ("number", True, SEPullRequestWatchInvalidNumber),
            ("number", 1.5, SEPullRequestWatchInvalidNumber),
            ("number", None, SEPullRequestWatchInvalidNumber),
            ("url", "", SEPullRequestWatchInvalidUrl),
            ("url", 3, SEPullRequestWatchInvalidUrl),
            ("url", None, SEPullRequestWatchInvalidUrl),
            ("title", "  ", SEPullRequestWatchInvalidTitle),
            ("title", 3, SEPullRequestWatchInvalidTitle),
            ("ticket", "", SEPullRequestWatchInvalidTicket),
            ("ticket", "T6", SEPullRequestWatchInvalidTicket),
            ("ticket", "E6.1", SEPullRequestWatchInvalidTicket),
            ("ticket", 3, SEPullRequestWatchInvalidTicket),
            ("head", "", SEPullRequestWatchInvalidHead),
            ("head", None, SEPullRequestWatchInvalidHead),
            ("base", "  ", SEPullRequestWatchInvalidBase),
            ("base", None, SEPullRequestWatchInvalidBase),
            ("head-sha", "", SEPullRequestWatchInvalidHeadSha),
            ("head-sha", "a" * 6, SEPullRequestWatchInvalidHeadSha),
            ("head-sha", "a" * 41, SEPullRequestWatchInvalidHeadSha),
            ("head-sha", "zzzzzzz", SEPullRequestWatchInvalidHeadSha),
            ("draft", "yes", SEPullRequestWatchInvalidDraft),
            ("draft", 1, SEPullRequestWatchInvalidDraft),
            ("draft", None, SEPullRequestWatchInvalidDraft),
            ("automerge", "no", SEPullRequestWatchInvalidAutomerge),
            ("automerge", 0, SEPullRequestWatchInvalidAutomerge),
            ("automerge", None, SEPullRequestWatchInvalidAutomerge),
            ("checks", "cancelled", SEPullRequestWatchInvalidChecks),
            ("checks", None, SEPullRequestWatchInvalidChecks),
            ("failed-checks", "pytest", SEPullRequestWatchInvalidFailedChecks),
            ("failed-checks", [""], SEPullRequestWatchInvalidFailedChecks),
            ("failed-checks", [3], SEPullRequestWatchInvalidFailedChecks),
            ("review", "maybe", SEPullRequestWatchInvalidReview),
            ("review", None, SEPullRequestWatchInvalidReview),
            ("merge", "maybe", SEPullRequestWatchInvalidMerge),
            ("merge", None, SEPullRequestWatchInvalidMerge),
            ("comments", "1744120", SEPullRequestWatchInvalidComments),
            ("comments", [3], SEPullRequestWatchInvalidComments),
            ("round", "T6.03-r2", SEPullRequestWatchInvalidRound),
            ("round", 3, SEPullRequestWatchInvalidRound),
            ("read-at", "2026-12-29T09:00:12", SEPullRequestWatchInvalidReadAt),
            ("read-at", datetime(2026, 12, 29, 9, 0, 12), SEPullRequestWatchInvalidReadAt),
            ("read-at", "yesterday", SEPullRequestWatchInvalidReadAt),
            ("read-at", True, SEPullRequestWatchInvalidReadAt),
            ("read-at", None, SEPullRequestWatchInvalidReadAt),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: type) -> None:
        with pytest.raises(exception) as raised:
            PullRequestWatch.model_validate({**VALID, field: value})
        assert isinstance(raised.value, SEInvalidPullRequestWatchException)
        assert isinstance(raised.value, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            PullRequestWatch.model_validate({**VALID, "colour": "red"})

    def test_round_trip(self) -> None:
        watch = PullRequestWatch.model_validate(
            {
                **VALID,
                "head-sha": "9f2c41a",
                "failed-checks": ["python / pytest"],
                "comments": [COMMENT],
                "round": ROUND,
            }
        )
        dumped = watch.model_dump(mode="json", by_alias=True)
        assert dumped["head-sha"] == "9f2c41a"
        assert dumped["failed-checks"] == ["python / pytest"]
        assert "read-at" in dumped
        assert dumped["comments"][0]["body-sha"] == COMMENT["body-sha"]
        assert PullRequestWatch.model_validate(dumped) == watch
        assert PullRequestWatch.model_validate_json(watch.model_dump_json(by_alias=True)) == watch

    def test_two_comments_with_the_same_id_are_refused(self) -> None:
        with pytest.raises(SEPullRequestWatchDuplicateComment) as raised:
            PullRequestWatch.model_validate({**VALID, "comments": [COMMENT, {**COMMENT, "author": "bob"}]})
        assert isinstance(raised.value, SEInvalidPullRequestWatchException)

    def test_a_round_naming_an_unknown_comment_is_refused(self) -> None:
        with pytest.raises(SEPullRequestWatchRoundUnknownComment) as raised:
            PullRequestWatch.model_validate(
                {**VALID, "comments": [COMMENT], "round": {**ROUND, "comments": ["1744120", "999"]}}
            )
        assert isinstance(raised.value, SEInvalidPullRequestWatchException)

    def test_a_comment_is_found_by_its_id(self) -> None:
        watch = PullRequestWatch.model_validate({**VALID, "comments": [COMMENT, {**COMMENT, "id": "2"}]})
        assert watch.comment("2") == watch.comments[1]

    def test_an_unknown_comment_id_gives_none(self) -> None:
        watch = PullRequestWatch.model_validate({**VALID, "comments": [COMMENT]})
        assert watch.comment("999") is None

    def test_the_model_is_frozen(self) -> None:
        watch = PullRequestWatch.model_validate(VALID)
        with pytest.raises(ValidationError):
            watch.draft = True  # type: ignore[misc]
