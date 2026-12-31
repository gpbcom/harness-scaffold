from __future__ import annotations

# Standard library imports
from pathlib import Path

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.extension.adapter.ai.enums import AdapterCapability, FileKind
from hscaffold.model.extension.adapter.ai.exception import SEAdapterScopeUnsupported
from tests.contract.ai.contract import AiAdapterContract
from tests.contract.ai.fake.blind_ai_tool import BlindAiToolAdapter
from tests.contract.ai.fake.claim_ai_tool import ClaimAiToolAdapter
from tests.contract.ai.fake.project_only_ai_tool import ProjectOnlyAiToolAdapter
from tests.contract.ai.fake.silent_ai_tool import SilentAiToolAdapter
from tests.contract.ai.fake.tool import FakeAiToolAdapter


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

        assert [lack.capability for lack in lacks] == [
            AdapterCapability.HOOKS,
            AdapterCapability.RATE_LIMIT_ANSWER,
        ]
        assert "format and check commands" in lacks[0].replacement
        assert lacks[0].message

    def test_the_fake_reports_the_lack_of_the_rate_limit_answer_with_its_replacement(self) -> None:
        (lack,) = [
            lack for lack in FakeAiToolAdapter().lacks() if lack.capability == AdapterCapability.RATE_LIMIT_ANSWER
        ]

        assert lack.replacement == "A rate-limited run ends as a failed run, and no hold is reported from the tool."
        assert lack.message == f"Fake does not tell a rate-limit answer. {lack.replacement}"

    def test_an_adapter_without_the_rate_limit_lack_fails_the_capability_check_naming_it(self) -> None:
        with pytest.raises(AssertionError) as caught:
            AiAdapterContract().check_capabilities(BlindAiToolAdapter())

        assert "blind-fake" in str(caught.value)
        assert "rate-limit-answer" in str(caught.value)

    def test_an_adapter_that_neither_tells_nor_lists_the_rate_limit_answer_fails(self) -> None:
        with pytest.raises(AssertionError) as caught:
            AiAdapterContract().check_rate_limit(BlindAiToolAdapter())

        assert str(caught.value) == (
            "Adapter 'blind-fake': it neither tells a rate-limit answer nor lists the lack of rate-limit-answer."
        )

    def test_an_adapter_that_claims_a_rate_limit_answer_its_reader_cannot_tell_fails(self) -> None:
        with pytest.raises(AssertionError) as caught:
            AiAdapterContract().check_rate_limit(ClaimAiToolAdapter())

        assert "claim-fake" in str(caught.value)
        assert "rate-limit-answer" in str(caught.value)

    def test_the_fake_global_scope_holds_no_repository_only_kind(self) -> None:
        kinds = FakeAiToolAdapter().scope(AiToolScope.GLOBAL).kinds

        assert FileKind.RULE not in kinds
