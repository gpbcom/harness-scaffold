from __future__ import annotations

import asyncio
from typing import Dict, Iterator, List, Optional, Union

import pytest
from pydantic import JsonValue

from hscaffold.core.credential.store import CredentialStore
from hscaffold.extension.adapter.pm.jira.assignee.assignee import JiraAssignee
from hscaffold.extension.adapter.pm.jira.jira import JiraAdapter
from hscaffold.model.core.config.pm.config import ProjectManagementConfig
from hscaffold.model.core.config.pm.enums import ProjectManagementTool
from hscaffold.model.extension.adapter.pm.board.item.item import BoardItem
from hscaffold.model.extension.adapter.pm.column.mapping.mapping import ColumnMapping
from hscaffold.model.extension.adapter.pm.degradation.degradation import Degradation
from hscaffold.model.extension.adapter.pm.enums import BoardItemKind, TicketState
from hscaffold.model.extension.adapter.pm.exception import SEProjectToolClaimedError
from hscaffold.model.extension.adapter.pm.tool.account.account import ToolAccount
from tests.contract.pm.jira.api.server import RecordedJiraApi


class TestJiraAssignee:
    @pytest.fixture(autouse=True)
    def no_proxy(self, monkeypatch: pytest.MonkeyPatch) -> None:
        for name in ("HTTP_PROXY", "HTTPS_PROXY", "ALL_PROXY", "http_proxy", "https_proxy", "all_proxy"):
            monkeypatch.delenv(name, raising=False)

    @pytest.fixture
    def api(self) -> Iterator[RecordedJiraApi]:
        stand_in = RecordedJiraApi()
        stand_in.start()
        yield stand_in
        stand_in.stop()

    @pytest.fixture
    def adapter(self, api: RecordedJiraApi) -> JiraAdapter:
        return JiraAdapter(
            project=ProjectManagementConfig(
                tool=ProjectManagementTool.JIRA,
                site=api.site,
                project=RecordedJiraApi.KEY,
            ),
            mapping=ColumnMapping(
                backlog="Backlog",
                ready="Selected for development",
                planned="Planned",
                running="In progress",
                in_review="In review",
                done="Done",
            ),
            credentials=CredentialStore(
                environment={"HSCAFFOLD_JIRA_TOKEN": "bot@example.com:jira-api-token-7c1e9a"}, masks=[]
            ),
        )

    def _item(self, result: Union[BoardItem, Degradation]) -> BoardItem:
        assert isinstance(result, BoardItem)
        return result

    def _ticket(self, adapter: JiraAdapter) -> str:
        item = self._item(
            asyncio.run(adapter.create_item(BoardItemKind.TICKET, "T4.10", "A title", "A body", ["hscaffold"], None))
        )
        assert item.tool_id is not None
        return item.tool_id

    def _account(self, adapter: JiraAdapter, handle: str) -> ToolAccount:
        account = asyncio.run(adapter.find_account(handle))
        assert account is not None
        return account

    def _assignee_of(self, api: RecordedJiraApi, key: str) -> JsonValue:
        fields = api.issues[key]["fields"]
        assert isinstance(fields, dict)
        return fields["assignee"]

    def _assignment_writes(self, api: RecordedJiraApi) -> List[str]:
        return [path for method, path, _ in api.requests if method == "PUT" and path.endswith("/assignee")]

    def test_an_issue_without_an_assignee_has_no_holder(self) -> None:
        assert JiraAssignee().holder({"key": "HS-1", "fields": {"assignee": None}}) is None

    def test_an_issue_without_an_assignee_field_has_no_holder(self) -> None:
        assert JiraAssignee().holder({"key": "HS-1", "fields": {}}) is None

    def test_an_issue_with_an_assignee_has_that_account_as_holder(self) -> None:
        issue: Dict[str, JsonValue] = {
            "key": "HS-1",
            "fields": {"assignee": {"accountId": "account-a", "displayName": "Account A"}},
        }
        holder = JiraAssignee().holder(issue)
        assert holder is not None
        assert holder.id == "account-a"
        assert holder.display_name == "Account A"

    def test_the_assignee_adapter_id_is_the_jira_adapter_id(self) -> None:
        assert JiraAssignee.ADAPTER_ID == JiraAdapter.ID

    def test_assigning_a_free_issue_makes_the_account_its_assignee(
        self, api: RecordedJiraApi, adapter: JiraAdapter
    ) -> None:
        key = self._ticket(adapter)
        account = self._account(adapter, "Account A")
        item = asyncio.run(adapter.assign(key, account))
        assert item.assignee is not None
        assert item.assignee.id == account.id
        assert self._assignment_writes(api) == [f"{RecordedJiraApi.PREFIX}/issue/{key}/assignee"]

    def test_assigning_by_the_holder_again_makes_no_write(self, api: RecordedJiraApi, adapter: JiraAdapter) -> None:
        key = self._ticket(adapter)
        account = self._account(adapter, "Account A")
        asyncio.run(adapter.assign(key, account))
        again = asyncio.run(adapter.assign(key, account))
        assert again.assignee is not None
        assert again.assignee.id == account.id
        assert len(self._assignment_writes(api)) == 1

    def test_assigning_while_another_account_holds_the_issue_is_refused_and_changes_nothing(
        self, api: RecordedJiraApi, adapter: JiraAdapter
    ) -> None:
        key = self._ticket(adapter)
        holder = self._account(adapter, "Account A")
        other = self._account(adapter, "Account B")
        asyncio.run(adapter.assign(key, holder))
        before = self._assignee_of(api, key)
        with pytest.raises(SEProjectToolClaimedError) as raised:
            asyncio.run(adapter.assign(key, other))
        message = str(raised.value)
        assert "Account A" in message
        assert "account-a" in message
        assert "jira-api-token" not in message
        assert "bot@example.com" not in message
        assert self._assignee_of(api, key) == before
        assert len(self._assignment_writes(api)) == 1

    def test_the_assignee_is_none_on_a_free_issue_and_the_account_once_assigned(self, adapter: JiraAdapter) -> None:
        key = self._ticket(adapter)
        account = self._account(adapter, "Account A")
        assert asyncio.run(adapter.assignee(key)) is None
        asyncio.run(adapter.assign(key, account))
        found = asyncio.run(adapter.assignee(key))
        assert isinstance(found, ToolAccount)
        assert found.id == account.id

    def test_unassigning_frees_the_issue(self, api: RecordedJiraApi, adapter: JiraAdapter) -> None:
        key = self._ticket(adapter)
        asyncio.run(adapter.assign(key, self._account(adapter, "Account A")))
        asyncio.run(adapter.unassign(key))
        assert self._assignee_of(api, key) is None
        assert asyncio.run(adapter.assignee(key)) is None

    def test_finding_an_account_that_matches_nobody_gives_none(self, adapter: JiraAdapter) -> None:
        assert asyncio.run(adapter.find_account("nobody at all")) is None

    def test_a_move_and_a_close_leave_the_assignee_as_it_is(self, adapter: JiraAdapter) -> None:
        key = self._ticket(adapter)
        account = self._account(adapter, "Account A")
        asyncio.run(adapter.assign(key, account))
        moved = asyncio.run(adapter.move_item(key, TicketState.RUNNING))
        assert moved.assignee is not None
        assert moved.assignee.id == account.id
        closed = asyncio.run(adapter.close_item(key))
        assert closed.assignee is not None
        assert closed.assignee.id == account.id

    def test_no_other_account_can_take_the_issue_after_a_close(self, adapter: JiraAdapter) -> None:
        key = self._ticket(adapter)
        asyncio.run(adapter.assign(key, self._account(adapter, "Account A")))
        asyncio.run(adapter.close_item(key))
        holder: Optional[Union[ToolAccount, Degradation]] = asyncio.run(adapter.assignee(key))
        assert isinstance(holder, ToolAccount)
        with pytest.raises(SEProjectToolClaimedError):
            asyncio.run(adapter.assign(key, self._account(adapter, "Account B")))
