from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import Dict, List

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.engine.skill.check import CommandSkillCheck
from hscaffold.extension.adapter.lookup.lookup import AdapterLookup
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.skill.catalog.catalog import HarnessCommandCatalog
from hscaffold.model.core.skill.command.command import HarnessCommand
from hscaffold.model.core.skill.command.enums import CommandKind


@pytest.fixture
def harness_config() -> HarnessConfig:
    data: Dict[str, JsonValue] = {
        "project": {"name": "demo"},
        "languages": ["python"],
        "git": {"host": "github"},
        "project-management": {"tool": "none"},
        "ai-tools": [{"id": "claude-code", "scope": "project"}, {"id": "codex", "scope": "project"}],
    }
    return HarnessConfig.model_validate(data)


@pytest.fixture
def person_commands() -> List[HarnessCommand]:
    return [
        HarnessCommand(
            name="tickets-approve",
            words=["ticket", "approve"],
            arguments="<refs>",
            kind=CommandKind.PERSON,
            summary="Approve the plans of tickets.",
        ),
        HarnessCommand(
            name="board-release",
            words=["board", "release"],
            arguments="<ticket>",
            kind=CommandKind.PERSON,
            confirms=True,
            summary="Release the claim of a ticket.",
        ),
    ]


@pytest.fixture
def catalog(person_commands: List[HarnessCommand]) -> HarnessCommandCatalog:
    terminal = HarnessCommand(name="init", words=["init"], kind=CommandKind.TERMINAL, summary="Set up a project.")
    return HarnessCommandCatalog(commands=[*person_commands, terminal])


@pytest.fixture
def skill_check(catalog: HarnessCommandCatalog) -> CommandSkillCheck:
    return CommandSkillCheck(lookup=AdapterLookup(), catalog=catalog)


@pytest.fixture
def home_folder(tmp_path: Path) -> Path:
    folder = tmp_path / "home"
    folder.mkdir()
    return folder


@pytest.fixture
def project_folder(tmp_path: Path, harness_config: HarnessConfig, person_commands: List[HarnessCommand]) -> Path:
    folder = tmp_path / "project"
    folder.mkdir()
    for adapter in AdapterLookup().ai_tools(harness_config, AiToolScope.PROJECT, None):
        for command in person_commands:
            for path in adapter.command_paths(command, AiToolScope.PROJECT):
                target = folder / path
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_text(f"Run `{command.line()}` and show its output.\n", encoding="utf-8")
    return folder
