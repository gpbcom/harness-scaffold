from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.spec.data.model.entity.entity import DataEntity
from hscaffold.model.module.spec.data.model.entity.exception import (
    SEDataEntityDuplicateField,
    SEDataEntityInvalidFields,
    SEDataEntityInvalidInvariants,
    SEDataEntityInvalidKnown,
    SEDataEntityInvalidName,
    SEDataEntityInvalidQuestions,
    SEDataEntityInvalidRelations,
    SEDataEntityInvalidStates,
    SEInvalidDataEntityException,
)
from hscaffold.model.module.spec.data.model.field.field import DataField
from hscaffold.model.module.spec.data.model.relation.relation import DataRelation


class TestDataEntity:
    def test_defaults(self) -> None:
        entity = DataEntity(name="Order")

        assert entity.name == "Order"
        assert entity.fields == []
        assert entity.relations == []
        assert entity.states == []
        assert entity.invariants == []
        assert entity.questions == []
        assert entity.known is True

    def test_full_valid_construction(self) -> None:
        entity = DataEntity.model_validate(
            {
                "name": "  Order  ",
                "fields": [{"name": "total", "type": "decimal"}],
                "relations": [{"target": "Customer"}],
                "states": [" draft ", " paid "],
                "invariants": [" total is not negative "],
                "questions": [" who cancels? "],
                "known": False,
            }
        )

        assert entity.name == "Order"
        assert entity.fields == [DataField(name="total", type="decimal")]
        assert entity.relations == [DataRelation(target="Customer")]
        assert entity.states == ["draft", "paid"]
        assert entity.invariants == ["total is not negative"]
        assert entity.questions == ["who cancels?"]
        assert entity.known is False

    def test_none_becomes_the_default(self) -> None:
        entity = DataEntity.model_validate(
            {
                "name": "Order",
                "fields": None,
                "relations": None,
                "states": None,
                "invariants": None,
                "questions": None,
                "known": None,
            }
        )

        assert entity.fields == []
        assert entity.relations == []
        assert entity.states == []
        assert entity.invariants == []
        assert entity.questions == []
        assert entity.known is True

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("name", "", SEDataEntityInvalidName),
            ("name", "   ", SEDataEntityInvalidName),
            ("name", 5, SEDataEntityInvalidName),
            ("name", True, SEDataEntityInvalidName),
            ("name", None, SEDataEntityInvalidName),
            ("fields", "total", SEDataEntityInvalidFields),
            ("fields", 5, SEDataEntityInvalidFields),
            ("relations", "Customer", SEDataEntityInvalidRelations),
            ("relations", 5, SEDataEntityInvalidRelations),
            ("states", "draft", SEDataEntityInvalidStates),
            ("states", [""], SEDataEntityInvalidStates),
            ("states", ["  "], SEDataEntityInvalidStates),
            ("states", [5], SEDataEntityInvalidStates),
            ("states", [True], SEDataEntityInvalidStates),
            ("invariants", "rule", SEDataEntityInvalidInvariants),
            ("invariants", [""], SEDataEntityInvalidInvariants),
            ("invariants", [5], SEDataEntityInvalidInvariants),
            ("questions", "why", SEDataEntityInvalidQuestions),
            ("questions", [""], SEDataEntityInvalidQuestions),
            ("questions", [5], SEDataEntityInvalidQuestions),
            ("known", "yes", SEDataEntityInvalidKnown),
            ("known", 1, SEDataEntityInvalidKnown),
            ("known", 0, SEDataEntityInvalidKnown),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        data: Dict[str, JsonValue] = {"name": "Order"}
        data[field] = value

        with pytest.raises(exception):
            DataEntity.model_validate(data)

    @pytest.mark.parametrize("second", ["total", "TOTAL", "Total"])
    def test_two_fields_with_the_same_name_ignoring_case_are_refused(self, second: str) -> None:
        with pytest.raises(SEDataEntityDuplicateField):
            DataEntity(
                name="Order", fields=[DataField(name="total", type="decimal"), DataField(name=second, type="int")]
            )

    def test_fields_with_distinct_names_are_accepted(self) -> None:
        entity = DataEntity(
            name="Order", fields=[DataField(name="total", type="decimal"), DataField(name="note", type="text")]
        )

        assert [field.name for field in entity.fields] == ["total", "note"]

    def test_field_finds_a_field_ignoring_case(self) -> None:
        total = DataField(name="Total", type="decimal")
        entity = DataEntity(name="Order", fields=[total, DataField(name="note", type="text")])

        assert entity.field("total") == total
        assert entity.field("TOTAL") == total

    def test_field_returns_none_for_an_unknown_name(self) -> None:
        assert DataEntity(name="Order").field("total") is None

    def test_every_exception_is_an_invalid_model_exception(self) -> None:
        for exception in (
            SEDataEntityDuplicateField,
            SEDataEntityInvalidFields,
            SEDataEntityInvalidInvariants,
            SEDataEntityInvalidKnown,
            SEDataEntityInvalidName,
            SEDataEntityInvalidQuestions,
            SEDataEntityInvalidRelations,
            SEDataEntityInvalidStates,
        ):
            assert issubclass(exception, SEInvalidDataEntityException)
        assert issubclass(SEInvalidDataEntityException, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            DataEntity.model_validate({"name": "Order", "colour": "red"})

    def test_the_model_is_frozen(self) -> None:
        entity = DataEntity(name="Order")

        with pytest.raises(ValidationError):
            entity.name = "Other"

    def test_round_trip(self) -> None:
        entity = DataEntity(
            name="Order",
            fields=[DataField(name="total", type="decimal", required=False, rule="at least zero")],
            relations=[DataRelation(target="Customer", description="belongs to")],
            states=["draft", "paid"],
            invariants=["total is not negative"],
            questions=["who cancels?"],
            known=False,
        )

        assert DataEntity.model_validate(entity.model_dump(by_alias=True)) == entity
        assert DataEntity.model_validate_json(entity.model_dump_json(by_alias=True)) == entity
