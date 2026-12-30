from __future__ import annotations

# Standard library imports
import asyncio
import json
from pathlib import Path
from typing import Dict, List

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.engine.orchestrator.run.agent.exception import SEAgentOutputUnreadable
from hscaffold.engine.orchestrator.run.agent.factory.factory import AgentRunFactory
from hscaffold.engine.orchestrator.run.agent.request import AgentRunRequestBuilder
from hscaffold.extension.adapter.ai.tool import AiToolAdapter
from hscaffold.model.extension.adapter.ai.run.enums import AgentKind, AgentStatus, AgentTier
from hscaffold.model.extension.adapter.ai.run.request.request import AgentRequest
from hscaffold.model.extension.adapter.ai.run.result.result import AgentResult
from tests.contract.ai.headless.stand_in_tool import StandInTool


class TestHeadlessContract:
    PROMPT = "Do the work."
    INSTRUCTION = f"{PROMPT}\n\nTime limit: 60 seconds. Give your answer before you reach it."

    def _request(self, kind: AgentKind, worktree_folder: Path) -> AgentRequest:
        return AgentRunRequestBuilder().build("K01", kind, self.PROMPT, str(worktree_folder), 60)

    def _run(self, adapter: AiToolAdapter, request: AgentRequest) -> AgentResult:
        run = AgentRunFactory(adapter, request).create()
        asyncio.run(run.execute())
        assert run.result is not None
        return run.result

    def _calls(self, record_path: Path) -> List[Dict[str, JsonValue]]:
        lines = record_path.read_text(encoding="utf-8").splitlines()
        return [json.loads(line) for line in lines]

    def _arguments(self, record_path: Path) -> List[str]:
        calls = self._calls(record_path)
        assert len(calls) == 1
        arguments = calls[0]["arguments"]
        assert isinstance(arguments, list)
        return [str(argument) for argument in arguments]

    def _value_after(self, arguments: List[str], option: str) -> str:
        return arguments[arguments.index(option) + 1]

    def test_the_command_line_starts_with_the_tool_own_headless_arguments(
        self, headless_adapter: AiToolAdapter, tool_case: Dict[str, str], record_path: Path, worktree_folder: Path
    ) -> None:
        self._run(headless_adapter, self._request(AgentKind.IMPLEMENTER, worktree_folder))

        arguments = self._arguments(record_path)
        assert arguments[0] == tool_case["first"]
        if tool_case["id"] == "gemini":
            assert arguments[1] == self.INSTRUCTION

    def test_the_prompt_goes_where_the_tool_reads_it(
        self, headless_adapter: AiToolAdapter, tool_case: Dict[str, str], record_path: Path, worktree_folder: Path
    ) -> None:
        self._run(headless_adapter, self._request(AgentKind.IMPLEMENTER, worktree_folder))

        entry = self._calls(record_path)[0]
        on_stdin = tool_case["id"] != "gemini"
        assert entry["stdin"] == (self.INSTRUCTION if on_stdin else "")

    @pytest.mark.parametrize(
        ("kind", "tier"),
        [(AgentKind.PLANNER, AgentTier.STRONG), (AgentKind.IMPLEMENTER, AgentTier.MID)],
    )
    def test_the_model_of_the_requests_tier_follows_the_model_option(
        self,
        headless_adapter: AiToolAdapter,
        tool_case: Dict[str, str],
        record_path: Path,
        worktree_folder: Path,
        kind: AgentKind,
        tier: AgentTier,
    ) -> None:
        self._run(headless_adapter, self._request(kind, worktree_folder))

        arguments = self._arguments(record_path)
        if tool_case["model"] == "yes":
            assert self._value_after(arguments, "--model") == headless_adapter.model_for_tier(tier)
        else:
            assert "--model" not in arguments

    def test_a_read_only_kind_gets_only_the_reading_limit(
        self, headless_adapter: AiToolAdapter, tool_case: Dict[str, str], record_path: Path, worktree_folder: Path
    ) -> None:
        self._run(headless_adapter, self._request(AgentKind.PLANNER, worktree_folder))

        arguments = self._arguments(record_path)
        option = tool_case["limit-option"]
        if not option:
            assert not {"--allowedTools", "--allowed-tools", "--sandbox"} & set(arguments)
            return
        assert set(self._value_after(arguments, option).split(",")) == set(tool_case["read-only"].split(","))

    def test_an_editing_kind_gets_the_writing_limit(
        self, headless_adapter: AiToolAdapter, tool_case: Dict[str, str], record_path: Path, worktree_folder: Path
    ) -> None:
        self._run(headless_adapter, self._request(AgentKind.IMPLEMENTER, worktree_folder))

        arguments = self._arguments(record_path)
        option = tool_case["limit-option"]
        if not option:
            assert not {"--allowedTools", "--allowed-tools", "--sandbox"} & set(arguments)
            return
        assert set(self._value_after(arguments, option).split(",")) == set(tool_case["editing"].split(","))

    @pytest.mark.parametrize("kind", [AgentKind.PLANNER, AgentKind.IMPLEMENTER, AgentKind.DOC_WRITER])
    def test_the_answer_is_read_back_and_the_run_is_done(
        self, headless_adapter: AiToolAdapter, worktree_folder: Path, kind: AgentKind
    ) -> None:
        result = self._run(headless_adapter, self._request(kind, worktree_folder))

        assert result.output.text == StandInTool.ANSWER
        assert result.status == AgentStatus.DONE
        assert result.task_id == "K01"
        assert result.ended >= result.started

    def test_the_lacks_of_the_run_are_the_ones_of_the_tool(
        self, headless_adapter: AiToolAdapter, tool_case: Dict[str, str], worktree_folder: Path
    ) -> None:
        result = self._run(headless_adapter, self._request(AgentKind.IMPLEMENTER, worktree_folder))

        expected = {name for name in tool_case["lacks"].split(",") if name}
        assert {lack.capability.value for lack in result.lacks} == expected

    @pytest.mark.parametrize("mode", ["malformed", "nothing"])
    def test_an_unreadable_answer_is_refused(
        self,
        headless_adapter: AiToolAdapter,
        monkeypatch: pytest.MonkeyPatch,
        worktree_folder: Path,
        mode: str,
    ) -> None:
        monkeypatch.setenv(StandInTool.MODE_VARIABLE, mode)

        with pytest.raises(SEAgentOutputUnreadable):
            self._run(headless_adapter, self._request(AgentKind.IMPLEMENTER, worktree_folder))
