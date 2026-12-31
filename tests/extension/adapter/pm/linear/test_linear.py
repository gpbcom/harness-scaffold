from __future__ import annotations

# Standard library imports
from typing import Callable

# First-party imports
from hscaffold.core.credential.store import CredentialStore
from hscaffold.extension.adapter.lookup.lookup import AdapterLookup
from hscaffold.extension.adapter.pm.linear.client.client import LinearGraphqlClient
from hscaffold.extension.adapter.pm.linear.linear import LinearAdapter
from hscaffold.extension.adapter.pm.none.none import NoToolAdapter
from hscaffold.extension.adapter.pm.tool import ProjectToolAdapter
from hscaffold.extension.registry.registry import Registry
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.extension.adapter.pm.column.mapping.mapping import ColumnMapping
from hscaffold.model.extension.adapter.pm.enums import PmCapability
from hscaffold.model.extension.registry.enums import RegistryKind
from tests.core.credential.keyring.stand_in_keyring import StandInKeyring


def _mapping() -> ColumnMapping:
    return ColumnMapping(
        backlog="Backlog", ready="Ready", planned="Planned", running="Running", in_review="In review", done="Done"
    )


class TestLinearAdapter:
    def _client(self, keyring: StandInKeyring) -> LinearGraphqlClient:
        return LinearGraphqlClient(store=CredentialStore(environment={}, backend=keyring))

    def test_it_is_a_project_tool_adapter(self) -> None:
        assert issubclass(LinearAdapter, ProjectToolAdapter)

    def test_its_identity_is_linear(self) -> None:
        assert LinearAdapter.ID == "linear"
        assert LinearAdapter.DISPLAY_NAME == "Linear"

    def test_it_speaks_version_2_of_the_interface(self) -> None:
        assert LinearAdapter.INTERFACE_VERSION == "2"

    def test_it_needs_read_and_write_permissions(self) -> None:
        assert LinearAdapter.NEEDED_PERMISSIONS == ("read", "write")

    def test_it_declares_four_capabilities(self) -> None:
        expected = frozenset(
            {PmCapability.ASSIGNEES, PmCapability.BLOCKED_BY_LINKS, PmCapability.LABELS, PmCapability.PARENT_LINKS}
        )

        assert expected == LinearAdapter.CAPABILITIES

    def test_it_describes_itself_with_sorted_capabilities(self) -> None:
        description = LinearAdapter().describe()

        assert description.tool_id == "linear"
        assert description.interface_version == "2"
        assert [capability.value for capability in description.capabilities] == [
            "assignees",
            "blocked-by-links",
            "labels",
            "parent-links",
        ]

    def test_it_builds_with_no_network_and_no_credential(self) -> None:
        keyring = StandInKeyring()

        adapter = LinearAdapter(client=self._client(keyring))

        assert isinstance(adapter.client, LinearGraphqlClient)
        assert keyring.calls == []

    def test_it_builds_with_a_mapping_and_no_credential(self) -> None:
        keyring = StandInKeyring()
        mapping = _mapping()

        adapter = LinearAdapter(mapping=mapping, client=self._client(keyring))

        assert adapter.mapping == mapping
        assert keyring.calls == []

    def test_it_makes_its_own_client_when_given_none(self) -> None:
        assert isinstance(LinearAdapter().client, LinearGraphqlClient)

    def test_the_registry_finds_it_under_the_name_linear(self) -> None:
        registry = Registry(contracts=[ProjectToolAdapter.CONTRACT])

        assert registry.get(RegistryKind.PM_TOOL, "linear") is LinearAdapter
        assert "linear" in registry.names(RegistryKind.PM_TOOL)

    def test_the_lookup_builds_it_from_a_linear_configuration(
        self, harness_config_for: Callable[[str], HarnessConfig]
    ) -> None:
        adapter = AdapterLookup().project_tool(harness_config_for("linear"))

        assert isinstance(adapter, LinearAdapter)
        assert adapter.project is not None
        assert adapter.project.project == "DEMO"

    def test_the_lookup_still_builds_the_no_tool_adapter_for_none(
        self, harness_config_for: Callable[[str], HarnessConfig]
    ) -> None:
        assert isinstance(AdapterLookup().project_tool(harness_config_for("none")), NoToolAdapter)
