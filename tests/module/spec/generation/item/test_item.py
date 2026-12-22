from __future__ import annotations

# Standard library imports
import hashlib
from datetime import date
from typing import List

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.module.setup.interview.answer.answer import InterviewAnswer
from hscaffold.model.module.setup.interview.answer.enums import AnswerState
from hscaffold.model.module.setup.interview.record.enums import RecordStatus
from hscaffold.model.module.setup.interview.record.record import InterviewRecord
from hscaffold.model.module.setup.interview.record.topic.enums import InterviewPart, TopicState
from hscaffold.model.module.setup.interview.record.topic.topic import InterviewTopic
from hscaffold.model.module.spec.generation.item.enums import GenerationPageKind
from hscaffold.model.module.spec.generation.ledger.entry.entry import GenerationEntry
from hscaffold.model.module.spec.generation.ledger.ledger import GenerationLedger
from hscaffold.module.spec.generation.item.item import GenerationItems

DAY = date(2026, 12, 3)


def an_answer(answer_id: str, question: str, state: AnswerState = AnswerState.ANSWERED) -> InterviewAnswer:
    if state == AnswerState.ANSWERED:
        return InterviewAnswer(
            id=answer_id, question=question, answer="Text.", option="free", state=state, given_by="Ana", on=DAY
        )
    return InterviewAnswer(id=answer_id, question=question, state=state, reason="Not now.", given_by="Ana", on=DAY)


def a_topic(topic_id: str, state: TopicState, answers: List[InterviewAnswer]) -> InterviewTopic:
    reason = "Because." if state in (TopicState.OPEN, TopicState.NOT_APPLICABLE) else None
    return InterviewTopic(
        id=topic_id,
        title=f"Title of {topic_id}",
        part=InterviewPart.FUNCTIONAL,
        state=state,
        reason=reason,
        answers=answers,
    )


def a_record(topics: List[InterviewTopic]) -> InterviewRecord:
    return InterviewRecord(
        project_name="acme-api",
        status=RecordStatus.CONFIRMED,
        catalogue_version="1",
        started=DAY,
        ai_tool="claude-code",
        topics=topics,
        confirmed_by="Ana",
        confirmed_on=DAY,
    )


def mixed_record() -> InterviewRecord:
    return a_record(
        [
            a_topic("FT-03", TopicState.OPEN, [an_answer("FT-03.1", "Where?", AnswerState.OPEN)]),
            a_topic(
                "FT-01",
                TopicState.ANSWERED,
                [
                    an_answer("FT-01.1", "What does it do?  "),
                    an_answer("FT-01.2", "Who uses it", AnswerState.NOT_APPLICABLE),
                    an_answer("FT-01.3", "Which plan?"),
                ],
            ),
            a_topic("FT-02", TopicState.NOT_APPLICABLE, []),
            a_topic("FT-04", TopicState.OPEN, [an_answer("FT-04.1", "When?", AnswerState.OPEN)]),
            a_topic("FT-05", TopicState.ANSWERED, [an_answer("FT-05.1", "Why?")]),
        ]
    )


class TestGenerationItems:
    def test_the_digest_is_the_sha_256_of_the_utf_8_bytes(self) -> None:
        assert GenerationItems().digest("café") == hashlib.sha256("café".encode()).hexdigest()

    def test_the_digest_is_64_lower_case_characters(self) -> None:
        digest = GenerationItems().digest("facts")
        assert len(digest) == 64
        assert digest == digest.lower()

    def test_decisions_come_first_then_questions_sorted_by_id(self) -> None:
        items = GenerationItems().items(mixed_record())
        assert [(item.item_id, item.kind) for item in items] == [
            ("FT-01.1", GenerationPageKind.DECISION),
            ("FT-01.3", GenerationPageKind.DECISION),
            ("FT-05.1", GenerationPageKind.DECISION),
            ("FT-03", GenerationPageKind.QUESTION),
            ("FT-04", GenerationPageKind.QUESTION),
        ]

    def test_a_decision_takes_its_topic_its_title_and_its_digest_from_the_answer(self) -> None:
        record = mixed_record()
        item = GenerationItems().items(record)[0]
        answer = record.topics[1].answers[0]
        assert item.topic_id == "FT-01"
        assert item.title == "What does it do"
        assert item.digest == hashlib.sha256(answer.model_dump_json(by_alias=True).encode("utf-8")).hexdigest()

    def test_a_question_takes_its_id_its_title_and_its_digest_from_the_topic(self) -> None:
        record = mixed_record()
        item = GenerationItems().items(record)[3]
        topic = record.topics[0]
        assert item.item_id == item.topic_id == "FT-03"
        assert item.title == "Title of FT-03"
        assert item.digest == hashlib.sha256(topic.model_dump_json(by_alias=True).encode("utf-8")).hexdigest()

    @pytest.mark.parametrize(
        "state", [TopicState.NOT_APPLICABLE, TopicState.PENDING, TopicState.IN_PROGRESS, TopicState.TO_REVIEW]
    )
    def test_a_topic_that_is_neither_answered_nor_open_gives_no_item(self, state: TopicState) -> None:
        record = a_record([a_topic("FT-01", state, [])])
        assert GenerationItems().items(record) == []

    def test_an_answer_that_is_not_answered_gives_no_decision(self) -> None:
        record = a_record(
            [a_topic("FT-01", TopicState.ANSWERED, [an_answer("FT-01.1", "Who?", AnswerState.NOT_APPLICABLE)])]
        )
        assert GenerationItems().items(record) == []

    def test_the_same_record_gives_the_same_items(self) -> None:
        assert GenerationItems().items(mixed_record()) == GenerationItems().items(mixed_record())

    def test_a_changed_answer_changes_the_digest_of_its_item_only(self) -> None:
        before = GenerationItems().items(mixed_record())
        record = mixed_record()
        topics = list(record.topics)
        answers = list(topics[1].answers)
        answers[0] = answers[0].model_copy(update={"answer": "Another text."})
        topics[1] = topics[1].model_copy(update={"answers": answers})
        after = GenerationItems().items(record.model_copy(update={"topics": topics}))
        assert after[0].digest != before[0].digest
        assert [item.digest for item in after[1:]] == [item.digest for item in before[1:]]

    def test_every_item_is_pending_against_an_empty_ledger(self) -> None:
        items = GenerationItems().items(mixed_record())
        assert GenerationItems().pending(items, GenerationLedger(record="INTERVIEW.md")) == items

    def test_an_item_with_the_same_digest_is_not_pending(self) -> None:
        items = GenerationItems().items(mixed_record())
        entries = [
            GenerationEntry(item_id=item.item_id, spec_id=f"D-F1-{index:02d}", path=f"p{index}.md", digest=item.digest)
            for index, item in enumerate(items, start=1)
        ]
        ledger = GenerationLedger(record="INTERVIEW.md", entries=entries)
        assert GenerationItems().pending(items, ledger) == []

    def test_a_changed_digest_a_missing_entry_and_a_none_digest_are_pending_in_order(self) -> None:
        items = GenerationItems().items(mixed_record())
        entries = [
            GenerationEntry(item_id=items[0].item_id, spec_id="D-F1-01", path="a.md", digest="0" * 64),
            GenerationEntry(item_id=items[1].item_id, spec_id="D-F1-02", path="b.md", digest=items[1].digest),
            GenerationEntry(item_id=items[3].item_id, spec_id="Q-F1-01", path="c.md"),
        ]
        ledger = GenerationLedger(record="INTERVIEW.md", entries=entries)
        assert GenerationItems().pending(items, ledger) == [items[0], items[2], items[3], items[4]]
