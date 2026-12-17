from __future__ import annotations

# Standard library imports
from datetime import date, datetime
from typing import Dict, List, Optional, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.setup.interview.record.enums import RecordStatus
from hscaffold.model.module.setup.interview.record.exception import (
    SEInterviewRecordDuplicateTopic,
    SEInterviewRecordInvalidAiTool,
    SEInterviewRecordInvalidCatalogueVersion,
    SEInterviewRecordInvalidConfirmation,
    SEInterviewRecordInvalidConfirmedBy,
    SEInterviewRecordInvalidConfirmedOn,
    SEInterviewRecordInvalidProjectName,
    SEInterviewRecordInvalidStarted,
    SEInterviewRecordInvalidStatus,
    SEInterviewRecordInvalidTopics,
    SEInvalidInterviewRecordException,
)
from hscaffold.model.module.setup.interview.record.record import InterviewRecord


def an_answer(answer_id: str, state: str = "answered") -> Dict[str, JsonValue]:
    answer: Dict[str, JsonValue] = {
        "id": answer_id,
        "question": "Which one?",
        "answer": "gitlab",
        "state": state,
        "on": "2026-12-03",
    }
    if state == "proposed":
        answer["proposed-by"] = "scan"
    else:
        answer["given-by"] = "Ana"
    return answer


def a_topic(topic_id: str, state: str = "pending", answers: Optional[List[JsonValue]] = None) -> Dict[str, JsonValue]:
    topic: Dict[str, JsonValue] = {"id": topic_id, "title": f"Topic {topic_id}", "part": "technical", "state": state}
    if state in ("open", "not-applicable"):
        topic["reason"] = "a reason"
    if answers is not None:
        topic["answers"] = answers
    return topic


def a_record(topics: Optional[List[JsonValue]] = None) -> Dict[str, JsonValue]:
    record: Dict[str, JsonValue] = {
        "project-name": "acme-api",
        "catalogue-version": 1,
        "started": "2026-12-03",
        "ai-tool": "claude-code",
    }
    if topics is not None:
        record["topics"] = topics
    return record


