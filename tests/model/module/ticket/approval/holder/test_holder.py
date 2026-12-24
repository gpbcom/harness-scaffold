from __future__ import annotations

from typing import Dict, List, Type, Union

import pytest
from pydantic import ValidationError

from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.ticket.approval.holder.exception import (
    SEInvalidRoleHoldersException,
    SERoleHoldersInvalidPeople,
    SERoleHoldersInvalidRole,
)
from hscaffold.model.module.ticket.approval.holder.holder import RoleHolders

Value = Union[str, int, bool, List[Union[str, int, bool, None]], Dict[str, str], None]


class TestRoleHolders:
    @pytest.fixture
    def values(self) -> Dict[str, Value]:
        return {"role": "lead", "people": ["ana"]}

    def test_defaults(self) -> None:
        assert {name for name, field in RoleHolders.model_fields.items() if field.is_required()} == {"role", "people"}

    def test_full_valid_construction(self) -> None:
        holders = RoleHolders.model_validate({"role": "  lead ", "people": [" zed ", "ana"]})
        assert holders.role == "lead"
        assert holders.people == ["zed", "ana"]

    @pytest.mark.parametrize(
        ("field", "exception"), [("role", SERoleHoldersInvalidRole), ("people", SERoleHoldersInvalidPeople)]
    )
    def test_none_becomes_the_default(
        self, values: Dict[str, Value], field: str, exception: Type[SEInvalidRoleHoldersException]
    ) -> None:
        values[field] = None
        with pytest.raises(exception):
            RoleHolders.model_validate(values)

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("role", "", SERoleHoldersInvalidRole),
            ("role", "   ", SERoleHoldersInvalidRole),
            ("role", 7, SERoleHoldersInvalidRole),
            ("role", True, SERoleHoldersInvalidRole),
            ("role", None, SERoleHoldersInvalidRole),
            ("people", "ana", SERoleHoldersInvalidPeople),
            ("people", 7, SERoleHoldersInvalidPeople),
            ("people", {"ana": "lead"}, SERoleHoldersInvalidPeople),
            ("people", [""], SERoleHoldersInvalidPeople),
            ("people", ["ana", "   "], SERoleHoldersInvalidPeople),
            ("people", [7], SERoleHoldersInvalidPeople),
            ("people", [True], SERoleHoldersInvalidPeople),
            ("people", [None], SERoleHoldersInvalidPeople),
            ("people", None, SERoleHoldersInvalidPeople),
        ],
    )
    def test_rejects_bad_values(
        self,
        values: Dict[str, Value],
        field: str,
        value: Value,
        exception: Type[SEInvalidRoleHoldersException],
    ) -> None:
        values[field] = value
        with pytest.raises(exception):
            RoleHolders.model_validate(values)

    def test_rejects_unknown_keys(self, values: Dict[str, Value]) -> None:
        values["colour"] = "red"
        with pytest.raises(ValidationError):
            RoleHolders.model_validate(values)

    def test_round_trip(self, values: Dict[str, Value]) -> None:
        holders = RoleHolders.model_validate(values)
        assert RoleHolders.model_validate(holders.model_dump()) == holders
        assert RoleHolders.model_validate_json(holders.model_dump_json()) == holders

    def test_a_role_nobody_holds_has_no_people(self) -> None:
        assert RoleHolders.model_validate({"role": "lead", "people": []}).people == []

    def test_the_model_is_frozen(self, values: Dict[str, Value]) -> None:
        holders = RoleHolders.model_validate(values)
        with pytest.raises(ValidationError):
            holders.role = "developer"

    def test_the_model_exception_subclasses_the_invalid_model_root(self) -> None:
        assert issubclass(SEInvalidRoleHoldersException, SEInvalidModelException)

    @pytest.mark.parametrize("exception", [SERoleHoldersInvalidPeople, SERoleHoldersInvalidRole])
    def test_every_field_exception_is_an_error_of_the_model(
        self, exception: Type[SEInvalidRoleHoldersException]
    ) -> None:
        assert issubclass(exception, SEInvalidRoleHoldersException)
