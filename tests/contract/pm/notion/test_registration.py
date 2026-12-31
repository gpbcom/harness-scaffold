from __future__ import annotations

# Standard library imports
from typing import Dict, List, Union

# First-party imports
from hscaffold.extension.adapter.lookup.lookup import AdapterLookup
from hscaffold.extension.adapter.pm.none.none import NoToolAdapter
from hscaffold.extension.adapter.pm.notion.notion import NotionAdapter
from hscaffold.extension.adapter.pm.tool import ProjectToolAdapter
from hscaffold.extension.registry.registry import Registry
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.extension.adapter.pm.enums import PmCapability
from hscaffold.model.extension.registry.enums import RegistryKind
from tests.contract.pm.notion.server.server import NotionStandIn


class TestNotionRegistration:
    @staticmethod
    def _config(management: Dict[str, str]) -> HarnessConfig:
        return HarnessConfig.model_validate(
            {
                "project": {"name": "demo"},
                "languages": ["python"],
                "git": {"host": "github"},
                "project-management": management,
                "ai-tools": [{"id": "claude-code", "scope": "project"}],
            }
        )

    def test_the_registry_holds_notion_under_the_pm_tool_group(self) -> None:
        registry = Registry(contracts=[ProjectToolAdapter.CONTRACT])

        assert registry.get(RegistryKind.PM_TOOL, "notion") is NotionAdapter
        assert "notion" in registry.names(RegistryKind.PM_TOOL)

    def test_the_notion_adapter_declares_interface_version_2(self) -> None:
        assert NotionAdapter.INTERFACE_VERSION == "2"

    def test_the_lookup_builds_a_notion_adapter_for_the_notion_tool(self) -> None:
        config = self._config({"tool": "notion", "project": NotionStandIn.DATABASE_ID})

        adapter = AdapterLookup().project_tool(config)

        assert isinstance(adapter, NotionAdapter)

    def test_the_lookup_still_builds_the_no_tool_adapter_for_none(self) -> None:
        adapter = AdapterLookup().project_tool(self._config({"tool": "none"}))

        assert isinstance(adapter, NoToolAdapter)

    def test_the_description_names_notion_its_version_and_five_capabilities(self) -> None:
        description = NotionAdapter().describe()
        expected: List[Union[PmCapability, str]] = [
            PmCapability.ASSIGNEES,
            PmCapability.BLOCKED_BY_LINKS,
            PmCapability.LABELS,
            PmCapability.PARENT_LINKS,
            PmCapability.TRANSITIONS,
        ]

        assert description.tool_id == "notion"
        assert description.interface_version == "2"
        assert sorted(description.capabilities) == sorted(expected)
        assert len(description.capabilities) == 5
