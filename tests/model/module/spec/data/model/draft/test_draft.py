from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.spec.data.model.draft.draft import DataModelDraft
from hscaffold.model.module.spec.data.model.draft.exception import (
    SEDataModelDraftDuplicateEntity,
    SEDataModelDraftInvalidEntities,
    SEInvalidDataModelDraftException,
)
from hscaffold.model.module.spec.data.model.entity.entity import DataEntity


class TestDataModelDraft:
    def test_defaults(self) -> None:
        assert DataModelDraft().entities == []

    def test_full_valid_construction(self) -> None:
        draft = DataModelDraft.model_validate({"entities": [{"name": "Order"}, {"name": "Customer", "known": False}]})

        assert draft.entities == [DataEntity(name="Order"), DataEntity(name="Customer", known=False)]

    def test_none_becomes_the_default(self) -> None:
        assert DataModelDraft.model_validate({"entities": None}).entities == []

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("entities", "Order", SEDataModelDraftInvalidEntities),
            ("entities", 5, SEDataModelDraftInvalidEntities),
            ("entities", True, SEDataModelDraftInvalidEntities),
            ("entities", {"name": "Order"}, SEDataModelDraftInvalidEntities),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        data: Dict[str, JsonValue] = {}
        data[field] = value

        with pytest.raises(exception):
            DataModelDraft.model_validate(data)

    @pytest.mark.parametrize("second", ["Order", "ORDER", "order"])
    def test_two_entities_with_the_same_name_ignoring_case_are_refused(self, second: str) -> None:
        with pytest.raises(SEDataModelDraftDuplicateEntity):
            DataModelDraft(entities=[DataEntity(name="Order"), DataEntity(name=second)])

    def test_entity_finds_an_entity_ignoring_case(self) -> None:
        order = DataEntity(name="Order")
        draft = DataModelDraft(entities=[order, DataEntity(name="Customer")])

        assert draft.entity("order") == order
        assert draft.entity("ORDER") == order

    def test_entity_returns_none_for_an_unknown_name(self) -> None:
        assert DataModelDraft(entities=[DataEntity(name="Order")]).entity("Invoice") is None

    def test_every_exception_is_an_invalid_model_exception(self) -> None:
        assert issubclass(SEDataModelDraftDuplicateEntity, SEInvalidDataModelDraftException)
        assert issubclass(SEDataModelDraftInvalidEntities, SEInvalidDataModelDraftException)
        assert issubclass(SEInvalidDataModelDraftException, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            DataModelDraft.model_validate({"colour": "red"})

    def test_the_model_is_frozen(self) -> None:
        draft = DataModelDraft()

        with pytest.raises(ValidationError):
            draft.entities = [DataEntity(name="Order")]

    def test_round_trip(self) -> None:
        draft = DataModelDraft(entities=[DataEntity(name="Order", states=["draft"]), DataEntity(name="Customer")])

        assert DataModelDraft.model_validate(draft.model_dump(by_alias=True)) == draft
        assert DataModelDraft.model_validate_json(draft.model_dump_json(by_alias=True)) == draft
