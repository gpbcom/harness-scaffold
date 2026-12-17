from __future__ import annotations

# Standard library imports
import asyncio
from pathlib import Path
from typing import Dict

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.engine.orchestrator.run.agent.exception import SEAgentUnavailable
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.extension.adapter.ai.run.enums import AgentKind, AgentTier, AgentTool
from hscaffold.module.ticket.agent.agent import TicketAgent
from hscaffold.module.ticket.exception import SETicketAgentAnswerInvalid, SETicketToolMissing
from tests.engine.orchestrator.run.agent.stand_in_ai_tool import StandInAiToolAdapter
from tests.module.ticket.agent.conftest import RecordingAdapter


class TestTicketAgent:
    VALUES = {"ticket": "T9.01", "topic": "TOPIC-MARKER"}

    def _ask(
        self,
        root: Path,
        adapter: StandInAiToolAdapter,
        config: HarnessConfig,
        template: Path,
        kind: AgentKind = AgentKind.PLANNER,
    ) -> Dict[str, JsonValue]:
        agent = TicketAgent(root, adapter)
        return asyncio.run(agent.ask(config, kind, "T9.01", template, dict(self.VALUES)))

    def test_the_json_object_the_agent_prints_is_returned(
        self, tmp_path: Path, config: HarnessConfig, template: Path
    ) -> None:
        adapter = StandInAiToolAdapter(script='print(\'{"status": "done", "title": "A title"}\')')
        answer = self._ask(tmp_path, adapter, config, template)
        assert answer == {"status": "done", "title": "A title"}

    def test_the_agent_receives_the_filled_template(
        self, tmp_path: Path, config: HarnessConfig, template: Path, echo_script: str
    ) -> None:
        answer = self._ask(tmp_path, StandInAiToolAdapter(script=echo_script), config, template)
        assert "Write the plan of T9.01 with TOPIC-MARKER." in str(answer["prompt"])

    @pytest.mark.parametrize(
        ("kind", "tier"),
        [(AgentKind.PLANNER, AgentTier.STRONG), (AgentKind.TICKET_WRITER, AgentTier.MID)],
    )
    def test_each_kind_runs_with_read_and_search_tools_on_its_own_tier(
        self, tmp_path: Path, config: HarnessConfig, template: Path, kind: AgentKind, tier: AgentTier
    ) -> None:
        adapter = RecordingAdapter()
        self._ask(tmp_path, adapter, config, template, kind)
        assert [(request.tier, request.tools) for request in adapter.requests] == [
            (tier, [AgentTool.READ, AgentTool.SEARCH])
        ]

    def test_the_worktree_of_the_run_is_the_project_root(
        self, tmp_path: Path, config: HarnessConfig, template: Path
    ) -> None:
        adapter = RecordingAdapter()
        self._ask(tmp_path, adapter, config, template)
        assert Path(adapter.requests[0].worktree).resolve() == tmp_path.resolve()

    def test_the_task_id_of_the_run_is_the_ticket_id(
        self, tmp_path: Path, config: HarnessConfig, template: Path
    ) -> None:
        adapter = RecordingAdapter()
        self._ask(tmp_path, adapter, config, template)
        assert adapter.requests[0].task_id == "T9.01"

    def test_an_answer_in_plain_text_is_refused(self, tmp_path: Path, config: HarnessConfig, template: Path) -> None:
        adapter = StandInAiToolAdapter(script="print('PLAIN-MARKER the plan is ready')")
        with pytest.raises(SETicketAgentAnswerInvalid) as raised:
            self._ask(tmp_path, adapter, config, template)
        assert "PLAIN-MARKER" not in f"{raised.value} {raised.value.cause} {raised.value.action}"

    @pytest.mark.parametrize("status", ["blocked", "failed"])
    def test_an_answer_that_is_not_done_is_refused_without_quoting_it(
        self, tmp_path: Path, config: HarnessConfig, template: Path, status: str
    ) -> None:
        adapter = StandInAiToolAdapter(script=f'print(\'{{"status": "{status}", "why": "SECRET-MARKER"}}\')')
        with pytest.raises(SETicketAgentAnswerInvalid) as raised:
            self._ask(tmp_path, adapter, config, template)
        assert "SECRET-MARKER" not in f"{raised.value} {raised.value.cause} {raised.value.action}"

    def test_no_tool_in_the_configuration_and_no_adapter_is_refused(
        self, tmp_path: Path, config_without_tools: HarnessConfig, template: Path
    ) -> None:
        agent = TicketAgent(tmp_path)
        with pytest.raises(SETicketToolMissing):
            asyncio.run(agent.ask(config_without_tools, AgentKind.PLANNER, "T9.01", template, dict(self.VALUES)))

    def test_the_adapter_given_is_the_one_used(self, tmp_path: Path, config: HarnessConfig) -> None:
        adapter = StandInAiToolAdapter()
        assert TicketAgent(tmp_path, adapter).adapter_for(config) is adapter

    def test_with_no_adapter_the_first_tool_of_the_configuration_is_loaded(
        self, tmp_path: Path, config_with_two_tools: HarnessConfig
    ) -> None:
        adapter = TicketAgent(tmp_path).adapter_for(config_with_two_tools)
        assert adapter.ID == "codex"

    def test_a_tool_that_is_not_installed_lets_the_unavailable_error_through(
        self, tmp_path: Path, config: HarnessConfig, template: Path
    ) -> None:
        adapter = StandInAiToolAdapter(executable="/nonexistent/stand-in-tool")
        with pytest.raises(SEAgentUnavailable):
            self._ask(tmp_path, adapter, config, template)
