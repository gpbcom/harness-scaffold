from __future__ import annotations

# Standard library imports
import asyncio
from typing import Dict, List, Optional, Union

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.extension.adapter.pm.shortcut.client.client import ShortcutRestClient
from hscaffold.extension.adapter.pm.shortcut.shortcut import ShortcutAdapter
from hscaffold.model.core.config.pm.config import ProjectManagementConfig
from hscaffold.model.core.config.pm.enums import ProjectManagementTool
from hscaffold.model.extension.adapter.pm.access.check.check import AccessCheck
from hscaffold.model.extension.adapter.pm.board.item.item import BoardItem
from hscaffold.model.extension.adapter.pm.column.mapping.mapping import ColumnMapping
from hscaffold.model.extension.adapter.pm.degradation.degradation import Degradation
from hscaffold.model.extension.adapter.pm.enums import BoardItemKind, FiledIssueKind, LinkKind, TicketState
from hscaffold.model.extension.adapter.pm.exception import SEProjectToolRefusedError
from hscaffold.model.extension.adapter.pm.filed.issue.issue import FiledIssue
from hscaffold.model.extension.adapter.pm.item.link.link import ItemLink
from hscaffold.model.extension.adapter.pm.project.board.board import ProjectBoard
from tests.contract.pm.shortcut.fake.server import ShortcutStandIn


