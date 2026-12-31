from __future__ import annotations

# Standard library imports
import asyncio
import logging
from pathlib import Path
from typing import Callable, ClassVar, Dict, List, Optional

# Third-party imports
import pytest
from pydantic import ValidationError

# First-party imports
from hscaffold.engine.managed.exception import SETemplateVariableMissing
from hscaffold.engine.orchestrator.routing.exception import SERoutingToolMissingError
from hscaffold.engine.orchestrator.run.agent.exception import (
    SEAgentNotDone,
    SEAgentOutputUnreadable,
    SEAgentUnavailable,
)
from hscaffold.engine.orchestrator.run.agent.request import AgentRunRequestBuilder
from hscaffold.engine.orchestrator.run.journal.call.call import CallJournal
from hscaffold.engine.orchestrator.worktree.scratch.exception import SEAgentWriteRefused
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.extension.adapter.ai.run.enums import AgentKind, AgentTier, AgentTool
from hscaffold.model.module.ticket.draft.draft import TicketDraft
from hscaffold.model.module.ticket.draft.exception import SETicketDraftInvalidDelivers
from hscaffold.module.ticket.agent.agent import TicketAgent
from hscaffold.module.ticket.exception import SETicketAgentAnswerInvalid, SETicketToolMissing
from tests.engine.orchestrator.run.agent.stand_in_ai_tool import StandInAiToolAdapter
from tests.module.ticket.agent.conftest import RecordingAdapter


