from __future__ import annotations

# Standard library imports
from typing import List, Tuple

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.module.setup.interview.answer.enums import AnswerState
from hscaffold.model.module.setup.interview.record.record import InterviewRecord
from hscaffold.model.module.spec.data.model.entity.entity import DataEntity
from hscaffold.model.module.spec.data.model.field.field import DataField
from hscaffold.model.module.spec.data.model.relation.relation import DataRelation
from hscaffold.module.spec.data.model.exception import SEDataModelNotConfirmed
from hscaffold.module.spec.data.model.record.record import DataModelRecord
from tests.module.spec.data.model.draft.helpers import DataModelSamples


class TestDataModelRecord:
    def _customer(self) -> DataEntity:
        return DataEntity(
            name="Customer",
            fields=[DataField(name="id", type="uuid"), DataField(name="email", type="text")],
            relations=[DataRelation(target="Order")],
            states=["active"],
            invariants=["The email is unique."],
        )

    def _order(self) -> DataEntity:
        return DataEntity(name="Order")

    def _write(self, entities: List[DataEntity]) -> Tuple[InterviewRecord, InterviewRecord]:
        samples = DataModelSamples()
        record = samples.record()
        return record, DataModelRecord().write(record, entities, "ana", samples.DAY)

    def test_the_topic_and_the_question_are_tt_35(self) -> None:
        assert DataModelRecord.TOPIC == "TT-35"
        assert DataModelRecord.QUESTION == "Approve the data model entity {name}?"

    def test_the_text_holds_the_name_the_fields_the_relations_the_states_and_the_invariants(self) -> None:
        text = DataModelRecord().text(self._customer())
        assert text.startswith("Customer: ")
        assert "\n" not in text
        for part in ("id uuid", "email text", "Order", "active", "The email is unique."):
            assert part in text

    def test_the_name_is_the_text_before_the_first_colon(self) -> None:
        record = DataModelRecord()
        assert record.name_of(record.text(self._customer())) == "Customer"
        assert record.name_of("A: b: c") == "A"

    @pytest.mark.parametrize("text", ["no separator", "", "name:no space"])
    def test_a_text_without_a_colon_and_a_space_has_no_name(self, text: str) -> None:
        assert DataModelRecord().name_of(text) is None

    def test_write_adds_one_answered_answer_per_entity(self) -> None:
        before, after = self._write([self._customer(), self._order()])
        old = next(topic for topic in before.topics if topic.id == "TT-35")
        new = next(topic for topic in after.topics if topic.id == "TT-35")
        added = new.answers[len(old.answers) :]
        assert len(added) == 2
        assert [answer.state for answer in added] == [AnswerState.ANSWERED, AnswerState.ANSWERED]
        assert [answer.question for answer in added] == [
            "Approve the data model entity Customer?",
            "Approve the data model entity Order?",
        ]
        assert added[0].answer == DataModelRecord().text(self._customer())
        assert all(answer.given_by == "ana" for answer in added)
        assert all(answer.on == DataModelSamples.DAY for answer in added)

    def test_the_ids_continue_the_numbering_of_the_topic(self) -> None:
        _, after = self._write([self._customer(), self._order()])
        new = next(topic for topic in after.topics if topic.id == "TT-35")
        assert [answer.id for answer in new.answers] == ["TT-35.1", "TT-35.2", "TT-35.3"]

    def test_no_other_topic_is_changed(self) -> None:
        before, after = self._write([self._customer()])
        others = [topic for topic in before.topics if topic.id != "TT-35"]
        assert [topic for topic in after.topics if topic.id != "TT-35"] == others

    def test_the_gate_answer_is_kept(self) -> None:
        before, after = self._write([self._customer()])
        old = next(topic for topic in before.topics if topic.id == "TT-35")
        new = next(topic for topic in after.topics if topic.id == "TT-35")
        assert new.answers[0] == old.answers[0]

    def test_a_rejected_entity_that_is_not_passed_is_not_in_the_record(self) -> None:
        _, after = self._write([self._customer()])
        assert DataModelRecord().entities(after) == ["Customer"]

    def test_entities_reads_the_names_back_in_order(self) -> None:
        _, after = self._write([self._customer(), self._order()])
        assert DataModelRecord().entities(after) == ["Customer", "Order"]

    def test_entities_lists_a_name_once(self) -> None:
        samples = DataModelSamples()
        writer = DataModelRecord()
        _, once = self._write([self._customer()])
        twice = writer.write(once, [self._customer()], "ana", samples.DAY)
        assert writer.entities(twice) == ["Customer"]

    def test_the_gate_answer_is_not_an_entity(self) -> None:
        assert DataModelRecord().entities(DataModelSamples().record()) == []

    def test_a_record_without_a_tt_35_topic_gives_no_entity(self) -> None:
        assert DataModelRecord().entities(DataModelSamples().record(storage=False)) == []

    def test_write_on_a_record_without_a_tt_35_topic_raises(self) -> None:
        samples = DataModelSamples()
        with pytest.raises(SEDataModelNotConfirmed):
            DataModelRecord().write(samples.record(storage=False), [self._customer()], "ana", samples.DAY)

    def test_the_record_passed_in_is_never_changed(self) -> None:
        samples = DataModelSamples()
        record = samples.record()
        before = record.model_copy(deep=True)
        DataModelRecord().write(record, [self._customer()], "ana", samples.DAY)
        assert record == before
