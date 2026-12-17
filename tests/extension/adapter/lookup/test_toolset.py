from __future__ import annotations

# Standard library imports
import sys
from pathlib import Path
from typing import List

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.core.config.file import HarnessConfigFile
from hscaffold.extension.adapter.lookup.toolset.toolset import Toolset
from hscaffold.extension.registry.entry_point import EntryPointScanner
from hscaffold.extension.registry.exception import SERegistryUnknownNameError
from hscaffold.extension.registry.registry import Registry
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.extension.registry.entry.entry import RegistryEntry
from hscaffold.model.extension.registry.enums import RegistryKind
from hscaffold.module.lifecycle.exception import SELifecycleAdapterInvalid
from tests.module.lifecycle import echo
from tests.module.lifecycle.echo import EchoAdapter
from tests.module.lifecycle.fixed_toolset import FixedToolset


class TestToolset:
    def _config(self, tools: List[JsonValue]) -> HarnessConfig:
        return HarnessConfigFile().validate(
            {
                "project": {"name": "demo"},
                "languages": ["python"],
                "git": {"host": "github"},
                "project-management": {"tool": "none"},
                "ai-tools": tools,
            }
        )

    def _toolset(self, tmp_path: Path) -> FixedToolset:
        adapters = {"claude-code": EchoAdapter(), "codex": EchoAdapter(), "gemini": EchoAdapter()}
        return FixedToolset(adapters, tmp_path)

    def test_scopes_is_the_chosen_scope_when_one_is_chosen(self, tmp_path: Path) -> None:
        config = self._config([{"id": "claude-code", "scope": "project"}])
        assert self._toolset(tmp_path).scopes(config, AiToolScope.GLOBAL) == [AiToolScope.GLOBAL]

    def test_scopes_lists_the_distinct_scopes_of_the_configuration_project_first(self, tmp_path: Path) -> None:
        config = self._config(
            [
                {"id": "codex", "scope": "global"},
                {"id": "claude-code", "scope": "project"},
                {"id": "gemini", "scope": "global"},
            ]
        )
        assert self._toolset(tmp_path).scopes(config, None) == [AiToolScope.PROJECT, AiToolScope.GLOBAL]

    def test_scopes_is_empty_when_no_tool_is_configured(self, tmp_path: Path) -> None:
        assert self._toolset(tmp_path).scopes(self._config([]), None) == []

    def test_adapters_keeps_the_tools_at_the_scope_in_configuration_order(self, tmp_path: Path) -> None:
        toolset = self._toolset(tmp_path)
        config = self._config(
            [
                {"id": "gemini", "scope": "project"},
                {"id": "codex", "scope": "global"},
                {"id": "claude-code", "scope": "project"},
            ]
        )
        found = toolset.adapters(config, AiToolScope.PROJECT, None)
        assert found == [toolset.given["gemini"], toolset.given["claude-code"]]

    def test_adapters_takes_every_configured_tool_when_a_scope_is_chosen(self, tmp_path: Path) -> None:
        toolset = self._toolset(tmp_path)
        config = self._config(
            [
                {"id": "codex", "scope": "global"},
                {"id": "claude-code", "scope": "project"},
            ]
        )
        found = toolset.adapters(config, AiToolScope.PROJECT, AiToolScope.PROJECT)
        assert found == [toolset.given["codex"], toolset.given["claude-code"]]

    def test_the_templates_folder_is_the_templates_folder_of_the_adapter_module(self) -> None:
        folder = Toolset().templates_folder(EchoAdapter())
        assert folder == Path(echo.__file__).parent / "templates"

    def test_a_class_that_is_no_adapter_is_refused(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        module = f"{tmp_path.name}_plain_tool"
        (tmp_path / f"{module}.py").write_text('class Plain:\n    INTERFACE_VERSION = "1"\n', encoding="utf-8")
        monkeypatch.syspath_prepend(str(tmp_path))
        registry = Registry(scanner=EntryPointScanner(paths=[str(tmp_path)]))
        registry.entries = {kind: [] for kind in RegistryKind}
        registry.entries[RegistryKind.AI_TOOL] = [
            RegistryEntry(
                kind=RegistryKind.AI_TOOL,
                name="claude-code",
                target=f"{module}:Plain",
                package="plain-tool",
                package_version="1.0.0",
            )
        ]
        try:
            with pytest.raises(SELifecycleAdapterInvalid):
                Toolset(registry=registry)._load("claude-code")
        finally:
            sys.modules.pop(module, None)

    def test_an_unknown_tool_is_refused_by_the_registry(self, tmp_path: Path) -> None:
        registry = Registry(scanner=EntryPointScanner(paths=[str(tmp_path)]))
        config = self._config([{"id": "claude-code", "scope": "project"}])
        with pytest.raises(SERegistryUnknownNameError):
            Toolset(registry=registry).adapters(config, AiToolScope.PROJECT, None)
