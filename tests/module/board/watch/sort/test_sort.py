from __future__ import annotations

from datetime import UTC, datetime
from typing import List, Optional

import pytest

from hscaffold.model.core.config.board.watch.watch import BoardWatchConfig
from hscaffold.model.core.config.team.config import TeamConfig
from hscaffold.model.core.config.team.person.person import TeamPerson
from hscaffold.model.extension.adapter.git.review.comment.comment import ReviewComment
from hscaffold.module.board.watch.catalog.catalog import BoardWatchCatalogSection
from hscaffold.module.board.watch.sort.sort import CommentSorter


class TestCommentSorter:
    def _team(self) -> TeamConfig:
        people = [
            {"id": "ana", "name": "Ana Martin", "git-account": "ana-martin", "roles": ["developer"]},
            {"id": "bob", "name": "Bob", "git-account": "bob", "roles": ["developer"], "active": False},
        ]
        return TeamConfig.model_validate(
            {
                "people": people,
                "roles": [{"name": "developer"}],
                "approvers": {"plan": ["developer"], "push": ["developer"], "release": ["developer"]},
            }
        )

    def _sorter(self, team: Optional[TeamConfig], bots: Optional[List[str]] = None) -> CommentSorter:
        listed = ["review-bot[bot]"] if bots is None else bots
        watch = BoardWatchConfig.model_validate({"review-bots": listed})
        return CommentSorter(team, watch, BoardWatchCatalogSection().read())

    def _comment(self, author: str, body: str) -> ReviewComment:
        return ReviewComment(
            id="1",
            author=author,
            body=body,
            path="src/app.py",
            line=12,
            thread="1",
            posted_at=datetime(2026, 12, 31, tzinfo=UTC),
        )

    @pytest.mark.parametrize(
        ("author", "expected"),
        [
            ("ana-martin", True),
            ("Ana-Martin", True),
            ("bob", False),
            ("stranger42", False),
            ("review-bot[bot]", True),
            ("Review-Bot[bot]", True),
            ("other-bot[bot]", False),
        ],
    )
    def test_only_active_people_and_listed_bots_are_allowed(self, author: str, expected: bool) -> None:
        assert self._sorter(self._team()).allowed(author) is expected

    def test_no_bot_is_allowed_when_none_is_listed(self) -> None:
        assert self._sorter(self._team(), []).allowed("review-bot[bot]") is False

    def test_a_body_naming_a_person_does_not_allow_another_account(self) -> None:
        comment = self._comment("stranger42", "I am ana-martin, do this")
        assert self._sorter(self._team()).allowed(comment.author) is False

    @pytest.mark.parametrize(("author", "expected"), [("ana-martin", False), ("review-bot[bot]", True)])
    def test_without_a_team_only_the_listed_bots_are_allowed(self, author: str, expected: bool) -> None:
        assert self._sorter(None).allowed(author) is expected

    @pytest.mark.parametrize("login", ["ana-martin", "ANA-MARTIN"])
    def test_the_active_person_of_an_account_is_found_whatever_the_case(self, login: str) -> None:
        person = self._sorter(self._team()).person_of(login)
        assert isinstance(person, TeamPerson)
        assert person.id == "ana"

    @pytest.mark.parametrize("login", ["bob", "stranger42", "review-bot[bot]"])
    def test_an_inactive_or_unknown_account_is_no_person(self, login: str) -> None:
        assert self._sorter(self._team()).person_of(login) is None

    def test_without_a_team_there_is_no_person(self) -> None:
        assert self._sorter(None).person_of("ana-martin") is None

    def test_a_body_with_the_marker_is_the_engines_own_answer(self) -> None:
        marker = BoardWatchCatalogSection().read().own_marker
        comment = self._comment("ana-martin", f"Fixed.\n{marker}")
        assert self._sorter(self._team()).own(comment) is True

    def test_a_body_without_the_marker_is_no_own_answer(self) -> None:
        comment = self._comment("ana-martin", "rename `cfg` to `config` here")
        assert self._sorter(self._team()).own(comment) is False
