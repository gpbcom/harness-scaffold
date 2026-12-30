from __future__ import annotations

# Standard library imports
from typing import List, Tuple

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.agent.pack.pack import AgentPackFile
from hscaffold.core.skill.pack.pack import SkillPackFile
from hscaffold.extension.adapter.ai.antigravity.antigravity import AntigravityAdapter
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.extension.adapter.ai.enums import FileKind
from hscaffold.model.extension.adapter.ai.file.spec.spec import FileSpec


class TestAntigravityAdapterFiles:
    PROJECT_ROWS = [
        (FileKind.INSTRUCTIONS, "AGENTS.md", "antigravity-instructions", False),
        (FileKind.RULE, ".agents/rules/hscaffold.md", "antigravity-rule-hscaffold", True),
        (FileKind.RULE, ".agents/rules.json", "antigravity-rules-index", True),
        (FileKind.HOOK, ".agents/hooks.json", "antigravity-hooks", True),
        (FileKind.SKELETON, ".agents/mcp_config.json", "antigravity-mcp-config", True),
    ]
    GLOBAL_ROWS = [
        (FileKind.INSTRUCTIONS, "AGENTS.md", "antigravity-instructions", False),
    ]

    def _specs(self, rows: List[Tuple[FileKind, str, str, bool]]) -> List[FileSpec]:
        return [
            FileSpec(kind=kind, path=path, template=template, template_version="1", repository_only=only)
            for kind, path, template, only in rows
        ]

    def _neutral(self, prefix: str) -> List[FileSpec]:
        agents = [
            (FileKind.AGENT, f"{prefix}agents/{kind.value}.md", f"agent/{kind.value}", False)
            for kind in AgentPackFile().read().kinds
        ]
        skills = [
            (FileKind.SKILL, f"{prefix}skills/{name}/SKILL.md", f"skill/{name}", False)
            for name in SkillPackFile().names()
        ]
        return self._specs(agents + skills)

    def _antigravity_config(self) -> HarnessConfig:
        return HarnessConfig.model_validate(
            {
                "project": {"name": "demo"},
                "languages": ["python"],
                "git": {"host": "github"},
                "project-management": {"tool": "none"},
                "ai-tools": [{"id": "antigravity", "scope": "project"}],
            }
        )

    def test_the_project_files_are_its_own_then_the_agents_skills_and_command_skills(
        self, harness_config: HarnessConfig
    ) -> None:
        specs = AntigravityAdapter().files(harness_config, AiToolScope.PROJECT)
        commands = AntigravityAdapter().command_files(AiToolScope.PROJECT)

        assert specs == self._specs(self.PROJECT_ROWS) + self._neutral(".agents/") + commands

    def test_only_the_rules_the_hooks_and_the_mcp_config_belong_to_one_repository(
        self, harness_config: HarnessConfig
    ) -> None:
        specs = AntigravityAdapter().files(harness_config, AiToolScope.PROJECT)

        assert [spec.path for spec in specs if spec.repository_only] == [
            ".agents/rules/hscaffold.md",
            ".agents/rules.json",
            ".agents/hooks.json",
            ".agents/mcp_config.json",
        ]

    def test_the_global_files_are_its_own_then_the_agents_skills_and_command_skills(
        self, harness_config: HarnessConfig
    ) -> None:
        specs = AntigravityAdapter().files(harness_config, AiToolScope.GLOBAL)
        commands = AntigravityAdapter().command_files(AiToolScope.GLOBAL)

        assert specs == self._specs(self.GLOBAL_ROWS) + self._neutral("") + commands

    def test_nothing_that_belongs_to_one_repository_goes_to_the_global_scope(
        self, harness_config: HarnessConfig
    ) -> None:
        specs = AntigravityAdapter().files(harness_config, AiToolScope.GLOBAL)

        assert not any(spec.repository_only for spec in specs)
        assert {spec.kind for spec in specs}.isdisjoint({FileKind.RULE, FileKind.HOOK, FileKind.SKELETON})

    @pytest.mark.parametrize("scope", [AiToolScope.PROJECT, AiToolScope.GLOBAL])
    def test_no_path_is_the_user_settings_or_the_old_tool_folder(
        self, scope: AiToolScope, harness_config: HarnessConfig
    ) -> None:
        for spec in AntigravityAdapter().files(harness_config, scope):
            assert not spec.path.endswith("settings.json")
            assert "antigravity-cli" not in spec.path

    @pytest.mark.parametrize("scope", [AiToolScope.PROJECT, AiToolScope.GLOBAL])
    def test_the_files_do_not_depend_on_the_config(self, scope: AiToolScope, harness_config: HarnessConfig) -> None:
        adapter = AntigravityAdapter()

        assert adapter.files(self._antigravity_config(), scope) == adapter.files(harness_config, scope)
