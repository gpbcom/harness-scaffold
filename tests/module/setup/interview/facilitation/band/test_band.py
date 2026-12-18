from __future__ import annotations

# Standard library imports
from typing import Callable, List, Tuple

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.module.setup.interview.answer.enums import AnswerState
from hscaffold.model.module.setup.interview.objective.enums import ObjectiveBand
from hscaffold.model.module.setup.interview.objective.objective import InterviewObjective
from hscaffold.model.module.setup.interview.question.question import InterviewQuestion
from hscaffold.model.module.setup.interview.record.record import InterviewRecord
from hscaffold.module.setup.interview.exception import SEInterviewTopicUnknown
from hscaffold.module.setup.interview.facilitation.band.band import ObjectiveBandAsk
from tests.module.lifecycle.tty import TtyProbe

Asking = Callable[[str], Tuple[ObjectiveBandAsk, TtyProbe]]
PASSABLE, GOOD, EXCELLENT = ObjectiveBand.PASSABLE, ObjectiveBand.GOOD, ObjectiveBand.EXCELLENT


def one_value() -> InterviewObjective:
    return InterviewObjective(name="Latency", good="under 2 seconds")


def full() -> InterviewObjective:
    return InterviewObjective(name="Latency", passable="5 s", good="2 s", excellent="1 s")


class TestObjectiveBandAsk:
    def test_the_texts_name_the_band_and_the_objective(self) -> None:
        assert ObjectiveBandAsk.BAND_QUESTION.format(band="Good", name="Latency") == (
            "Which value is Good for Latency? Press Enter to leave it open."
        )
        assert ObjectiveBandAsk.OPEN_REASON.format(band="Good", name="Latency") == "Which value is Good for Latency?"
        assert ObjectiveBandAsk.KEPT.format(band="Good", value="2 s") == "Good: 2 s."

    @pytest.mark.parametrize(
        ("objective", "expected"),
        [
            (one_value(), [PASSABLE, EXCELLENT]),
            (InterviewObjective(name="Latency", passable="5 s"), [GOOD, EXCELLENT]),
            (full(), []),
            (InterviewObjective(name="Online", good="yes", scaled=False), []),
        ],
    )
    def test_missing_lists_the_bands_without_a_value_in_order(
        self, asking: Asking, objective: InterviewObjective, expected: List[ObjectiveBand]
    ) -> None:
        ask, _ = asking("")
        assert ask.missing(objective) == expected

    def test_a_value_given_is_kept_and_only_the_other_two_bands_are_asked(self, asking: Asking) -> None:
        ask, probe = asking("5 s\n1 s\n")
        result = ask.ask(one_value())
        assert result.passable == "5 s"
        assert result.good == "under 2 seconds"
        assert result.excellent == "1 s"
        output = probe.output.getvalue()
        assert "Which value is Passable for Latency?" in output
        assert "Which value is Excellent for Latency?" in output
        assert "Which value is Good for Latency?" not in output

    def test_an_empty_reply_leaves_the_band_open(self, asking: Asking) -> None:
        ask, _ = asking("\n1 s\n")
        result = ask.ask(one_value())
        assert result.passable is None
        assert result.excellent == "1 s"
        assert result.good == "under 2 seconds"

    def test_the_end_of_input_leaves_the_rest_open_and_asks_no_more(self, asking: Asking) -> None:
        ask, probe = asking("")
        result = ask.ask(one_value())
        assert result.passable is None
        assert result.excellent is None
        assert result.good == "under 2 seconds"
        assert probe.output.getvalue().count("Press Enter to leave it open.") == 1

    def test_an_objective_with_all_bands_is_not_asked(self, asking: Asking) -> None:
        ask, probe = asking("")
        assert ask.ask(full()) == full()
        assert probe.output.getvalue() == ""

    def test_an_unscaled_objective_is_not_asked(self, asking: Asking) -> None:
        ask, probe = asking("")
        objective = InterviewObjective(name="Online", good="yes", scaled=False)
        assert ask.ask(objective) == objective
        assert probe.output.getvalue() == ""

    def test_an_objective_with_one_value_is_never_refused(self, asking: Asking) -> None:
        ask, _ = asking("")
        assert ask.ask(one_value()).good == "under 2 seconds"

    def test_record_writes_one_answered_answer_and_one_open_answer_per_band_left_open(
        self, asking: Asking, record: InterviewRecord, question: InterviewQuestion
    ) -> None:
        ask, _ = asking("")
        result = ask.record(record, question, one_value(), "Ana")
        topic = result.topic("FT-01")
        assert topic is not None
        assert [answer.id for answer in topic.answers] == ["FT-01.1", "FT-01.2", "FT-01.3"]
        kept, first, second = topic.answers
        assert kept.state == AnswerState.ANSWERED
        assert kept.answer == "Good: under 2 seconds."
        assert kept.given_by == "Ana"
        for answer, band in ((first, "Passable"), (second, "Excellent")):
            assert answer.state == AnswerState.OPEN
            assert answer.reason == f"Which value is {band} for Latency?"
            assert answer.question == f"Which value is {band} for Latency?"

    def test_the_kept_text_joins_every_band_with_a_value_in_order(
        self, asking: Asking, record: InterviewRecord, question: InterviewQuestion
    ) -> None:
        ask, _ = asking("")
        result = ask.record(record, question, full(), "Ana")
        topic = result.topic("FT-01")
        assert topic is not None
        assert [answer.answer for answer in topic.answers] == ["Passable: 5 s. Good: 2 s. Excellent: 1 s."]

    def test_an_objective_with_all_three_bands_gives_no_open_answer(
        self, asking: Asking, record: InterviewRecord, question: InterviewQuestion
    ) -> None:
        ask, _ = asking("")
        topic = ask.record(record, question, full(), "Ana").topic("FT-01")
        assert topic is not None
        assert [answer.state for answer in topic.answers] == [AnswerState.ANSWERED]

    def test_record_refuses_a_topic_the_record_does_not_have(
        self, asking: Asking, record: InterviewRecord, question: InterviewQuestion
    ) -> None:
        ask, _ = asking("")
        stray = question.model_copy(update={"topic_id": "ZZ-99", "id": "ZZ-99.1"})
        with pytest.raises(SEInterviewTopicUnknown):
            ask.record(record, stray, one_value(), "Ana")
