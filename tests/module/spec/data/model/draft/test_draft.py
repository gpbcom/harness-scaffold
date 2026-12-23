from __future__ import annotations

# Standard library imports
import asyncio
from typing import Tuple

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.module.spec.data.model.draft.draft import DataModelDraft
from hscaffold.module.spec.data.model.draft.draft import DataModelDrafting
from hscaffold.module.spec.data.model.exception import SEDataModelAgentFailed, SEDataModelNotConfirmed
from tests.module.spec.data.model.draft.helpers import DataModelSamples
from tests.module.spec.data.model.draft.stand_in_agent import StandInDataModelAgent


class TestDataModelDrafting:
    def _drafting(self, fail: bool = False) -> Tuple[DataModelDrafting, StandInDataModelAgent]:
        agent = StandInDataModelAgent(DataModelSamples().draft(), fail=fail)
        return DataModelDrafting(agent), agent

    def test_an_unconfirmed_record_is_refused_and_the_agent_is_not_called(self) -> None:
        drafting, agent = self._drafting()
        with pytest.raises(SEDataModelNotConfirmed):
            asyncio.run(drafting.draft(DataModelSamples().record(confirmed=False)))
        assert agent.calls == 0

    @pytest.mark.parametrize(
        ("personas", "entities", "part"),
        [(False, True, "FT-06"), (True, False, "FT-11")],
    )
    def test_the_refusal_names_the_missing_part(self, personas: bool, entities: bool, part: str) -> None:
        drafting, _ = self._drafting()
        record = DataModelSamples().record(personas=personas, entities=entities, confirmed=False)
        with pytest.raises(SEDataModelNotConfirmed) as raised:
            asyncio.run(drafting.draft(record))
        assert part in str(raised.value)

    def test_when_both_are_answered_but_not_confirmed_the_refusal_names_both_topics(self) -> None:
        drafting, _ = self._drafting()
        with pytest.raises(SEDataModelNotConfirmed) as raised:
            asyncio.run(drafting.draft(DataModelSamples().record(confirmed=False)))
        assert "FT-06" in str(raised.value)
        assert "FT-11" in str(raised.value)

    def test_a_confirmed_record_gives_the_entities_of_the_agent_in_one_call(self) -> None:
        drafting, agent = self._drafting()
        result = asyncio.run(drafting.draft(DataModelSamples().record()))
        assert agent.calls == 1
        assert [entity.name for entity in result.entities] == ["Customer", "Order", "Invoice"]

    def test_each_entity_keeps_its_fields_relations_states_and_invariants(self) -> None:
        drafting, _ = self._drafting()
        customer = asyncio.run(drafting.draft(DataModelSamples().record())).entity("customer")
        assert customer is not None
        assert [field.name for field in customer.fields] == ["id", "email"]
        assert [relation.target for relation in customer.relations] == ["Order"]
        assert customer.states == ["active", "closed"]
        assert customer.invariants == ["The email is unique."]

    def test_an_entity_the_answers_do_not_name_comes_back_not_known(self) -> None:
        drafting, _ = self._drafting()
        result = asyncio.run(drafting.draft(DataModelSamples().record()))
        known = {entity.name: entity.known for entity in result.entities}
        assert known == {"Customer": True, "Order": True, "Invoice": False}

    def test_the_given_model_goes_to_the_agent(self) -> None:
        drafting, agent = self._drafting()
        given = DataModelDraft(entities=[])
        asyncio.run(drafting.draft(DataModelSamples().record(), given))
        assert agent.given_seen == [given]

    def test_a_failing_agent_raises_the_agent_error(self) -> None:
        drafting, agent = self._drafting(fail=True)
        with pytest.raises(SEDataModelAgentFailed):
            asyncio.run(drafting.draft(DataModelSamples().record()))
        assert agent.calls == 1

    def test_the_record_passed_in_is_never_changed(self) -> None:
        drafting, _ = self._drafting()
        record = DataModelSamples().record()
        before = record.model_copy(deep=True)
        asyncio.run(drafting.draft(record))
        assert record == before
        assert record.topics == before.topics

    @pytest.mark.parametrize(
        ("name", "expected"),
        [
            ("Customer", True),
            ("customer", True),
            ("ORDER", True),
            ("Order", True),
            ("Invoice", False),
            ("Reorder", False),
            ("Cust", False),
        ],
    )
    def test_a_name_is_known_when_it_is_a_whole_word_ignoring_case(self, name: str, expected: bool) -> None:
        drafting, _ = self._drafting()
        assert drafting.known(DataModelSamples().record(), name) is expected

    def test_a_name_is_not_known_when_the_entities_topic_is_not_answered(self) -> None:
        drafting, _ = self._drafting()
        assert drafting.known(DataModelSamples().record(entities=False), "Customer") is False

    def test_a_name_in_another_topic_is_not_known(self) -> None:
        drafting, _ = self._drafting()
        assert drafting.known(DataModelSamples().record(), "persona") is False
