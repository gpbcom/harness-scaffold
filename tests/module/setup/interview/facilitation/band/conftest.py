from __future__ import annotations

# Standard library imports
from datetime import date
from typing import Callable, Tuple

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.model.module.setup.interview.question.question import InterviewQuestion
from hscaffold.model.module.setup.interview.record.record import InterviewRecord
from hscaffold.module.setup.interview.answer.recorder import AnswerRecorder
from hscaffold.module.setup.interview.facilitation.band.band import ObjectiveBandAsk
from tests.module.lifecycle.tty import TtyProbe
from tests.module.setup.interview.sample_source import SampleQuestionSource

DAY = date(2026, 12, 3)


@pytest.fixture
def record() -> InterviewRecord:
    source = SampleQuestionSource()
    return AnswerRecorder().begin("acme-api", source.catalogue_version(), "claude-code", DAY, source.topics())


@pytest.fixture
def question() -> InterviewQuestion:
    return SampleQuestionSource().questions("FT-01")[0]


@pytest.fixture
def asking() -> Callable[[str], Tuple[ObjectiveBandAsk, TtyProbe]]:
    def build(replies: str) -> Tuple[ObjectiveBandAsk, TtyProbe]:
        probe = TtyProbe(answers=replies)
        return ObjectiveBandAsk(DAY, console=TerminalConsole(probe=probe)), probe

    return build
