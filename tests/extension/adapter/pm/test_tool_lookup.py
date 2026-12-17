from __future__ import annotations

# Standard library imports
import ast
import logging
from pathlib import Path
from typing import Callable, List, Optional

# Third-party imports
import pytest

# First-party imports
from hscaffold.extension.adapter.lookup.tool_lookup import PmToolLookup
from hscaffold.extension.adapter.pm.none.none import NoToolAdapter
from hscaffold.extension.adapter.pm.tool import ProjectToolAdapter
from hscaffold.extension.registry.entry_point import EntryPointScanner
from hscaffold.extension.registry.exception import SERegistryUnknownNameError
from hscaffold.extension.registry.registry import Registry
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.config.pm.enums import ProjectManagementTool
from hscaffold.model.extension.adapter.pm.column.mapping.mapping import ColumnMapping
from hscaffold.model.extension.registry.enums import RegistryKind
from tests.extension.adapter.pm.stub_pm_tool import StubPmToolAdapter
from tests.extension.registry.throw_away_package import ThrowAwayPackage


class TestPmToolLookup:
    SOURCE = (
        Path(__file__).resolve().parents[4]
        / "src"
        / "hscaffold"
        / "extension"
        / "adapter"
        / "lookup"
        / "tool_lookup.py"
    )

    def _registry(self, site: Path, install_package: Callable[[str], ThrowAwayPackage]) -> Registry:
        target = "tests.extension.adapter.pm.stub_pm_tool:StubPmToolAdapter"
        install_package("stub-pm").declare(RegistryKind.PM_TOOL.group, "jira", target).install()
        return Registry(contracts=[ProjectToolAdapter.CONTRACT], scanner=EntryPointScanner(paths=[str(site)]))

    def _mapping(self) -> ColumnMapping:
        return ColumnMapping(
            backlog="Backlog", ready="Ready", planned="Planned", running="Running", in_review="Review", done="Done"
        )

    def test_a_jira_config_gives_the_adapter_the_registry_holds_for_jira(
        self,
        site: Path,
        install_package: Callable[[str], ThrowAwayPackage],
        harness_config_for: Callable[[str], HarnessConfig],
    ) -> None:
        config = harness_config_for("jira")
        lookup = PmToolLookup(registry=self._registry(site, install_package))

        adapter = lookup.adapter(config)

        assert isinstance(adapter, StubPmToolAdapter)
        assert adapter.project == config.project_management
        assert adapter.mapping is None

    def test_the_mapping_given_reaches_the_adapter(
        self,
        site: Path,
        install_package: Callable[[str], ThrowAwayPackage],
        harness_config_for: Callable[[str], HarnessConfig],
    ) -> None:
        mapping = self._mapping()
        lookup = PmToolLookup(registry=self._registry(site, install_package))

        adapter = lookup.adapter(harness_config_for("jira"), mapping)

        assert adapter.mapping == mapping

    def test_a_tool_no_package_declares_is_refused_by_the_registry(
        self,
        site: Path,
        install_package: Callable[[str], ThrowAwayPackage],
        harness_config_for: Callable[[str], HarnessConfig],
    ) -> None:
        lookup = PmToolLookup(registry=self._registry(site, install_package))

        with pytest.raises(SERegistryUnknownNameError):
            lookup.adapter(harness_config_for("gitlab"))

    def test_the_default_registry_gives_the_no_tool_adapter_for_none(
        self, harness_config_for: Callable[[str], HarnessConfig]
    ) -> None:
        adapter = PmToolLookup().adapter(harness_config_for("none"))

        assert isinstance(adapter, NoToolAdapter)

    def test_the_lookup_names_no_tool_and_imports_no_tool_adapter(self) -> None:
        tree = ast.parse(self.SOURCE.read_text(encoding="utf-8"))
        values = {tool.value for tool in ProjectManagementTool}
        constants = [
            node.value for node in ast.walk(tree) if isinstance(node, ast.Constant) and isinstance(node.value, str)
        ]
        modules: List[str] = []
        for node in ast.walk(tree):
            if isinstance(node, ast.ImportFrom) and node.module:
                modules.append(node.module)
                modules.extend(f"{node.module}.{alias.name}" for alias in node.names)
            elif isinstance(node, ast.Import):
                modules.extend(alias.name for alias in node.names)
        forbidden = {f"hscaffold.extension.adapter.pm.{value.replace('-', '_')}" for value in values}

        assert [constant for constant in constants if constant in values] == []
        assert [
            module for module in modules if any(module == name or module.startswith(f"{name}.") for name in forbidden)
        ] == []

    def test_the_info_record_names_the_tool(
        self,
        site: Path,
        install_package: Callable[[str], ThrowAwayPackage],
        harness_config_for: Callable[[str], HarnessConfig],
        caplog: pytest.LogCaptureFixture,
    ) -> None:
        lookup = PmToolLookup(registry=self._registry(site, install_package))

        with caplog.at_level(logging.INFO):
            lookup.adapter(harness_config_for("jira"))

        messages: List[Optional[str]] = [
            record.getMessage() for record in caplog.records if record.levelno == logging.INFO
        ]
        assert any(message and "jira" in message for message in messages)
