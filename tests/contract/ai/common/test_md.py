from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import Callable, List, Tuple

# Third-party imports
import pytest

# First-party imports
import hscaffold
from hscaffold.core.skill.pack.pack import SkillPackFile
from hscaffold.extension.adapter.ai.common.md import AgentsMdAdapter
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.extension.adapter.ai.enums import FileKind
from hscaffold.model.extension.adapter.ai.exception import (
    SEAdapterHeadlessUnavailable,
    SEAdapterScopeUnsupported,
    SEAdapterTierUnknown,
)
from hscaffold.model.extension.adapter.ai.run.enums import AgentTier, AgentTool
from hscaffold.model.extension.adapter.ai.run.request.request import AgentRequest
from tests.contract.ai.contract import AiAdapterContract


class TestAgentsMdAdapter:
    contract = AiAdapterContract()
    NAMES = tuple(SkillPackFile().names())

    def _command_names(self) -> List[str]:
        return [command.name for command in AgentsMdAdapter().commands().person_commands()]

    def _expected(self) -> List[Tuple[FileKind, str, str]]:
        found = [(FileKind.INSTRUCTIONS, "AGENTS.md", "agents-md-instructions")]
        for name in self.NAMES:
            found.append((FileKind.SKILL, f".agents/skills/{name}/SKILL.md", f"skill/{name}"))
        for name in self._command_names():
            found.append((FileKind.SKILL, f".agents/skills/{name}/SKILL.md", f"agents-md-command-{name}"))
        return found

    def _listed(self, adapter: AgentsMdAdapter, config: HarnessConfig) -> List[Tuple[FileKind, str, str]]:
        return [(spec.kind, spec.path, spec.template) for spec in adapter.files(config, AiToolScope.PROJECT)]

    def test_the_scopes_are_declared_and_match_the_description(self) -> None:
        self.contract.check_scopes(AgentsMdAdapter())

    def test_every_target_path_stays_inside_its_root(self) -> None:
        self.contract.check_target_paths(AgentsMdAdapter())

    def test_an_undeclared_scope_is_refused_and_writes_nothing(
        self, harness_config: HarnessConfig, project_folder: Path, home_folder: Path
    ) -> None:
        self.contract.check_undeclared_scope(AgentsMdAdapter(), harness_config, project_folder, home_folder)

    def test_nothing_of_one_repository_goes_to_the_global_scope(self, harness_config: HarnessConfig) -> None:
        self.contract.check_global_scope(AgentsMdAdapter(), harness_config)

    def test_no_capability_is_silently_missing(self) -> None:
        self.contract.check_capabilities(AgentsMdAdapter())

    def test_the_headless_command_is_refused_for_every_tier_and_agent(
        self, an_agent_request: Callable[[AgentTier, List[AgentTool]], AgentRequest]
    ) -> None:
        self.contract.check_headless_commands(AgentsMdAdapter, an_agent_request)

    def test_a_missing_executable_is_reported_as_not_installed(self, tmp_path: Path) -> None:
        self.contract.check_missing_executable(AgentsMdAdapter, tmp_path)

    def test_an_empty_folder_holds_no_instruction_file(self, tmp_path: Path) -> None:
        self.contract.check_instruction_files(AgentsMdAdapter(), tmp_path)

    def test_the_forbidden_actions_are_distinct_strings(self) -> None:
        self.contract.check_forbidden_actions(AgentsMdAdapter())

    def test_the_interface_version_is_one(self) -> None:
        self.contract.check_interface_version(AgentsMdAdapter())

    def test_the_project_files_are_the_instructions_then_the_skills(self, harness_config: HarnessConfig) -> None:
        assert self._listed(AgentsMdAdapter(), harness_config) == self._expected()

    def test_every_file_is_version_one_and_not_repository_only(self, harness_config: HarnessConfig) -> None:
        for spec in AgentsMdAdapter().files(harness_config, AiToolScope.PROJECT):
            assert spec.template_version == "1"
            assert spec.repository_only is False

    def test_the_global_scope_is_refused(self, harness_config: HarnessConfig) -> None:
        with pytest.raises(SEAdapterScopeUnsupported):
            AgentsMdAdapter().files(harness_config, AiToolScope.GLOBAL)

    def test_the_headless_command_is_unavailable(
        self, an_agent_request: Callable[[AgentTier, List[AgentTool]], AgentRequest]
    ) -> None:
        with pytest.raises(SEAdapterHeadlessUnavailable):
            AgentsMdAdapter().headless_command(an_agent_request(AgentTier.MID, [AgentTool.READ]))

    def test_the_model_of_a_tier_is_unknown(self) -> None:
        with pytest.raises(SEAdapterTierUnknown):
            AgentsMdAdapter().model_for_tier(AgentTier.MID)

    def test_the_templates_are_one_per_file_in_the_same_order(self, harness_config: HarnessConfig) -> None:
        adapter = AgentsMdAdapter()

        templates = adapter.templates()

        assert [template.id for template in templates] == [item[2] for item in self._expected()]
        assert {template.version for template in templates} == {"1"}

    def test_the_template_paths_are_below_the_folder_of_the_interface(self) -> None:
        root = Path(hscaffold.__file__).resolve().parent / "conf" / "templates" / "adapter" / "ai"
        folder = root / "common"

        paths = [template.path.resolve() for template in AgentsMdAdapter().templates()]

        expected = [folder / "AGENTS.md"] + [SkillPackFile().path(name).resolve() for name in self.NAMES]
        expected += [root / "command" / f"{name}.md" for name in self._command_names()]
        assert paths == expected

    def test_nothing_is_left_at_construction(self) -> None:
        assert AgentsMdAdapter().left_paths == frozenset()

    def test_a_left_instructions_file_is_gone_with_its_layout_and_the_skills_stay(
        self, harness_config: HarnessConfig
    ) -> None:
        adapter = AgentsMdAdapter()

        adapter.leave(["AGENTS.md"])

        assert self._listed(adapter, harness_config) == self._expected()[1:]
        assert adapter.rule_layout() is None

    def test_a_left_skill_is_the_only_file_gone(self, harness_config: HarnessConfig) -> None:
        adapter = AgentsMdAdapter()

        adapter.leave([".agents/skills/board/SKILL.md"])

        expected = [item for item in self._expected() if item[1] != ".agents/skills/board/SKILL.md"]
        assert self._listed(adapter, harness_config) == expected
        assert adapter.rule_layout() is not None

    def test_the_templates_stay_whatever_is_left(self) -> None:
        adapter = AgentsMdAdapter()
        before = [template.id for template in adapter.templates()]

        adapter.leave(["AGENTS.md", ".agents/skills/board/SKILL.md"])

        assert [template.id for template in adapter.templates()] == before

    def test_leaving_nothing_gives_every_file_back(self, harness_config: HarnessConfig) -> None:
        adapter = AgentsMdAdapter()
        adapter.leave(["AGENTS.md", ".agents/skills/board/SKILL.md"])

        adapter.leave([])

        assert self._listed(adapter, harness_config) == self._expected()
        assert adapter.rule_layout() is not None
