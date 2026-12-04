from __future__ import annotations

# Standard library imports
import logging
from pathlib import Path
from typing import Dict

# Third-party imports
import pytest

# First-party imports
from hscaffold.adapters.ai.ai_tool_adapter import AiToolAdapter
from hscaffold.exceptions.enums import ExitCode
from hscaffold.models.agent_runs.enums import AgentTier
from hscaffold.models.agent_runs.requests.request import AgentRequest
from hscaffold.models.ai_adapters.enums import AdapterCapability, FileKind
from hscaffold.models.ai_adapters.exceptions import (
    SEAdapterHeadlessUnavailable,
    SEAdapterKindUnsupported,
    SEAdapterScopeUnsupported,
    SEAdapterTierUnknown,
)
from hscaffold.models.ai_adapters.file_specs.file_spec import FileSpec
from hscaffold.models.ai_adapters.lacks.lack import Lack
from hscaffold.models.ai_adapters.scope_specs.scope_spec import ScopeSpec
from hscaffold.models.config.ai_tools.enums import AiToolScope
from hscaffold.models.config.harness_config.harness_config import HarnessConfig
from tests.adapters.ai.no_headless_ai_tool_adapter import NoHeadlessAiToolAdapter
from tests.adapters.ai.stub_ai_tool_adapter import StubAiToolAdapter


def a_file(kind: FileKind, repository_only: bool = False) -> FileSpec:
    return FileSpec(
        kind=kind, path="docs/file.md", template="file.md", template_version="1", repository_only=repository_only
    )


