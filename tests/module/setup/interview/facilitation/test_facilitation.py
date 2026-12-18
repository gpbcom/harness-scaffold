from __future__ import annotations

import asyncio
from datetime import date
from pathlib import Path
from typing import List, Optional, Tuple

import pytest

from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.model.module.setup.interview.answer.enums import AnswerState
from hscaffold.model.module.setup.interview.panel.enums import FacilitationTechnique, PanelRole
from hscaffold.model.module.setup.interview.panel.proposal.proposal import PanelProposal
from hscaffold.model.module.setup.interview.question.option.option import QuestionOption
from hscaffold.model.module.setup.interview.record.record import InterviewRecord
from hscaffold.module.setup.interview.answer.recorder import AnswerRecorder
from hscaffold.module.setup.interview.facilitation.choice.choice import ProposalChoice
from hscaffold.module.setup.interview.facilitation.exception import (
    SEFacilitationAgentFailed,
    SEFacilitationTopicUnknown,
)
from hscaffold.module.setup.interview.facilitation.facilitation import InterviewFacilitation
from hscaffold.module.setup.interview.record.record import InterviewRecordFile
from tests.module.lifecycle.tty import TtyProbe
from tests.module.setup.interview.facilitation.stand_in_agent import StandInProposalAgent
from tests.module.setup.interview.sample_source import SampleQuestionSource

DAY = date(2026, 12, 3)
TOPIC = "FT-01"


def a_record() -> InterviewRecord:
    source = SampleQuestionSource()
    return AnswerRecorder().begin("acme-api", source.catalogue_version(), "claude-code", DAY, source.topics())


def a_proposal(
    question: str,
    role: Optional[PanelRole] = None,
    technique: Optional[FacilitationTechnique] = None,
) -> PanelProposal:
    return PanelProposal(
        role=role,
        technique=technique,
        topic_id=TOPIC,
        question=question,
        reason="It is not asked yet.",
        options=[
            QuestionOption(id="a", label="Option A", recommended=True),
            QuestionOption(id="b", label="Option B"),
        ],
    )


def answers_of(record: InterviewRecord) -> List[str]:
    topic = record.topic(TOPIC)
    assert topic is not None
    return [answer.question for answer in topic.answers]


class TestInterviewFacilitation:
    def build(
        self,
        agent: Optional[StandInProposalAgent],
        replies: str = "",
        enabled: bool = True,
    ) -> Tuple[InterviewFacilitation, TtyProbe]:
        probe = TtyProbe(answers=replies)
        console = TerminalConsole(probe=probe)
        facilitation = InterviewFacilitation(
            enabled, ProposalChoice(DAY, console=console), agent=agent, console=console
        )
        return facilitation, probe

    def test_it_is_off_by_default_when_not_enabled(self) -> None:
        facilitation, _ = self.build(StandInProposalAgent(), enabled=False)
        assert facilitation.offered() is False

    def test_it_is_not_offered_without_an_agent(self) -> None:
        facilitation, _ = self.build(None)
        assert facilitation.offered() is False

    def test_it_is_offered_when_enabled_with_an_agent(self) -> None:
        facilitation, _ = self.build(StandInProposalAgent())
        assert facilitation.offered() is True

    @pytest.mark.parametrize(("enabled", "has_agent"), [(False, True), (True, False), (False, False)])
    def test_a_facilitation_that_is_not_offered_changes_nothing_and_asks_no_agent(
        self, enabled: bool, has_agent: bool
    ) -> None:
        agent = StandInProposalAgent({role.value: [a_proposal("Who pays?", role=role)] for role in PanelRole})
        facilitation, _ = self.build(agent if has_agent else None, replies="1\n", enabled=enabled)
        record = a_record()
        assert asyncio.run(facilitation.facilitate(record, TOPIC, "Ana")) == record
        technique = FacilitationTechnique.BRAINSTORMING
        assert asyncio.run(facilitation.run_technique(record, TOPIC, technique, "Ana")) == record
        assert agent.asks == []

    def test_every_role_is_asked_and_only_the_kept_proposal_is_recorded(self) -> None:
        agent = StandInProposalAgent(
            {
                PanelRole.ANALYST.value: [a_proposal("Who pays?", role=PanelRole.ANALYST)],
                PanelRole.ARCHITECT.value: [a_proposal("Where does it run?", role=PanelRole.ARCHITECT)],
            }
        )
        facilitation, _ = self.build(agent, replies="1\nreject\n")
        record = a_record()
        result = asyncio.run(facilitation.facilitate(record, TOPIC, "Ana"))
        assert sorted(ask.role for ask in agent.asks if ask.role) == sorted(PanelRole)
        assert answers_of(result) == ["Who pays?"]
        topic = result.topic(TOPIC)
        assert topic is not None
        kept = topic.answers[0]
        assert kept.state == AnswerState.ANSWERED
        assert kept.given_by == "Ana"
        assert kept.source == PanelRole.ANALYST.value
        assert answers_of(record) == []

    @pytest.mark.parametrize("technique", list(FacilitationTechnique))
    def test_a_technique_keeps_the_first_proposal_and_drops_the_rest_after_stop(
        self, technique: FacilitationTechnique
    ) -> None:
        agent = StandInProposalAgent(
            {
                technique.value: [
                    a_proposal("First question?", technique=technique),
                    a_proposal("Second question?", technique=technique),
                ]
            }
        )
        facilitation, _ = self.build(agent, replies="1\nstop\n")
        result = asyncio.run(facilitation.run_technique(a_record(), TOPIC, technique, "Ana"))
        assert answers_of(result) == ["First question?"]
        assert [ask.technique for ask in agent.asks] == [technique]
        assert agent.asks[0].topic_id == TOPIC

    def test_a_failing_agent_prints_the_cause_and_changes_nothing(self, tmp_path: Path) -> None:
        record = a_record()
        path = tmp_path / "INTERVIEW.md"
        InterviewRecordFile().write(path, record)
        before = path.read_bytes()
        failure = SEFacilitationAgentFailed("The agent timed out.", "Run it again.")
        agent = StandInProposalAgent(failures={PanelRole.ARCHITECT.value: failure})
        facilitation, probe = self.build(agent, replies="1\n")
        assert asyncio.run(facilitation.facilitate(record, TOPIC, "Ana")) == record
        output = probe.output.getvalue()
        assert "The facilitation could not run" in output
        assert "The agent timed out." in output
        assert path.read_bytes() == before

    def test_a_failing_technique_prints_the_cause_and_changes_nothing(self, tmp_path: Path) -> None:
        record = a_record()
        path = tmp_path / "INTERVIEW.md"
        InterviewRecordFile().write(path, record)
        before = path.read_bytes()
        technique = FacilitationTechnique.PRFAQ
        failure = SEFacilitationAgentFailed("No readable proposals.", "Run it again.")
        facilitation, probe = self.build(StandInProposalAgent(failures={technique.value: failure}))
        assert asyncio.run(facilitation.run_technique(record, TOPIC, technique, "Ana")) == record
        assert "No readable proposals." in probe.output.getvalue()
        assert path.read_bytes() == before

    def test_an_unknown_topic_is_refused_before_any_ask(self) -> None:
        agent = StandInProposalAgent()
        facilitation, _ = self.build(agent)
        with pytest.raises(SEFacilitationTopicUnknown):
            asyncio.run(facilitation.facilitate(a_record(), "XX-99", "Ana"))
        assert agent.asks == []
