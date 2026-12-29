from __future__ import annotations

# Standard library imports
from datetime import UTC, datetime
from typing import Dict, List, Optional

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.extension.adapter.git.gitlab.reader.reader import GitLabReader
from hscaffold.model.extension.adapter.git.enums import GitAccountKind, PullRequestState, ReviewState
from hscaffold.model.extension.adapter.git.review.comment.comment import ReviewComment


def a_merge_request(**changes: JsonValue) -> Dict[str, JsonValue]:
    data: Dict[str, JsonValue] = {
        "id": 9001,
        "iid": 7,
        "web_url": "https://gitlab.example/octo/demo/-/merge_requests/7",
        "source_branch": "feature/x",
        "target_branch": "main",
        "state": "opened",
        "draft": False,
        "work_in_progress": False,
        "labels": ["bug", "urgent"],
    }
    data.update(changes)
    return data


def a_note(author: str, body: str, created_at: str, system: JsonValue = True) -> Dict[str, JsonValue]:
    return {
        "id": 1,
        "body": body,
        "system": system,
        "created_at": created_at,
        "author": {"id": 1, "username": author, "name": author.title()},
    }


def a_comment_note(**changes: JsonValue) -> Dict[str, JsonValue]:
    data: Dict[str, JsonValue] = {
        "id": 301,
        "body": "Rename this variable.",
        "system": False,
        "created_at": "2026-01-02T09:00:00.000Z",
        "updated_at": "2026-01-02T09:00:00.000Z",
        "author": {"id": 1, "username": "alice", "name": "Alice Ng"},
        "position": {"new_path": "src/app.py", "new_line": 12, "old_path": "src/app.py", "old_line": None},
    }
    data.update(changes)
    return data


