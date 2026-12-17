from __future__ import annotations

# Standard library imports
from datetime import date, datetime
from typing import Dict, List, Optional, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.setup.interview.answer.answer import InterviewAnswer
from hscaffold.model.module.setup.interview.answer.enums import AnswerState
from hscaffold.model.module.setup.interview.answer.exception import (
    SEInterviewAnswerInvalidAnswer,
    SEInterviewAnswerInvalidGivenBy,
    SEInterviewAnswerInvalidHarnessKey,
    SEInterviewAnswerInvalidHistory,
    SEInterviewAnswerInvalidId,
    SEInterviewAnswerInvalidOn,
    SEInterviewAnswerInvalidOption,
    SEInterviewAnswerInvalidProposedBy,
    SEInterviewAnswerInvalidQuestion,
    SEInterviewAnswerInvalidReason,
    SEInterviewAnswerInvalidSource,
    SEInterviewAnswerInvalidState,
    SEInterviewAnswerNoAuthor,
    SEInterviewAnswerNoReason,
    SEInterviewAnswerNoSource,
    SEInterviewAnswerNoText,
    SEInvalidInterviewAnswerException,
)


def an_answered() -> Dict[str, JsonValue]:
    return {
        "id": "TT-02.1",
        "question": "Which Git host?",
        "answer": "gitlab",
        "state": "answered",
        "given-by": "Ana",
        "on": "2026-12-03",
    }


