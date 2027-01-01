from __future__ import annotations

# Standard library imports
import asyncio
import contextlib
import json
import logging
from pathlib import Path
from typing import Dict, List, Optional

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.engine.orchestrator.routing.exception import SERoutingError
from hscaffold.engine.orchestrator.routing.routing import AgentRouting
from hscaffold.engine.orchestrator.run.agent.exception import SEAgentRunError
from hscaffold.engine.orchestrator.run.journal.call.call import CallJournal
from hscaffold.engine.orchestrator.worktree.scratch.exception import SEAgentWriteRefused
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.extension.adapter.ai.run.enums import AgentKind
from hscaffold.model.module.setup.interview.panel.ask.ask import PanelAsk
from hscaffold.model.module.setup.interview.panel.brief.brief import PanelBriefs
from hscaffold.model.module.setup.interview.panel.brief.role.role import PanelRoleBriefs
from hscaffold.model.module.setup.interview.panel.brief.technique.technique import PanelTechniqueBriefs
from hscaffold.model.module.setup.interview.panel.enums import FacilitationTechnique, PanelRole
from hscaffold.model.module.setup.interview.panel.proposal.proposal import PanelProposal
from hscaffold.module.setup.interview.facilitation.agent.headless.headless import HeadlessProposalAgent
from hscaffold.module.setup.interview.facilitation.exception import SEFacilitationAgentFailed
from tests.module.setup.interview.facilitation.agent.headless.conftest import RecordingInterviewerAdapter