class TestShortcutBoard:
    def _id(self, item: BoardItem) -> str:
        assert item.tool_id is not None
        return item.tool_id

    def _item(self, value: Union[BoardItem, Degradation]) -> BoardItem:
        assert isinstance(value, BoardItem)
        return value

    def _link(self, value: Union[ItemLink, Degradation]) -> ItemLink:
        assert isinstance(value, ItemLink)
        return value

    def _issue(self, value: Union[FiledIssue, Degradation]) -> FiledIssue:
        assert isinstance(value, FiledIssue)
        return value

    def _object(self, value: JsonValue) -> Dict[str, JsonValue]:
        assert isinstance(value, dict)
        return value

    def _array(self, value: JsonValue) -> List[JsonValue]:
        assert isinstance(value, list)
        return value

    def _story(self, client: ShortcutRestClient, tool_id: str) -> Dict[str, JsonValue]:
        return self._object(asyncio.run(client.request("check", "GET", "/stories/" + tool_id)))

    def _label_names(self, story: Dict[str, JsonValue]) -> List[JsonValue]:
        return [self._object(label)["name"] for label in self._array(story["labels"])]

    def _bodies(self, stand_in: ShortcutStandIn, method: str, path: str) -> List[Dict[str, JsonValue]]:
        found: List[Dict[str, JsonValue]] = []
        for request in stand_in.requests:
            if request["method"] == method and request["path"] == path:
                found.append(self._object(request["body"]))
        return found

    def _count(self, stand_in: ShortcutStandIn, method: str, path: str) -> int:
        return len([r for r in stand_in.requests if r["method"] == method and r["path"] == path])

    def _by_name(self, client: ShortcutRestClient, path: str, name: str) -> Optional[Dict[str, JsonValue]]:
        for entry in self._array(asyncio.run(client.request("check", "GET", path))):
            if self._object(entry)["name"] == name:
                return self._object(entry)
        return None

    def _create(
        self,
        adapter: ShortcutAdapter,
        kind: BoardItemKind,
        roadmap_id: str,
        title: str,
        milestone: Optional[str] = None,
    ) -> BoardItem:
        return self._item(
            asyncio.run(
                adapter.create_item(
                    kind=kind, roadmap_id=roadmap_id, title=title, body="Body.", labels=[], milestone=milestone
                )
            )
        )

    @pytest.mark.parametrize(
        ("kind", "roadmap_id"),
        [(BoardItemKind.PHASE, "P4"), (BoardItemKind.EPIC, "E4.3"), (BoardItemKind.TICKET, "T4.15")],
    )
    def test_each_kind_of_item_is_one_feature_story_in_the_team_backlog(
        self,
        shortcut_adapter: ShortcutAdapter,
        shortcut_client: ShortcutRestClient,
        kind: BoardItemKind,
        roadmap_id: str,
    ) -> None:
        item = self._create(shortcut_adapter, kind, roadmap_id, "Some title")
        story = self._story(shortcut_client, self._id(item))
        assert item.roadmap_id == roadmap_id
        assert item.kind == kind
        assert item.title.startswith(roadmap_id)
        assert item.column == TicketState.BACKLOG
        assert str(story["name"]).startswith(roadmap_id)
        assert story["group_id"] == "group-eng"
        assert story["workflow_state_id"] == 501
        assert story["story_type"] == "feature"

    def test_a_title_that_starts_with_its_id_is_kept_as_it_is(
        self, shortcut_adapter: ShortcutAdapter, shortcut_client: ShortcutRestClient
    ) -> None:
        item = self._create(shortcut_adapter, BoardItemKind.TICKET, "T4.15", "T4.15 The Shortcut adapter")
        assert self._story(shortcut_client, self._id(item))["name"] == "T4.15 The Shortcut adapter"

    def test_a_title_without_its_id_gets_it_in_front(
        self, shortcut_adapter: ShortcutAdapter, shortcut_client: ShortcutRestClient
    ) -> None:
        item = self._create(shortcut_adapter, BoardItemKind.TICKET, "T4.15", "The Shortcut adapter")
        assert self._story(shortcut_client, self._id(item))["name"] == "T4.15 The Shortcut adapter"

    def test_creating_twice_posts_one_story_and_gives_the_same_tool_id(
        self, shortcut_adapter: ShortcutAdapter, shortcut_stand_in: ShortcutStandIn
    ) -> None:
        first = self._create(shortcut_adapter, BoardItemKind.TICKET, "T4.15", "Title")
        second = self._create(shortcut_adapter, BoardItemKind.TICKET, "T4.15", "Title")
        assert first.tool_id == second.tool_id
        assert self._count(shortcut_stand_in, "POST", "/stories") == 1

    def test_a_second_adapter_on_the_same_workspace_returns_the_existing_story(
        self,
        shortcut_adapter: ShortcutAdapter,
        shortcut_project: ProjectManagementConfig,
        column_mapping: ColumnMapping,
        shortcut_client: ShortcutRestClient,
        shortcut_stand_in: ShortcutStandIn,
    ) -> None:
        first = self._create(shortcut_adapter, BoardItemKind.TICKET, "T4.15", "Title")
        other = ShortcutAdapter(project=shortcut_project, mapping=column_mapping, client=shortcut_client)
        second = self._create(other, BoardItemKind.TICKET, "T4.15", "Title")
        assert second.tool_id == first.tool_id
        assert self._count(shortcut_stand_in, "POST", "/stories") == 1

    def test_an_epic_item_also_gets_one_shortcut_epic_of_the_same_name_created_once(
        self, shortcut_adapter: ShortcutAdapter, shortcut_stand_in: ShortcutStandIn
    ) -> None:
        item = self._create(shortcut_adapter, BoardItemKind.EPIC, "E4.3", "Board")
        self._create(shortcut_adapter, BoardItemKind.EPIC, "E4.3", "Board")
        posted = self._bodies(shortcut_stand_in, "POST", "/epics")
        assert len(posted) == 1
        assert posted[0]["name"] == item.title
        assert posted[0]["group_ids"] == ["group-eng"]
        assert "objective_ids" not in posted[0]

    def test_a_ticket_gets_no_shortcut_epic(
        self, shortcut_adapter: ShortcutAdapter, shortcut_stand_in: ShortcutStandIn
    ) -> None:
        self._create(shortcut_adapter, BoardItemKind.TICKET, "T4.15", "Title")
        assert self._count(shortcut_stand_in, "POST", "/epics") == 0

    def test_an_epic_carries_the_id_of_the_objective_named_as_the_milestone(
        self, shortcut_adapter: ShortcutAdapter, shortcut_client: ShortcutRestClient, shortcut_stand_in: ShortcutStandIn
    ) -> None:
        objective = self._object(
            asyncio.run(
                shortcut_client.request("setup", "POST", "/objectives", {"name": "P4 Adapters", "description": ""})
            )
        )
        self._create(shortcut_adapter, BoardItemKind.EPIC, "E4.3", "Board", milestone="P4 Adapters")
        posted = self._bodies(shortcut_stand_in, "POST", "/epics")
        assert posted[0]["objective_ids"] == [objective["id"]]

    def test_the_milestone_is_not_stored_on_the_story(self, shortcut_adapter: ShortcutAdapter) -> None:
        item = self._create(shortcut_adapter, BoardItemKind.TICKET, "T4.15", "Title", milestone="P4 Adapters")
        assert item.milestone is None

    def test_a_ticket_linked_to_an_epic_item_takes_the_shortcut_epic(
        self, shortcut_adapter: ShortcutAdapter, shortcut_client: ShortcutRestClient
    ) -> None:
        epic = self._create(shortcut_adapter, BoardItemKind.EPIC, "E4.3", "Board")
        ticket = self._create(shortcut_adapter, BoardItemKind.TICKET, "T4.15", "Title")
        link = self._link(asyncio.run(shortcut_adapter.link(LinkKind.PARENT, self._id(ticket), self._id(epic))))
        shortcut_epic = self._by_name(shortcut_client, "/epics", epic.title)
        assert shortcut_epic is not None
        assert link.tool_link == "epic"
        assert link.exact is True
        assert self._story(shortcut_client, self._id(ticket))["epic_id"] == shortcut_epic["id"]
        assert self._item(asyncio.run(shortcut_adapter.read_item(self._id(ticket)))).parent == "E4.3"

    def test_a_parent_link_between_two_tickets_is_a_relates_to_link_that_is_not_exact(
        self, shortcut_adapter: ShortcutAdapter, shortcut_stand_in: ShortcutStandIn
    ) -> None:
        child = self._create(shortcut_adapter, BoardItemKind.TICKET, "T4.15", "Title")
        parent = self._create(shortcut_adapter, BoardItemKind.TICKET, "T4.08", "Title")
        link = self._link(asyncio.run(shortcut_adapter.link(LinkKind.PARENT, self._id(child), self._id(parent))))
        posted = self._bodies(shortcut_stand_in, "POST", "/story-links")
        assert link.tool_link == "relates to"
        assert link.exact is False
        assert len(posted) == 1
        assert posted[0]["verb"] == "relates to"

    def test_a_blocked_by_link_is_a_blocks_link_from_the_blocker(
        self, shortcut_adapter: ShortcutAdapter, shortcut_stand_in: ShortcutStandIn
    ) -> None:
        blocked = self._create(shortcut_adapter, BoardItemKind.TICKET, "T4.15", "Title")
        blocker = self._create(shortcut_adapter, BoardItemKind.TICKET, "T4.08", "Title")
        link = self._link(asyncio.run(shortcut_adapter.link(LinkKind.BLOCKED_BY, self._id(blocked), self._id(blocker))))
        posted = self._bodies(shortcut_stand_in, "POST", "/story-links")
        assert link.tool_link == "blocks"
        assert link.exact is True
        assert str(posted[0]["subject_id"]) == self._id(blocker)
        assert str(posted[0]["object_id"]) == self._id(blocked)
        assert posted[0]["verb"] == "blocks"
        assert self._item(asyncio.run(shortcut_adapter.read_item(self._id(blocked)))).blocked_by == ["T4.08"]

    def test_linking_twice_keeps_one_link(
        self, shortcut_adapter: ShortcutAdapter, shortcut_client: ShortcutRestClient
    ) -> None:
        blocked = self._create(shortcut_adapter, BoardItemKind.TICKET, "T4.15", "Title")
        blocker = self._create(shortcut_adapter, BoardItemKind.TICKET, "T4.08", "Title")
        asyncio.run(shortcut_adapter.link(LinkKind.BLOCKED_BY, self._id(blocked), self._id(blocker)))
        asyncio.run(shortcut_adapter.link(LinkKind.BLOCKED_BY, self._id(blocked), self._id(blocker)))
        assert len(self._array(self._story(shortcut_client, self._id(blocked))["story_links"])) == 1
        assert self._item(asyncio.run(shortcut_adapter.read_item(self._id(blocked)))).blocked_by == ["T4.08"]

    @pytest.mark.parametrize("kind", [LinkKind.PARENT, LinkKind.BLOCKED_BY])
    def test_a_self_link_is_refused_without_a_request(
        self, shortcut_adapter: ShortcutAdapter, shortcut_stand_in: ShortcutStandIn, kind: LinkKind
    ) -> None:
        item = self._create(shortcut_adapter, BoardItemKind.TICKET, "T4.15", "Title")
        sent = len(shortcut_stand_in.requests)
        link = self._link(asyncio.run(shortcut_adapter.link(kind, self._id(item), self._id(item))))
        assert link.tool_link == "none"
        assert link.exact is False
        assert len(shortcut_stand_in.requests) == sent

    def test_ensuring_a_milestone_twice_creates_one_objective_and_returns_none(
        self, shortcut_adapter: ShortcutAdapter, shortcut_stand_in: ShortcutStandIn
    ) -> None:
        assert asyncio.run(shortcut_adapter.ensure_milestone("P4 Adapters")) is None
        assert asyncio.run(shortcut_adapter.ensure_milestone("P4 Adapters")) is None
        posted = self._bodies(shortcut_stand_in, "POST", "/objectives")
        assert len(posted) == 1
        assert posted[0] == {"name": "P4 Adapters", "description": ""}

    def test_without_objectives_a_milestone_degrades_to_a_label(
        self, shortcut_adapter: ShortcutAdapter, shortcut_client: ShortcutRestClient, shortcut_stand_in: ShortcutStandIn
    ) -> None:
        shortcut_stand_in.refuse_objectives()
        degradation = asyncio.run(shortcut_adapter.ensure_milestone("P4 Adapters"))
        assert isinstance(degradation, Degradation)
        assert degradation.adapter == "shortcut"
        assert degradation.operation == "ensure_milestone"
        assert self._by_name(shortcut_client, "/labels", "P4 Adapters") is not None

    def test_closing_a_milestone_sets_its_objective_to_done(
        self, shortcut_adapter: ShortcutAdapter, shortcut_client: ShortcutRestClient
    ) -> None:
        asyncio.run(shortcut_adapter.ensure_milestone("P4 Adapters"))
        assert asyncio.run(shortcut_adapter.close_milestone("P4 Adapters")) is None
        objective = self._by_name(shortcut_client, "/objectives", "P4 Adapters")
        assert objective is not None
        assert objective["state"] == "done"

    def test_closing_an_unknown_milestone_degrades(self, shortcut_adapter: ShortcutAdapter) -> None:
        degradation = asyncio.run(shortcut_adapter.close_milestone("Unknown"))
        assert isinstance(degradation, Degradation)
        assert degradation.operation == "close_milestone"

    def test_ensuring_labels_creates_each_label_once(
        self, shortcut_adapter: ShortcutAdapter, shortcut_stand_in: ShortcutStandIn
    ) -> None:
        assert asyncio.run(shortcut_adapter.ensure_labels(["alpha", "beta"])) is None
        assert asyncio.run(shortcut_adapter.ensure_labels(["alpha", "beta"])) is None
        posted = self._bodies(shortcut_stand_in, "POST", "/labels")
        assert sorted(str(body["name"]) for body in posted) == ["alpha", "beta"]

    def test_an_update_keeps_a_label_a_person_added_and_never_sends_the_owners(
        self, shortcut_adapter: ShortcutAdapter, shortcut_client: ShortcutRestClient, shortcut_stand_in: ShortcutStandIn
    ) -> None:
        item = self._item(
            asyncio.run(
                shortcut_adapter.create_item(
                    kind=BoardItemKind.TICKET,
                    roadmap_id="T4.15",
                    title="Title",
                    body="Body.",
                    labels=["phase-4"],
                    milestone=None,
                )
            )
        )
        asyncio.run(
            shortcut_client.request(
                "setup", "PUT", "/stories/" + self._id(item), {"labels": [{"name": "phase-4"}, {"name": "by-hand"}]}
            )
        )
        updated = self._item(
            asyncio.run(
                shortcut_adapter.update_item(self._id(item), "T4.15 New title", "New body.", ["phase-4", "extra"])
            )
        )
        story = self._story(shortcut_client, self._id(item))
        assert sorted(str(name) for name in self._label_names(story)) == ["by-hand", "extra", "phase-4"]
        assert story["name"] == "T4.15 New title"
        assert story["description"] == "New body."
        assert updated.title == "T4.15 New title"
        sent = self._bodies(shortcut_stand_in, "PUT", "/stories/" + self._id(item))
        assert all("owner_ids" not in body for body in sent)

    def test_removing_a_label_removes_only_that_label(
        self, shortcut_adapter: ShortcutAdapter, shortcut_client: ShortcutRestClient
    ) -> None:
        item = self._item(
            asyncio.run(
                shortcut_adapter.create_item(
                    kind=BoardItemKind.TICKET,
                    roadmap_id="T4.15",
                    title="Title",
                    body="Body.",
                    labels=["a", "b"],
                    milestone=None,
                )
            )
        )
        assert asyncio.run(shortcut_adapter.remove_label(self._id(item), "a")) is None
        assert self._label_names(self._story(shortcut_client, self._id(item))) == ["b"]

    def test_removing_a_label_the_item_lacks_sends_no_update(
        self, shortcut_adapter: ShortcutAdapter, shortcut_stand_in: ShortcutStandIn
    ) -> None:
        item = self._create(shortcut_adapter, BoardItemKind.TICKET, "T4.15", "Title")
        before = self._count(shortcut_stand_in, "PUT", "/stories/" + self._id(item))
        assert asyncio.run(shortcut_adapter.remove_label(self._id(item), "absent")) is None
        assert self._count(shortcut_stand_in, "PUT", "/stories/" + self._id(item)) == before

    def test_filing_an_issue_twice_with_one_fingerprint_makes_one_bug_story(
        self, shortcut_adapter: ShortcutAdapter, shortcut_client: ShortcutRestClient, shortcut_stand_in: ShortcutStandIn
    ) -> None:
        first = self._issue(
            asyncio.run(
                shortcut_adapter.file_issue("Crash on start", "It crashes.", ["bug"], "fp-1", FiledIssueKind.BUG)
            )
        )
        second = self._issue(
            asyncio.run(
                shortcut_adapter.file_issue("Crash on start", "It crashes.", ["bug"], "fp-1", FiledIssueKind.BUG)
            )
        )
        story = self._story(shortcut_client, first.tool_id)
        assert second == first
        assert first.kind == FiledIssueKind.BUG
        assert first.fingerprint == "fp-1"
        assert self._count(shortcut_stand_in, "POST", "/stories") == 1
        assert story["story_type"] == "bug"
        assert "hscaffold-fingerprint: fp-1" in str(story["description"])
        assert str(story["description"]).startswith("It crashes.")

    def test_a_fingerprint_that_starts_another_one_is_a_different_issue(
        self, shortcut_adapter: ShortcutAdapter, shortcut_stand_in: ShortcutStandIn
    ) -> None:
        longer = self._issue(
            asyncio.run(
                shortcut_adapter.file_issue("Crash on start", "It crashes.", ["bug"], "fp-10", FiledIssueKind.BUG)
            )
        )
        shorter = self._issue(
            asyncio.run(
                shortcut_adapter.file_issue("Crash on stop", "It crashes.", ["bug"], "fp-1", FiledIssueKind.BUG)
            )
        )
        assert shorter.tool_id != longer.tool_id
        assert self._count(shortcut_stand_in, "POST", "/stories") == 2

    def test_a_filed_issue_is_not_in_the_list_of_items(self, shortcut_adapter: ShortcutAdapter) -> None:
        issue = self._issue(
            asyncio.run(shortcut_adapter.file_issue("Odd wording", "Unclear.", [], "fp-2", FiledIssueKind.AMBIGUITY))
        )
        item = self._create(shortcut_adapter, BoardItemKind.TICKET, "T4.15", "Title")
        listed = [entry.tool_id for entry in asyncio.run(shortcut_adapter.list_items())]
        assert listed == [item.tool_id]
        assert issue.tool_id not in listed

    def test_a_filed_issue_that_is_not_a_bug_is_a_chore(
        self, shortcut_adapter: ShortcutAdapter, shortcut_client: ShortcutRestClient
    ) -> None:
        issue = self._issue(
            asyncio.run(shortcut_adapter.file_issue("Odd wording", "Unclear.", [], "fp-3", FiledIssueKind.USABILITY))
        )
        assert self._story(shortcut_client, issue.tool_id)["story_type"] == "chore"

    def test_the_access_check_names_the_member_and_the_permissions(self, shortcut_adapter: ShortcutAdapter) -> None:
        check = asyncio.run(shortcut_adapter.check_access())
        assert isinstance(check, AccessCheck)
        assert check.account is not None
        assert check.account.id == "member-viewer"
        assert check.account.display_name == "Stand-in Viewer"
        assert check.granted == ["read", "write"]
        assert check.needed == ["read", "write"]

    def test_the_project_is_the_team_and_its_board_the_workspace_url(self, shortcut_adapter: ShortcutAdapter) -> None:
        board = asyncio.run(shortcut_adapter.ensure_project())
        assert board == ProjectBoard(tool_id="group-eng", name="Engineering", url="https://app.shortcut.com/stand-in")
        assert shortcut_adapter.board_url() == "https://app.shortcut.com/stand-in"

    def test_the_board_url_is_none_without_a_project_and_makes_no_call(
        self, shortcut_client: ShortcutRestClient, shortcut_stand_in: ShortcutStandIn
    ) -> None:
        assert ShortcutAdapter(client=shortcut_client).board_url() is None
        assert (
            ShortcutAdapter(
                project=ProjectManagementConfig(tool=ProjectManagementTool.SHORTCUT), client=shortcut_client
            ).board_url()
            is None
        )
        assert shortcut_stand_in.requests == []

    def test_the_columns_are_the_workflow_states_by_position(self, shortcut_adapter: ShortcutAdapter) -> None:
        assert asyncio.run(shortcut_adapter.columns()) == [
            "Backlog",
            "Ready",
            "Planned",
            "Running",
            "In review",
            "Done",
        ]

    def test_an_unknown_team_is_refused_naming_it(
        self, shortcut_client: ShortcutRestClient, column_mapping: ColumnMapping
    ) -> None:
        project = ProjectManagementConfig(tool=ProjectManagementTool.SHORTCUT, project="nowhere")
        adapter = ShortcutAdapter(project=project, mapping=column_mapping, client=shortcut_client)
        with pytest.raises(SEProjectToolRefusedError, match="nowhere"):
            asyncio.run(adapter.ensure_project())

    @pytest.mark.parametrize("project", [None, ProjectManagementConfig(tool=ProjectManagementTool.SHORTCUT)])
    def test_a_missing_project_is_refused_naming_the_setting(
        self,
        shortcut_client: ShortcutRestClient,
        column_mapping: ColumnMapping,
        project: Optional[ProjectManagementConfig],
    ) -> None:
        adapter = ShortcutAdapter(project=project, mapping=column_mapping, client=shortcut_client)
        with pytest.raises(SEProjectToolRefusedError, match=r"project-management\.project"):
            asyncio.run(adapter.ensure_project())
