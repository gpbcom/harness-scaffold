from __future__ import annotations

# Standard library imports
import asyncio
from pathlib import Path
from typing import Dict, Iterator, List, Optional

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.core.credential.store import CredentialStore
from hscaffold.extension.adapter.pm.gitlab.assignee.assignee import GitLabAssignee
from hscaffold.extension.adapter.pm.gitlab.client.client import GitLabIssueClient
from hscaffold.extension.adapter.pm.gitlab.gitlab import GitLabIssueAdapter
from hscaffold.model.core.config.pm.config import ProjectManagementConfig
from hscaffold.model.extension.adapter.pm.board.item.item import BoardItem
from hscaffold.model.extension.adapter.pm.column.mapping.mapping import ColumnMapping
from hscaffold.model.extension.adapter.pm.enums import BoardItemKind, TicketState
from hscaffold.model.extension.adapter.pm.exception import SEProjectToolClaimedError
from hscaffold.model.extension.adapter.pm.tool.account.account import ToolAccount
from tests.contract.pm.gitlab.fake.server import GitLabStandIn
from tests.core.credential.keyring.stand_in_keyring import StandInKeyring


class TestGitLabAssignee:
    ISSUES = "/projects/acme/tools/demo/issues/"
    ALICE: Dict[str, JsonValue] = {"id": 1, "username": "alice", "name": "Alice Martin"}
    BOB: Dict[str, JsonValue] = {"id": 2, "username": "bob", "name": "Bob Stone"}

    @pytest.fixture
    def stand_in(self) -> Iterator[GitLabStandIn]:
        recording = Path(__file__).parents[4] / "contract" / "pm" / "gitlab" / "recording" / "project.json"
        server = GitLabStandIn(recording)
        server.listen()
        yield server
        server.close()

    @pytest.fixture
    def adapter(self, stand_in: GitLabStandIn) -> GitLabIssueAdapter:
        store = CredentialStore(
            environment={"HSCAFFOLD_GITLAB_TOKEN": GitLabStandIn.TOKEN}, backend=StandInKeyring(), masks=[]
        )
        project = ProjectManagementConfig.model_validate(
            {"tool": "gitlab", "site": stand_in.url, "project": GitLabStandIn.PROJECT}
        )
        mapping = ColumnMapping(
            backlog="Backlog", ready="Ready", planned="Planned", running="Running", in_review="In review", done="Done"
        )
        client = GitLabIssueClient(site=stand_in.url, project=GitLabStandIn.PROJECT, store=store, retry_wait_s=0.0)
        return GitLabIssueAdapter(project=project, mapping=mapping, client=client)

    def _create(self, adapter: GitLabIssueAdapter) -> str:
        item = asyncio.run(adapter.create_item(BoardItemKind.TICKET, "T4.11", "T4.11 GitLab", "Body.", [], None))
        assert isinstance(item, BoardItem)
        assert item.tool_id is not None
        return item.tool_id

    def _alice(self, adapter: GitLabIssueAdapter) -> ToolAccount:
        account = asyncio.run(adapter.find_account("alice"))
        assert account is not None
        return account

    def _holder(self, adapter: GitLabIssueAdapter, tool_id: str) -> Optional[ToolAccount]:
        holder = asyncio.run(adapter.assignee(tool_id))
        assert holder is None or isinstance(holder, ToolAccount)
        return holder

    def _puts(self, stand_in: GitLabStandIn, tool_id: str) -> List[Dict[str, JsonValue]]:
        return stand_in.bodies("PUT", self.ISSUES + tool_id)

    def test_the_holder_of_an_issue_without_assignees_is_none(self) -> None:
        assert GitLabAssignee().holder({"assignees": []}) is None
        assert GitLabAssignee().holder({}) is None

    def test_the_holder_is_the_first_of_the_assignees(self) -> None:
        holder = GitLabAssignee().holder({"assignees": [self.ALICE, self.BOB]})

        assert holder is not None
        assert (holder.id, holder.display_name) == ("alice", "Alice Martin")

    def test_the_holder_falls_back_on_the_legacy_assignee_field(self) -> None:
        holder = GitLabAssignee().holder({"assignees": [], "assignee": self.BOB})

        assert holder is not None
        assert (holder.id, holder.display_name) == ("bob", "Bob Stone")

    def test_the_adapter_id_is_the_one_of_the_issues_adapter(self) -> None:
        assert GitLabAssignee.ADAPTER_ID == GitLabIssueAdapter.ID

    def test_a_free_issue_has_no_assignee(self, adapter: GitLabIssueAdapter) -> None:
        tool_id = self._create(adapter)

        assert self._holder(adapter, tool_id) is None

    def test_assigning_a_free_issue_makes_the_account_its_assignee(
        self, adapter: GitLabIssueAdapter, stand_in: GitLabStandIn
    ) -> None:
        tool_id = self._create(adapter)

        item = asyncio.run(adapter.assign(tool_id, self._alice(adapter)))

        assert isinstance(item, BoardItem)
        assert "assignee_ids" in self._puts(stand_in, tool_id)[-1]
        holder = self._holder(adapter, tool_id)
        assert holder is not None
        assert (holder.id, holder.display_name) == ("alice", "Alice Martin")

    def test_assigning_by_the_holder_again_changes_nothing(
        self, adapter: GitLabIssueAdapter, stand_in: GitLabStandIn
    ) -> None:
        tool_id = self._create(adapter)
        account = self._alice(adapter)
        asyncio.run(adapter.assign(tool_id, account))
        puts = len(self._puts(stand_in, tool_id))

        item = asyncio.run(adapter.assign(tool_id, account))

        assert isinstance(item, BoardItem)
        assert len(self._puts(stand_in, tool_id)) == puts
        holder = self._holder(adapter, tool_id)
        assert holder is not None
        assert holder.id == "alice"

    def test_assigning_while_another_account_holds_the_issue_is_refused_and_changes_nothing(
        self, adapter: GitLabIssueAdapter, stand_in: GitLabStandIn
    ) -> None:
        tool_id = self._create(adapter)
        asyncio.run(adapter.assign(tool_id, self._alice(adapter)))
        puts = len(self._puts(stand_in, tool_id))

        with pytest.raises(SEProjectToolClaimedError) as raised:
            asyncio.run(adapter.assign(tool_id, ToolAccount(id="account-a", display_name="Account A")))

        assert "Alice Martin" in str(raised.value)
        assert len(self._puts(stand_in, tool_id)) == puts
        holder = self._holder(adapter, tool_id)
        assert holder is not None
        assert holder.id == "alice"

    def test_unassigning_frees_the_issue(self, adapter: GitLabIssueAdapter) -> None:
        tool_id = self._create(adapter)
        asyncio.run(adapter.assign(tool_id, self._alice(adapter)))

        assert asyncio.run(adapter.unassign(tool_id)) is None

        assert self._holder(adapter, tool_id) is None

    @pytest.mark.parametrize("handle", ["nobody", "@nobody"], ids=["plain", "at"])
    def test_an_unknown_username_gives_no_account(self, adapter: GitLabIssueAdapter, handle: str) -> None:
        assert asyncio.run(adapter.find_account(handle)) is None

    @pytest.mark.parametrize("operation", ["move", "close"])
    def test_moving_or_closing_an_item_leaves_its_assignee(self, adapter: GitLabIssueAdapter, operation: str) -> None:
        tool_id = self._create(adapter)
        asyncio.run(adapter.assign(tool_id, self._alice(adapter)))

        if operation == "move":
            asyncio.run(adapter.move_item(tool_id, TicketState.RUNNING))
        else:
            asyncio.run(adapter.close_item(tool_id))

        holder = self._holder(adapter, tool_id)
        assert holder is not None
        assert holder.id == "alice"
