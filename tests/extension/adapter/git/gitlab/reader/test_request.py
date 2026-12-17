from __future__ import annotations

# Standard library imports
from datetime import UTC, datetime
from typing import Dict, List

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.extension.adapter.git.gitlab.reader.reader import GitLabAccountReader
from hscaffold.extension.adapter.git.gitlab.reader.request import MergeRequestReader
from hscaffold.model.extension.adapter.git.enums import GitAccountKind, PullRequestState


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


class TestMergeRequestReader:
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
        assert MergeRequestReader().to_state(value) == expected

    def test_the_states_table_is_the_pinned_one(self) -> None:
        assert MergeRequestReader.STATES == {
            "opened": PullRequestState.OPEN,
            "merged": PullRequestState.MERGED,
            "closed": PullRequestState.CLOSED,
            "locked": PullRequestState.CLOSED,
        }

    @pytest.mark.parametrize("value", ["weird", "", "OPENED"])
    def test_an_unknown_state_gives_closed_and_a_warning(self, value: str, caplog: pytest.LogCaptureFixture) -> None:
        with caplog.at_level("WARNING"):
            state = MergeRequestReader().to_state(value)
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
        assert MergeRequestReader().state_query(state) == query

    def test_the_number_is_the_iid_never_the_id(self) -> None:
        request = MergeRequestReader().to_pull_request(a_merge_request(), [], [])
        assert request.number == 7

    def test_the_address_and_branches_are_read(self) -> None:
        request = MergeRequestReader().to_pull_request(a_merge_request(), [], [])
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
        request = MergeRequestReader().to_pull_request(a_merge_request(state=value), [], [])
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
        assert MergeRequestReader().to_pull_request(data, [], []).draft is expected

    def test_a_merge_request_without_draft_keys_is_not_a_draft(self) -> None:
        data = a_merge_request()
        del data["draft"]
        del data["work_in_progress"]
        assert MergeRequestReader().to_pull_request(data, [], []).draft is False

    def test_the_labels_keep_their_order(self) -> None:
        request = MergeRequestReader().to_pull_request(a_merge_request(labels=["z", "a", "m"]), [], [])
        assert request.labels == ["z", "a", "m"]

    def test_absent_labels_are_empty(self) -> None:
        data = a_merge_request()
        del data["labels"]
        assert MergeRequestReader().to_pull_request(data, [], []).labels == []

    def test_the_checks_and_approvals_are_kept_as_given(self) -> None:
        reader = MergeRequestReader()
        approvals = reader.to_approvals([a_note("ada", reader.APPROVED_NOTE, "2026-01-02T03:04:05Z")])
        request = reader.to_pull_request(a_merge_request(), [], approvals)
        assert request.checks == []
        assert request.approvals == approvals

    def test_the_default_account_reader_is_a_gitlab_one(self) -> None:
        assert isinstance(MergeRequestReader().accounts, GitLabAccountReader)

    def test_a_given_account_reader_is_kept(self) -> None:
        accounts = GitLabAccountReader()
        assert MergeRequestReader(accounts).accounts is accounts

    def test_the_note_bodies_are_the_pinned_ones(self) -> None:
        assert MergeRequestReader.APPROVED_NOTE == "approved this merge request"
        assert MergeRequestReader.UNAPPROVED_NOTE == "unapproved this merge request"
        assert MergeRequestReader.DRAFT_PREFIX == "Draft: "

    def test_an_approval_note_gives_an_approval_of_its_author(self) -> None:
        reader = MergeRequestReader()
        approvals = reader.to_approvals([a_note("ada", reader.APPROVED_NOTE, "2026-01-02T03:04:05Z")])
        assert len(approvals) == 1
        assert approvals[0].account.login == "ada"
        assert approvals[0].account.display_name == "Ada"

    def test_a_z_time_is_parsed(self) -> None:
        reader = MergeRequestReader()
        approvals = reader.to_approvals([a_note("ada", reader.APPROVED_NOTE, "2026-01-02T03:04:05Z")])
        assert approvals[0].approved_at == datetime(2026, 1, 2, 3, 4, 5, tzinfo=UTC)

    def test_a_time_with_milliseconds_and_z_is_parsed(self) -> None:
        reader = MergeRequestReader()
        approvals = reader.to_approvals([a_note("ada", reader.APPROVED_NOTE, "2026-01-02T03:04:05.250Z")])
        assert approvals[0].approved_at == datetime(2026, 1, 2, 3, 4, 5, 250000, tzinfo=UTC)

    def test_a_note_that_is_not_a_system_note_is_ignored(self) -> None:
        reader = MergeRequestReader()
        notes: List[JsonValue] = [
            a_note("ada", reader.APPROVED_NOTE, "2026-01-02T03:04:05Z", system=False),
            a_note("bob", reader.APPROVED_NOTE, "2026-01-02T03:04:06Z", system="true"),
        ]
        assert reader.to_approvals(notes) == []

    def test_an_unrelated_system_note_is_ignored(self) -> None:
        reader = MergeRequestReader()
        assert reader.to_approvals([a_note("ada", "added 1 commit", "2026-01-02T03:04:05Z")]) == []

    def test_an_unapproval_removes_the_approval(self) -> None:
        reader = MergeRequestReader()
        notes: List[JsonValue] = [
            a_note("ada", reader.APPROVED_NOTE, "2026-01-02T03:04:05Z"),
            a_note("ada", reader.UNAPPROVED_NOTE, "2026-01-02T04:00:00Z"),
        ]
        assert reader.to_approvals(notes) == []

    def test_an_unapproval_removes_only_its_author(self) -> None:
        reader = MergeRequestReader()
        notes: List[JsonValue] = [
            a_note("ada", reader.APPROVED_NOTE, "2026-01-02T03:04:05Z"),
            a_note("bob", reader.APPROVED_NOTE, "2026-01-02T03:04:06Z"),
            a_note("ada", reader.UNAPPROVED_NOTE, "2026-01-02T04:00:00Z"),
        ]
        assert [approval.account.login for approval in reader.to_approvals(notes)] == ["bob"]

    def test_an_approval_after_an_unapproval_counts(self) -> None:
        reader = MergeRequestReader()
        notes: List[JsonValue] = [
            a_note("ada", reader.APPROVED_NOTE, "2026-01-02T03:00:00Z"),
            a_note("ada", reader.UNAPPROVED_NOTE, "2026-01-02T04:00:00Z"),
            a_note("ada", reader.APPROVED_NOTE, "2026-01-02T05:00:00Z"),
        ]
        approvals = reader.to_approvals(notes)
        assert [approval.account.login for approval in approvals] == ["ada"]
        assert approvals[0].approved_at == datetime(2026, 1, 2, 5, 0, 0, tzinfo=UTC)

    def test_a_re_approval_keeps_the_latest_time(self) -> None:
        reader = MergeRequestReader()
        notes: List[JsonValue] = [
            a_note("ada", reader.APPROVED_NOTE, "2026-01-02T03:00:00Z"),
            a_note("ada", reader.APPROVED_NOTE, "2026-01-03T03:00:00Z"),
        ]
        approvals = reader.to_approvals(notes)
        assert len(approvals) == 1
        assert approvals[0].approved_at == datetime(2026, 1, 3, 3, 0, 0, tzinfo=UTC)

    def test_notes_are_taken_in_time_order_whatever_their_given_order(self) -> None:
        reader = MergeRequestReader()
        notes: List[JsonValue] = [
            a_note("ada", reader.UNAPPROVED_NOTE, "2026-01-02T04:00:00Z"),
            a_note("ada", reader.APPROVED_NOTE, "2026-01-02T03:00:00Z"),
        ]
        assert reader.to_approvals(notes) == []

    def test_the_approvals_are_sorted_by_time(self) -> None:
        reader = MergeRequestReader()
        notes: List[JsonValue] = [
            a_note("cy", reader.APPROVED_NOTE, "2026-01-02T05:00:00Z"),
            a_note("ada", reader.APPROVED_NOTE, "2026-01-02T03:00:00Z"),
            a_note("bob", reader.APPROVED_NOTE, "2026-01-02T04:00:00Z"),
        ]
        assert [approval.account.login for approval in reader.to_approvals(notes)] == ["ada", "bob", "cy"]

    def test_a_bot_author_is_an_automation_approval(self) -> None:
        reader = MergeRequestReader()
        note = a_note("robot", reader.APPROVED_NOTE, "2026-01-02T03:00:00Z")
        author = note["author"]
        assert isinstance(author, dict)
        author["bot"] = True
        approvals = reader.to_approvals([note])
        assert approvals[0].account.kind == GitAccountKind.AUTOMATION

    def test_no_notes_give_no_approvals(self) -> None:
        assert MergeRequestReader().to_approvals([]) == []