class TestAiToolAdapter:
    def test_the_abstract_base_cannot_be_instantiated(self) -> None:
        with pytest.raises(TypeError):
            AiToolAdapter()  # type: ignore[abstract]

    def test_the_interface_version_is_one(self) -> None:
        assert AiToolAdapter.INTERFACE_VERSION == "1"

    def test_describe_is_built_from_the_id_the_name_the_scopes_and_the_sorted_capabilities(self) -> None:
        description = StubAiToolAdapter().describe()

        assert description.id == "stub"
        assert description.name == "Stub"
        assert description.scopes == [AiToolScope.PROJECT]
        assert description.capabilities == sorted(AdapterCapability, key=lambda capability: capability.value)

    def test_a_declared_scope_is_given_back(self) -> None:
        adapter = StubAiToolAdapter()

        assert adapter.scope(AiToolScope.PROJECT) == adapter.scopes()[0]

    @pytest.mark.parametrize("operation", ["scope", "target_path", "files"])
    def test_an_undeclared_scope_is_refused_and_nothing_is_written(
        self, operation: str, harness_config: HarnessConfig, tmp_path: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        adapter = StubAiToolAdapter()
        calls = {
            "scope": lambda: adapter.scope(AiToolScope.GLOBAL),
            "target_path": lambda: adapter.target_path(FileKind.INSTRUCTIONS, "main", AiToolScope.GLOBAL),
            "files": lambda: adapter.files(harness_config, AiToolScope.GLOBAL),
        }

        with caplog.at_level(logging.ERROR), pytest.raises(SEAdapterScopeUnsupported) as caught:
            calls[operation]()

        assert caught.value.adapter_id == "stub"
        assert "global" in str(caught.value)
        assert "project" in str(caught.value)
        assert caught.value.exit_code == ExitCode.USAGE
        assert list(tmp_path.iterdir()) == []
        assert any(record.levelno == logging.ERROR for record in caplog.records)

    def test_the_refusal_names_every_supported_scope(self) -> None:
        specs = [
            ScopeSpec(name=AiToolScope.PROJECT, root=".", kinds=[FileKind.INSTRUCTIONS]),
            ScopeSpec(name=AiToolScope.GLOBAL, root="home", kinds=[FileKind.INSTRUCTIONS]),
        ]
        adapter = StubAiToolAdapter(scope_specs=[specs[0]])

        with pytest.raises(SEAdapterScopeUnsupported) as caught:
            adapter.scope(AiToolScope.GLOBAL)

        assert "project" in str(caught.value)
        assert StubAiToolAdapter(scope_specs=specs).scope(AiToolScope.GLOBAL) == specs[1]

    def test_target_path_of_a_kind_outside_the_scope_is_refused(self) -> None:
        with pytest.raises(SEAdapterKindUnsupported) as caught:
            StubAiToolAdapter().target_path(FileKind.CI, "build", AiToolScope.PROJECT)

        assert caught.value.adapter_id == "stub"
        assert "ci" in str(caught.value)

    def test_target_path_turns_a_backslash_into_a_slash(self) -> None:
        adapter = StubAiToolAdapter(target="docs\\agents\\main.md")

        assert adapter.target_path(FileKind.AGENT, "main", AiToolScope.PROJECT) == "docs/agents/main.md"

    def test_files_of_a_kind_outside_the_scope_are_refused(self, harness_config: HarnessConfig) -> None:
        adapter = StubAiToolAdapter(file_specs=[a_file(FileKind.CI)])

        with pytest.raises(SEAdapterKindUnsupported) as caught:
            adapter.files(harness_config, AiToolScope.PROJECT)

        assert "ci" in str(caught.value)
        assert caught.value.adapter_id == "stub"

    def test_a_repository_only_file_at_the_global_scope_is_refused(self, harness_config: HarnessConfig) -> None:
        scope = ScopeSpec(name=AiToolScope.GLOBAL, root="home", kinds=[FileKind.INSTRUCTIONS])
        adapter = StubAiToolAdapter(scope_specs=[scope], file_specs=[a_file(FileKind.INSTRUCTIONS, True)])

        with pytest.raises(SEAdapterKindUnsupported) as caught:
            adapter.files(harness_config, AiToolScope.GLOBAL)

        assert "instructions" in str(caught.value)

    def test_files_of_the_declared_kinds_are_given_back(self, harness_config: HarnessConfig) -> None:
        specs = [a_file(FileKind.INSTRUCTIONS), a_file(FileKind.AGENT)]

        assert StubAiToolAdapter(file_specs=specs).files(harness_config, AiToolScope.PROJECT) == specs

    def test_capability_gaps_lists_a_capability_neither_provided_nor_reported(
        self, caplog: pytest.LogCaptureFixture
    ) -> None:
        adapter = NoHeadlessAiToolAdapter()

        with caplog.at_level(logging.WARNING):
            gaps = adapter.capability_gaps()

        assert gaps == [AdapterCapability.HEADLESS]
        assert any(record.levelno == logging.WARNING for record in caplog.records)

    def test_capability_gaps_is_empty_when_every_capability_is_accounted_for(self) -> None:
        lack = Lack(capability=AdapterCapability.HEADLESS, replacement="Run it by hand.", message="No headless mode.")

        assert NoHeadlessAiToolAdapter(lack_list=[lack]).capability_gaps() == []
        assert StubAiToolAdapter().capability_gaps() == []

    def test_a_missing_executable_is_reported_without_an_exception(self, missing_executable: str) -> None:
        availability = StubAiToolAdapter(executable=missing_executable).check_available()

        assert availability.installed is False
        assert availability.headless is False
        assert availability.version is None

    def test_a_present_executable_is_reported_with_its_version_and_headless(self, stand_in_executable: str) -> None:
        availability = StubAiToolAdapter(executable=stand_in_executable).check_available()

        assert availability.installed is True
        assert availability.version == "1.2.3"
        assert availability.headless is True

    def test_a_version_that_cannot_be_read_gives_no_version(self, stand_in_executable: str) -> None:
        availability = StubAiToolAdapter(executable=stand_in_executable, version_raises=True).check_available()

        assert availability.installed is True
        assert availability.version is None

    @pytest.mark.parametrize("tier", list(AgentTier))
    def test_a_tier_gives_its_model(self, tier: AgentTier) -> None:
        adapter = StubAiToolAdapter()

        assert adapter.model_for_tier(tier) == adapter.tier_models[tier]

    def test_a_tier_with_no_model_is_refused(self) -> None:
        adapter = StubAiToolAdapter(tier_models={AgentTier.STRONG: "big-model"})

        with pytest.raises(SEAdapterTierUnknown) as caught:
            adapter.model_for_tier(AgentTier.LIGHT)

        assert "light" in str(caught.value)
        assert "ai-tools[].tiers" in str(caught.value)
        assert caught.value.adapter_id == "stub"

    def test_a_tool_without_headless_cannot_build_a_headless_command(
        self, stand_in_executable: str, agent_request: AgentRequest
    ) -> None:
        with pytest.raises(SEAdapterHeadlessUnavailable) as caught:
            NoHeadlessAiToolAdapter(executable=stand_in_executable).headless_command(agent_request)

        assert caught.value.adapter_id == "stub"
        assert "stub" in str(caught.value).lower()

    def test_a_missing_executable_cannot_build_a_headless_command(
        self, missing_executable: str, agent_request: AgentRequest
    ) -> None:
        with pytest.raises(SEAdapterHeadlessUnavailable) as caught:
            StubAiToolAdapter(executable=missing_executable).headless_command(agent_request)

        assert caught.value.adapter_id == "stub"
        assert "stub" in str(caught.value).lower()

    @pytest.mark.parametrize("tier", list(AgentTier))
    def test_the_headless_command_receives_the_resolved_path_and_the_model_of_the_tier(
        self, tier: AgentTier, stand_in_executable: str, agent_request: AgentRequest
    ) -> None:
        adapter = StubAiToolAdapter(executable=stand_in_executable)
        request = agent_request.model_copy(update={"tier": tier})

        command = adapter.headless_command(request)

        received = adapter.received[0]
        models: Dict[AgentTier, str] = adapter.tier_models
        assert received["executable"] == stand_in_executable
        assert received["request"] == request
        assert received["model"] == models[tier]
        assert command.arguments == [stand_in_executable, models[tier]]
