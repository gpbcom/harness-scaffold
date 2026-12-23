from __future__ import annotations

from typing import List, Optional

import pytest

from hscaffold.model.module.setup.interview.answer.enums import AnswerState
from hscaffold.model.module.setup.interview.record.topic.enums import TopicState
from hscaffold.model.module.spec.data.model.enums import StorageGateState
from hscaffold.module.spec.data.model.exception import SEDataModelNotConfirmed
from hscaffold.module.spec.data.model.gate.gate import StorageGate
from tests.module.spec.data.model.gate.helpers import COMPLETE, DAY, LATER, NOW, a_record, topic_of

ANSWERED = TopicState.ANSWERED
PENDING = TopicState.PENDING
NA = TopicState.NOT_APPLICABLE


class TestStorageGate:
    def test_the_constants_name_the_topics_and_the_options(self) -> None:
        assert StorageGate.PERSONAS_TOPIC == "FT-06"
        assert StorageGate.ENTITIES_TOPIC == "FT-11"
        assert StorageGate.STORAGE_TOPICS == ("TT-34", "TT-35")
        assert StorageGate.QUESTION == "Are the personas and the entities complete?"
        assert StorageGate.COMPLETE_OPTION == "complete"
        assert StorageGate.NOW_OPTION == "ask-storage-now"
        assert StorageGate.CONFIRMATION == "confirmation"

    def test_storage_is_asked_when_the_person_says_both_are_complete(self) -> None:
        record = a_record(gate=[COMPLETE])
        gate = StorageGate()
        assert gate.state(record) == StorageGateState.OPEN
        assert gate.missing(record) == []
        assert not gate.holds(record, "TT-34")
        assert not gate.holds(record, "TT-35")

    def test_the_tool_asks_and_waits_when_the_person_is_not_yet_sure(self) -> None:
        record = a_record()
        gate = StorageGate()
        assert gate.state(record) == StorageGateState.WAITING
        assert gate.missing(record) == [StorageGate.CONFIRMATION]
        assert gate.holds(record, "TT-34")
        assert gate.holds(record, "TT-35")

    @pytest.mark.parametrize(
        ("personas", "entities"), [(PENDING, PENDING), (ANSWERED, PENDING), (PENDING, ANSWERED), (None, ANSWERED)]
    )
    def test_asking_storage_now_lifts_the_gate_whatever_the_topics(
        self, personas: Optional[TopicState], entities: Optional[TopicState]
    ) -> None:
        record = a_record(personas=personas, entities=entities, gate=[NOW])
        gate = StorageGate()
        assert gate.state(record) == StorageGateState.LIFTED
        assert gate.missing(record) == []
        assert not gate.holds(record, "TT-34")
        assert not gate.holds(record, "TT-35")

    def test_a_project_with_no_personas_or_entities_of_its_own_has_the_gate_open(self) -> None:
        record = a_record(personas=NA, entities=NA)
        gate = StorageGate()
        assert gate.state(record) == StorageGateState.NOT_APPLICABLE
        assert gate.missing(record) == []
        assert not gate.holds(record, "TT-34")

    @pytest.mark.parametrize(("personas", "entities"), [(None, ANSWERED), (ANSWERED, None), (None, None)])
    def test_a_record_without_the_personas_or_the_entities_keeps_todays_order(
        self, personas: Optional[TopicState], entities: Optional[TopicState]
    ) -> None:
        record = a_record(personas=personas, entities=entities)
        gate = StorageGate()
        assert gate.state(record) == StorageGateState.NOT_APPLICABLE
        assert not gate.holds(record, "TT-34")
        assert not gate.holds(record, "TT-35")

    @pytest.mark.parametrize("topic_id", ["FT-01", "FT-06", "FT-11", "TT-01", "TT-36", "TT-3"])
    def test_a_topic_other_than_the_storage_topics_is_never_held(self, topic_id: str) -> None:
        assert not StorageGate().holds(a_record(), topic_id)

    @pytest.mark.parametrize(
        ("personas", "entities", "expected"),
        [
            (PENDING, ANSWERED, ["FT-06"]),
            (ANSWERED, PENDING, ["FT-11"]),
            (PENDING, PENDING, ["FT-06", "FT-11"]),
            (ANSWERED, ANSWERED, ["confirmation"]),
        ],
    )
    def test_the_missing_parts_come_in_order(
        self, personas: TopicState, entities: TopicState, expected: List[str]
    ) -> None:
        assert StorageGate().missing(a_record(personas=personas, entities=entities)) == expected

    def test_both_topics_answered_without_a_confirmation_wait(self) -> None:
        assert StorageGate().state(a_record(gate=[None])) == StorageGateState.WAITING

    def test_a_confirmation_does_not_open_the_gate_while_a_topic_is_not_answered(self) -> None:
        record = a_record(personas=PENDING, gate=[COMPLETE])
        gate = StorageGate()
        assert gate.state(record) == StorageGateState.WAITING
        assert gate.missing(record) == ["FT-06"]
        assert gate.holds(record, "TT-34")

    @pytest.mark.parametrize(
        ("gate", "expected"),
        [
            ([COMPLETE, NOW], StorageGateState.LIFTED),
            ([NOW, COMPLETE], StorageGateState.OPEN),
        ],
    )
    def test_the_latest_gate_answer_decides(self, gate: List[str], expected: StorageGateState) -> None:
        assert StorageGate().state(a_record(gate=gate)) == expected

    def test_a_record_without_the_gate_topic_still_waits(self) -> None:
        record = a_record(with_gate_topic=False)
        gate = StorageGate()
        assert gate.state(record) == StorageGateState.WAITING
        assert gate.holds(record, "TT-34")

    def test_confirming_opens_the_gate_with_one_answer_of_the_last_storage_topic(self) -> None:
        gate = StorageGate()
        record = gate.confirm(a_record(), "Ben", LATER)
        assert gate.state(record) == StorageGateState.OPEN
        answers = topic_of(record, "TT-35").answers
        assert [answer.id for answer in answers] == ["TT-35.1"]
        answer = answers[0]
        assert answer.state == AnswerState.ANSWERED
        assert answer.question == StorageGate.QUESTION
        assert answer.option == StorageGate.COMPLETE_OPTION
        assert answer.given_by == "Ben"
        assert answer.on == LATER

    def test_the_new_answer_is_one_more_than_the_highest_number_of_the_topic(self) -> None:
        record = a_record(gate=[None, None, COMPLETE])
        record = StorageGate().confirm(record, "Ben", LATER)
        assert [answer.id for answer in topic_of(record, "TT-35").answers][-1] == "TT-35.4"

    def test_lifting_the_gate_records_the_option_ask_storage_now(self) -> None:
        gate = StorageGate()
        record = gate.lift(a_record(personas=PENDING, entities=PENDING), "Ben", LATER)
        assert gate.state(record) == StorageGateState.LIFTED
        answer = topic_of(record, "TT-35").answers[-1]
        assert answer.id == "TT-35.1"
        assert answer.option == StorageGate.NOW_OPTION
        assert answer.question == StorageGate.QUESTION
        assert answer.given_by == "Ben"
        assert answer.on == LATER
        assert answer.state == AnswerState.ANSWERED

    @pytest.mark.parametrize(
        ("method", "personas", "entities"),
        [
            ("confirm", ANSWERED, ANSWERED),
            ("lift", ANSWERED, ANSWERED),
            ("lift", PENDING, ANSWERED),
            ("lift", PENDING, PENDING),
        ],
    )
    def test_the_personas_and_the_entities_and_the_storage_state_are_never_changed(
        self, method: str, personas: TopicState, entities: TopicState
    ) -> None:
        before = a_record(personas=personas, entities=entities, storage=PENDING)
        after = getattr(StorageGate(), method)(before, "Ben", LATER)
        assert topic_of(after, "FT-06") == topic_of(before, "FT-06")
        assert topic_of(after, "FT-11") == topic_of(before, "FT-11")
        assert topic_of(after, "TT-35").state == topic_of(before, "TT-35").state
        assert topic_of(after, "TT-34") == topic_of(before, "TT-34")

    def test_confirming_leaves_the_record_given_untouched(self) -> None:
        before = a_record()
        snapshot = before.model_copy(deep=True)
        StorageGate().confirm(before, "Ben", LATER)
        assert before == snapshot

    @pytest.mark.parametrize(
        ("personas", "entities", "named"),
        [
            (PENDING, ANSWERED, ["FT-06"]),
            (ANSWERED, PENDING, ["FT-11"]),
            (PENDING, PENDING, ["FT-06", "FT-11"]),
            (None, ANSWERED, ["FT-06"]),
        ],
    )
    def test_confirming_with_a_topic_not_answered_is_refused_naming_it(
        self, personas: Optional[TopicState], entities: TopicState, named: List[str]
    ) -> None:
        with pytest.raises(SEDataModelNotConfirmed) as raised:
            StorageGate().confirm(a_record(personas=personas, entities=entities), "Ben", DAY)
        for topic_id in named:
            assert topic_id in raised.value.message

    def test_confirming_a_record_without_the_gate_topic_is_refused(self) -> None:
        with pytest.raises(SEDataModelNotConfirmed):
            StorageGate().confirm(a_record(with_gate_topic=False), "Ben", DAY)

    def test_lifting_a_record_without_the_gate_topic_returns_it_unchanged(self) -> None:
        record = a_record(with_gate_topic=False)
        assert StorageGate().lift(record, "Ben", DAY) == record

    def test_lifting_never_refuses_a_record_without_the_personas(self) -> None:
        record = a_record(personas=None, entities=None)
        lifted = StorageGate().lift(record, "Ben", DAY)
        assert topic_of(lifted, "TT-35").answers[-1].option == StorageGate.NOW_OPTION
