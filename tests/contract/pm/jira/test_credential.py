from __future__ import annotations

# Standard library imports
import asyncio
import logging
from typing import Callable, Dict, List, Optional, Union

# Third-party imports
import pytest
from keyring.backends.null import Keyring
from pydantic import BaseModel

# First-party imports
from hscaffold.core.credential.store import CredentialStore
from hscaffold.extension.adapter.pm.jira.jira import JiraAdapter
from hscaffold.extension.adapter.pm.tool import ProjectToolAdapter
from hscaffold.model.core.config.pm.config import ProjectManagementConfig
from hscaffold.model.core.config.pm.enums import ProjectManagementTool
from hscaffold.model.extension.adapter.pm.board.item.item import BoardItem
from hscaffold.model.extension.adapter.pm.column.mapping.mapping import ColumnMapping
from hscaffold.model.extension.adapter.pm.degradation.degradation import Degradation
from hscaffold.model.extension.adapter.pm.enums import BoardItemKind, FiledIssueKind, LinkKind, TicketState
from hscaffold.model.extension.adapter.pm.exception import SEProjectToolError, SEProjectToolUnauthorizedError
from hscaffold.model.extension.adapter.pm.tool.account.account import ToolAccount
from tests.contract.pm.jira.api.server import RecordedJiraApi


