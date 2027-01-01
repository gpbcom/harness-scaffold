from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import Callable, Dict

# Third-party imports
import pytest

# First-party imports
from hscaffold.engine.managed.render.render import AdapterFileRender
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.extension.adapter.ai.enums import FileKind
from tests.contract.ai.content.helpers import (
    ADAPTERS,
    SKILL_BODY,
    SKILL_DESCRIPTION,
    SKILL_NAME,
    rendered_files,
    skill_files,
)


class TestPackSkillContract:
    @pytest.mark.parametrize(
        ("adapter_name", "folder"),
        [
            ("claude", ".claude/skills"),
            ("codex", ".agents/skills"),
            ("gemini", ".gemini/skills"),
            ("cursor", ".cursor/skills"),
            ("antigravity", ".agents/skills"),
        ],
    )
    def test_the_skill_is_rendered_into_the_skills_folder_of_the_tool(
        self,
        adapter_name: str,
        folder: str,
        installed_root: Callable[[str, Dict[str, str]], Path],
        harness_config: HarnessConfig,
    ) -> None:
        root = installed_root("skill", skill_files())
        adapter = ADAPTERS[adapter_name]()
        path = f"{folder}/{SKILL_NAME}/SKILL.md"
        specs = AdapterFileRender(root).files(adapter, harness_config, AiToolScope.PROJECT)
        assert [spec.kind for spec in specs if spec.path == path] == [FileKind.SKILL]
        text = rendered_files(root, adapter, harness_config)[path]
        assert text.startswith("---\n")
        assert f"name: {SKILL_NAME}" in text
        assert SKILL_DESCRIPTION in text
        assert SKILL_BODY in text

    def test_a_tool_without_skills_is_given_no_skill_file(
        self, installed_root: Callable[[str, Dict[str, str]], Path], harness_config: HarnessConfig
    ) -> None:
        root = installed_root("skill", skill_files())
        files = rendered_files(root, ADAPTERS["opencode"](), harness_config)
        assert not [path for path in files if SKILL_NAME in path]
        assert not [path for path, text in files.items() if SKILL_BODY in text]
