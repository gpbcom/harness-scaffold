from __future__ import annotations

# Standard library imports
import ast
from pathlib import Path
from typing import Callable, List

# First-party imports
from hscaffold.core.credential.store import CredentialStore
from hscaffold.extension.adapter.lookup.lookup import AdapterLookup
from hscaffold.extension.adapter.pm.none.none import NoToolAdapter
from hscaffold.extension.adapter.pm.shortcut.client.client import ShortcutRestClient
from hscaffold.extension.adapter.pm.shortcut.reader.reader import ShortcutStoryReader
from hscaffold.extension.adapter.pm.shortcut.shortcut import ShortcutAdapter
from hscaffold.extension.adapter.pm.tool import ProjectToolAdapter
from hscaffold.extension.registry.registry import Registry
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.config.pm.config import ProjectManagementConfig
from hscaffold.model.core.config.pm.enums import ProjectManagementTool
from hscaffold.model.extension.adapter.pm.column.mapping.mapping import ColumnMapping
from hscaffold.model.extension.adapter.pm.enums import PmCapability
from hscaffold.model.extension.registry.enums import RegistryKind
from tests.core.credential.keyring.stand_in_keyring import StandInKeyring


class TestShortcutAdapter:
    SOURCE = (
        Path(__file__).resolve().parents[5]
        / "src"
        / "hscaffold"
        / "extension"
        / "adapter"
        / "pm"
        / "shortcut"
        / "shortcut.py"
    )

    def _mapping(self) -> ColumnMapping:
        return ColumnMapping(
            backlog="Backlog", ready="Ready", planned="Planned", running="Running", in_review="In review", done="Done"
        )

    def _silent_client(self, keyring: StandInKeyring) -> ShortcutRestClient:
        store = CredentialStore(environment={}, backend=keyring, masks=[])
        return ShortcutRestClient(endpoint="http://127.0.0.1:1/api/v3", store=store, retry_wait_s=0.0)

    def test_the_adapter_declares_its_id_name_and_permissions(self) -> None:
        assert ShortcutAdapter.ID == "shortcut"
        assert ShortcutAdapter.DISPLAY_NAME == "Shortcut"
        assert ShortcutAdapter.NEEDED_PERMISSIONS == ("read", "write")

    def test_the_adapter_declares_interface_version_two(self) -> None:
        assert ShortcutAdapter.INTERFACE_VERSION == "2"

    def test_the_adapter_declares_its_link_names(self) -> None:
        assert ShortcutAdapter.EPIC_LINK == "epic"
        assert ShortcutAdapter.BLOCKS_LINK == "blocks"
        assert ShortcutAdapter.RELATES_LINK == "relates to"
        assert ShortcutAdapter.SELF_LINK == "none"

    def test_describe_gives_the_tool_the_version_and_the_five_capabilities_sorted_without_milestones(self) -> None:
        description = ShortcutAdapter().describe()

        assert description.tool_id == "shortcut"
        assert description.interface_version == "2"
        assert description.capabilities == [
            PmCapability.ASSIGNEES,
            PmCapability.BLOCKED_BY_LINKS,
            PmCapability.LABELS,
            PmCapability.PARENT_LINKS,
            PmCapability.TRANSITIONS,
        ]
        assert PmCapability.MILESTONES not in description.capabilities

    def test_the_constructor_builds_a_default_client_and_a_reader_with_the_mapping(self) -> None:
        mapping = self._mapping()

        adapter = ShortcutAdapter(mapping=mapping)

        assert isinstance(adapter.client, ShortcutRestClient)
        assert adapter.client.address == ShortcutRestClient.ENDPOINT
        assert isinstance(adapter.reader, ShortcutStoryReader)
        assert adapter.reader.mapping == mapping
        assert adapter.mapping == mapping
        assert adapter.project is None

    def test_the_constructor_keeps_the_client_it_is_given(self) -> None:
        client = self._silent_client(StandInKeyring())

        adapter = ShortcutAdapter(client=client)

        assert adapter.client is client

    def test_the_constructor_makes_no_call_and_reads_no_credential(self) -> None:
        keyring = StandInKeyring(failing=True)
        client = self._silent_client(keyring)

        ShortcutAdapter(
            project=ProjectManagementConfig(tool=ProjectManagementTool.SHORTCUT, project="eng"), client=client
        )

        assert keyring.calls == []

    def test_the_board_url_is_none_with_no_project_and_makes_no_call(self) -> None:
        keyring = StandInKeyring(failing=True)
        adapter = ShortcutAdapter(client=self._silent_client(keyring))

        assert adapter.board_url() is None
        assert keyring.calls == []

    def test_the_registry_finds_the_adapter_under_shortcut(self) -> None:
        registry = Registry(contracts=[ProjectToolAdapter.CONTRACT])

        assert registry.get(RegistryKind.PM_TOOL, "shortcut") is ShortcutAdapter

    def test_the_lookup_gives_a_shortcut_adapter_for_a_shortcut_project(
        self, harness_config_for: Callable[[str], HarnessConfig]
    ) -> None:
        config = harness_config_for("shortcut")

        adapter = AdapterLookup().project_tool(config)

        assert isinstance(adapter, ShortcutAdapter)
        assert adapter.project == config.project_management
        assert config.project_management.tool == ProjectManagementTool.SHORTCUT

    def test_the_lookup_still_gives_the_no_tool_adapter_for_a_project_not_on_shortcut(
        self, harness_config_for: Callable[[str], HarnessConfig]
    ) -> None:
        adapter = AdapterLookup().project_tool(harness_config_for("none"))

        assert isinstance(adapter, NoToolAdapter)

    def test_the_module_imports_no_other_adapter(self) -> None:
        tree = ast.parse(self.SOURCE.read_text(encoding="utf-8"))
        modules: List[str] = []
        for node in ast.walk(tree):
            if isinstance(node, ast.ImportFrom) and node.module:
                modules.append(node.module)
            elif isinstance(node, ast.Import):
                modules.extend(alias.name for alias in node.names)
        others = [
            module
            for module in modules
            if module.startswith("hscaffold.extension.adapter.")
            and module != "hscaffold.extension.adapter.pm.tool"
            and not module.startswith("hscaffold.extension.adapter.pm.shortcut")
        ]

        assert others == []