class TestGitLabReaderMergeRequests:
    @pytest.mark.parametrize(
        ("value", "expected"),
        [
            ("opened", PullRequestState.OPEN),
            ("merged", PullRequestState.MERGED),
            ("closed", PullRequestState.CLOSED),
            ("locked", PullRequestState.CLOSED),
        ],
    )
    def test_each_known_state_maps_to_the_engine_state(self, value: str, expected: PullRequestState) -> None:
        assert GitLabReader().to_state(value) == expected

    def test_the_states_table_is_the_pinned_one(self) -> None:
        assert GitLabReader.STATES == {
            "opened": PullRequestState.OPEN,
            "merged": PullRequestState.MERGED,
            "closed": PullRequestState.CLOSED,
            "locked": PullRequestState.CLOSED,
        }

    @pytest.mark.parametrize("value", ["weird", "", "OPENED"])
    def test_an_unknown_state_gives_closed_and_a_warning(self, value: str, caplog: pytest.LogCaptureFixture) -> None:
        with caplog.at_level("WARNING"):
            state = GitLabReader().to_state(value)
        assert state == PullRequestState.CLOSED
        assert any(record.levelname == "WARNING" for record in caplog.records)

    @pytest.mark.parametrize(
        ("state", "query"),
        [
            (PullRequestState.OPEN, "opened"),
            (PullRequestState.MERGED, "merged"),
            (PullRequestState.CLOSED, "closed"),
        ],
    )
    def test_each_state_has_its_query_value(self, state: PullRequestState, query: str) -> None:
        assert GitLabReader().state_query(state) == query

    def test_the_number_is_the_iid_never_the_id(self) -> None:
        request = GitLabReader().to_pull_request(a_merge_request(), [], [])
        assert request.number == 7

    def test_the_address_and_branches_are_read(self) -> None:
        request = GitLabReader().to_pull_request(a_merge_request(), [], [])
        assert request.address == "https://gitlab.example/octo/demo/-/merge_requests/7"
        assert request.head == "feature/x"
        assert request.base == "main"

    @pytest.mark.parametrize(
        ("value", "expected"),
        [
            ("opened", PullRequestState.OPEN),
            ("merged", PullRequestState.MERGED),
            ("closed", PullRequestState.CLOSED),
            ("locked", PullRequestState.CLOSED),
            ("mystery", PullRequestState.CLOSED),
        ],
    )
    def test_the_pull_request_state_goes_through_the_states_table(self, value: str, expected: PullRequestState) -> None:
        request = GitLabReader().to_pull_request(a_merge_request(state=value), [], [])
        assert request.state == expected

    @pytest.mark.parametrize(
        ("draft", "work_in_progress", "expected"),
        [
            (True, False, True),
            (False, True, True),
            (True, True, True),
            (False, False, False),
            (None, None, False),
            ("true", "true", False),
        ],
    )
    def test_a_merge_request_is_a_draft_from_either_key(
        self, draft: JsonValue, work_in_progress: JsonValue, expected: bool
    ) -> None:
        data = a_merge_request(draft=draft, work_in_progress=work_in_progress)
        assert GitLabReader().to_pull_request(data, [], []).draft is expected

    def test_a_merge_request_without_draft_keys_is_not_a_draft(self) -> None:
        data = a_merge_request()
        del data["draft"]
        del data["work_in_progress"]
        assert GitLabReader().to_pull_request(data, [], []).draft is False

    def test_the_labels_keep_their_order(self) -> None:
        request = GitLabReader().to_pull_request(a_merge_request(labels=["z", "a", "m"]), [], [])
        assert request.labels == ["z", "a", "m"]

    def test_absent_labels_are_empty(self) -> None:
        data = a_merge_request()
        del data["labels"]
        assert GitLabReader().to_pull_request(data, [], []).labels == []

    def test_the_checks_and_approvals_are_kept_as_given(self) -> None:
        reader = GitLabReader()
        approvals = reader.to_approvals([a_note("ada", reader.APPROVED_NOTE, "2026-01-02T03:04:05Z")])
        request = reader.to_pull_request(a_merge_request(), [], approvals)
        assert request.checks == []
        assert request.approvals == approvals

    def test_the_note_bodies_are_the_pinned_ones(self) -> None:
        assert GitLabReader.APPROVED_NOTE == "approved this merge request"
        assert GitLabReader.UNAPPROVED_NOTE == "unapproved this merge request"
        assert GitLabReader.DRAFT_PREFIX == "Draft: "

    def test_an_approval_note_gives_an_approval_of_its_author(self) -> None:
        reader = GitLabReader()
        approvals = reader.to_approvals([a_note("ada", reader.APPROVED_NOTE, "2026-01-02T03:04:05Z")])
        assert len(approvals) == 1
        assert approvals[0].account.login == "ada"
        assert approvals[0].account.display_name == "Ada"

    def test_a_z_time_is_parsed(self) -> None:
        reader = GitLabReader()
        approvals = reader.to_approvals([a_note("ada", reader.APPROVED_NOTE, "2026-01-02T03:04:05Z")])
        assert approvals[0].approved_at == datetime(2026, 1, 2, 3, 4, 5, tzinfo=UTC)

    def test_a_time_with_milliseconds_and_z_is_parsed(self) -> None:
        reader = GitLabReader()
        approvals = reader.to_approvals([a_note("ada", reader.APPROVED_NOTE, "2026-01-02T03:04:05.250Z")])
        assert approvals[0].approved_at == datetime(2026, 1, 2, 3, 4, 5, 250000, tzinfo=UTC)

    def test_a_note_that_is_not_a_system_note_is_ignored(self) -> None:
        reader = GitLabReader()
        notes: List[JsonValue] = [
            a_note("ada", reader.APPROVED_NOTE, "2026-01-02T03:04:05Z", system=False),
            a_note("bob", reader.APPROVED_NOTE, "2026-01-02T03:04:06Z", system="true"),
        ]
        assert reader.to_approvals(notes) == []

    def test_an_unrelated_system_note_is_ignored(self) -> None:
        reader = GitLabReader()
        assert reader.to_approvals([a_note("ada", "added 1 commit", "2026-01-02T03:04:05Z")]) == []

    def test_an_unapproval_removes_the_approval(self) -> None:
        reader = GitLabReader()
        notes: List[JsonValue] = [
            a_note("ada", reader.APPROVED_NOTE, "2026-01-02T03:04:05Z"),
            a_note("ada", reader.UNAPPROVED_NOTE, "2026-01-02T04:00:00Z"),
        ]
        assert reader.to_approvals(notes) == []

    def test_an_unapproval_removes_only_its_author(self) -> None:
        reader = GitLabReader()
        notes: List[JsonValue] = [
            a_note("ada", reader.APPROVED_NOTE, "2026-01-02T03:04:05Z"),
            a_note("bob", reader.APPROVED_NOTE, "2026-01-02T03:04:06Z"),
            a_note("ada", reader.UNAPPROVED_NOTE, "2026-01-02T04:00:00Z"),
        ]
        assert [approval.account.login for approval in reader.to_approvals(notes)] == ["bob"]

    def test_an_approval_after_an_unapproval_counts(self) -> None:
        reader = GitLabReader()
        notes: List[JsonValue] = [
            a_note("ada", reader.APPROVED_NOTE, "2026-01-02T03:00:00Z"),
            a_note("ada", reader.UNAPPROVED_NOTE, "2026-01-02T04:00:00Z"),
            a_note("ada", reader.APPROVED_NOTE, "2026-01-02T05:00:00Z"),
        ]
        approvals = reader.to_approvals(notes)
        assert [approval.account.login for approval in approvals] == ["ada"]
        assert approvals[0].approved_at == datetime(2026, 1, 2, 5, 0, 0, tzinfo=UTC)

    def test_a_re_approval_keeps_the_latest_time(self) -> None:
        reader = GitLabReader()
        notes: List[JsonValue] = [
            a_note("ada", reader.APPROVED_NOTE, "2026-01-02T03:00:00Z"),
            a_note("ada", reader.APPROVED_NOTE, "2026-01-03T03:00:00Z"),
        ]
        approvals = reader.to_approvals(notes)
        assert len(approvals) == 1
        assert approvals[0].approved_at == datetime(2026, 1, 3, 3, 0, 0, tzinfo=UTC)

    def test_notes_are_taken_in_time_order_whatever_their_given_order(self) -> None:
        reader = GitLabReader()
        notes: List[JsonValue] = [
            a_note("ada", reader.UNAPPROVED_NOTE, "2026-01-02T04:00:00Z"),
            a_note("ada", reader.APPROVED_NOTE, "2026-01-02T03:00:00Z"),
        ]
        assert reader.to_approvals(notes) == []

    def test_the_approvals_are_sorted_by_time(self) -> None:
        reader = GitLabReader()
        notes: List[JsonValue] = [
            a_note("cy", reader.APPROVED_NOTE, "2026-01-02T05:00:00Z"),
            a_note("ada", reader.APPROVED_NOTE, "2026-01-02T03:00:00Z"),
            a_note("bob", reader.APPROVED_NOTE, "2026-01-02T04:00:00Z"),
        ]
        assert [approval.account.login for approval in reader.to_approvals(notes)] == ["ada", "bob", "cy"]

    def test_a_bot_author_is_an_automation_approval(self) -> None:
        reader = GitLabReader()
        note = a_note("robot", reader.APPROVED_NOTE, "2026-01-02T03:00:00Z")
        author = note["author"]
        assert isinstance(author, dict)
        author["bot"] = True
        approvals = reader.to_approvals([note])
        assert approvals[0].account.kind == GitAccountKind.AUTOMATION

    def test_no_notes_give_no_approvals(self) -> None:
        assert GitLabReader().to_approvals([]) == []

    def test_the_head_commit_is_the_sha_of_the_merge_request(self) -> None:
        sha = "0123456789abcdef0123456789abcdef01234567"
        assert GitLabReader().to_pull_request(a_merge_request(sha=sha), [], []).head_commit == sha

    @pytest.mark.parametrize("value", ["", None, 5])
    def test_a_sha_that_is_no_text_gives_no_head_commit(self, value: JsonValue) -> None:
        assert GitLabReader().to_pull_request(a_merge_request(sha=value), [], []).head_commit is None

    def test_a_merge_request_without_a_sha_has_no_head_commit(self) -> None:
        assert GitLabReader().to_pull_request(a_merge_request(), [], []).head_commit is None

    @pytest.mark.parametrize(
        ("status", "expected"),
        [
            ("mergeable", True),
            ("checking", None),
            ("unchecked", None),
            ("preparing", None),
            ("conflict", False),
            ("draft_status", False),
            ("not_approved", False),
            ("ci_still_running", False),
            ("something_new", False),
        ],
    )
    def test_each_detailed_merge_status_says_whether_it_is_mergeable(
        self, status: str, expected: Optional[bool]
    ) -> None:
        data = a_merge_request(detailed_merge_status=status)
        assert GitLabReader().to_pull_request(data, [], []).mergeable is expected

    def test_a_merge_request_without_a_detailed_merge_status_has_an_unknown_mergeable(self) -> None:
        assert GitLabReader().to_pull_request(a_merge_request(), [], []).mergeable is None

    def test_a_merge_request_with_approvals_is_approved(self) -> None:
        reader = GitLabReader()
        approvals = reader.to_approvals([a_note("ada", reader.APPROVED_NOTE, "2026-01-02T03:04:05Z")])
        assert reader.to_pull_request(a_merge_request(), [], approvals).review_state == ReviewState.APPROVED

    def test_a_merge_request_with_no_approval_has_no_review_state(self) -> None:
        assert GitLabReader().to_pull_request(a_merge_request(), [], []).review_state == ReviewState.NONE

    def test_an_inline_note_is_a_review_comment_on_its_file_and_line(self) -> None:
        comment = GitLabReader().to_review_comment("d1", a_comment_note())
        assert comment == ReviewComment(
            id="301",
            author="alice",
            body="Rename this variable.",
            path="src/app.py",
            line=12,
            thread="d1",
            posted_at=datetime(2026, 1, 2, 9, 0, 0, tzinfo=UTC),
            edited=False,
            changed_at=None,
        )

    def test_an_updated_note_is_edited_and_changed_when_it_was_updated(self) -> None:
        comment = GitLabReader().to_review_comment("d1", a_comment_note(updated_at="2026-01-03T12:00:00.000Z"))
        assert comment.edited is True
        assert comment.changed_at == datetime(2026, 1, 3, 12, 0, 0, tzinfo=UTC)
        assert comment.posted_at == datetime(2026, 1, 2, 9, 0, 0, tzinfo=UTC)

    @pytest.mark.parametrize("position", [None, "src/app.py"])
    def test_a_note_without_a_position_object_has_no_file_and_no_line(self, position: JsonValue) -> None:
        comment = GitLabReader().to_review_comment("d1", a_comment_note(position=position))
        assert (comment.path, comment.line) == (None, None)

    def test_a_note_with_no_position_key_has_no_file_and_no_line(self) -> None:
        note = a_comment_note()
        del note["position"]
        comment = GitLabReader().to_review_comment("d1", note)
        assert (comment.path, comment.line) == (None, None)

    @pytest.mark.parametrize("line", [None, "12"])
    def test_a_position_whose_new_line_is_no_number_keeps_only_the_file(self, line: JsonValue) -> None:
        note = a_comment_note(position={"new_path": "src/app.py", "new_line": line})
        comment = GitLabReader().to_review_comment("d1", note)
        assert (comment.path, comment.line) == ("src/app.py", None)
