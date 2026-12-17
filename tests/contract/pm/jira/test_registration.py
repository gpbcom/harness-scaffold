from __future__ import annotations

# Third-party imports
from keyring.backends.null import Keyring

# First-party imports
from hscaffold.core.credential.store import CredentialStore
from hscaffold.extension.adapter.pm.jira.jira import JiraAdapter
from hscaffold.extension.adapter.pm.tool import ProjectToolAdapter
from hscaffold.extension.registry.registry import Registry
from hscaffold.model.extension.adapter.pm.enums import PmCapability
from hscaffold.model.extension.registry.enums import RegistryKind


class TestJiraRegistration:
    def _registry(self) -> Registry:
        return Registry(contracts=[ProjectToolAdapter.CONTRACT])

    def test_jira_is_registered_in_the_project_management_group(self) -> None:
        registry = self._registry()

        assert registry.get(RegistryKind.PM_TOOL, "jira") is JiraAdapter
        assert "jira" in registry.names(RegistryKind.PM_TOOL)

    def test_the_adapter_names_itself_jira(self) -> None:
        assert JiraAdapter.ID == "jira"
        assert JiraAdapter.DISPLAY_NAME == "Jira"

    def test_the_adapter_declares_the_six_capabilities(self) -> None:
        expected = frozenset(
            {
                PmCapability.ASSIGNEES,
                PmCapability.BLOCKED_BY_LINKS,
                PmCapability.LABELS,
                PmCapability.MILESTONES,
                PmCapability.PARENT_LINKS,
                PmCapability.TRANSITIONS,
            }
        )

        assert set(JiraAdapter.CAPABILITIES) == expected

    def test_describe_works_with_no_project_and_no_network(self) -> None:
        description = JiraAdapter(credentials=CredentialStore(environment={}, backend=Keyring())).describe()

        assert description.tool_id == "jira"
        assert set(description.capabilities) == set(JiraAdapter.CAPABILITIES)

    def test_constructing_the_adapter_reads_no_credential(self) -> None:
        store = CredentialStore(environment={}, backend=Keyring())

        adapter = JiraAdapter(credentials=store)

        assert adapter.ID == "jira"
