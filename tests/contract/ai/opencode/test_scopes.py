from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import List

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.agent.pack.pack import AgentPackFile
from hscaffold.extension.adapter.ai.opencode.instruction.reader import OpenCodeInstructionReader
from hscaffold.extension.adapter.ai.opencode.opencode import OpenCodeAdapter
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.extension.adapter.ai.enums import AdapterCapability, FileKind
from hscaffold.model.extension.adapter.ai.exception import SEAdapterKindUnsupported
from hscaffold.model.extension.adapter.ai.file.spec.spec import FileSpec
from hscaffold.model.extension.adapter.ai.scope.spec.spec import ScopeSpec
from tests.contract.ai.contract import AiAdapterContract


class TestOpenCodeScopes:
    def _config(self) -> HarnessConfig:
        return HarnessConfig.model_validate(
            {
                "project": {"name": "demo"},
                "languages": ["python"],
                "git": {"host": "github"},
                "project-management": {"tool": "none"},
                "ai-tools": [{"id": "opencode", "scope": "project"}],
            }
        )

    def _spec(self, kind: FileKind, path: str, template: str, repository_only: bool = False) -> FileSpec:
        return FileSpec(
            kind=kind,
            path=path,
            template=template,
            template_version="1",
            repository_only=repository_only,
        )

    def _project(self) -> List[FileSpec]:
        return [
            self._spec(FileKind.INSTRUCTIONS, "AGENTS.md", "opencode-instructions"),
            self._spec(FileKind.PERMISSIONS, "opencode.json", "opencode-permissions", True),
            *(
                self._spec(FileKind.AGENT, f".opencode/agent/{kind.value}.md", f"agent/{kind.value}")
                for kind in AgentPackFile().read().kinds
            ),
        ]

    def test_the_description_names_the_tool_its_scopes_and_its_capabilities(self) -> None:
        description = OpenCodeAdapter().describe()

        assert description.id == "opencode"
        assert description.name == "OpenCode"
        assert description.scopes == [AiToolScope.PROJECT, AiToolScope.GLOBAL]
        assert description.capabilities == sorted(
            (
                AdapterCapability.INSTRUCTIONS,
                AdapterCapability.AGENTS,
                AdapterCapability.COMMANDS,
                AdapterCapability.PERMISSIONS,
                AdapterCapability.HEADLESS,
                AdapterCapability.TIERS,
            ),
            key=lambda capability: capability.value,
        )

    def test_the_scopes_are_the_project_one_then_the_global_one(self) -> None:
        assert OpenCodeAdapter().scopes() == [
            ScopeSpec(name=AiToolScope.PROJECT, root=".", kinds=list(OpenCodeAdapter.PROJECT_KINDS)),
            ScopeSpec(name=AiToolScope.GLOBAL, root="~/.config/opencode", kinds=list(OpenCodeAdapter.GLOBAL_KINDS)),
        ]

    @pytest.mark.parametrize(
        ("kind", "name", "scope", "expected"),
        [
            (FileKind.INSTRUCTIONS, "ignored", AiToolScope.PROJECT, "AGENTS.md"),
            (FileKind.AGENT, "planner", AiToolScope.PROJECT, ".opencode/agent/planner.md"),
            (FileKind.COMMAND, "ticket-plan", AiToolScope.PROJECT, ".opencode/command/ticket-plan.md"),
            (FileKind.PERMISSIONS, "ignored", AiToolScope.PROJECT, "opencode.json"),
            (FileKind.INSTRUCTIONS, "ignored", AiToolScope.GLOBAL, "AGENTS.md"),
            (FileKind.AGENT, "planner", AiToolScope.GLOBAL, "agent/planner.md"),
            (FileKind.COMMAND, "ticket-plan", AiToolScope.GLOBAL, "command/ticket-plan.md"),
        ],
    )
    def test_the_target_path_of_each_kind_at_each_scope(
        self, kind: FileKind, name: str, scope: AiToolScope, expected: str
    ) -> None:
        path = OpenCodeAdapter().target_path(kind, name, scope)

        assert path == expected
        assert "\\" not in path

    @pytest.mark.parametrize(
        ("scope", "kind"),
        [
            (AiToolScope.PROJECT, FileKind.RULE),
            (AiToolScope.PROJECT, FileKind.HOOK),
            (AiToolScope.PROJECT, FileKind.SKILL),
            (AiToolScope.PROJECT, FileKind.CI),
            (AiToolScope.PROJECT, FileKind.SKELETON),
            (AiToolScope.GLOBAL, FileKind.RULE),
            (AiToolScope.GLOBAL, FileKind.HOOK),
            (AiToolScope.GLOBAL, FileKind.SKILL),
            (AiToolScope.GLOBAL, FileKind.CI),
            (AiToolScope.GLOBAL, FileKind.SKELETON),
            (AiToolScope.GLOBAL, FileKind.PERMISSIONS),
        ],
    )
    def test_a_kind_the_scope_does_not_hold_is_refused(self, scope: AiToolScope, kind: FileKind) -> None:
        with pytest.raises(SEAdapterKindUnsupported) as raised:
            OpenCodeAdapter().target_path(kind, "name", scope)

        assert raised.value.adapter_id == "opencode"

    def test_the_project_files_are_the_templates_then_the_agent_and_the_command_files(self) -> None:
        adapter = OpenCodeAdapter()
        commands = adapter.rendered_commands()

        specs = adapter.files(self._config(), AiToolScope.PROJECT)

        project = self._project()
        assert specs[: len(project)] == project
        assert commands
        assert [(spec.kind, spec.path) for spec in specs[len(project) :]] == [
            (FileKind.COMMAND, f".opencode/command/{command.name}.md") for command in commands
        ]

    def test_the_global_files_hold_nothing_of_one_repository(self) -> None:
        specs = OpenCodeAdapter().files(self._config(), AiToolScope.GLOBAL)

        assert specs
        assert not any(spec.repository_only for spec in specs)
        assert not any(spec.path == "opencode.json" for spec in specs)

    def test_the_config_file_is_the_one_key_managed_path_and_no_folder_is_owned(self) -> None:
        adapter = OpenCodeAdapter()

        assert adapter.key_managed_paths(AiToolScope.PROJECT) == ["opencode.json"]
        assert adapter.tool_folders(AiToolScope.PROJECT) == []

    def test_the_instruction_files_are_agents_md_and_the_agents_sorted_and_nothing_is_written(
        self, tmp_path: Path
    ) -> None:
        agents = tmp_path / ".opencode" / "agent"
        agents.mkdir(parents=True)
        for path in (tmp_path / "AGENTS.md", agents / "planner.md", agents / "implementer.md", agents / "notes.txt"):
            path.write_text("text", encoding="utf-8")
        before = sorted(tmp_path.rglob("*"))

        found = OpenCodeAdapter().instruction_files(tmp_path)

        assert found == [tmp_path / "AGENTS.md", agents / "implementer.md", agents / "planner.md"]
        assert sorted(tmp_path.rglob("*")) == before

    def test_the_forbidden_actions_are_the_six_git_actions(self) -> None:
        assert OpenCodeAdapter().forbidden_actions() == [
            "git commit",
            "git merge",
            "git rebase",
            "git stash",
            "git reset",
            "git push",
        ]

    def test_there_is_no_rule_layout_or_hook_mapping_but_an_instruction_reader(self) -> None:
        adapter = OpenCodeAdapter()

        assert adapter.rule_layout() is None
        assert adapter.hook_mapping() is None
        assert isinstance(adapter.instruction_reader(), OpenCodeInstructionReader)

    def test_the_contract_accepts_the_scopes_of_opencode(self) -> None:
        AiAdapterContract().check_scopes(OpenCodeAdapter())

    def test_the_contract_accepts_the_target_paths_of_opencode(self) -> None:
        AiAdapterContract().check_target_paths(OpenCodeAdapter())

    def test_the_contract_accepts_the_global_scope_of_opencode(self) -> None:
        AiAdapterContract().check_global_scope(OpenCodeAdapter(), self._config())

    def test_the_contract_accepts_the_capabilities_of_opencode(self) -> None:
        AiAdapterContract().check_capabilities(OpenCodeAdapter())

    def test_the_contract_accepts_the_forbidden_actions_of_opencode(self) -> None:
        AiAdapterContract().check_forbidden_actions(OpenCodeAdapter())

    def test_the_contract_accepts_the_interface_version_of_opencode(self) -> None:
        AiAdapterContract().check_interface_version(OpenCodeAdapter())

    def test_the_contract_accepts_the_instruction_files_of_opencode(self, tmp_path: Path) -> None:
        AiAdapterContract().check_instruction_files(OpenCodeAdapter(), tmp_path)
