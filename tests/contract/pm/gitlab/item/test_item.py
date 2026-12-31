from __future__ import annotations

# Standard library imports
import asyncio
from typing import Dict, List, Optional, Union

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.extension.adapter.pm.gitlab.gitlab import GitLabIssueAdapter
from hscaffold.model.extension.adapter.pm.board.item.item import BoardItem
from hscaffold.model.extension.adapter.pm.degradation.degradation import Degradation
from hscaffold.model.extension.adapter.pm.enums import BoardItemKind, FiledIssueKind, LinkKind, TicketState
from hscaffold.model.extension.adapter.pm.exception import SEProjectToolRefusedError
from hscaffold.model.extension.adapter.pm.filed.issue.issue import FiledIssue
from hscaffold.model.extension.adapter.pm.gitlab.issue.issue import GitLabIssue
from hscaffold.model.extension.adapter.pm.tool.account.account import ToolAccount
from tests.contract.pm.gitlab.fake.server import GitLabStandIn


class TestGitLabItem:
    ISSUES = "/projects/acme/tools/demo/issues"
    LABELS = "/projects/acme/tools/demo/labels"
    MILESTONES = "/projects/acme/tools/demo/milestones"
    MARKER = "<!-- hscaffold-fingerprint: {fingerprint} -->"

    def _item(self, value: Union[BoardItem, Degradation]) -> BoardItem:
        assert isinstance(value, BoardItem)
        return value

    def _id(self, item: BoardItem) -> str:
        assert item.tool_id is not None
        return item.tool_id

    def _create(
        self,
        adapter: GitLabIssueAdapter,
        roadmap_id: str = "T4.11",
        title: str = "The GitLab adapter",
        kind: BoardItemKind = BoardItemKind.TICKET,
        labels: Optional[List[str]] = None,
        milestone: Optional[str] = None,
    ) -> BoardItem:
        return self._item(
            asyncio.run(
                adapter.create_item(
                    kind=kind,
                    roadmap_id=roadmap_id,
                    title=title,
                    body="Body.",
                    labels=labels if labels else [],
                    milestone=milestone,
                )
            )
        )

    def _account(self, adapter: GitLabIssueAdapter) -> ToolAccount:
        account = asyncio.run(adapter.find_account("alice"))
        assert account is not None
        return account

    def _read(self, adapter: GitLabIssueAdapter, tool_id: str) -> BoardItem:
        return self._item(asyncio.run(adapter.read_item(tool_id)))

    def _issue(self, value: Union[FiledIssue, Degradation]) -> FiledIssue:
        assert isinstance(value, FiledIssue)
        return value

    def _puts(self, stand_in: GitLabStandIn, tool_id: str) -> List[Dict[str, JsonValue]]:
        return stand_in.bodies("PUT", f"{self.ISSUES}/{tool_id}")

    @pytest.mark.parametrize(
        ("kind", "roadmap_id"),
        [(BoardItemKind.PHASE, "P4"), (BoardItemKind.EPIC, "E4.3"), (BoardItemKind.TICKET, "T4.11")],
    )
    def test_each_kind_of_item_is_one_issue_with_its_title_labels_milestone_and_first_column(
        self,
        gitlab_adapter: GitLabIssueAdapter,
        gitlab_stand_in: GitLabStandIn,
        kind: BoardItemKind,
        roadmap_id: str,
    ) -> None:
        asyncio.run(gitlab_adapter.ensure_milestone("P4 Adapters"))

        item = self._create(gitlab_adapter, roadmap_id, "Some title", kind, ["phase-4"], "P4 Adapters")

        read = self._read(gitlab_adapter, self._id(item))
        posted = gitlab_stand_in.bodies("POST", self.ISSUES)
        assert read.roadmap_id == roadmap_id
        assert read.kind == kind
        assert read.title.startswith(roadmap_id)
        assert read.column == TicketState.BACKLOG
        assert read.milestone == "P4 Adapters"
        assert "phase-4" in read.labels
        assert str(posted[-1]["description"]).startswith("Body.")
        assert str(posted[-1]["title"]).startswith(roadmap_id)

    def test_a_title_that_opens_with_its_id_is_kept(
        self, gitlab_adapter: GitLabIssueAdapter, gitlab_stand_in: GitLabStandIn
    ) -> None:
        self._create(gitlab_adapter, title="T4.11 The GitLab adapter")
        assert gitlab_stand_in.bodies("POST", self.ISSUES)[-1]["title"] == "T4.11 The GitLab adapter"

    def test_a_title_without_its_id_gets_it_in_front(
        self, gitlab_adapter: GitLabIssueAdapter, gitlab_stand_in: GitLabStandIn
    ) -> None:
        self._create(gitlab_adapter, title="The GitLab adapter")
        assert gitlab_stand_in.bodies("POST", self.ISSUES)[-1]["title"] == "T4.11 The GitLab adapter"

    def test_t4_1_and_t4_11_are_two_items(self, gitlab_adapter: GitLabIssueAdapter) -> None:
        shorter = self._create(gitlab_adapter, "T4.1", "Short")
        longer = self._create(gitlab_adapter, "T4.11", "Long")
        assert shorter.tool_id != longer.tool_id
        assert sorted(item.roadmap_id for item in asyncio.run(gitlab_adapter.list_items())) == ["T4.1", "T4.11"]

    def test_creating_twice_gives_one_issue(
        self, gitlab_adapter: GitLabIssueAdapter, gitlab_stand_in: GitLabStandIn
    ) -> None:
        first = self._create(gitlab_adapter)
        second = self._create(gitlab_adapter)
        assert first.tool_id == second.tool_id
        assert gitlab_stand_in.count("POST", self.ISSUES) == 1

    def test_a_missing_label_is_created_once_for_two_items(
        self, gitlab_adapter: GitLabIssueAdapter, gitlab_stand_in: GitLabStandIn
    ) -> None:
        self._create(gitlab_adapter, "T4.11", labels=["shared-label"])
        self._create(gitlab_adapter, "T4.12", labels=["shared-label"])
        posted = [body["name"] for body in gitlab_stand_in.bodies("POST", self.LABELS)]
        assert posted.count("shared-label") == 1

    def test_ensuring_labels_creates_each_missing_one_once(
        self, gitlab_adapter: GitLabIssueAdapter, gitlab_stand_in: GitLabStandIn
    ) -> None:
        assert asyncio.run(gitlab_adapter.ensure_labels(["alpha", "beta"])) is None
        assert asyncio.run(gitlab_adapter.ensure_labels(["alpha", "beta"])) is None
        posted = [str(body["name"]) for body in gitlab_stand_in.bodies("POST", self.LABELS)]
        assert sorted(posted) == ["alpha", "beta"]

    def test_an_update_keeps_the_labels_the_column_and_the_assignee_and_sends_no_assignee_ids(
        self, gitlab_adapter: GitLabIssueAdapter, gitlab_stand_in: GitLabStandIn
    ) -> None:
        item = self._create(gitlab_adapter, labels=["phase-4"])
        tool_id = self._id(item)
        asyncio.run(gitlab_adapter.ensure_labels(["by-hand"]))
        asyncio.run(gitlab_adapter.move_item(tool_id, TicketState.READY))
        asyncio.run(gitlab_adapter.assign(tool_id, self._account(gitlab_adapter)))
        before = len(self._puts(gitlab_stand_in, tool_id))

        updated = self._item(
            asyncio.run(gitlab_adapter.update_item(tool_id, "T4.11 New title", "New body.", ["extra"]))
        )

        read = self._read(gitlab_adapter, tool_id)
        assert updated.title == "T4.11 New title"
        assert read.title == "T4.11 New title"
        assert {"phase-4", "extra"} <= set(read.labels)
        assert read.column == TicketState.READY
        assert read.assignee is not None
        sent = self._puts(gitlab_stand_in, tool_id)[before:]
        assert sent
        assert all(set(body) <= {"title", "description", "add_labels"} for body in sent)

    def test_an_update_gives_the_id_back_to_a_title_without_it(self, gitlab_adapter: GitLabIssueAdapter) -> None:
        item = self._create(gitlab_adapter)
        updated = self._item(asyncio.run(gitlab_adapter.update_item(self._id(item), "Renamed", "Body.", [])))
        assert updated.title == "T4.11 Renamed"

    def test_an_item_reads_back_with_its_parent_blockers_column_and_milestone(
        self, gitlab_adapter: GitLabIssueAdapter
    ) -> None:
        asyncio.run(gitlab_adapter.ensure_milestone("P4 Adapters"))
        epic = self._create(gitlab_adapter, "E4.3", "Board", BoardItemKind.EPIC, milestone="P4 Adapters")
        blocker = self._create(gitlab_adapter, "T4.08", "Blocker", milestone="P4 Adapters")
        ticket = self._create(gitlab_adapter, milestone="P4 Adapters")
        asyncio.run(gitlab_adapter.link(LinkKind.PARENT, self._id(ticket), self._id(epic)))
        asyncio.run(gitlab_adapter.link(LinkKind.BLOCKED_BY, self._id(ticket), self._id(blocker)))

        read = self._read(gitlab_adapter, self._id(ticket))

        assert read.parent == "E4.3"
        assert read.blocked_by == ["T4.08"]
        assert read.column == TicketState.BACKLOG
        assert read.milestone == "P4 Adapters"
        assert read.closed is False

    def test_the_list_of_items_goes_over_more_than_one_page(
        self, gitlab_adapter: GitLabIssueAdapter, gitlab_stand_in: GitLabStandIn
    ) -> None:
        total = 130
        for number in range(total):
            self._create(gitlab_adapter, f"T9.{number}", f"Ticket {number}")
        before = gitlab_stand_in.count("GET", self.ISSUES)

        listed = asyncio.run(gitlab_adapter.list_items())

        assert len(listed) == total
        assert len({item.tool_id for item in listed}) == total
        assert gitlab_stand_in.count("GET", self.ISSUES) - before >= 2

    def test_an_issue_with_no_roadmap_id_is_left_out_of_the_list_and_refused_by_read_item(
        self, gitlab_adapter: GitLabIssueAdapter
    ) -> None:
        filed = self._issue(
            asyncio.run(gitlab_adapter.file_issue("Odd wording", "Unclear.", [], "fp-2", FiledIssueKind.AMBIGUITY))
        )
        item = self._create(gitlab_adapter)

        assert [entry.tool_id for entry in asyncio.run(gitlab_adapter.list_items())] == [item.tool_id]
        with pytest.raises(SEProjectToolRefusedError):
            asyncio.run(gitlab_adapter.read_item(filed.tool_id))

    def test_updating_a_filed_issue_is_refused_and_sends_no_put(
        self, gitlab_adapter: GitLabIssueAdapter, gitlab_stand_in: GitLabStandIn
    ) -> None:
        filed = self._issue(
            asyncio.run(gitlab_adapter.file_issue("Crash", "It crashes.", [], "fp-7", FiledIssueKind.BUG))
        )
        with pytest.raises(SEProjectToolRefusedError):
            asyncio.run(gitlab_adapter.update_item(filed.tool_id, "T4.11 Crash", "Replaced.", []))
        assert self._puts(gitlab_stand_in, filed.tool_id) == []
        again = self._issue(
            asyncio.run(gitlab_adapter.file_issue("Crash", "It crashes.", [], "fp-7", FiledIssueKind.BUG))
        )
        assert again.tool_id == filed.tool_id

    def test_updating_an_issue_with_no_roadmap_id_is_refused_and_sends_no_put(
        self, gitlab_adapter: GitLabIssueAdapter, gitlab_stand_in: GitLabStandIn
    ) -> None:
        created = asyncio.run(
            gitlab_adapter.client.request(
                "setup",
                "POST",
                gitlab_adapter.client.project_path("setup", "/issues"),
                GitLabIssue,
                body={"title": "Plain title", "description": "By hand."},
            )
        )
        tool_id = str(created.iid)
        with pytest.raises(SEProjectToolRefusedError):
            asyncio.run(gitlab_adapter.update_item(tool_id, "Another title", "Body.", []))
        assert self._puts(gitlab_stand_in, tool_id) == []

    def test_removing_a_label_removes_only_that_label(self, gitlab_adapter: GitLabIssueAdapter) -> None:
        item = self._create(gitlab_adapter, labels=["a", "b"])
        assert asyncio.run(gitlab_adapter.remove_label(self._id(item), "a")) is None
        labels = self._read(gitlab_adapter, self._id(item)).labels
        assert "a" not in labels
        assert "b" in labels

    def test_removing_a_label_the_item_lacks_sends_no_write(
        self, gitlab_adapter: GitLabIssueAdapter, gitlab_stand_in: GitLabStandIn
    ) -> None:
        item = self._create(gitlab_adapter)
        before = len(self._puts(gitlab_stand_in, self._id(item)))
        assert asyncio.run(gitlab_adapter.remove_label(self._id(item), "absent")) is None
        assert len(self._puts(gitlab_stand_in, self._id(item))) == before

    def test_ensuring_a_milestone_twice_creates_one_and_closing_it_closes_it_once(
        self, gitlab_adapter: GitLabIssueAdapter, gitlab_stand_in: GitLabStandIn
    ) -> None:
        assert asyncio.run(gitlab_adapter.ensure_milestone("P4 Adapters")) is None
        assert asyncio.run(gitlab_adapter.ensure_milestone("P4 Adapters")) is None
        assert len(gitlab_stand_in.bodies("POST", self.MILESTONES)) == 1

        assert asyncio.run(gitlab_adapter.close_milestone("P4 Adapters")) is None
        assert asyncio.run(gitlab_adapter.close_milestone("P4 Adapters")) is None

        closing = [
            request
            for request in gitlab_stand_in.requests
            if request["method"] == "PUT" and str(request["path"]).startswith(self.MILESTONES + "/")
        ]
        assert len(closing) == 1

    def test_an_unknown_milestone_is_refused_on_closing(self, gitlab_adapter: GitLabIssueAdapter) -> None:
        with pytest.raises(SEProjectToolRefusedError, match="Unknown"):
            asyncio.run(gitlab_adapter.close_milestone("Unknown"))

    def test_filing_twice_with_one_fingerprint_makes_one_issue_with_its_marker_last(
        self, gitlab_adapter: GitLabIssueAdapter, gitlab_stand_in: GitLabStandIn
    ) -> None:
        first = self._issue(
            asyncio.run(gitlab_adapter.file_issue("Crash", "It crashes.", ["bug"], "fp-1", FiledIssueKind.BUG))
        )
        second = self._issue(
            asyncio.run(gitlab_adapter.file_issue("Crash", "It crashes.", ["bug"], "fp-1", FiledIssueKind.BUG))
        )

        description = str(gitlab_stand_in.bodies("POST", self.ISSUES)[0]["description"])
        assert second == first
        assert first.kind == FiledIssueKind.BUG
        assert first.fingerprint == "fp-1"
        assert gitlab_stand_in.count("POST", self.ISSUES) == 1
        assert description.startswith("It crashes.")
        assert description.splitlines()[-1] == self.MARKER.format(fingerprint="fp-1")

    def test_a_fingerprint_that_starts_another_one_is_a_different_issue(
        self, gitlab_adapter: GitLabIssueAdapter, gitlab_stand_in: GitLabStandIn
    ) -> None:
        longer = self._issue(
            asyncio.run(gitlab_adapter.file_issue("Crash", "It crashes.", [], "fp-10", FiledIssueKind.BUG))
        )
        shorter = self._issue(
            asyncio.run(gitlab_adapter.file_issue("Hang", "It hangs.", [], "fp-1", FiledIssueKind.BUG))
        )
        assert shorter.tool_id != longer.tool_id
        assert gitlab_stand_in.count("POST", self.ISSUES) == 2

    def test_a_filed_issue_is_never_listed_even_when_its_title_opens_with_a_roadmap_id(
        self, gitlab_adapter: GitLabIssueAdapter
    ) -> None:
        filed = self._issue(
            asyncio.run(
                gitlab_adapter.file_issue("T4.99 Odd wording", "Unclear.", [], "fp-3", FiledIssueKind.USABILITY)
            )
        )
        item = self._create(gitlab_adapter)
        listed = [entry.tool_id for entry in asyncio.run(gitlab_adapter.list_items())]
        assert listed == [item.tool_id]
        assert filed.tool_id not in listed