class TestInterviewRecord:
    def test_defaults(self) -> None:
        record = InterviewRecord.model_validate(a_record())

        assert record.project_name == "acme-api"
        assert record.status == RecordStatus.DRAFT
        assert record.catalogue_version == "1"
        assert record.started == date(2026, 12, 3)
        assert record.ai_tool == "claude-code"
        assert record.topics == []
        assert record.confirmed_by is None
        assert record.confirmed_on is None

    def test_full_valid_construction(self) -> None:
        record = InterviewRecord.model_validate(
            {
                "project-name": " acme-api ",
                "status": " in-review ",
                "catalogue-version": " 2 ",
                "started": date(2026, 12, 3),
                "ai-tool": " claude-code ",
                "topics": [a_topic("TT-01"), a_topic("TT-02")],
            }
        )

        assert record.project_name == "acme-api"
        assert record.status == RecordStatus.IN_REVIEW
        assert record.catalogue_version == "2"
        assert record.started == date(2026, 12, 3)
        assert record.ai_tool == "claude-code"
        assert [topic.id for topic in record.topics] == ["TT-01", "TT-02"]

    def test_full_valid_confirmed_construction(self) -> None:
        record = InterviewRecord.model_validate(
            {**a_record(), "status": "confirmed", "confirmed-by": " Ana ", "confirmed-on": date(2026, 12, 5)}
        )

        assert record.status == RecordStatus.CONFIRMED
        assert record.confirmed_by == "Ana"
        assert record.confirmed_on == date(2026, 12, 5)

    @pytest.mark.parametrize("field", ["status", "topics", "confirmed-by", "confirmed-on"])
    def test_none_becomes_the_default(self, field: str) -> None:
        data = a_record()
        data[field] = None

        record = InterviewRecord.model_validate(data)

        assert record.status == RecordStatus.DRAFT
        assert record.topics == []
        assert record.confirmed_by is None
        assert record.confirmed_on is None

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("project-name", "", SEInterviewRecordInvalidProjectName),
            ("project-name", "   ", SEInterviewRecordInvalidProjectName),
            ("project-name", 5, SEInterviewRecordInvalidProjectName),
            ("project-name", None, SEInterviewRecordInvalidProjectName),
            ("status", "unknown", SEInterviewRecordInvalidStatus),
            ("status", "", SEInterviewRecordInvalidStatus),
            ("status", 5, SEInterviewRecordInvalidStatus),
            ("catalogue-version", "", SEInterviewRecordInvalidCatalogueVersion),
            ("catalogue-version", "  ", SEInterviewRecordInvalidCatalogueVersion),
            ("catalogue-version", True, SEInterviewRecordInvalidCatalogueVersion),
            ("catalogue-version", False, SEInterviewRecordInvalidCatalogueVersion),
            ("catalogue-version", ["1"], SEInterviewRecordInvalidCatalogueVersion),
            ("catalogue-version", None, SEInterviewRecordInvalidCatalogueVersion),
            ("started", "", SEInterviewRecordInvalidStarted),
            ("started", "03/12/2026", SEInterviewRecordInvalidStarted),
            ("started", 5, SEInterviewRecordInvalidStarted),
            ("started", None, SEInterviewRecordInvalidStarted),
            ("ai-tool", "", SEInterviewRecordInvalidAiTool),
            ("ai-tool", "   ", SEInterviewRecordInvalidAiTool),
            ("ai-tool", 5, SEInterviewRecordInvalidAiTool),
            ("ai-tool", None, SEInterviewRecordInvalidAiTool),
            ("topics", "TT-01", SEInterviewRecordInvalidTopics),
            ("topics", 5, SEInterviewRecordInvalidTopics),
            ("topics", {"id": "TT-01"}, SEInterviewRecordInvalidTopics),
            ("confirmed-by", "", SEInterviewRecordInvalidConfirmedBy),
            ("confirmed-by", "   ", SEInterviewRecordInvalidConfirmedBy),
            ("confirmed-by", 5, SEInterviewRecordInvalidConfirmedBy),
            ("confirmed-on", "", SEInterviewRecordInvalidConfirmedOn),
            ("confirmed-on", "03/12/2026", SEInterviewRecordInvalidConfirmedOn),
            ("confirmed-on", "not a date", SEInterviewRecordInvalidConfirmedOn),
            ("confirmed-on", 5, SEInterviewRecordInvalidConfirmedOn),
            ("confirmed-on", datetime(2026, 12, 5, 10, 0), SEInterviewRecordInvalidConfirmedOn),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        data = a_record()
        data[field] = value

        with pytest.raises(exception):
            InterviewRecord.model_validate(data)

    @pytest.mark.parametrize(
        "exception",
        [
            SEInterviewRecordDuplicateTopic,
            SEInterviewRecordInvalidAiTool,
            SEInterviewRecordInvalidCatalogueVersion,
            SEInterviewRecordInvalidConfirmation,
            SEInterviewRecordInvalidConfirmedBy,
            SEInterviewRecordInvalidConfirmedOn,
            SEInterviewRecordInvalidProjectName,
            SEInterviewRecordInvalidStarted,
            SEInterviewRecordInvalidStatus,
            SEInterviewRecordInvalidTopics,
        ],
    )
    def test_every_exception_is_an_invalid_model_exception(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidInterviewRecordException)
        assert issubclass(SEInvalidInterviewRecordException, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        data = a_record()
        data["colour"] = "red"

        with pytest.raises(ValidationError):
            InterviewRecord.model_validate(data)

    def test_the_model_is_frozen(self) -> None:
        record = InterviewRecord.model_validate(a_record())

        with pytest.raises(ValidationError):
            record.ai_tool = "other"

    def test_round_trip(self) -> None:
        record = InterviewRecord.model_validate(
            a_record([a_topic("TT-01", "answered", [an_answer("TT-01.1")]), a_topic("TT-02")])
        )

        assert InterviewRecord.model_validate(record.model_dump()) == record
        assert InterviewRecord.model_validate_json(record.model_dump_json()) == record

    def test_a_confirmed_record_round_trips_with_its_kebab_case_keys(self) -> None:
        record = InterviewRecord.model_validate(
            {**a_record(), "status": "confirmed", "confirmed-by": "Ana", "confirmed-on": "2026-12-05"}
        )

        dumped = record.model_dump(mode="json", by_alias=True)

        assert dumped["confirmed-by"] == "Ana"
        assert dumped["confirmed-on"] == "2026-12-05"
        assert "confirmed_by" not in dumped
        assert InterviewRecord.model_validate(dumped) == record

    @pytest.mark.parametrize(
        "extra",
        [
            {"status": "confirmed"},
            {"status": "confirmed", "confirmed-by": "Ana"},
            {"status": "confirmed", "confirmed-on": "2026-12-05"},
            {"status": "draft", "confirmed-by": "Ana", "confirmed-on": "2026-12-05"},
            {"status": "in-review", "confirmed-by": "Ana"},
            {"status": "in-review", "confirmed-on": "2026-12-05"},
        ],
    )
    def test_a_confirmed_record_has_both_confirmation_fields_and_any_other_has_neither(
        self, extra: Dict[str, JsonValue]
    ) -> None:
        with pytest.raises(SEInterviewRecordInvalidConfirmation):
            InterviewRecord.model_validate({**a_record(), **extra})

    def test_the_unsettled_topics_are_the_unsettled_ones_in_record_order(self) -> None:
        record = InterviewRecord.model_validate(
            a_record(
                [
                    a_topic("TT-05", "to-review"),
                    a_topic("TT-01", "answered"),
                    a_topic("TT-03", "pending"),
                    a_topic("TT-04", "open"),
                    a_topic("TT-02", "in-progress"),
                    a_topic("TT-06", "not-applicable"),
                ]
            )
        )

        assert [topic.id for topic in record.unsettled_topics] == ["TT-05", "TT-03", "TT-02"]

    def test_a_record_with_no_topic_is_not_confirmable(self) -> None:
        assert InterviewRecord.model_validate(a_record()).is_confirmable is False

    @pytest.mark.parametrize("state", ["pending", "in-progress", "to-review"])
    def test_a_record_with_an_unsettled_topic_is_not_confirmable(self, state: str) -> None:
        record = InterviewRecord.model_validate(a_record([a_topic("TT-01", "answered"), a_topic("TT-02", state)]))

        assert record.is_confirmable is False

    def test_a_record_with_a_proposal_is_not_confirmable(self) -> None:
        record = InterviewRecord.model_validate(
            a_record([a_topic("TT-01", "answered", [an_answer("TT-01.1", "proposed")])])
        )

        assert record.is_confirmable is False

    def test_a_record_whose_topics_are_answered_open_or_not_applicable_is_confirmable(self) -> None:
        record = InterviewRecord.model_validate(
            a_record([a_topic("TT-01", "answered"), a_topic("TT-02", "open"), a_topic("TT-03", "not-applicable")])
        )

        assert record.is_confirmable is True

    @pytest.mark.parametrize(("value", "expected"), [(1, "1"), (12, "12"), ("3", "3"), (0, "0")])
    def test_an_integer_catalogue_version_becomes_its_string(self, value: int, expected: str) -> None:
        data = a_record()
        data["catalogue-version"] = value

        assert InterviewRecord.model_validate(data).catalogue_version == expected

    def test_a_duplicate_topic_is_refused(self) -> None:
        with pytest.raises(SEInterviewRecordDuplicateTopic):
            InterviewRecord.model_validate(a_record([a_topic("TT-01"), a_topic("TT-01", "answered")]))

    def test_the_decisions_are_the_answered_topics_sorted_by_id(self) -> None:
        record = InterviewRecord.model_validate(
            a_record(
                [
                    a_topic("TT-03", "answered"),
                    a_topic("TT-01", "answered"),
                    a_topic("TT-02", "pending"),
                    a_topic("TT-04", "open"),
                ]
            )
        )

        assert [topic.id for topic in record.decisions] == ["TT-01", "TT-03"]

    def test_the_proposals_are_every_proposed_answer_in_topic_order(self) -> None:
        record = InterviewRecord.model_validate(
            a_record(
                [
                    a_topic("TT-02", "to-review", [an_answer("TT-02.1", "proposed"), an_answer("TT-02.2")]),
                    a_topic("TT-01", "to-review", [an_answer("TT-01.1"), an_answer("TT-01.2", "proposed")]),
                ]
            )
        )

        assert [answer.id for answer in record.proposals] == ["TT-02.1", "TT-01.2"]

    def test_there_is_no_proposal_when_nothing_is_proposed(self) -> None:
        record = InterviewRecord.model_validate(a_record([a_topic("TT-01", "answered", [an_answer("TT-01.1")])]))

        assert record.proposals == []

    def test_the_open_topics_are_sorted_by_id(self) -> None:
        record = InterviewRecord.model_validate(
            a_record([a_topic("TT-03", "open"), a_topic("TT-01", "open"), a_topic("TT-02", "not-applicable")])
        )

        assert [topic.id for topic in record.open_topics] == ["TT-01", "TT-03"]

    def test_the_not_applicable_topics_are_sorted_by_id(self) -> None:
        record = InterviewRecord.model_validate(
            a_record([a_topic("TT-03", "not-applicable"), a_topic("TT-01", "not-applicable"), a_topic("TT-02", "open")])
        )

        assert [topic.id for topic in record.not_applicable_topics] == ["TT-01", "TT-03"]

    def test_a_topic_is_found_by_its_id(self) -> None:
        record = InterviewRecord.model_validate(a_record([a_topic("TT-01"), a_topic("TT-02")]))

        found = record.topic("TT-02")

        assert found is not None
        assert found.id == "TT-02"

    def test_an_unknown_topic_is_none(self) -> None:
        record = InterviewRecord.model_validate(a_record([a_topic("TT-01")]))

        assert record.topic("TT-09") is None

    def test_the_kebab_case_aliases_are_what_is_written(self) -> None:
        record = InterviewRecord.model_validate(a_record())

        dumped = record.model_dump(by_alias=True)

        assert dumped["project-name"] == "acme-api"
        assert dumped["catalogue-version"] == "1"
        assert dumped["ai-tool"] == "claude-code"
        assert "project_name" not in dumped
        assert "catalogue_version" not in dumped
        assert "ai_tool" not in dumped

    def test_the_field_names_are_read_as_well_as_the_aliases(self) -> None:
        record = InterviewRecord(
            project_name="acme-api", catalogue_version="1", started=date(2026, 12, 3), ai_tool="claude-code"
        )

        assert record.project_name == "acme-api"
        assert record.ai_tool == "claude-code"
