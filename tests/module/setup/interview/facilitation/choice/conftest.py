from __future__ import annotations

from datetime import date
from typing import Callable, List, Tuple

import pytest

from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.model.module.setup.interview.panel.enums import FacilitationTechnique, PanelRole
from hscaffold.model.module.setup.interview.panel.proposal.proposal import PanelProposal
from hscaffold.model.module.setup.interview.question.option.option import QuestionOption
from hscaffold.model.module.setup.interview.record.record import InterviewRecord
from hscaffold.module.setup.interview.answer.recorder import AnswerRecorder
from hscaffold.module.setup.interview.facilitation.choice.choice import ProposalChoice
from tests.module.lifecycle.tty import TtyProbe
from tests.module.setup.interview.sample_source import SampleQuestionSource

TODAY = date(2026, 12, 3)


@pytest.fixture
def record() -> InterviewRecord:
    source = SampleQuestionSource()
    return AnswerRecorder().begin("acme-api", source.catalogue_version(), "claude-code", TODAY, source.topics())


@pytest.fixture
def language_proposal() -> PanelProposal:
    return PanelProposal(
        role=PanelRole.ARCHITECT,
        topic_id="TT-01",
        question="Which language fits the services?",
        reason="The services are small and typed.",
        options=[
            QuestionOption(id="python", label="Python", recommended=True),
            QuestionOption(id="go", label="Go"),
            QuestionOption(id="rust", label="Rust"),
        ],
    )


@pytest.fixture
def host_proposal() -> PanelProposal:
    return PanelProposal(
        technique=FacilitationTechnique.PROBE,
        topic_id="TT-02",
        question="Where will the code live?",
        reason="No host was named yet.",
        options=[
            QuestionOption(id="github", label="GitHub", recommended=True),
            QuestionOption(id="gitlab", label="GitLab"),
        ],
    )


@pytest.fixture
def make_choice() -> Callable[[str], Tuple[ProposalChoice, TtyProbe]]:
    def build(replies: str) -> Tuple[ProposalChoice, TtyProbe]:
        probe = TtyProbe(replies)
        return ProposalChoice(TODAY, console=TerminalConsole(probe=probe)), probe

    return build


@pytest.fixture
def no_proposals() -> List[PanelProposal]:
    return []
