from __future__ import annotations

from typing import Callable, List, Tuple

import pytest

from hscaffold.model.module.setup.interview.answer.enums import AnswerState
from hscaffold.model.module.setup.interview.panel.proposal.proposal import PanelProposal
from hscaffold.model.module.setup.interview.record.record import InterviewRecord
from hscaffold.model.module.setup.interview.record.topic.enums import InterviewPart, TopicState
from hscaffold.module.setup.interview.answer.recorder import AnswerRecorder
from hscaffold.module.setup.interview.facilitation.choice.choice import ProposalChoice
from hscaffold.module.setup.interview.facilitation.exception import SEFacilitationTopicUnknown
from tests.module.lifecycle.tty import TtyProbe
from tests.module.setup.interview.facilitation.choice.conftest import TODAY
from tests.module.setup.interview.sample_source import SampleQuestionSource

Maker = Callable[[str], Tuple[ProposalChoice, TtyProbe]]


def answers_of(record: InterviewRecord) -> List[Tuple[str, str]]:
    return [(answer.id, answer.state.value) for topic in record.topics for answer in topic.answers]


class TestProposalChoice:
    def test_the_next_answer_id_is_one_for_a_topic_without_answers(
        self, make_choice: Maker, record: InterviewRecord, language_proposal: PanelProposal
    ) -> None:
        choice, _ = make_choice("")
        assert choice.question(record, language_proposal).id == "TT-01.1"

    def test_the_next_answer_id_follows_the_highest_one_of_the_topic(
        self, make_choice: Maker, record: InterviewRecord, language_proposal: PanelProposal
    ) -> None:
        question = SampleQuestionSource().questions("TT-01")[0].model_copy(update={"id": "TT-01.4"})
        record = AnswerRecorder().type_answer(record, question, "Python", "Ana", TODAY)
        choice, _ = make_choice("")
        assert choice.question(record, language_proposal).id == "TT-01.5"

    def test_the_question_takes_its_topic_and_its_text_from_the_record_and_the_proposal(
        self, make_choice: Maker, record: InterviewRecord, language_proposal: PanelProposal
    ) -> None:
        choice, _ = make_choice("")
        question = choice.question(record, language_proposal)
        assert question.topic_id == "TT-01"
        assert question.topic_title == "Languages"
        assert question.part == InterviewPart.TECHNICAL
        assert question.text == "Which language fits the services?"
        assert question.harness_key is None

    def test_the_position_is_the_rank_among_the_topics_of_the_same_part(
        self, make_choice: Maker, record: InterviewRecord, host_proposal: PanelProposal
    ) -> None:
        choice, _ = make_choice("")
        question = choice.question(record, host_proposal)
        assert question.position == 2
        assert question.total == 2

    def test_the_options_keep_their_order_with_the_recommended_one_first_and_the_author_as_source(
        self, make_choice: Maker, record: InterviewRecord, language_proposal: PanelProposal
    ) -> None:
        choice, _ = make_choice("")
        options = choice.question(record, language_proposal).options
        assert [option.id for option in options] == ["python", "go", "rust"]
        assert options[0].recommended
        assert {option.proposed_from for option in options} == {"architect"}

    def test_a_technique_is_the_source_of_its_options(
        self, make_choice: Maker, record: InterviewRecord, host_proposal: PanelProposal
    ) -> None:
        choice, _ = make_choice("")
        options = choice.question(record, host_proposal).options
        assert {option.proposed_from for option in options} == {"probe"}

    def test_a_topic_the_record_lacks_is_refused(
        self, make_choice: Maker, record: InterviewRecord, language_proposal: PanelProposal
    ) -> None:
        choice, _ = make_choice("")
        lost = language_proposal.model_copy(update={"topic_id": "ZZ-99"})
        with pytest.raises(SEFacilitationTopicUnknown):
            choice.question(record, lost)
        with pytest.raises(SEFacilitationTopicUnknown):
            choice.choose(record, [lost], "Ana")

    def test_a_kept_option_is_answered_by_the_person_with_the_role_as_its_source(
        self, make_choice: Maker, record: InterviewRecord, language_proposal: PanelProposal
    ) -> None:
        choice, _ = make_choice("2\n")
        result = choice.choose(record, [language_proposal], "Ana")
        topic = result.topic("TT-01")
        assert topic is not None
        assert topic.state == TopicState.ANSWERED
        answer = topic.answers[0]
        assert answer.id == "TT-01.1"
        assert answer.state == AnswerState.ANSWERED
        assert answer.option == "go"
        assert answer.answer == "Go"
        assert answer.given_by == "Ana"
        assert answer.source == "architect"
        assert answer.on == TODAY

    def test_a_typed_answer_is_answered_by_the_person(
        self, make_choice: Maker, record: InterviewRecord, language_proposal: PanelProposal
    ) -> None:
        choice, _ = make_choice("0\n  Kotlin  \n")
        result = choice.choose(record, [language_proposal], "Ana")
        topic = result.topic("TT-01")
        assert topic is not None
        answer = topic.answers[0]
        assert answer.state == AnswerState.ANSWERED
        assert answer.answer == "Kotlin"
        assert answer.option == AnswerRecorder.FREE_OPTION
        assert answer.given_by == "Ana"

    @pytest.mark.parametrize("replies", ["0\n\n", "0\n", "0\n   \n"])
    def test_an_empty_or_missing_typed_answer_drops_the_proposal(
        self, make_choice: Maker, record: InterviewRecord, language_proposal: PanelProposal, replies: str
    ) -> None:
        choice, _ = make_choice(replies)
        assert choice.choose(record, [language_proposal], "Ana") == record

    @pytest.mark.parametrize("reply", ["reject", "  REJECT ", "Reject"])
    def test_reject_records_nothing_and_goes_on_to_the_next_proposal(
        self,
        make_choice: Maker,
        record: InterviewRecord,
        language_proposal: PanelProposal,
        host_proposal: PanelProposal,
        reply: str,
    ) -> None:
        choice, _ = make_choice(f"{reply}\n1\n")
        result = choice.choose(record, [language_proposal, host_proposal], "Ana")
        assert answers_of(result) == [("TT-02.1", "answered")]

    @pytest.mark.parametrize("replies", ["stop\n1\n", " STOP \n1\n", "1\nstop\n", "1\n"])
    def test_stop_and_the_end_of_input_drop_the_rest(
        self,
        make_choice: Maker,
        record: InterviewRecord,
        language_proposal: PanelProposal,
        host_proposal: PanelProposal,
        replies: str,
    ) -> None:
        choice, _ = make_choice(replies)
        result = choice.choose(record, [language_proposal, host_proposal], "Ana")
        expected = [] if replies.strip().startswith(("stop", "STOP")) else [("TT-01.1", "answered")]
        assert answers_of(result) == expected

    @pytest.mark.parametrize("reply", ["9", "-1", "maybe", "1.5", ""])
    def test_an_unknown_reply_asks_again_for_the_same_proposal(
        self, make_choice: Maker, record: InterviewRecord, language_proposal: PanelProposal, reply: str
    ) -> None:
        choice, probe = make_choice(f"{reply}\n3\n")
        result = choice.choose(record, [language_proposal], "Ana")
        topic = result.topic("TT-01")
        assert topic is not None
        assert topic.answers[0].option == "rust"
        assert probe.output.getvalue().count(ProposalChoice.ACTIONS) == 2

    def test_a_proposal_is_never_recorded_unchosen_and_the_record_given_is_unchanged(
        self,
        make_choice: Maker,
        record: InterviewRecord,
        language_proposal: PanelProposal,
        host_proposal: PanelProposal,
    ) -> None:
        before = record.model_copy(deep=True)
        choice, _ = make_choice("reject\nstop\n")
        result = choice.choose(record, [language_proposal, host_proposal], "Ana")
        assert record == before
        assert answers_of(result) == []
        choice, _ = make_choice("1\n0\nKotlin\n")
        result = choice.choose(record, [language_proposal, host_proposal], "Ana")
        assert record == before
        states = {answer.state for topic in result.topics for answer in topic.answers}
        assert states == {AnswerState.ANSWERED}

    def test_two_proposals_of_one_topic_get_successive_ids_from_the_current_record(
        self, make_choice: Maker, record: InterviewRecord, language_proposal: PanelProposal
    ) -> None:
        choice, _ = make_choice("1\n2\n")
        result = choice.choose(record, [language_proposal, language_proposal], "Ana")
        assert [item[0] for item in answers_of(result)] == ["TT-01.1", "TT-01.2"]

    def test_the_author_and_the_reason_are_printed(
        self, make_choice: Maker, record: InterviewRecord, language_proposal: PanelProposal
    ) -> None:
        choice, probe = make_choice("reject\n")
        choice.choose(record, [language_proposal], "Ana")
        text = probe.output.getvalue()
        assert ProposalChoice.MADE_BY.format(author="architect", reason="The services are small and typed.") in text
        assert "Which language fits the services?" in text

    def test_no_proposal_gives_the_same_record(
        self, make_choice: Maker, record: InterviewRecord, no_proposals: List[PanelProposal]
    ) -> None:
        choice, _ = make_choice("")
        assert choice.choose(record, no_proposals, "Ana") == record
