from __future__ import annotations

# Standard library imports
from typing import Dict

# Third-party imports
from pydantic import JsonValue

# First-party imports
from hscaffold.extension.adapter.lookup.lookup import AdapterLookup
from hscaffold.extension.adapter.pm.tool import ProjectToolAdapter
from hscaffold.extension.adapter.pm.trello.trello import TrelloAdapter
from hscaffold.extension.registry.registry import Registry
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.extension.adapter.pm.column.mapping.mapping import ColumnMapping
from hscaffold.model.extension.registry.enums import RegistryKind
from tests.contract.pm.contract import PmAdapterContract


class TestTrelloRegistration:
    BOARD = "Harness roadmap"

    def _config(self) -> HarnessConfig:
        management: Dict[str, JsonValue] = {"tool": "trello", "project": self.BOARD}
        data: Dict[str, JsonValue] = {
            "project": {"name": "demo"},
            "languages": ["fake"],
            "git": {"host": "github"},
            "project-management": management,
            "ai-tools": [{"id": "claude-code", "scope": "project"}],
        }
        return HarnessConfig.model_validate(data)

    def test_the_registry_lists_trello_and_loads_its_adapter(self) -> None:
        registry = Registry(contracts=[ProjectToolAdapter.CONTRACT])

        assert "trello" in registry.names(RegistryKind.PM_TOOL)
        assert registry.get(RegistryKind.PM_TOOL, "trello") is TrelloAdapter

    def test_the_adapter_declares_interface_version_two(self) -> None:
        assert TrelloAdapter.INTERFACE_VERSION == "2"

    def test_a_trello_config_gives_a_trello_adapter_on_the_named_board(self) -> None:
        adapter = AdapterLookup().project_tool(self._config())

        assert isinstance(adapter, TrelloAdapter)
        assert adapter.project is not None
        assert adapter.project.project == self.BOARD
        assert adapter.reader.name == self.BOARD

    def test_the_contract_passes_with_no_board_set_and_no_network(self, column_mapping: ColumnMapping) -> None:
        PmAdapterContract().check_all(TrelloAdapter, column_mapping)
