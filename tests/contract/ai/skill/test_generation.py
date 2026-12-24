from __future__ import annotations

import asyncio
import io
import json
from pathlib import Path
from typing import Dict, List, Set, Tuple

import pytest
import yaml
from pydantic import JsonValue

from hscaffold.core.config.file import HarnessConfigFile
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.skill.catalog.catalog import HarnessCommandCatalogFile
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.mode.mode import ModeProbe
from hscaffold.extension.adapter.ai.tool import AiToolAdapter
from hscaffold.extension.adapter.lookup.lookup import AdapterLookup
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.module.lifecycle.root.roots import ScopeRoots
from hscaffold.module.setup.generation.generation import SetupGeneration

TOOLS = ("claude-code", "codex", "gemini", "cursor", "antigravity", "agents-md")
Generated = Tuple[Path, Dict[str, AiToolAdapter], Set[str]]


class TestGeneration:
    @pytest.fixture(scope="class")
    def generated(self, tmp_path_factory: pytest.TempPathFactory) -> Generated:
        folder = tmp_path_factory.mktemp("command-skills")
        roots = ScopeRoots(project=folder / "project", home=folder / "home")
        roots.project.mkdir()
        data: Dict[str, JsonValue] = {
            "project": {"name": "demo"},
            "languages": ["python"],
            "git": {"host": "github"},
            "project-management": {"tool": "none"},
            "ai-tools": [{"id": tool, "scope": "project"} for tool in TOOLS],
        }
        (roots.project / "harness.yaml").write_text(yaml.safe_dump(data), encoding="utf-8")
        probe = ModeProbe(environment={"NO_COLOR": "1"}, stdout=io.StringIO())
        generation = SetupGeneration(roots, engine_version="1.2.3", console=TerminalConsole(probe=probe))
        assert asyncio.run(generation.generate()) == ExitCode.SUCCESS
        config = HarnessConfigFile().load(roots.project / "harness.yaml")
        adapters = {adapter.ID: adapter for adapter in AdapterLookup().ai_tools(config, AiToolScope.PROJECT, None)}
        manifest = json.loads((roots.project / ".hscaffold" / "manifest.json").read_text(encoding="utf-8"))
        return roots.project, adapters, {entry["path"] for entry in manifest["files"]}

    @pytest.mark.parametrize("tool", TOOLS)
    def test_every_person_command_has_its_managed_skill_in_the_folder_of_the_tool(
        self, generated: Generated, tool: str
    ) -> None:
        project, adapters, listed = generated
        adapter = adapters[tool]
        commands = HarnessCommandCatalogFile().read().person_commands()
        assert commands
        problems: List[str] = []
        for command in commands:
            paths = adapter.command_paths(command, AiToolScope.PROJECT)
            if not paths:
                problems.append(f"{command.name}: no path")
            for path in paths:
                file = project / path
                if not file.is_file():
                    problems.append(f"{path}: not written")
                elif command.line() not in file.read_text(encoding="utf-8"):
                    problems.append(f"{path}: does not run {command.line()!r}")
                if path not in listed:
                    problems.append(f"{path}: not in the manifest")
        assert problems == []
