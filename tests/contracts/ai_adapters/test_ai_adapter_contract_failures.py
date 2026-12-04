from __future__ import annotations

# Standard library imports
from pathlib import Path

# Third-party imports
import pytest

# First-party imports
from hscaffold.models.ai_adapters.enums import AdapterCapability, FileKind
from hscaffold.models.ai_adapters.exceptions import SEAdapterScopeUnsupported
from hscaffold.models.config.ai_tools.enums import AiToolScope
from hscaffold.models.config.harness_config.harness_config import HarnessConfig
from tests.contracts.ai_adapters.ai_adapter_contract import AiAdapterContract
from tests.contracts.ai_adapters.fakes.fake_ai_tool_adapter import FakeAiToolAdapter
from tests.contracts.ai_adapters.fakes.project_only_ai_tool_adapter import ProjectOnlyAiToolAdapter
from tests.contracts.ai_adapters.fakes.silent_ai_tool_adapter import SilentAiToolAdapter


class TestAiAdapterContractFailures:
    def test_a_silent_adapter_fails_the_capability_check_naming_hooks(self) -> None:
        with pytest.raises(AssertionError) as caught:
            AiAdapterContract().check_capabilities(SilentAiToolAdapter())

        assert "silent-fake" in str(caught.value)
        assert "hooks" in str(caught.value)

    def test_a_project_only_adapter_refuses_the_global_scope_and_writes_nothing(
        self, harness_config: HarnessConfig, project_folder: Path, home_folder: Path
    ) -> None:
        adapter = ProjectOnlyAiToolAdapter()

        with pytest.raises(SEAdapterScopeUnsupported) as caught:
            adapter.files(harness_config, AiToolScope.GLOBAL)

        assert "global" in str(caught.value)
        assert "project" in str(caught.value)
        assert list(project_folder.iterdir()) == []
        assert list(home_folder.iterdir()) == []

    def test_a_project_only_adapter_still_passes_the_undeclared_scope_check(
        self, harness_config: HarnessConfig, project_folder: Path, home_folder: Path
    ) -> None:
        AiAdapterContract().check_undeclared_scope(
            ProjectOnlyAiToolAdapter(), harness_config, project_folder, home_folder
        )

    def test_the_fake_reports_the_lack_of_hooks_with_its_replacement(self) -> None:
        lacks = FakeAiToolAdapter().lacks()

        assert [lack.capability for lack in lacks] == [AdapterCapability.HOOKS]
        assert "format and check commands" in lacks[0].replacement
        assert lacks[0].message

    def test_the_fake_global_scope_holds_no_repository_only_kind(self) -> None:
        kinds = FakeAiToolAdapter().scope(AiToolScope.GLOBAL).kinds

        assert FileKind.RULE not in kinds
