from __future__ import annotations

# Standard library imports
from datetime import date
from typing import Callable, List

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.module.setup.interview.answer.answer import InterviewAnswer
from hscaffold.model.module.setup.interview.answer.enums import AnswerState
from hscaffold.model.module.setup.interview.question.option.option import QuestionOption
from hscaffold.model.module.setup.interview.question.question import InterviewQuestion
from hscaffold.model.module.setup.interview.record.enums import RecordStatus
from hscaffold.model.module.setup.interview.record.record import InterviewRecord
from hscaffold.model.module.setup.interview.record.topic.enums import InterviewPart, TopicState
from hscaffold.module.setup.interview.answer.recorder import AnswerRecorder
from hscaffold.module.setup.interview.exception import (
    SEInterviewOptionUnknown,
    SEInterviewReasonMissing,
    SEInterviewTopicUnknown,
)
from tests.module.setup.interview.sample_source import SampleQuestionSource

DAY = date(2026, 12, 3)
LATER = date(2026, 12, 4)
BLANK_REASONS: List[str] = ["", "   ", "\n\t"]


def started_record() -> InterviewRecord:
    source = SampleQuestionSource()
    return AnswerRecorder().begin("acme-api", source.catalogue_version(), "claude-code", DAY, source.topics())


def question(topic_id: str) -> InterviewQuestion:
    return SampleQuestionSource().questions(topic_id)[0]


def answer_of(record: InterviewRecord, topic_id: str) -> InterviewAnswer:
    topic = record.topic(topic_id)
    assert topic is not None
    return topic.answers[0]


def state_of(record: InterviewRecord, topic_id: str) -> TopicState:
    topic = record.topic(topic_id)
    assert topic is not None
    return topic.state