class TestJiraCredential:
    def _adapter(
        self,
        api: RecordedJiraApi,
        mapping: ColumnMapping,
        environment: Dict[str, str],
        backend: Optional[Keyring] = None,
    ) -> JiraAdapter:
        project = ProjectManagementConfig(tool=ProjectManagementTool.JIRA, site=api.site, project=RecordedJiraApi.KEY)
        store = CredentialStore(environment=environment, backend=backend, masks=[])
        return JiraAdapter(project=project, mapping=mapping, credentials=store)

    def _item(self, created: Union[BoardItem, Degradation]) -> BoardItem:
        assert isinstance(created, BoardItem)
        return created

    def test_the_token_read_from_the_variable_lets_every_call_through(
        self, jira_api: RecordedJiraApi, jira_mapping: ColumnMapping, jira_environment: Dict[str, str]
    ) -> None:
        adapter = self._adapter(jira_api, jira_mapping, jira_environment)

        assert asyncio.run(adapter.check_access()).account is not None
        assert asyncio.run(adapter.columns())
        assert asyncio.run(adapter.ensure_project()).name

    def test_the_constructor_reads_no_credential_and_makes_no_call(
        self, jira_api: RecordedJiraApi, jira_mapping: ColumnMapping
    ) -> None:
        self._adapter(jira_api, jira_mapping, {}, Keyring())

        assert jira_api.requests == []

    def test_no_variable_and_no_keyring_is_refused_naming_the_credential_and_the_command(
        self, jira_api: RecordedJiraApi, jira_mapping: ColumnMapping
    ) -> None:
        adapter = self._adapter(jira_api, jira_mapping, {}, Keyring())

        with pytest.raises(SEProjectToolUnauthorizedError) as caught:
            asyncio.run(adapter.read_item("HS-1"))

        assert "jira" in str(caught.value)
        assert "hscaffold credentials set jira" in str(caught.value)
        assert "HSCAFFOLD_JIRA_TOKEN" in str(caught.value)

    @pytest.mark.parametrize("value", ["onlyatokenwithoutcolon", ":secret-part-x", "someone@example.com:"])
    def test_a_value_that_is_not_an_email_and_a_token_is_refused_without_quoting_it(
        self, jira_api: RecordedJiraApi, jira_mapping: ColumnMapping, value: str
    ) -> None:
        adapter = self._adapter(jira_api, jira_mapping, {"HSCAFFOLD_JIRA_TOKEN": value}, Keyring())

        with pytest.raises(SEProjectToolUnauthorizedError) as caught:
            asyncio.run(adapter.read_item("HS-1"))

        assert "hscaffold credentials set jira" in str(caught.value)
        for part in value.split(":"):
            assert not part or part not in str(caught.value)

    def test_a_token_that_jira_refuses_is_refused_without_quoting_it(
        self, jira_api: RecordedJiraApi, jira_mapping: ColumnMapping
    ) -> None:
        environment = {"HSCAFFOLD_JIRA_TOKEN": "bot@example.com:a-token-jira-does-not-know"}
        adapter = self._adapter(jira_api, jira_mapping, environment)

        with pytest.raises(SEProjectToolUnauthorizedError) as caught:
            asyncio.run(adapter.read_item("HS-1"))

        assert "a-token-jira-does-not-know" not in str(caught.value)

    def test_check_access_gives_the_bot_and_every_permission_when_all_are_granted(
        self, jira_api: RecordedJiraApi, jira_mapping: ColumnMapping, jira_environment: Dict[str, str]
    ) -> None:
        check = asyncio.run(self._adapter(jira_api, jira_mapping, jira_environment).check_access())

        assert check.account is not None
        assert check.granted == check.needed == list(JiraAdapter.NEEDED)
        assert check.missing == []

    def test_check_access_names_the_permission_the_token_lacks(
        self,
        jira_api_with: Callable[..., RecordedJiraApi],
        jira_mapping: ColumnMapping,
        jira_environment: Dict[str, str],
    ) -> None:
        granted = [name for name in JiraAdapter.NEEDED if name != "LINK_ISSUES"]
        api = jira_api_with(granted=granted)

        check = asyncio.run(self._adapter(api, jira_mapping, jira_environment).check_access())

        assert check.missing == ["LINK_ISSUES"]

    def test_the_permissions_cover_every_operation_but_describe_within_the_needed_ones(self) -> None:
        operations = [name for name in ProjectToolAdapter.OPERATIONS if name != "describe"]

        assert sorted(JiraAdapter.PERMISSIONS) == sorted(operations)
        for operation in operations:
            assert JiraAdapter.PERMISSIONS[operation]
            assert set(JiraAdapter.PERMISSIONS[operation]) <= set(JiraAdapter.NEEDED)

    def test_a_refused_call_names_the_operation_and_the_permissions_it_needs(
        self,
        jira_api_with: Callable[..., RecordedJiraApi],
        jira_mapping: ColumnMapping,
        jira_environment: Dict[str, str],
    ) -> None:
        granted = [name for name in JiraAdapter.NEEDED if name != "LINK_ISSUES"]
        api = jira_api_with(workflow="linear", granted=granted)
        adapter = self._adapter(api, jira_mapping, jira_environment)
        first = self._item(asyncio.run(adapter.create_item(BoardItemKind.EPIC, "E1.1", "An epic", "Body", [], None)))
        second = self._item(
            asyncio.run(adapter.create_item(BoardItemKind.TICKET, "T1.01", "A ticket", "Body", [], None))
        )
        assert first.tool_id is not None
        assert second.tool_id is not None

        with pytest.raises(SEProjectToolUnauthorizedError) as caught:
            asyncio.run(adapter.link(LinkKind.BLOCKED_BY, second.tool_id, first.tool_id))

        text = f"{caught.value.message} {caught.value!s}"
        assert "403" in text
        assert "LINK_ISSUES" in text
        assert "link" in text
        assert RecordedJiraApi.TOKEN not in text
        assert RecordedJiraApi.EMAIL not in text

    def test_the_permissions_of_create_item_and_find_account_are_pinned(self) -> None:
        assert JiraAdapter.PERMISSIONS["create_item"] == (
            "ADMINISTER_PROJECTS",
            "BROWSE_PROJECTS",
            "CREATE_ISSUES",
            "RESOLVE_ISSUES",
        )
        assert JiraAdapter.PERMISSIONS["find_account"] == ("BROWSE_PROJECTS", "USER_PICKER")
        assert "USER_PICKER" in JiraAdapter.NEEDED
        assert list(JiraAdapter.NEEDED) == sorted(JiraAdapter.NEEDED)

    def test_a_full_run_leaks_neither_the_email_nor_the_token(
        self,
        jira_api_with: Callable[..., RecordedJiraApi],
        jira_mapping: ColumnMapping,
        jira_environment: Dict[str, str],
        caplog: pytest.LogCaptureFixture,
    ) -> None:
        api = jira_api_with(workflow="linear")
        adapter = self._adapter(api, jira_mapping, jira_environment)
        texts: List[str] = []
        caplog.set_level(logging.DEBUG, logger="")

        def keep(*models: Optional[BaseModel]) -> None:
            texts.extend(model.model_dump_json() for model in models if model is not None)

        keep(adapter.describe(), asyncio.run(adapter.check_access()), asyncio.run(adapter.ensure_project()))
        asyncio.run(adapter.columns())
        asyncio.run(adapter.check_columns(jira_mapping))
        asyncio.run(adapter.ensure_labels(["area"]))
        parent = self._item(
            asyncio.run(adapter.create_item(BoardItemKind.EPIC, "E1.1", "An epic", "Body", ["area"], "v1"))
        )
        child = self._item(
            asyncio.run(adapter.create_item(BoardItemKind.TICKET, "T1.01", "A ticket", "Body", [], None))
        )
        assert parent.tool_id is not None
        assert child.tool_id is not None
        keep(parent, child, asyncio.run(adapter.update_item(child.tool_id, "A ticket", "New body", ["more"])))
        keep(asyncio.run(adapter.read_item(child.tool_id)), *asyncio.run(adapter.list_items()))
        keep(asyncio.run(adapter.link(LinkKind.PARENT, child.tool_id, parent.tool_id)))
        keep(asyncio.run(adapter.link(LinkKind.BLOCKED_BY, child.tool_id, parent.tool_id)))
        keep(asyncio.run(adapter.move_item(child.tool_id, TicketState.RUNNING)))
        try:
            keep(asyncio.run(adapter.move_item(child.tool_id, TicketState.BACKLOG)))
        except SEProjectToolError as error:
            texts.append(str(error))
        keep(asyncio.run(adapter.close_item(child.tool_id)))
        asyncio.run(adapter.ensure_milestone("v2"))
        asyncio.run(adapter.close_milestone("v2"))
        keep(asyncio.run(adapter.assign(parent.tool_id, ToolAccount(id="account-a", display_name="Account A"))))
        asyncio.run(adapter.unassign(parent.tool_id))
        keep(asyncio.run(adapter.find_account("account-a")))
        asyncio.run(adapter.remove_label(child.tool_id, "more"))
        keep(asyncio.run(adapter.file_issue("A bug", "Body", ["bug"], "abc123", FiledIssueKind.BUG)))
        adapter.board_url()
        stranger = {"HSCAFFOLD_JIRA_TOKEN": "bot@example.com:not-the-token"}
        with pytest.raises(SEProjectToolUnauthorizedError) as caught:
            asyncio.run(self._adapter(api, jira_mapping, stranger).read_item(child.tool_id))
        texts.append(str(caught.value))
        texts.extend(record.getMessage() for record in caplog.records)

        assert caplog.records
        for text in texts:
            assert RecordedJiraApi.TOKEN not in text
            assert RecordedJiraApi.EMAIL not in text
