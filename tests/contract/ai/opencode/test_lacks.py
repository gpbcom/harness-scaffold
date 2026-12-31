from __future__ import annotations

# Standard library imports
import asyncio
from pathlib import Path
from typing import Optional

# Third-party imports
import pytest

# First-party imports
from hscaffold.extension.adapter.ai.opencode.opencode import OpenCodeAdapter
from hscaffold.extension.adapter.ai.tool import AiToolAdapter
from hscaffold.model.extension.adapter.ai.enums import AdapterCapability
from hscaffold.model.extension.adapter.ai.exception import SEAdapterHeadlessUnavailable
from hscaffold.model.extension.adapter.ai.lack.lack import Lack
from hscaffold.model.extension.adapter.ai.run.enums import AgentTier, AgentTool
from hscaffold.model.extension.adapter.ai.run.request.request import AgentRequest
from hscaffold.model.extension.catalog.enums import ReasoningLevel
from tests.contract.ai.contract import AiAdapterContract


class TestOpenCodeLacks:
    def _request(
        self, folder: Path, reasoning: Optional[ReasoningLevel] = None, max_turns: Optional[int] = None
    ) -> AgentRequest:
        return AgentRequest(
            task_id="K04",
            tier=AgentTier.MID,
            prompt="Do the work.",
            tools=[AgentTool.READ],
            worktree=str(folder),
            timeout_s=60,
            reasoning=reasoning,
            max_turns=max_turns,
        )

    def test_the_lacks_are_exactly_the_thirteen_capabilities_opencode_is_missing(self) -> None:
        capabilities = [lack.capability.value for lack in OpenCodeAdapter().lacks()]

        assert sorted(capabilities) == [
            "conversation",
            "hooks",
            "mcp-client",
            "notify",
            "plugin-bundle",
            "rate-limit-answer",
            "reasoning-levels",
            "scheduled-run",
            "skill-invocation",
            "skills",
            "structured-output",
            "tool-limits",
            "turn-limit",
        ]

    def test_the_five_default_desktop_lacks_end_the_list_and_the_profile_has_none(self) -> None:
        adapter = OpenCodeAdapter()

        assert adapter.lacks()[-5:] == [
            Lack(capability=capability, replacement=replacement, message=message.format(name=adapter.DISPLAY_NAME))
            for capability, replacement, message in AiToolAdapter.DESKTOP_LACKS
        ]
        assert [lack.capability.value for lack in adapter.lacks()[-5:]] == [
            "plugin-bundle",
            "mcp-client",
            "notify",
            "scheduled-run",
            "conversation",
        ]
        assert all("not documented" in lack.message for lack in adapter.lacks()[-5:])
        assert adapter.desktop_profile().has() == []

    def test_every_lack_names_what_replaces_it_and_says_what_is_missing(self) -> None:
        lacks = OpenCodeAdapter().lacks()

        assert lacks
        assert all(lack.replacement.strip() and lack.message.strip() for lack in lacks)

    def test_the_rate_limit_lack_says_what_replaces_the_answer_opencode_does_not_tell(self) -> None:
        found = [lack for lack in OpenCodeAdapter().lacks() if lack.capability == AdapterCapability.RATE_LIMIT_ANSWER]

        assert len(found) == 1
        assert found[0].replacement == "A rate-limited run ends as a failed run, and no hold is reported from the tool."
        assert found[0].message == (
            "OpenCode does not tell a rate-limit answer. "
            "A rate-limited run ends as a failed run, and no hold is reported from the tool."
        )

    def test_no_capability_is_both_implemented_and_lacking(self) -> None:
        lacking = {lack.capability for lack in OpenCodeAdapter().lacks()}

        assert not (set(OpenCodeAdapter.CAPABILITIES) & lacking)

    def test_no_capability_gap_is_left_unreported(self) -> None:
        assert OpenCodeAdapter().capability_gaps() == []

    def test_opencode_has_no_lack_of_its_own_in_ci(self) -> None:
        assert OpenCodeAdapter().ci_lacks() == []

    @pytest.mark.parametrize(
        ("reasoning", "max_turns", "capability"),
        [
            (ReasoningLevel.HIGH, None, AdapterCapability.REASONING_LEVELS),
            (None, 5, AdapterCapability.TURN_LIMIT),
        ],
    )
    def test_a_request_that_asks_for_what_is_missing_reports_it_with_its_replacement(
        self,
        reasoning: Optional[ReasoningLevel],
        max_turns: Optional[int],
        capability: AdapterCapability,
        tmp_path: Path,
    ) -> None:
        lacks = OpenCodeAdapter().lacks_for(self._request(tmp_path, reasoning, max_turns))

        found = [lack for lack in lacks if lack.capability == capability]
        assert len(found) == 1
        assert found[0].replacement.strip()
        assert found[0].message.strip()

    @pytest.mark.parametrize("provider", [None, "", "  "])
    def test_the_tiers_are_reported_as_lacking_when_no_provider_is_named(
        self, provider: Optional[str], tmp_path: Path
    ) -> None:
        lacks = OpenCodeAdapter(provider=provider).lacks_for(self._request(tmp_path))

        assert [lack.capability for lack in lacks] == [AdapterCapability.TIERS]
        assert lacks[0].replacement.strip()
        assert "OpenCode" in lacks[0].message

    def test_the_tiers_are_not_reported_as_lacking_when_a_provider_is_named(self, tmp_path: Path) -> None:
        assert OpenCodeAdapter(provider="anthropic").lacks_for(self._request(tmp_path)) == []

    def test_a_missing_opencode_is_reported_as_not_installed(self, tmp_path: Path) -> None:
        adapter = OpenCodeAdapter(executable=str(tmp_path / "nowhere" / "opencode"))

        availability = asyncio.run(adapter.check_available())

        assert availability.installed is False

    def test_a_headless_run_with_a_missing_opencode_is_refused_with_what_to_do(self, tmp_path: Path) -> None:
        adapter = OpenCodeAdapter(executable=str(tmp_path / "nowhere" / "opencode"))

        with pytest.raises(SEAdapterHeadlessUnavailable) as raised:
            adapter.headless_command(self._request(tmp_path))

        assert raised.value.adapter_id == "opencode"
        assert "OpenCode" in raised.value.action

    def test_the_contract_accepts_a_missing_opencode(self, tmp_path: Path) -> None:
        AiAdapterContract().check_missing_executable(OpenCodeAdapter, tmp_path)

    def test_the_contract_accepts_the_capabilities_of_opencode(self) -> None:
        AiAdapterContract().check_capabilities(OpenCodeAdapter())
