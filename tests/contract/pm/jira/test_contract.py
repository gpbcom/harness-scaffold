from __future__ import annotations

# Standard library imports
from typing import Callable, Dict

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.credential.store import CredentialStore
from hscaffold.extension.adapter.pm.jira.jira import JiraAdapter
from hscaffold.model.core.config.pm.config import ProjectManagementConfig
from hscaffold.model.core.config.pm.enums import ProjectManagementTool
from hscaffold.model.extension.adapter.pm.column.mapping.mapping import ColumnMapping
from tests.contract.pm.contract import PmAdapterContract
from tests.contract.pm.jira.api.server import RecordedJiraApi

WORKFLOWS = ["open", "linear"]


class TestJiraContract:
    contract = PmAdapterContract()

    def _adapter(
        self,
        api: RecordedJiraApi,
        jira_mapping: ColumnMapping,
        jira_environment: Dict[str, str],
    ) -> JiraAdapter:
        project = ProjectManagementConfig(tool=ProjectManagementTool.JIRA, site=api.site, project=RecordedJiraApi.KEY)
        credentials = CredentialStore(environment=jira_environment, masks=[])
        return JiraAdapter(project=project, mapping=jira_mapping, credentials=credentials)

    @pytest.mark.parametrize("workflow", WORKFLOWS)
    def test_every_operation_is_present_callable_and_not_abstract(self, workflow: str) -> None:
        self.contract.check_operations(JiraAdapter)

    @pytest.mark.parametrize("workflow", WORKFLOWS)
    def test_the_interface_version_is_one_the_contract_accepts(
        self,
        workflow: str,
        jira_api_with: Callable[..., RecordedJiraApi],
        jira_mapping: ColumnMapping,
        jira_environment: Dict[str, str],
    ) -> None:
        api = jira_api_with(workflow=workflow)
        self.contract.check_interface_version(self._adapter(api, jira_mapping, jira_environment))

    @pytest.mark.parametrize("workflow", WORKFLOWS)
    def test_creating_one_roadmap_id_twice_gives_one_item(
        self,
        workflow: str,
        jira_api_with: Callable[..., RecordedJiraApi],
        jira_mapping: ColumnMapping,
        jira_environment: Dict[str, str],
    ) -> None:
        api = jira_api_with(workflow=workflow)
        self.contract.check_create_twice(self._adapter(api, jira_mapping, jira_environment))

    @pytest.mark.parametrize("workflow", WORKFLOWS)
    def test_each_kind_of_link_gives_a_link_or_a_degradation(
        self,
        workflow: str,
        jira_api_with: Callable[..., RecordedJiraApi],
        jira_mapping: ColumnMapping,
        jira_environment: Dict[str, str],
    ) -> None:
        api = jira_api_with(workflow=workflow)
        self.contract.check_link(self._adapter(api, jira_mapping, jira_environment))

    @pytest.mark.parametrize("workflow", WORKFLOWS)
    def test_a_move_puts_the_item_in_the_column_of_the_state(
        self,
        workflow: str,
        jira_api_with: Callable[..., RecordedJiraApi],
        jira_mapping: ColumnMapping,
        jira_environment: Dict[str, str],
    ) -> None:
        api = jira_api_with(workflow=workflow)
        self.contract.check_move_uses_mapping(self._adapter(api, jira_mapping, jira_environment))

    @pytest.mark.parametrize("workflow", WORKFLOWS)
    def test_the_assignee_survives_a_move_and_a_close(
        self,
        workflow: str,
        jira_api_with: Callable[..., RecordedJiraApi],
        jira_mapping: ColumnMapping,
        jira_environment: Dict[str, str],
    ) -> None:
        api = jira_api_with(workflow=workflow)
        self.contract.check_assignee(self._adapter(api, jira_mapping, jira_environment))

    @pytest.mark.parametrize("workflow", WORKFLOWS)
    def test_a_second_account_cannot_claim_an_item(
        self,
        workflow: str,
        jira_api_with: Callable[..., RecordedJiraApi],
        jira_mapping: ColumnMapping,
        jira_environment: Dict[str, str],
    ) -> None:
        api = jira_api_with(workflow=workflow)
        self.contract.check_second_claim(self._adapter(api, jira_mapping, jira_environment))

    @pytest.mark.parametrize("workflow", WORKFLOWS)
    def test_filing_one_fingerprint_twice_gives_one_issue(
        self,
        workflow: str,
        jira_api_with: Callable[..., RecordedJiraApi],
        jira_mapping: ColumnMapping,
        jira_environment: Dict[str, str],
    ) -> None:
        api = jira_api_with(workflow=workflow)
        self.contract.check_file_issue_twice(self._adapter(api, jira_mapping, jira_environment))

    @pytest.mark.parametrize("workflow", WORKFLOWS)
    def test_every_degradation_names_the_adapter_and_hides_no_declared_capability(
        self,
        workflow: str,
        jira_api_with: Callable[..., RecordedJiraApi],
        jira_mapping: ColumnMapping,
        jira_environment: Dict[str, str],
    ) -> None:
        api = jira_api_with(workflow=workflow)
        self.contract.check_degradations(self._adapter(api, jira_mapping, jira_environment))