class TestTicketAgent:
    VALUES: ClassVar[Dict[str, str]] = {"ticket": "T9.01", "topic": "TOPIC-MARKER"}
    DRAFT: ClassVar[str] = '{"delivers": "- The models.", "criteria": "- They validate."}'
    REFUSED: ClassVar[str] = '{"delivers": "", "criteria": "- They validate."}'
    FAILED: ClassVar[str] = '{"status": "failed"}'
    WRITE: ClassVar[str] = "Path('made-up.txt').write_text('x', encoding='utf-8')"

    def _ask(
        self,
        agent: TicketAgent,
        config: HarnessConfig,
        template: Path,
        kind: AgentKind = AgentKind.PLANNER,
        values: Optional[Dict[str, str]] = None,
    ) -> TicketDraft:
        given = dict(self.VALUES) if values is None else values
        return asyncio.run(agent.ask(config, kind, "T9.01", template, given, TicketDraft))

    def test_the_json_object_the_agent_prints_is_returned_as_the_model_asked_for(
        self, project: Path, agent_of: Callable[..., TicketAgent], config: HarnessConfig, template: Path
    ) -> None:
        answer = self._ask(agent_of(project, RecordingAdapter()), config, template)
        assert answer == TicketDraft(delivers="- The models.", criteria="- They validate.")

    def test_the_brief_of_the_agent_is_the_filled_template(
        self, project: Path, agent_of: Callable[..., TicketAgent], config: HarnessConfig, template: Path
    ) -> None:
        adapter = RecordingAdapter()
        self._ask(agent_of(project, adapter), config, template)
        timeout_s = AgentRunRequestBuilder().timeout_for(AgentKind.PLANNER)
        limit = AgentRunRequestBuilder.TIME_LIMIT_LINE.format(timeout_s=timeout_s)
        assert adapter.requests[0].prompt == f"Write the plan of T9.01 with TOPIC-MARKER.\n\n{limit}"

    def test_a_placeholder_with_no_value_is_refused_before_any_run(
        self, project: Path, agent_of: Callable[..., TicketAgent], config: HarnessConfig, template: Path
    ) -> None:
        adapter = RecordingAdapter()
        with pytest.raises(SETemplateVariableMissing):
            self._ask(agent_of(project, adapter), config, template, values={"ticket": "T9.01"})
        assert adapter.requests == []

    @pytest.mark.parametrize(
        ("kind", "tier"),
        [
            (AgentKind.PLANNER, AgentTier.STRONG),
            (AgentKind.REVIEWER, AgentTier.STRONG),
            (AgentKind.TICKET_WRITER, AgentTier.MID),
            (AgentKind.EXPLAINER, AgentTier.MID),
            (AgentKind.IMPLEMENTER, AgentTier.MID),
        ],
    )
    def test_each_kind_runs_as_itself_on_its_own_tier_with_read_and_search_tools_only(
        self,
        project: Path,
        agent_of: Callable[..., TicketAgent],
        config: HarnessConfig,
        template: Path,
        kind: AgentKind,
        tier: AgentTier,
    ) -> None:
        adapter = RecordingAdapter()
        self._ask(agent_of(project, adapter), config, template, kind)
        assert [(request.agent_kind, request.tier, request.tools) for request in adapter.requests] == [
            (kind, tier, [AgentTool.READ, AgentTool.SEARCH])
        ]

    def test_the_task_id_of_the_run_is_the_ticket_id(
        self, project: Path, agent_of: Callable[..., TicketAgent], config: HarnessConfig, template: Path
    ) -> None:
        adapter = RecordingAdapter()
        self._ask(agent_of(project, adapter), config, template)
        assert adapter.requests[0].task_id == "T9.01"

    @pytest.mark.parametrize("kind", [AgentKind.PLANNER, AgentKind.EXPLAINER])
    @pytest.mark.parametrize("reply", [DRAFT, FAILED], ids=["done", "failed"])
    def test_the_agent_works_in_a_throwaway_folder_that_is_gone_after_the_call(
        self,
        agent_of: Callable[..., TicketAgent],
        config: HarnessConfig,
        template: Path,
        script_of: Callable[..., str],
        folders_of_runs: Callable[[], List[Path]],
        git_of: Callable[..., str],
        git_project: Path,
        kind: AgentKind,
        reply: str,
    ) -> None:
        agent = agent_of(git_project, StandInAiToolAdapter(script=script_of(reply)))

        if reply == self.DRAFT:
            self._ask(agent, config, template, kind)
        else:
            with pytest.raises(SETicketAgentAnswerInvalid):
                self._ask(agent, config, template, kind)

        folders = folders_of_runs()
        assert folders
        for folder in folders:
            assert not folder.resolve().is_relative_to(git_project)
            assert not folder.exists()
        assert git_of(git_project, "status", "--porcelain") == ""

    @pytest.mark.parametrize("kind", [AgentKind.PLANNER, AgentKind.EXPLAINER])
    def test_an_agent_that_writes_a_file_has_its_answer_refused_and_the_project_is_unchanged(
        self,
        agent_of: Callable[..., TicketAgent],
        config: HarnessConfig,
        template: Path,
        script_of: Callable[..., str],
        folders_of_runs: Callable[[], List[Path]],
        git_of: Callable[..., str],
        git_project: Path,
        kind: AgentKind,
    ) -> None:
        agent = agent_of(git_project, StandInAiToolAdapter(script=script_of(self.DRAFT, before=self.WRITE)))

        with pytest.raises(SETicketAgentAnswerInvalid) as raised:
            self._ask(agent, config, template, kind)

        assert isinstance(raised.value.__cause__, SEAgentWriteRefused)
        assert raised.value.cause == f"The {kind.value} agent of T9.01 gave no usable answer."
        assert len(folders_of_runs()) == 1
        assert not (git_project / "made-up.txt").exists()
        assert git_of(git_project, "status", "--porcelain") == ""

    def test_a_refused_answer_is_asked_again_once_and_then_refused(
        self,
        project: Path,
        agent_of: Callable[..., TicketAgent],
        config: HarnessConfig,
        template: Path,
        script_of: Callable[..., str],
        folders_of_runs: Callable[[], List[Path]],
    ) -> None:
        agent = agent_of(project, StandInAiToolAdapter(script=script_of(self.REFUSED)))
        with pytest.raises(SETicketAgentAnswerInvalid):
            self._ask(agent, config, template)
        assert len(folders_of_runs()) == 2

    def test_a_second_answer_the_model_accepts_is_returned(
        self,
        project: Path,
        agent_of: Callable[..., TicketAgent],
        config: HarnessConfig,
        template: Path,
        script_of: Callable[..., str],
        folders_of_runs: Callable[[], List[Path]],
    ) -> None:
        agent = agent_of(project, StandInAiToolAdapter(script=script_of(self.REFUSED, self.DRAFT)))
        assert self._ask(agent, config, template).delivers == "- The models."
        assert len(folders_of_runs()) == 2

    def test_one_line_of_the_journal_holds_the_kind_and_the_ticket(
        self,
        project: Path,
        agent_of: Callable[..., TicketAgent],
        journal_of: Callable[[Path], CallJournal],
        config: HarnessConfig,
        template: Path,
    ) -> None:
        self._ask(agent_of(project, RecordingAdapter()), config, template, AgentKind.TICKET_WRITER)
        records = journal_of(project).read()
        assert [(record.kind, record.task, record.ticket) for record in records] == [
            (AgentKind.TICKET_WRITER, "T9.01", "T9.01")
        ]

    @pytest.mark.parametrize(
        "reply",
        [
            "PLAIN-MARKER the plan is ready",
            '{"status": "blocked", "why": "SECRET-MARKER"}',
            '{"status": "failed", "why": "SECRET-MARKER"}',
        ],
        ids=["plain-text", "blocked", "failed"],
    )
    def test_an_answer_that_is_not_done_is_refused_without_quoting_it(
        self,
        project: Path,
        agent_of: Callable[..., TicketAgent],
        config: HarnessConfig,
        template: Path,
        script_of: Callable[..., str],
        reply: str,
    ) -> None:
        agent = agent_of(project, StandInAiToolAdapter(script=script_of(reply)))
        with pytest.raises(SETicketAgentAnswerInvalid) as raised:
            self._ask(agent, config, template)
        assert isinstance(raised.value.__cause__, SEAgentNotDone)
        assert raised.value.cause == "The planner agent of T9.01 gave no usable answer."
        assert raised.value.action == "Run the command again, and check the AI tool."
        assert "MARKER" not in f"{raised.value} {raised.value.cause} {raised.value.action}"

    def test_an_answer_the_model_refuses_gives_the_cause_and_action_of_its_error(
        self, project: Path, agent_of: Callable[..., TicketAgent], config: HarnessConfig, template: Path
    ) -> None:
        adapter = StandInAiToolAdapter(script=f"print('{self.REFUSED}')")
        with pytest.raises(SETicketAgentAnswerInvalid) as raised:
            self._ask(agent_of(project, adapter), config, template)
        error = raised.value.__cause__
        assert isinstance(error, SETicketDraftInvalidDelivers)
        assert raised.value.cause == f"The {AgentKind.PLANNER.value} answer of T9.01 is refused: {error.cause}"
        assert raised.value.action == error.action

    @pytest.mark.parametrize(
        ("script", "field", "message"),
        [
            ('print(\'{"delivers": "SECRET-MARKER"}\')', "criteria", "Field required"),
            (
                'print(\'{"delivers": "d", "criteria": "c", "colour": "SECRET-MARKER"}\')',
                "colour",
                "Extra inputs are not permitted",
            ),
        ],
        ids=["a-missing-field", "an-unknown-key"],
    )
    def test_an_answer_pydantic_refuses_names_the_field_without_quoting_the_answer(
        self,
        project: Path,
        agent_of: Callable[..., TicketAgent],
        config: HarnessConfig,
        template: Path,
        script: str,
        field: str,
        message: str,
    ) -> None:
        with pytest.raises(SETicketAgentAnswerInvalid) as raised:
            self._ask(agent_of(project, StandInAiToolAdapter(script=script)), config, template)
        assert isinstance(raised.value.__cause__, ValidationError)
        assert raised.value.cause == f"The planner answer of T9.01 is refused in the field {field}: {message}."
        assert raised.value.action == "Run the command again."

    @pytest.mark.parametrize(
        ("script", "error_name"),
        [
            ('print(\'{"delivers": ["SECRET-MARKER"], "criteria": "c"}\')', "SETicketDraftInvalidDelivers"),
            ('print(\'{"delivers": "SECRET-MARKER"}\')', "ValidationError"),
        ],
        ids=["a-model-error", "a-pydantic-error"],
    )
    def test_a_refused_answer_is_logged_at_error_with_the_type_of_the_error_only(
        self,
        project: Path,
        agent_of: Callable[..., TicketAgent],
        config: HarnessConfig,
        template: Path,
        caplog: pytest.LogCaptureFixture,
        script: str,
        error_name: str,
    ) -> None:
        caplog.set_level(logging.DEBUG)
        with pytest.raises(SETicketAgentAnswerInvalid):
            self._ask(agent_of(project, StandInAiToolAdapter(script=script)), config, template)
        errors = [record for record in caplog.records if record.levelno == logging.ERROR]
        assert any(record.name == TicketAgent.__module__ and error_name in record.getMessage() for record in errors)
        assert all("SECRET-MARKER" not in record.getMessage() for record in errors)

    def test_no_tool_in_the_configuration_and_no_adapter_is_refused(
        self,
        project: Path,
        agent_of: Callable[..., TicketAgent],
        config_without_tools: HarnessConfig,
        template: Path,
    ) -> None:
        with pytest.raises(SETicketToolMissing) as raised:
            self._ask(agent_of(project), config_without_tools, template)
        assert raised.value.cause == "The configuration lists no AI tool."
        assert raised.value.action == "Add an AI tool to ai-tools in harness.yaml."
        assert isinstance(raised.value.__cause__, SERoutingToolMissingError)

    def test_the_adapter_given_is_the_one_used(
        self, project: Path, agent_of: Callable[..., TicketAgent], config: HarnessConfig
    ) -> None:
        adapter = StandInAiToolAdapter()
        assert agent_of(project, adapter).adapter_for(config) is adapter

    def test_with_no_adapter_the_first_tool_of_the_configuration_is_loaded(
        self, project: Path, agent_of: Callable[..., TicketAgent], config_with_two_tools: HarnessConfig
    ) -> None:
        assert agent_of(project).adapter_for(config_with_two_tools).ID == "codex"

    @pytest.mark.parametrize("kind", [AgentKind.PLANNER, AgentKind.EXPLAINER])
    def test_the_routing_maps_the_tool_of_the_kind_to_the_adapter_given(
        self,
        project: Path,
        agent_of: Callable[..., TicketAgent],
        config_with_two_tools: HarnessConfig,
        kind: AgentKind,
    ) -> None:
        adapter = StandInAiToolAdapter()
        routing = agent_of(project, adapter).routing_for(config_with_two_tools, kind)
        assert routing.tool_for(kind) == "codex"
        assert routing.adapter_for(kind) is adapter

    def test_the_routing_with_no_adapter_loads_the_tool_of_the_kind(
        self, project: Path, agent_of: Callable[..., TicketAgent], config_with_two_tools: HarnessConfig
    ) -> None:
        routing = agent_of(project).routing_for(config_with_two_tools, AgentKind.PLANNER)
        assert routing.adapter_for(AgentKind.PLANNER).ID == "codex"

    def test_a_tool_that_is_not_installed_lets_the_unavailable_error_through(
        self, project: Path, agent_of: Callable[..., TicketAgent], config: HarnessConfig, template: Path
    ) -> None:
        adapter = StandInAiToolAdapter(executable="/nonexistent/stand-in-tool")
        with pytest.raises(SEAgentUnavailable):
            self._ask(agent_of(project, adapter), config, template)

    def test_an_unreadable_output_lets_its_error_through(
        self, project: Path, agent_of: Callable[..., TicketAgent], config: HarnessConfig, template: Path
    ) -> None:
        with pytest.raises(SEAgentOutputUnreadable):
            self._ask(agent_of(project, StandInAiToolAdapter(script="pass")), config, template)