class TestAnswerRecorder:
    def test_begin_copies_every_topic_as_pending_without_answer_in_order(self) -> None:
        record = started_record()
        assert record.project_name == "acme-api"
        assert record.status == RecordStatus.DRAFT
        assert record.catalogue_version == "1"
        assert record.started == DAY
        assert record.ai_tool == "claude-code"
        assert [topic.id for topic in record.topics] == ["FT-01", "TT-01", "TT-02"]
        for topic in record.topics:
            assert topic.state == TopicState.PENDING
            assert topic.answers == []
            assert topic.reason is None

    def test_a_scripted_interview_leaves_each_topic_in_its_expected_state(self) -> None:
        recorder = AnswerRecorder()
        record = started_record()
        record = recorder.type_answer(record, question("FT-01"), "  A tool for invoices.  ", "Ana", DAY)
        record = recorder.choose(record, question("TT-01"), "python", "Ana", DAY)
        record = recorder.leave_open(record, question("TT-02"), "The team has not decided.", "Ana", LATER)
        assert state_of(record, "FT-01") == TopicState.ANSWERED
        assert state_of(record, "TT-01") == TopicState.ANSWERED
        assert state_of(record, "TT-02") == TopicState.OPEN
        typed = answer_of(record, "FT-01")
        assert typed.answer == "A tool for invoices."
        assert typed.option == AnswerRecorder.FREE_OPTION
        assert typed.given_by == "Ana"
        chosen = answer_of(record, "TT-01")
        assert chosen.answer == "Python"
        assert chosen.option == "python"
        assert chosen.harness_key == "languages"
        assert chosen.state == AnswerState.ANSWERED
        left_open = answer_of(record, "TT-02")
        assert left_open.state == AnswerState.OPEN
        assert left_open.reason == "The team has not decided."
        assert left_open.given_by == "Ana"
        assert left_open.on == LATER
        topic = record.topic("TT-02")
        assert topic is not None
        assert topic.reason == "The team has not decided."

    def test_a_topic_set_not_applicable_keeps_its_reason(self) -> None:
        record = AnswerRecorder().not_applicable(started_record(), question("TT-02"), "No remote.", "Ana", DAY)
        topic = record.topic("TT-02")
        assert topic is not None
        assert topic.state == TopicState.NOT_APPLICABLE
        assert topic.reason == "No remote."
        assert answer_of(record, "TT-02").state == AnswerState.NOT_APPLICABLE
        assert answer_of(record, "TT-02").given_by == "Ana"

    def test_the_answer_copies_the_question_and_the_date(self) -> None:
        record = AnswerRecorder().choose(started_record(), question("TT-02"), "gitlab", "Ana", LATER)
        answer = answer_of(record, "TT-02")
        assert answer.id == "TT-02.1"
        assert answer.question == "Which Git host will the project use?"
        assert answer.harness_key == "git.host"
        assert answer.on == LATER
        assert answer.proposed_by is None

    def test_a_proposal_the_person_never_chose_stays_proposed_and_is_no_decision(self) -> None:
        recorder = AnswerRecorder()
        record = recorder.propose(started_record(), question("TT-02"), "GitHub", "scan", ".git/config", DAY)
        answer = answer_of(record, "TT-02")
        assert answer.state == AnswerState.PROPOSED
        assert answer.given_by is None
        assert answer.proposed_by == "scan"
        assert answer.source == ".git/config"
        assert state_of(record, "TT-02") == TopicState.IN_PROGRESS
        assert record.decisions == []
        assert record.proposals == [answer]

    def test_a_proposal_without_source_is_accepted(self) -> None:
        record = AnswerRecorder().propose(started_record(), question("TT-02"), "GitHub", "agent", None, DAY)
        assert answer_of(record, "TT-02").source is None

    def test_choosing_the_proposed_option_makes_it_answered_by_the_person_with_its_source(self) -> None:
        proposed = InterviewQuestion(
            id="TT-02.1",
            topic_id="TT-02",
            topic_title="Git host",
            part=InterviewPart.TECHNICAL,
            position=2,
            total=2,
            text="Which Git host will the project use?",
            options=[
                QuestionOption(id="github", label="GitHub", proposed_from=".git/config"),
                QuestionOption(id="gitlab", label="GitLab"),
            ],
            harness_key="git.host",
        )
        recorder = AnswerRecorder()
        record = recorder.propose(started_record(), proposed, "GitHub", "scan", ".git/config", DAY)
        record = recorder.choose(record, proposed, "github", "Ana", LATER)
        answer = answer_of(record, "TT-02")
        assert answer.state == AnswerState.ANSWERED
        assert answer.given_by == "Ana"
        assert answer.proposed_by is None
        assert answer.source == ".git/config"
        topic = record.topic("TT-02")
        assert topic is not None
        assert len(topic.answers) == 1
        assert state_of(record, "TT-02") == TopicState.ANSWERED
        assert record.proposals == []
        assert record.decisions == [record.topic("TT-02")]

    def test_a_proposal_leaves_an_answered_topic_unchanged(self) -> None:
        recorder = AnswerRecorder()
        record = recorder.choose(started_record(), question("TT-02"), "gitlab", "Ana", DAY)
        record = recorder.propose(record, question("TT-02"), "GitHub", "scan", None, DAY)
        assert state_of(record, "TT-02") == TopicState.ANSWERED
        assert answer_of(record, "TT-02").state == AnswerState.PROPOSED

    def test_an_answer_with_the_same_id_replaces_the_earlier_one_in_place(self) -> None:
        recorder = AnswerRecorder()
        record = recorder.choose(started_record(), question("TT-01"), "python", "Ana", DAY)
        record = recorder.choose(record, question("TT-01"), "typescript", "Ana", LATER)
        topic = record.topic("TT-01")
        assert topic is not None
        assert [answer.answer for answer in topic.answers] == ["TypeScript"]

    @pytest.mark.parametrize("reason", BLANK_REASONS)
    def test_leaving_a_topic_open_without_a_reason_is_refused(self, reason: str) -> None:
        with pytest.raises(SEInterviewReasonMissing):
            AnswerRecorder().leave_open(started_record(), question("TT-02"), reason, "Ana", DAY)

    @pytest.mark.parametrize("reason", BLANK_REASONS)
    def test_a_not_applicable_topic_without_a_reason_is_refused(self, reason: str) -> None:
        with pytest.raises(SEInterviewReasonMissing):
            AnswerRecorder().not_applicable(started_record(), question("TT-02"), reason, "Ana", DAY)

    def test_a_blank_reason_is_logged_at_error_before_the_refusal(self, caplog: pytest.LogCaptureFixture) -> None:
        with caplog.at_level("ERROR"), pytest.raises(SEInterviewReasonMissing):
            AnswerRecorder().leave_open(started_record(), question("TT-02"), " ", "Ana", DAY)
        assert any(entry.levelname == "ERROR" for entry in caplog.records)

    def test_an_unknown_option_is_refused(self) -> None:
        with pytest.raises(SEInterviewOptionUnknown):
            AnswerRecorder().choose(started_record(), question("TT-02"), "svn", "Ana", DAY)

    def test_the_free_option_is_not_a_choice(self) -> None:
        with pytest.raises(SEInterviewOptionUnknown):
            AnswerRecorder().choose(started_record(), question("TT-02"), AnswerRecorder.FREE_OPTION, "Ana", DAY)

    @pytest.mark.parametrize(
        "act",
        [
            lambda recorder, record, asked: recorder.choose(record, asked, "python", "Ana", DAY),
            lambda recorder, record, asked: recorder.type_answer(record, asked, "Text", "Ana", DAY),
            lambda recorder, record, asked: recorder.propose(record, asked, "Text", "scan", None, DAY),
            lambda recorder, record, asked: recorder.leave_open(record, asked, "Why.", "Ana", DAY),
            lambda recorder, record, asked: recorder.not_applicable(record, asked, "Why.", "Ana", DAY),
        ],
    )
    def test_a_question_of_an_unknown_topic_is_refused(
        self, act: Callable[[AnswerRecorder, InterviewRecord, InterviewQuestion], InterviewRecord]
    ) -> None:
        stranger = InterviewQuestion(
            id="ZZ-99.1",
            topic_id="ZZ-99",
            topic_title="Stranger",
            part=InterviewPart.TECHNICAL,
            position=1,
            total=1,
            text="Who are you?",
            options=[QuestionOption(id="python", label="Python"), QuestionOption(id="go", label="Go")],
        )
        with pytest.raises(SEInterviewTopicUnknown):
            act(AnswerRecorder(), started_record(), stranger)

    @pytest.mark.parametrize(
        "act",
        [
            lambda recorder, record: recorder.choose(record, question("TT-01"), "python", "Ana", DAY),
            lambda recorder, record: recorder.type_answer(record, question("FT-01"), "Text", "Ana", DAY),
            lambda recorder, record: recorder.propose(record, question("TT-02"), "Text", "scan", None, DAY),
            lambda recorder, record: recorder.leave_open(record, question("TT-02"), "Why.", "Ana", DAY),
            lambda recorder, record: recorder.not_applicable(record, question("TT-02"), "Why.", "Ana", DAY),
        ],
    )
    def test_the_record_given_is_never_changed(
        self, act: Callable[[AnswerRecorder, InterviewRecord], InterviewRecord]
    ) -> None:
        record = started_record()
        before = record.model_dump(mode="json", by_alias=True)
        result = act(AnswerRecorder(), record)
        assert result is not record
        assert record.model_dump(mode="json", by_alias=True) == before
