from __future__ import annotations

import asyncio
from typing import Dict, List, Optional, Sequence

import pytest

from hscaffold.model.module.setup.interview.panel.enums import PanelRole
from hscaffold.model.module.setup.interview.panel.proposal.proposal import PanelProposal
from hscaffold.model.module.setup.interview.question.option.option import QuestionOption
from hscaffold.module.setup.interview.facilitation.exception import SEFacilitationAgentFailed
from hscaffold.module.setup.interview.facilitation.panel.panel import InterviewPanel
from tests.module.setup.interview.facilitation.stand_in_agent import StandInProposalAgent

RECORD_TEXT = "The record text."
TOPIC_ID = "audience"


def _proposal(role: PanelRole, question: str) -> PanelProposal:
    return PanelProposal(
        role=role,
        topic_id=TOPIC_ID,
        question=question,
        reason="A reason.",
        options=[
            QuestionOption(id="first", label="First", recommended=True),
            QuestionOption(id="second", label="Second"),
        ],
    )


def _each_role_proposes(roles: Sequence[PanelRole]) -> Dict[str, List[PanelProposal]]:
    return {role.value: [_proposal(role, f"Question of {role.value}?")] for role in roles}


def _read(panel: InterviewPanel, roles: Optional[Sequence[PanelRole]] = None) -> List[PanelProposal]:
    return asyncio.run(panel.read(RECORD_TEXT, TOPIC_ID, roles))


class TestInterviewPanel:
    def test_the_roles_are_the_five_roles_in_order(self) -> None:
        assert InterviewPanel.ROLES == (
            PanelRole.ANALYST,
            PanelRole.PRODUCT_MANAGER,
            PanelRole.UX_DESIGNER,
            PanelRole.ARCHITECT,
            PanelRole.PRODUCT_OWNER,
        )

    def test_without_roles_the_five_roles_are_asked(self) -> None:
        agent = StandInProposalAgent()
        _read(InterviewPanel(agent))
        assert sorted(ask.role.value for ask in agent.asks if ask.role) == sorted(
            role.value for role in InterviewPanel.ROLES
        )

    def test_with_chosen_roles_only_those_are_asked(self) -> None:
        agent = StandInProposalAgent()
        _read(InterviewPanel(agent), [PanelRole.ARCHITECT, PanelRole.ANALYST])
        assert [ask.role for ask in agent.asks] == [PanelRole.ARCHITECT, PanelRole.ANALYST]

    def test_a_role_given_twice_is_asked_once(self) -> None:
        agent = StandInProposalAgent()
        _read(InterviewPanel(agent), [PanelRole.ANALYST, PanelRole.ANALYST])
        assert [ask.role for ask in agent.asks] == [PanelRole.ANALYST]

    def test_each_ask_holds_only_the_record_text_and_the_topic(self) -> None:
        agent = StandInProposalAgent(proposals=_each_role_proposes(InterviewPanel.ROLES))
        _read(InterviewPanel(agent))
        assert len(agent.asks) == len(InterviewPanel.ROLES)
        for ask in agent.asks:
            assert ask.record_text == RECORD_TEXT
            assert ask.topic_id == TOPIC_ID
            assert ask.technique is None
            assert set(type(ask).model_fields) == {"role", "technique", "topic_id", "record_text"}

    def test_each_role_gets_its_own_ask(self) -> None:
        agent = StandInProposalAgent()
        _read(InterviewPanel(agent))
        assert len({ask.role for ask in agent.asks}) == len(InterviewPanel.ROLES)

    def test_each_proposal_says_which_role_made_it(self) -> None:
        agent = StandInProposalAgent(proposals=_each_role_proposes(InterviewPanel.ROLES))
        found = _read(InterviewPanel(agent))
        assert [proposal.made_by for proposal in found] == [role.value for role in InterviewPanel.ROLES]

    def test_the_proposals_come_in_role_order(self) -> None:
        roles = [PanelRole.PRODUCT_OWNER, PanelRole.ANALYST]
        agent = StandInProposalAgent(proposals=_each_role_proposes(roles))
        found = _read(InterviewPanel(agent), roles)
        assert [proposal.role for proposal in found] == roles

    def test_duplicates_are_merged_and_the_first_author_is_kept(self) -> None:
        agent = StandInProposalAgent(
            proposals={
                PanelRole.ANALYST.value: [_proposal(PanelRole.ANALYST, "Who is it for?")],
                PanelRole.ARCHITECT.value: [_proposal(PanelRole.ARCHITECT, "  who   IS it   for? ")],
            }
        )
        found = _read(InterviewPanel(agent), [PanelRole.ANALYST, PanelRole.ARCHITECT])
        assert [proposal.made_by for proposal in found] == [PanelRole.ANALYST.value]

    def test_merge_keeps_distinct_questions_in_order(self) -> None:
        panel = InterviewPanel(StandInProposalAgent())
        first = _proposal(PanelRole.ANALYST, "One?")
        second = _proposal(PanelRole.ARCHITECT, "Two?")
        assert panel.merge([[first], [second, _proposal(PanelRole.UX_DESIGNER, "ONE?")]]) == [first, second]

    def test_merge_of_nothing_is_empty(self) -> None:
        assert InterviewPanel(StandInProposalAgent()).merge([]) == []

    def test_one_failing_role_makes_read_raise(self) -> None:
        failure = SEFacilitationAgentFailed("The agent failed.", "Run it again.")
        agent = StandInProposalAgent(failures={PanelRole.ARCHITECT.value: failure})
        with pytest.raises(SEFacilitationAgentFailed):
            _read(InterviewPanel(agent))

    def test_the_first_failing_role_is_re_raised_after_every_ask_has_ended(self) -> None:
        first = SEFacilitationAgentFailed("First failed.", "Run it again.")
        second = SEFacilitationAgentFailed("Second failed.", "Run it again.")
        agent = StandInProposalAgent(
            failures={PanelRole.UX_DESIGNER.value: first, PanelRole.PRODUCT_OWNER.value: second}
        )
        with pytest.raises(SEFacilitationAgentFailed) as raised:
            _read(InterviewPanel(agent))
        assert raised.value is first
        assert len(agent.asks) == len(InterviewPanel.ROLES)

    def test_an_empty_roles_list_asks_nothing(self) -> None:
        agent = StandInProposalAgent(proposals=_each_role_proposes(InterviewPanel.ROLES))
        assert _read(InterviewPanel(agent), []) == []
        assert agent.asks == []