class TestInterviewAnswer:
    def test_defaults(self) -> None:
        answer = InterviewAnswer.model_validate(an_answered())

        assert answer.id == "TT-02.1"
        assert answer.question == "Which Git host?"
        assert answer.answer == "gitlab"
        assert answer.option is None
        assert answer.state == AnswerState.ANSWERED
        assert answer.given_by == "Ana"
        assert answer.proposed_by is None
        assert answer.source is None
        assert answer.on == date(2026, 12, 3)
        assert answer.harness_key is None
        assert answer.reason is None
        assert answer.history == []

    def test_full_valid_construction(self) -> None:
        answer = InterviewAnswer.model_validate(
            {
                "id": " TT-02.1 ",
                "question": " Which Git host? ",
                "answer": " gitlab \n",
                "option": " free ",
                "state": " answered ",
                "given-by": " Ana ",
                "proposed-by": " scan ",
                "source": " .git/HEAD:3 ",
                "on": date(2026, 12, 3),
                "harness-key": " git.host ",
                "reason": " chosen by the team ",
                "history": [an_answered()],
            }
        )

        assert answer.id == "TT-02.1"
        assert answer.question == "Which Git host?"
        assert answer.answer == "gitlab"
        assert answer.option == "free"
        assert answer.state == AnswerState.ANSWERED
        assert answer.given_by == "Ana"
        assert answer.proposed_by == "scan"
        assert answer.source == ".git/HEAD:3"
        assert answer.on == date(2026, 12, 3)
        assert answer.harness_key == "git.host"
        assert answer.reason == "chosen by the team"
        assert [entry.answer for entry in answer.history] == ["gitlab"]

    @pytest.mark.parametrize("field", ["option", "proposed-by", "source", "harness-key", "reason", "history"])
    def test_none_becomes_the_default(self, field: str) -> None:
        data = an_answered()
        data[field] = None

        answer = InterviewAnswer.model_validate(data)

        expected: Optional[List[str]] = [] if field == "history" else None
        assert getattr(answer, field.replace("-", "_")) == expected

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("id", "", SEInterviewAnswerInvalidId),
            ("id", "TT-02", SEInterviewAnswerInvalidId),
            ("id", "TT-02.", SEInterviewAnswerInvalidId),
            ("id", "TT-02.0", SEInterviewAnswerInvalidId),
            ("id", "TT-02.-1", SEInterviewAnswerInvalidId),
            ("id", "TT-02.a", SEInterviewAnswerInvalidId),
            ("id", "TT 02.1", SEInterviewAnswerInvalidId),
            ("id", ".1", SEInterviewAnswerInvalidId),
            ("id", 5, SEInterviewAnswerInvalidId),
            ("id", None, SEInterviewAnswerInvalidId),
            ("question", "", SEInterviewAnswerInvalidQuestion),
            ("question", "   ", SEInterviewAnswerInvalidQuestion),
            ("question", 5, SEInterviewAnswerInvalidQuestion),
            ("question", None, SEInterviewAnswerInvalidQuestion),
            ("answer", "", SEInterviewAnswerInvalidAnswer),
            ("answer", "  ", SEInterviewAnswerInvalidAnswer),
            ("answer", 5, SEInterviewAnswerInvalidAnswer),
            ("option", "", SEInterviewAnswerInvalidOption),
            ("option", True, SEInterviewAnswerInvalidOption),
            ("state", "unknown", SEInterviewAnswerInvalidState),
            ("state", "", SEInterviewAnswerInvalidState),
            ("state", 5, SEInterviewAnswerInvalidState),
            ("state", None, SEInterviewAnswerInvalidState),
            ("given-by", "", SEInterviewAnswerInvalidGivenBy),
            ("given-by", 5, SEInterviewAnswerInvalidGivenBy),
            ("proposed-by", "", SEInterviewAnswerInvalidProposedBy),
            ("proposed-by", ["scan"], SEInterviewAnswerInvalidProposedBy),
            ("source", "", SEInterviewAnswerInvalidSource),
            ("source", 5, SEInterviewAnswerInvalidSource),
            ("on", "", SEInterviewAnswerInvalidOn),
            ("on", "03/12/2026", SEInterviewAnswerInvalidOn),
            ("on", "not a date", SEInterviewAnswerInvalidOn),
            ("on", 5, SEInterviewAnswerInvalidOn),
            ("on", datetime(2026, 12, 3, 10, 0), SEInterviewAnswerInvalidOn),
            ("on", None, SEInterviewAnswerInvalidOn),
            ("harness-key", "", SEInterviewAnswerInvalidHarnessKey),
            ("harness-key", "git host", SEInterviewAnswerInvalidHarnessKey),
            ("harness-key", 5, SEInterviewAnswerInvalidHarnessKey),
            ("reason", "", SEInterviewAnswerInvalidReason),
            ("reason", "   ", SEInterviewAnswerInvalidReason),
            ("reason", True, SEInterviewAnswerInvalidReason),
            ("history", "earlier", SEInterviewAnswerInvalidHistory),
            ("history", 5, SEInterviewAnswerInvalidHistory),
            ("history", {"id": "TT-02.1"}, SEInterviewAnswerInvalidHistory),
            ("history", [{**an_answered(), "id": "TT-02.2"}], SEInterviewAnswerInvalidHistory),
            ("history", [{**an_answered(), "history": [an_answered()]}], SEInterviewAnswerInvalidHistory),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        data = an_answered()
        data[field] = value

        with pytest.raises(exception):
            InterviewAnswer.model_validate(data)

    @pytest.mark.parametrize(
        "exception",
        [
            SEInterviewAnswerInvalidAnswer,
            SEInterviewAnswerInvalidGivenBy,
            SEInterviewAnswerInvalidHarnessKey,
            SEInterviewAnswerInvalidHistory,
            SEInterviewAnswerInvalidId,
            SEInterviewAnswerInvalidOn,
            SEInterviewAnswerInvalidOption,
            SEInterviewAnswerInvalidProposedBy,
            SEInterviewAnswerInvalidQuestion,
            SEInterviewAnswerInvalidReason,
            SEInterviewAnswerInvalidSource,
            SEInterviewAnswerInvalidState,
            SEInterviewAnswerNoAuthor,
            SEInterviewAnswerNoReason,
            SEInterviewAnswerNoSource,
            SEInterviewAnswerNoText,
        ],
    )
    def test_every_exception_is_an_invalid_model_exception(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidInterviewAnswerException)
        assert issubclass(SEInvalidInterviewAnswerException, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        data = an_answered()
        data["colour"] = "red"

        with pytest.raises(ValidationError):
            InterviewAnswer.model_validate(data)

    def test_the_model_is_frozen(self) -> None:
        answer = InterviewAnswer.model_validate(an_answered())

        with pytest.raises(ValidationError):
            answer.answer = "github"

    def test_round_trip(self) -> None:
        answer = InterviewAnswer.model_validate(
            {**an_answered(), "option": "gitlab", "harness-key": "git.host", "source": "a.md:4"}
        )

        assert InterviewAnswer.model_validate(answer.model_dump()) == answer
        assert InterviewAnswer.model_validate_json(answer.model_dump_json()) == answer

    def test_the_history_survives_a_json_round_trip_by_alias(self) -> None:
        earlier = {**an_answered(), "answer": "github"}
        answer = InterviewAnswer.model_validate({**an_answered(), "history": [earlier]})

        dumped = answer.model_dump(mode="json", by_alias=True)

        assert dumped["history"][0]["answer"] == "github"
        assert dumped["history"][0]["given-by"] == "Ana"
        assert InterviewAnswer.model_validate(dumped) == answer

    @pytest.mark.parametrize("answer_id", ["TT-02.1", "TT-02.10", "F-1.3"])
    def test_an_id_with_a_positive_number_is_accepted(self, answer_id: str) -> None:
        data = an_answered()
        data["id"] = answer_id

        assert InterviewAnswer.model_validate(data).id == answer_id

    @pytest.mark.parametrize(
        ("answer_id", "topic_id"),
        [("TT-02.1", "TT-02"), ("TT-02.10", "TT-02"), ("F-1.3", "F-1")],
    )
    def test_the_topic_id_is_the_id_before_its_last_dot(self, answer_id: str, topic_id: str) -> None:
        data = an_answered()
        data["id"] = answer_id

        assert InterviewAnswer.model_validate(data).topic_id == topic_id

    def test_an_answered_answer_with_no_text_is_refused(self) -> None:
        data = an_answered()
        del data["answer"]

        with pytest.raises(SEInterviewAnswerNoText):
            InterviewAnswer.model_validate(data)

    def test_an_answered_answer_with_no_author_is_refused(self) -> None:
        data = an_answered()
        del data["given-by"]

        with pytest.raises(SEInterviewAnswerNoAuthor):
            InterviewAnswer.model_validate(data)

    def test_a_proposed_answer_with_no_text_is_refused(self) -> None:
        data = {**an_answered(), "state": "proposed", "proposed-by": "scan"}
        del data["answer"]

        with pytest.raises(SEInterviewAnswerNoText):
            InterviewAnswer.model_validate(data)

    def test_a_proposed_answer_with_no_proposer_is_refused(self) -> None:
        data = {**an_answered(), "state": "proposed"}
        del data["given-by"]

        with pytest.raises(SEInterviewAnswerNoSource):
            InterviewAnswer.model_validate(data)

    def test_a_proposed_answer_with_its_proposer_is_accepted(self) -> None:
        data = {**an_answered(), "state": "proposed", "proposed-by": "agent"}
        del data["given-by"]

        answer = InterviewAnswer.model_validate(data)

        assert answer.state == AnswerState.PROPOSED
        assert answer.given_by is None

    @pytest.mark.parametrize("state", ["open", "not-applicable"])
    def test_an_open_or_not_applicable_answer_with_no_reason_is_refused(self, state: str) -> None:
        data = {"id": "TT-02.1", "question": "Which Git host?", "state": state, "on": "2026-12-03"}

        with pytest.raises(SEInterviewAnswerNoReason):
            InterviewAnswer.model_validate(data)

    @pytest.mark.parametrize("state", ["open", "not-applicable"])
    def test_an_open_or_not_applicable_answer_with_a_reason_is_accepted(self, state: str) -> None:
        data = {
            "id": "TT-02.1",
            "question": "Which Git host?",
            "state": state,
            "on": "2026-12-03",
            "reason": "no remote yet",
        }

        answer = InterviewAnswer.model_validate(data)

        assert answer.state == AnswerState(state)
        assert answer.reason == "no remote yet"

    def test_the_kebab_case_aliases_are_what_is_written(self) -> None:
        answer = InterviewAnswer.model_validate({**an_answered(), "harness-key": "git.host", "proposed-by": "scan"})

        dumped = answer.model_dump(by_alias=True)

        assert dumped["given-by"] == "Ana"
        assert dumped["harness-key"] == "git.host"
        assert dumped["proposed-by"] == "scan"
        assert "given_by" not in dumped
        assert "harness_key" not in dumped

    def test_the_field_names_are_read_as_well_as_the_aliases(self) -> None:
        answer = InterviewAnswer(
            id="TT-02.1",
            question="Which Git host?",
            answer="gitlab",
            state=AnswerState.ANSWERED,
            given_by="Ana",
            on=date(2026, 12, 3),
            harness_key="git.host",
        )

        assert answer.given_by == "Ana"
        assert answer.harness_key == "git.host"