class TestHeadlessProposalAgent:
    ROLE_BRIEF = "ROLE-BRIEF-5521 look at the record as an analyst."
    TECHNIQUE_BRIEF = "TECHNIQUE-BRIEF-8830 brainstorm."
    RECORD_TEXT = "RECORD-TEXT-4417"

    def _briefs(self) -> PanelBriefs:
        return PanelBriefs(
            roles=PanelRoleBriefs(
                analyst=f"{PanelRole.ANALYST.value} {self.ROLE_BRIEF}",
                architect=f"{PanelRole.ARCHITECT.value} {self.ROLE_BRIEF}",
                product_manager=f"{PanelRole.PRODUCT_MANAGER.value} {self.ROLE_BRIEF}",
                product_owner=f"{PanelRole.PRODUCT_OWNER.value} {self.ROLE_BRIEF}",
                ux_designer=f"{PanelRole.UX_DESIGNER.value} {self.ROLE_BRIEF}",
            ),
            techniques=PanelTechniqueBriefs(
                advanced_elicitation=f"{FacilitationTechnique.ADVANCED_ELICITATION.value} {self.TECHNIQUE_BRIEF}",
                brainstorming=f"{FacilitationTechnique.BRAINSTORMING.value} {self.TECHNIQUE_BRIEF}",
                prfaq=f"{FacilitationTechnique.PRFAQ.value} {self.TECHNIQUE_BRIEF}",
                probe=f"{FacilitationTechnique.PROBE.value} {self.TECHNIQUE_BRIEF}",
            ),
        )

    def _item(self, question: str = "Which database?") -> Dict[str, JsonValue]:
        return {
            "question": question,
            "reason": "The record names none.",
            "options": [
                {"id": "a", "label": "SQLite", "recommended": True},
                {"id": "b", "label": "Postgres", "recommended": False},
            ],
        }

    def _script(self, payload: Dict[str, JsonValue], before: str = "") -> str:
        return f"{before}\nprint({json.dumps(payload)!r})"

    def _agent(
        self,
        config: HarnessConfig,
        project: Path,
        adapter: RecordingInterviewerAdapter,
        script: Optional[str] = None,
    ) -> HeadlessProposalAgent:
        adapter.script = script if script is not None else self._script({"proposals": []})
        routing = AgentRouting(config, adapters={"gemini": adapter})
        return HeadlessProposalAgent(project, config, self._briefs(), routing=routing, journal=CallJournal(project))

    def _role_ask(self, role: PanelRole = PanelRole.ARCHITECT) -> PanelAsk:
        return PanelAsk(role=role, topic_id="storage", record_text=self.RECORD_TEXT)

    def _technique_ask(self, technique: FacilitationTechnique = FacilitationTechnique.PROBE) -> PanelAsk:
        return PanelAsk(technique=technique, topic_id="storage", record_text=self.RECORD_TEXT)

    def _propose(self, agent: HeadlessProposalAgent, ask: Optional[PanelAsk] = None) -> List[PanelProposal]:
        return list(asyncio.run(agent.propose(ask if ask is not None else self._role_ask())))

    def _files_of(self, folder: Path) -> Dict[str, str]:
        return {
            path.relative_to(folder).as_posix(): path.read_text(encoding="utf-8")
            for path in folder.rglob("*")
            if path.is_file()
        }

    def test_the_constants_name_the_section_the_task_the_kind_and_the_action(self) -> None:
        assert HeadlessProposalAgent.BRIEFS_SECTION == "interview-briefs"
        assert HeadlessProposalAgent.TASK_ID == "interview-{author}"
        assert HeadlessProposalAgent.KIND is AgentKind.INTERVIEWER
        assert HeadlessProposalAgent.ACTION == "Check the AI coding tool, then ask again."

    def test_the_default_briefs_and_routing_come_from_the_shipped_settings_and_the_configuration(
        self, config: HarnessConfig, project: Path
    ) -> None:
        agent = HeadlessProposalAgent(project, config)
        assert all(agent.briefs.roles.brief_for_role(role) for role in PanelRole)
        assert all(agent.briefs.techniques.brief_for_technique(technique) for technique in FacilitationTechnique)
        assert isinstance(agent.routing, AgentRouting)
        assert agent.project_root == project

    def test_a_role_brief_holds_the_brief_of_the_role_the_topic_and_the_record(
        self, config: HarnessConfig, project: Path, adapter: RecordingInterviewerAdapter
    ) -> None:
        brief = self._agent(config, project, adapter).brief(self._role_ask(PanelRole.ANALYST))
        assert f"analyst {self.ROLE_BRIEF}" in brief
        assert "storage" in brief
        assert self.RECORD_TEXT in brief

    def test_a_technique_brief_holds_the_brief_of_the_technique_the_topic_and_the_record(
        self, config: HarnessConfig, project: Path, adapter: RecordingInterviewerAdapter
    ) -> None:
        agent = self._agent(config, project, adapter)
        brief = agent.brief(self._technique_ask(FacilitationTechnique.BRAINSTORMING))
        assert f"brainstorming {self.TECHNIQUE_BRIEF}" in brief
        assert "storage" in brief
        assert self.RECORD_TEXT in brief

    def test_an_ask_with_no_author_is_a_failure(
        self, config: HarnessConfig, project: Path, adapter: RecordingInterviewerAdapter
    ) -> None:
        ask = PanelAsk.model_construct(role=None, technique=None, topic_id="storage", record_text=self.RECORD_TEXT)
        with pytest.raises(SEFacilitationAgentFailed) as caught:
            self._agent(config, project, adapter).brief(ask)
        assert caught.value.cause == "The ask has no author."
        assert caught.value.action == HeadlessProposalAgent.ACTION

    @pytest.mark.parametrize(
        ("role", "technique", "task_id"),
        [
            (PanelRole.UX_DESIGNER, None, "interview-ux-designer"),
            (None, FacilitationTechnique.PRFAQ, "interview-prfaq"),
        ],
    )
    def test_the_request_is_that_of_an_interviewer_with_no_tools_named_after_the_author(
        self,
        config: HarnessConfig,
        project: Path,
        adapter: RecordingInterviewerAdapter,
        role: Optional[PanelRole],
        technique: Optional[FacilitationTechnique],
        task_id: str,
    ) -> None:
        ask = PanelAsk(role=role, technique=technique, topic_id="storage", record_text=self.RECORD_TEXT)
        self._propose(self._agent(config, project, adapter), ask)
        [request] = adapter.requests
        assert request.agent_kind is AgentKind.INTERVIEWER
        assert request.tools == []
        assert request.task_id == task_id
        assert self.RECORD_TEXT in request.prompt

    def test_the_agent_works_in_an_empty_folder_that_is_removed_afterwards(
        self, config: HarnessConfig, project: Path, adapter: RecordingInterviewerAdapter
    ) -> None:
        (project / "INTERVIEW.md").write_text(self.RECORD_TEXT, encoding="utf-8")
        script = self._script({"proposals": []}, before="import os\nassert os.listdir('.') == []")
        assert self._propose(self._agent(config, project, adapter, script)) == []
        [request] = adapter.requests
        folder = Path(request.worktree)
        assert not folder.resolve().is_relative_to(project)
        assert not folder.exists()

    def test_one_proposal_is_returned_per_question_in_order_for_a_role(
        self, config: HarnessConfig, project: Path, adapter: RecordingInterviewerAdapter
    ) -> None:
        script = self._script({"proposals": [self._item("First?"), self._item("Second?")]})
        proposals = self._propose(self._agent(config, project, adapter, script), self._role_ask(PanelRole.ANALYST))
        assert [proposal.question for proposal in proposals] == ["First?", "Second?"]
        assert {proposal.role for proposal in proposals} == {PanelRole.ANALYST}
        assert {proposal.technique for proposal in proposals} == {None}
        assert {proposal.topic_id for proposal in proposals} == {"storage"}

    def test_a_proposal_of_a_technique_carries_the_technique_the_reason_and_the_options(
        self, config: HarnessConfig, project: Path, adapter: RecordingInterviewerAdapter
    ) -> None:
        script = self._script({"proposals": [self._item()]})
        [proposal] = self._propose(self._agent(config, project, adapter, script), self._technique_ask())
        assert proposal.technique == FacilitationTechnique.PROBE
        assert proposal.role is None
        assert proposal.reason == "The record names none."
        assert [option.label for option in proposal.options] == ["SQLite", "Postgres"]

    def test_the_agent_proposes_and_writes_no_answer_in_the_project(
        self, config: HarnessConfig, project: Path, adapter: RecordingInterviewerAdapter
    ) -> None:
        (project / "INTERVIEW.md").write_text(self.RECORD_TEXT, encoding="utf-8")
        before = self._files_of(project)
        script = self._script({"proposals": [self._item()]})
        assert len(self._propose(self._agent(config, project, adapter, script))) == 1
        assert self._files_of(project) == before

    @pytest.mark.parametrize("payload", [{"other": []}, {"proposals": "none"}])
    def test_an_answer_with_no_list_of_proposals_is_asked_again_then_is_a_failure(
        self,
        config: HarnessConfig,
        project: Path,
        adapter: RecordingInterviewerAdapter,
        payload: Dict[str, JsonValue],
    ) -> None:
        agent = self._agent(config, project, adapter, self._script(payload))
        with pytest.raises(SEFacilitationAgentFailed) as caught:
            self._propose(agent)
        assert len(adapter.requests) == 2
        assert isinstance(caught.value.__cause__, SEAgentRunError)
        assert caught.value.cause == caught.value.__cause__.cause
        assert caught.value.action == HeadlessProposalAgent.ACTION

    def test_a_question_with_one_option_only_is_an_invalid_proposal(
        self, config: HarnessConfig, project: Path, adapter: RecordingInterviewerAdapter
    ) -> None:
        only: List[JsonValue] = [{"id": "a", "label": "Only", "recommended": True}]
        item: Dict[str, JsonValue] = {**self._item(), "options": only}
        agent = self._agent(config, project, adapter, self._script({"proposals": [item]}))
        with pytest.raises(SEFacilitationAgentFailed) as caught:
            self._propose(agent)
        assert caught.value.cause.startswith("A proposal is invalid: SE")
        assert caught.value.action == HeadlessProposalAgent.ACTION

    def test_a_failing_tool_is_a_failure(
        self, config: HarnessConfig, project: Path, adapter: RecordingInterviewerAdapter
    ) -> None:
        script = self._script({"proposals": [self._item()]}) + "\nraise SystemExit(1)"
        with pytest.raises(SEFacilitationAgentFailed) as caught:
            self._propose(self._agent(config, project, adapter, script))
        assert isinstance(caught.value.__cause__, SEAgentRunError)

    def test_a_missing_executable_is_a_failure_that_is_not_retried(
        self, config: HarnessConfig, project: Path, missing_adapter: RecordingInterviewerAdapter
    ) -> None:
        with pytest.raises(SEFacilitationAgentFailed):
            self._propose(self._agent(config, project, missing_adapter))
        [record] = CallJournal(project).read()
        assert record.attempts == 1

    def test_a_tool_with_no_adapter_is_a_failure(self, config: HarnessConfig, project: Path) -> None:
        agent = HeadlessProposalAgent(project, config, self._briefs(), routing=AgentRouting(config, adapters={}))
        with pytest.raises(SEFacilitationAgentFailed) as caught:
            self._propose(agent)
        assert isinstance(caught.value.__cause__, SERoutingError)

    def test_a_write_in_the_folder_is_a_failure(
        self, config: HarnessConfig, project: Path, adapter: RecordingInterviewerAdapter
    ) -> None:
        before = "from pathlib import Path\nPath('made-up.txt').write_text('x', encoding='utf-8')"
        agent = self._agent(config, project, adapter, self._script({"proposals": []}, before=before))
        with pytest.raises(SEFacilitationAgentFailed) as caught:
            self._propose(agent)
        assert isinstance(caught.value.__cause__, SEAgentWriteRefused)
        assert caught.value.action == HeadlessProposalAgent.ACTION

    @pytest.mark.parametrize(
        ("payload", "outcome"),
        [
            ({"proposals": []}, contextlib.nullcontext()),
            ({"other": []}, pytest.raises(SEFacilitationAgentFailed)),
        ],
    )
    def test_neither_the_prompt_nor_the_record_text_is_logged(
        self,
        config: HarnessConfig,
        project: Path,
        adapter: RecordingInterviewerAdapter,
        caplog: pytest.LogCaptureFixture,
        payload: Dict[str, JsonValue],
        outcome: contextlib.AbstractContextManager,
    ) -> None:
        caplog.set_level(logging.DEBUG)
        agent = self._agent(config, project, adapter, self._script(payload))
        with outcome:
            self._propose(agent)
        assert self.RECORD_TEXT not in caplog.text
        assert self.ROLE_BRIEF not in caplog.text
