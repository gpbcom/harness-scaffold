from __future__ import annotations

# Standard library imports
import asyncio
from typing import Dict, Iterator, List

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.core.credential.store import CredentialStore
from hscaffold.extension.adapter.pm.github.assignee.assignee import GitHubAssignee
from hscaffold.extension.adapter.pm.github.client.client import GitHubApiClient
from hscaffold.extension.adapter.pm.github.github import GitHubProjectAdapter
from hscaffold.model.core.config.pm.config import ProjectManagementConfig
from hscaffold.model.extension.adapter.pm.board.item.item import BoardItem
from hscaffold.model.extension.adapter.pm.column.mapping.mapping import ColumnMapping
from hscaffold.model.extension.adapter.pm.enums import BoardItemKind, TicketState
from hscaffold.model.extension.adapter.pm.exception import SEProjectToolClaimedError
from hscaffold.model.extension.adapter.pm.tool.account.account import ToolAccount
from tests.contract.pm.github.recording.api import RecordedGitHubApi
from tests.core.credential.keyring.stand_in_keyring import StandInKeyring


class TestGitHubAssignee:
    ACCOUNT_A = ToolAccount(id="account-a", display_name="Account A")
    ACCOUNT_B = ToolAccount(id="account-b", display_name="Account B")
    TOKEN = "ghp_" + "aB3dE5fG7hJ9kL1mN3pQ5rS7tU9vW1xY3zA5"

    @pytest.fixture
    def recorded_api(self) -> Iterator[RecordedGitHubApi]:
        api = RecordedGitHubApi()
        api.start()
        yield api
        api.stop()

    @pytest.fixture
    def adapter(self, recorded_api: RecordedGitHubApi) -> GitHubProjectAdapter:
        store = CredentialStore(environment={"HSCAFFOLD_GITHUB_TOKEN": self.TOKEN}, backend=StandInKeyring(), masks=[])
        client = GitHubApiClient(recorded_api.graphql_url, recorded_api.rest_url, store=store)
        config = ProjectManagementConfig.model_validate(
            {"tool": "github-projects", "site": recorded_api.site, "project": "Roadmap"}
        )
        mapping = ColumnMapping(
            backlog="Backlog", ready="Ready", planned="Planned", running="Running", in_review="In review", done="Done"
        )
        return GitHubProjectAdapter(project=config, mapping=mapping, client=client)

    def a_ticket(self, adapter: GitHubProjectAdapter) -> str:
        item = asyncio.run(adapter.create_item(BoardItemKind.TICKET, "T1.01", "First ticket", "Body.", [], None))
        assert isinstance(item, BoardItem)
        assert item.tool_id is not None
        return item.tool_id

    def an_issue(self, nodes: List[Dict[str, JsonValue]]) -> Dict[str, JsonValue]:
        listed: List[JsonValue] = list(nodes)
        return {"id": "issue-1", "assignees": {"nodes": listed}}

    def test_an_issue_with_no_assignee_has_no_holder(self) -> None:
        assert GitHubAssignee().holder(self.an_issue([])) is None

    def test_the_holder_of_an_issue_is_its_assignee(self) -> None:
        holder = GitHubAssignee().holder(self.an_issue([{"id": "u-1", "login": "ada", "name": "Ada Lovelace"}]))

        assert holder == ToolAccount(id="u-1", display_name="Ada Lovelace")

    def test_a_holder_without_a_name_is_shown_by_its_login(self) -> None:
        holder = GitHubAssignee().holder(self.an_issue([{"id": "u-1", "login": "ada", "name": None}]))

        assert holder is not None
        assert holder.display_name == "ada"

    def test_the_holder_of_an_issue_with_several_assignees_is_the_first(self) -> None:
        nodes: List[Dict[str, JsonValue]] = [
            {"id": "u-1", "login": "ada", "name": "Ada"},
            {"id": "u-2", "login": "grace", "name": "Grace"},
        ]

        holder = GitHubAssignee().holder(self.an_issue(nodes))

        assert holder is not None
        assert holder.id == "u-1"

    def test_the_adapter_id_is_the_one_of_the_github_adapter(self) -> None:
        assert GitHubAssignee.ADAPTER_ID == GitHubProjectAdapter.ID

    def test_a_free_issue_is_assigned_to_the_account(
        self, adapter: GitHubProjectAdapter, recorded_api: RecordedGitHubApi
    ) -> None:
        item_id = self.a_ticket(adapter)

        assigned = asyncio.run(adapter.assign(item_id, self.ACCOUNT_A))

        assert isinstance(assigned, BoardItem)
        assert assigned.assignee is not None
        assert assigned.assignee.id == "account-a"
        assert recorded_api.issues()[0]["assignees"] == ["account-a"]

    def test_the_holder_assigning_again_changes_nothing(
        self, adapter: GitHubProjectAdapter, recorded_api: RecordedGitHubApi
    ) -> None:
        item_id = self.a_ticket(adapter)
        asyncio.run(adapter.assign(item_id, self.ACCOUNT_A))
        before = recorded_api.operations.count("AddAssignees")

        again = asyncio.run(adapter.assign(item_id, self.ACCOUNT_A))

        assert isinstance(again, BoardItem)
        assert again.assignee is not None
        assert again.assignee.id == "account-a"
        assert recorded_api.operations.count("AddAssignees") == before
        assert recorded_api.issues()[0]["assignees"] == ["account-a"]

    def test_another_account_cannot_take_a_held_issue(
        self, adapter: GitHubProjectAdapter, recorded_api: RecordedGitHubApi
    ) -> None:
        item_id = self.a_ticket(adapter)
        recorded_api.seed_assignee(item_id, "account-a")
        before = recorded_api.operations.count("AddAssignees")

        with pytest.raises(SEProjectToolClaimedError) as caught:
            asyncio.run(adapter.assign(item_id, self.ACCOUNT_B))

        assert caught.value.adapter_id == GitHubAssignee.ADAPTER_ID
        assert caught.value.operation == "assign"
        assert "Account A (account-a)" in str(caught.value)
        assert self.TOKEN not in str(caught.value)
        assert recorded_api.operations.count("AddAssignees") == before
        assert recorded_api.issues()[0]["assignees"] == ["account-a"]

    def test_the_assignee_of_a_free_item_is_none(self, adapter: GitHubProjectAdapter) -> None:
        item_id = self.a_ticket(adapter)

        assert asyncio.run(adapter.assignee(item_id)) is None

    def test_the_assignee_of_a_held_item_is_its_account(self, adapter: GitHubProjectAdapter) -> None:
        item_id = self.a_ticket(adapter)
        asyncio.run(adapter.assign(item_id, self.ACCOUNT_A))

        assert asyncio.run(adapter.assignee(item_id)) == self.ACCOUNT_A

    def test_unassign_frees_the_item(self, adapter: GitHubProjectAdapter, recorded_api: RecordedGitHubApi) -> None:
        item_id = self.a_ticket(adapter)
        asyncio.run(adapter.assign(item_id, self.ACCOUNT_A))

        assert asyncio.run(adapter.unassign(item_id)) is None

        assert recorded_api.issues()[0]["assignees"] == []
        assert asyncio.run(adapter.assignee(item_id)) is None

    def test_an_unknown_login_finds_no_account(self, adapter: GitHubProjectAdapter) -> None:
        assert asyncio.run(adapter.find_account("nobody")) is None

    def test_a_move_leaves_the_assignee_as_it_is(self, adapter: GitHubProjectAdapter) -> None:
        item_id = self.a_ticket(adapter)
        asyncio.run(adapter.assign(item_id, self.ACCOUNT_A))

        asyncio.run(adapter.move_item(item_id, TicketState.RUNNING))

        assert asyncio.run(adapter.assignee(item_id)) == self.ACCOUNT_A

    def test_an_update_leaves_the_assignee_as_it_is(self, adapter: GitHubProjectAdapter) -> None:
        item_id = self.a_ticket(adapter)
        asyncio.run(adapter.assign(item_id, self.ACCOUNT_A))

        asyncio.run(adapter.update_item(item_id, "T1.01: Renamed", "New body.", []))

        assert asyncio.run(adapter.assignee(item_id)) == self.ACCOUNT_A

    def test_a_close_leaves_the_assignee_as_it_is(self, adapter: GitHubProjectAdapter) -> None:
        item_id = self.a_ticket(adapter)
        asyncio.run(adapter.assign(item_id, self.ACCOUNT_A))

        asyncio.run(adapter.close_item(item_id))

        assert asyncio.run(adapter.assignee(item_id)) == self.ACCOUNT_A
