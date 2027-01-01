from __future__ import annotations

# Standard library imports
import asyncio
import json
import logging
from pathlib import Path
from typing import Callable, Dict, List, Optional

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.engine.orchestrator.run.agent.exception import SEAgentOutputUnreadable
from hscaffold.engine.orchestrator.run.agent.factory.factory import AgentRunFactory
from hscaffold.engine.orchestrator.run.agent.request import AgentRunRequestBuilder
from hscaffold.extension.adapter.ai.opencode.opencode import OpenCodeAdapter
from hscaffold.extension.catalog.exception import SECatalogMissing
from hscaffold.extension.catalog.provider.provider import ProviderCatalogFile
from hscaffold.model.extension.adapter.ai.run.enums import AgentKind, AgentStatus, AgentTier, AgentTool
from hscaffold.model.extension.adapter.ai.run.request.request import AgentRequest
from hscaffold.model.extension.adapter.ai.run.result.result import AgentResult
from hscaffold.model.extension.catalog.enums import ReasoningLevel
from tests.contract.ai.contract import AiAdapterContract
from tests.contract.ai.opencode.stand_in import OpenCodeStandIn


class TestOpenCodeHeadless:
    PROMPT = "Do the work."
    CREDENTIAL = "stand-in-credential-0001"
    NO_PROVIDERS = [None, "", "  "]

    def _request(self, kind: AgentKind, worktree: Path) -> AgentRequest:
        return AgentRunRequestBuilder().build("K01", kind, self.PROMPT, str(worktree), 60)

    def _tool_request(
        self,
        worktree: Path,
        tools: List[AgentTool],
        tier: AgentTier = AgentTier.MID,
        reasoning: Optional[ReasoningLevel] = None,
    ) -> AgentRequest:
        return AgentRequest(
            task_id="K01",
            tier=tier,
            prompt=self.PROMPT,
            tools=tools,
            worktree=str(worktree),
            timeout_s=60,
            reasoning=reasoning,
        )

    def _run(self, adapter: OpenCodeAdapter, request: AgentRequest) -> AgentResult:
        run = AgentRunFactory(adapter, request).create()
        asyncio.run(run.execute())
        assert run.result is not None
        return run.result

    def _call(self, record: Path) -> Dict[str, JsonValue]:
        lines = record.read_text(encoding="utf-8").splitlines()
        assert len(lines) == 1
        entry: Dict[str, JsonValue] = json.loads(lines[0])
        return entry

    def _arguments(self, record: Path) -> List[str]:
        arguments = self._call(record)["arguments"]
        assert isinstance(arguments, list)
        return [str(argument) for argument in arguments]

    @pytest.mark.parametrize("kind", [AgentKind.PLANNER, AgentKind.IMPLEMENTER])
    def test_the_run_starts_with_run_in_json_and_ends_with_the_prompt_on_no_standard_input(
        self,
        opencode_adapter: Callable[[Optional[str]], OpenCodeAdapter],
        opencode_record: Path,
        opencode_worktree: Path,
        kind: AgentKind,
    ) -> None:
        request = self._request(kind, opencode_worktree)

        self._run(opencode_adapter("anthropic"), request)

        arguments = self._arguments(opencode_record)
        assert arguments[:3] == ["run", "--format", "json"]
        assert arguments[-1] == request.prompt
        assert self._call(opencode_record)["stdin"] == ""

    @pytest.mark.parametrize("level", list(ReasoningLevel))
    @pytest.mark.parametrize("tier", list(AgentTier))
    @pytest.mark.parametrize("provider", ["anthropic", "openai", "google"])
    def test_the_model_is_the_provider_and_the_model_of_the_tier_in_its_catalogue(
        self,
        opencode_adapter: Callable[[Optional[str]], OpenCodeAdapter],
        opencode_worktree: Path,
        provider: str,
        tier: AgentTier,
        level: ReasoningLevel,
    ) -> None:
        request = self._tool_request(opencode_worktree, [AgentTool.READ], tier, level)

        arguments = opencode_adapter(provider).headless_command(request).arguments

        model = ProviderCatalogFile().read(provider).tiers.model_for(tier)
        assert arguments[1:] == ["run", "--format", "json", "--model", f"{provider}/{model}", self.PROMPT]

    @pytest.mark.parametrize("provider", NO_PROVIDERS)
    @pytest.mark.parametrize("tier", list(AgentTier))
    def test_no_model_is_passed_when_no_provider_is_named(
        self,
        opencode_adapter: Callable[[Optional[str]], OpenCodeAdapter],
        opencode_worktree: Path,
        tier: AgentTier,
        provider: Optional[str],
    ) -> None:
        adapter = opencode_adapter(provider)

        command = adapter.headless_command(self._tool_request(opencode_worktree, [AgentTool.READ], tier))

        assert "--model" not in command.arguments
        assert adapter.model_for_tier(tier) == "default"

    @pytest.mark.parametrize("provider", NO_PROVIDERS)
    def test_a_run_with_no_provider_reports_that_the_tiers_are_lacking(
        self,
        opencode_adapter: Callable[[Optional[str]], OpenCodeAdapter],
        opencode_worktree: Path,
        provider: Optional[str],
    ) -> None:
        result = self._run(opencode_adapter(provider), self._request(AgentKind.IMPLEMENTER, opencode_worktree))

        assert "tiers" in {lack.capability.value for lack in result.lacks}

    def test_a_run_with_a_provider_reports_no_lack_of_tiers(
        self, opencode_adapter: Callable[[Optional[str]], OpenCodeAdapter], opencode_worktree: Path
    ) -> None:
        result = self._run(opencode_adapter("anthropic"), self._request(AgentKind.IMPLEMENTER, opencode_worktree))

        assert "tiers" not in {lack.capability.value for lack in result.lacks}

    @pytest.mark.parametrize(
        ("tools", "options"),
        [
            ([AgentTool.EDIT], ["--auto"]),
            ([AgentTool.WRITE], ["--auto"]),
            ([AgentTool.SHELL], ["--auto"]),
            (list(AgentTool), ["--auto"]),
            ([AgentTool.READ], []),
            ([AgentTool.READ, AgentTool.SEARCH], []),
        ],
    )
    def test_only_an_editing_request_is_approved_automatically_and_no_tool_list_is_passed(
        self,
        opencode_adapter: Callable[[Optional[str]], OpenCodeAdapter],
        opencode_worktree: Path,
        tools: List[AgentTool],
        options: List[str],
    ) -> None:
        command = opencode_adapter(None).headless_command(self._tool_request(opencode_worktree, tools))

        assert command.arguments[1:] == ["run", "--format", "json", *options, self.PROMPT]

    def test_the_command_adds_no_environment_and_works_in_the_worktree_of_the_request(
        self, opencode_adapter: Callable[[Optional[str]], OpenCodeAdapter], opencode_worktree: Path
    ) -> None:
        request = self._tool_request(opencode_worktree, [AgentTool.READ])

        command = opencode_adapter("openai").headless_command(request)

        assert command.environment == []
        assert command.working_folder == str(opencode_worktree)
        assert command.stdin_text == ""

    @pytest.mark.parametrize("kind", [AgentKind.PLANNER, AgentKind.IMPLEMENTER, AgentKind.DOC_WRITER])
    def test_the_answer_is_read_back_and_the_run_is_done(
        self,
        opencode_adapter: Callable[[Optional[str]], OpenCodeAdapter],
        opencode_worktree: Path,
        kind: AgentKind,
    ) -> None:
        result = self._run(opencode_adapter(None), self._request(kind, opencode_worktree))

        assert result.output.text == OpenCodeStandIn.ANSWER
        assert result.status == AgentStatus.DONE

    @pytest.mark.parametrize("mode", ["malformed", "nothing", "error"])
    def test_an_unreadable_answer_is_refused(
        self,
        opencode_adapter: Callable[[Optional[str]], OpenCodeAdapter],
        opencode_worktree: Path,
        monkeypatch: pytest.MonkeyPatch,
        mode: str,
    ) -> None:
        monkeypatch.setenv(OpenCodeStandIn.MODE_VARIABLE, mode)

        with pytest.raises(SEAgentOutputUnreadable):
            self._run(opencode_adapter(None), self._request(AgentKind.IMPLEMENTER, opencode_worktree))

    def test_a_provider_with_no_catalogue_is_refused(
        self, opencode_adapter: Callable[[Optional[str]], OpenCodeAdapter]
    ) -> None:
        with pytest.raises(SECatalogMissing):
            opencode_adapter("nowhere").model_for_tier(AgentTier.MID)

    def test_the_contract_accepts_the_headless_commands_of_opencode(
        self, an_agent_request: Callable[[AgentTier, List[AgentTool]], AgentRequest]
    ) -> None:
        AiAdapterContract().check_headless_commands(OpenCodeAdapter, an_agent_request)

    def test_a_credential_of_the_environment_reaches_no_argument_log_or_file(
        self,
        opencode_adapter: Callable[[Optional[str]], OpenCodeAdapter],
        opencode_record: Path,
        opencode_worktree: Path,
        monkeypatch: pytest.MonkeyPatch,
        caplog: pytest.LogCaptureFixture,
    ) -> None:
        monkeypatch.setenv("ANTHROPIC_API_KEY", self.CREDENTIAL)
        caplog.set_level(logging.DEBUG)
        adapter = opencode_adapter("anthropic")
        request = self._request(AgentKind.IMPLEMENTER, opencode_worktree)

        command = adapter.headless_command(request)
        self._run(adapter, request)

        assert all(self.CREDENTIAL not in argument for argument in command.arguments)
        assert all(self.CREDENTIAL not in f"{variable.name}={variable.value}" for variable in command.environment)
        assert all(self.CREDENTIAL not in argument for argument in self._arguments(opencode_record))
        assert caplog.records
        assert all(self.CREDENTIAL not in record.getMessage() for record in caplog.records)
        assert self.CREDENTIAL not in caplog.text
        files = [opencode_record, *(path for path in opencode_worktree.rglob("*") if path.is_file())]
        assert all(self.CREDENTIAL.encode("utf-8") not in path.read_bytes() for path in files)
