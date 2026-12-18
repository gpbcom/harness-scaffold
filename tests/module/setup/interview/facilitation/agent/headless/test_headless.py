from __future__ import annotations

# Standard library imports
import asyncio
from pathlib import Path
from typing import Dict, List, Optional

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.model.extension.adapter.ai.run.enums import AgentTier
from hscaffold.model.module.setup.interview.panel.ask.ask import PanelAsk
from hscaffold.model.module.setup.interview.panel.brief.brief import PanelBriefs
from hscaffold.model.module.setup.interview.panel.enums import FacilitationTechnique, PanelRole
from hscaffold.model.module.setup.interview.panel.proposal.proposal import PanelProposal
from hscaffold.module.setup.interview.facilitation.agent.headless.headless import HeadlessProposalAgent
from hscaffold.module.setup.interview.facilitation.exception import SEFacilitationAgentFailed
from tests.engine.orchestrator.run.agent.stand_in_ai_tool import StandInAiToolAdapter


class TestHeadlessProposalAgent:
    ROLE_BRIEF = "ROLE-BRIEF-5521 look at the record as an analyst."
    TECHNIQUE_BRIEF = "TECHNIQUE-BRIEF-8830 brainstorm."
    RECORD_TEXT = "RECORD-TEXT-4417"

    def _briefs(self) -> PanelBriefs:
        return PanelBriefs(
            roles={role: f"{role.value} {self.ROLE_BRIEF}" for role in PanelRole},
            techniques={technique: f"{technique.value} {self.TECHNIQUE_BRIEF}" for technique in FacilitationTechnique},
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

    def _script(self, payload: Dict[str, JsonValue]) -> str:
        return f"import json\nprint(json.dumps({payload!r}))"

    def _agent(self, tmp_path: Path, script: str = "print('{}')", with_headless: bool = True) -> HeadlessProposalAgent:
        adapter = StandInAiToolAdapter(script=script, with_headless=with_headless)
        return HeadlessProposalAgent(adapter, tmp_path, self._briefs())

    def _role_ask(self, role: PanelRole = PanelRole.ARCHITECT) -> PanelAsk:
        return PanelAsk(role=role, topic_id="storage", record_text=self.RECORD_TEXT)

    def _technique_ask(self, technique: FacilitationTechnique = FacilitationTechnique.PROBE) -> PanelAsk:
        return PanelAsk(technique=technique, topic_id="storage", record_text=self.RECORD_TEXT)

    def _propose(self, agent: HeadlessProposalAgent, ask: Optional[PanelAsk] = None) -> List[PanelProposal]:
        return list(asyncio.run(agent.propose(ask if ask is not None else self._role_ask())))

    def test_a_role_request_carries_the_task_id_the_tier_no_tools_the_worktree_and_the_timeout(
        self, tmp_path: Path
    ) -> None:
        request = self._agent(tmp_path).request(self._role_ask(PanelRole.UX_DESIGNER))
        assert request.task_id == "interview-ux-designer"
        assert request.tier == AgentTier.MID
        assert request.tools == []
        assert request.worktree == str(tmp_path)
        assert request.timeout_s == HeadlessProposalAgent.TIMEOUT_S

    def test_a_technique_request_is_named_after_the_technique(self, tmp_path: Path) -> None:
        request = self._agent(tmp_path).request(self._technique_ask(FacilitationTechnique.PRFAQ))
        assert request.task_id == "interview-prfaq"

    def test_a_role_prompt_holds_the_brief_of_the_role_the_topic_and_the_record(self, tmp_path: Path) -> None:
        prompt = self._agent(tmp_path).request(self._role_ask(PanelRole.ANALYST)).prompt
        assert f"analyst {self.ROLE_BRIEF}" in prompt
        assert "storage" in prompt
        assert self.RECORD_TEXT in prompt

    def test_a_technique_prompt_holds_the_brief_of_the_technique_and_the_record(self, tmp_path: Path) -> None:
        prompt = self._agent(tmp_path).request(self._technique_ask(FacilitationTechnique.BRAINSTORMING)).prompt
        assert f"brainstorming {self.TECHNIQUE_BRIEF}" in prompt
        assert self.RECORD_TEXT in prompt

    def test_the_constants_name_the_section_the_key_and_the_limits(self) -> None:
        assert HeadlessProposalAgent.BRIEFS_SECTION == "interview-briefs"
        assert HeadlessProposalAgent.PROPOSALS_KEY == "proposals"
        assert HeadlessProposalAgent.TASK_ID == "interview-{author}"
        assert HeadlessProposalAgent.TIER == AgentTier.MID
        assert HeadlessProposalAgent.TIMEOUT_S == 600

    def test_the_default_briefs_are_the_shipped_section_with_a_brief_for_every_author(self, tmp_path: Path) -> None:
        agent = HeadlessProposalAgent(StandInAiToolAdapter(), tmp_path)
        assert set(agent.briefs.roles) == set(PanelRole)
        assert set(agent.briefs.techniques) == set(FacilitationTechnique)

    def test_one_proposal_is_returned_per_item_in_order_for_a_role(self, tmp_path: Path) -> None:
        payload: Dict[str, JsonValue] = {"proposals": [self._item("First?"), self._item("Second?")]}
        proposals = self._propose(self._agent(tmp_path, self._script(payload)), self._role_ask(PanelRole.ANALYST))
        assert [proposal.question for proposal in proposals] == ["First?", "Second?"]
        assert {proposal.role for proposal in proposals} == {PanelRole.ANALYST}
        assert {proposal.technique for proposal in proposals} == {None}
        assert {proposal.topic_id for proposal in proposals} == {"storage"}

    def test_a_proposal_of_a_technique_carries_the_technique(self, tmp_path: Path) -> None:
        payload: Dict[str, JsonValue] = {"proposals": [self._item()]}
        ask = self._technique_ask(FacilitationTechnique.PROBE)
        proposals = self._propose(self._agent(tmp_path, self._script(payload)), ask)
        assert len(proposals) == 1
        assert proposals[0].technique == FacilitationTechnique.PROBE
        assert proposals[0].role is None
        assert [option.label for option in proposals[0].options] == ["SQLite", "Postgres"]

    def test_an_empty_list_of_proposals_gives_nothing(self, tmp_path: Path) -> None:
        agent = self._agent(tmp_path, self._script({"proposals": []}))
        assert self._propose(agent) == []

    def test_a_tool_with_no_headless_mode_is_a_failure(self, tmp_path: Path) -> None:
        agent = self._agent(tmp_path, self._script({"proposals": []}), with_headless=False)
        with pytest.raises(SEFacilitationAgentFailed):
            self._propose(agent)

    def test_an_output_that_is_not_json_is_a_failure(self, tmp_path: Path) -> None:
        with pytest.raises(SEFacilitationAgentFailed):
            self._propose(self._agent(tmp_path, "print('plain words, no JSON')"))

    def test_a_result_without_proposals_is_a_failure(self, tmp_path: Path) -> None:
        with pytest.raises(SEFacilitationAgentFailed):
            self._propose(self._agent(tmp_path, self._script({"other": []})))

    @pytest.mark.parametrize(
        "bad_item",
        [
            "not an object",
            {
                "question": "Which?",
                "reason": "Why.",
                "options": [{"id": "a", "label": "Only", "recommended": True}],
            },
        ],
    )
    def test_an_item_that_is_not_a_valid_proposal_is_a_failure(self, tmp_path: Path, bad_item: JsonValue) -> None:
        script = self._script({"proposals": [bad_item]})
        with pytest.raises(SEFacilitationAgentFailed):
            self._propose(self._agent(tmp_path, script))

    def test_a_failing_script_is_a_failure(self, tmp_path: Path) -> None:
        script = self._script({"proposals": [self._item()]}) + "\nimport sys\nsys.exit(1)"
        with pytest.raises(SEFacilitationAgentFailed):
            self._propose(self._agent(tmp_path, script))
