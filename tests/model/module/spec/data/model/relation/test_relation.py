from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.spec.data.model.relation.exception import (
    SEDataRelationInvalidDescription,
    SEDataRelationInvalidTarget,
    SEInvalidDataRelationException,
)
from hscaffold.model.module.spec.data.model.relation.relation import DataRelation


class TestDataRelation:
    def test_defaults(self) -> None:
        relation = DataRelation(target="Customer")

        assert relation.target == "Customer"
        assert relation.description is None

    def test_full_valid_construction(self) -> None:
        relation = DataRelation.model_validate({"target": "  Customer  ", "description": " belongs to "})

        assert relation.target == "Customer"
        assert relation.description == "belongs to"

    def test_none_becomes_the_default(self) -> None:
        relation = DataRelation.model_validate({"target": "Customer", "description": None})

        assert relation.description is None

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("target", "", SEDataRelationInvalidTarget),
            ("target", "   ", SEDataRelationInvalidTarget),
            ("target", 5, SEDataRelationInvalidTarget),
            ("target", True, SEDataRelationInvalidTarget),
            ("target", None, SEDataRelationInvalidTarget),
            ("description", "", SEDataRelationInvalidDescription),
            ("description", "  ", SEDataRelationInvalidDescription),
            ("description", 5, SEDataRelationInvalidDescription),
            ("description", True, SEDataRelationInvalidDescription),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        data: Dict[str, JsonValue] = {"target": "Customer"}
        data[field] = value

        with pytest.raises(exception):
            DataRelation.model_validate(data)

    def test_every_exception_is_an_invalid_model_exception(self) -> None:
        assert issubclass(SEDataRelationInvalidDescription, SEInvalidDataRelationException)
        assert issubclass(SEDataRelationInvalidTarget, SEInvalidDataRelationException)
        assert issubclass(SEInvalidDataRelationException, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            DataRelation.model_validate({"target": "Customer", "colour": "red"})

    def test_the_model_is_frozen(self) -> None:
        relation = DataRelation(target="Customer")

        with pytest.raises(ValidationError):
            relation.target = "Order"

    def test_round_trip(self) -> None:
        relation = DataRelation(target="Customer", description="belongs to")

        assert DataRelation.model_validate(relation.model_dump(by_alias=True)) == relation
        assert DataRelation.model_validate_json(relation.model_dump_json(by_alias=True)) == relation
