from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.engine.orchestrator.run.progress.partner.exception.task_partners_exceptions import (
    SEInvalidTaskPartnersException,
    SETaskPartnersInvalidPartners,
    SETaskPartnersInvalidTaskId,
    SETaskPartnersSelfPartner,
)
from hscaffold.model.engine.orchestrator.run.progress.partner.partner import TaskPartners


def valid_data() -> Dict[str, JsonValue]:
    return {"task_id": "K01", "partners": ["K02", "K03"]}


class TestTaskPartners:
    @pytest.mark.parametrize("field", ["task_id", "partners"])
    def test_defaults(self, field: str) -> None:
        data = valid_data()
        del data[field]

        with pytest.raises(ValidationError):
            TaskPartners.model_validate(data)

    def test_full_valid_construction(self) -> None:
        found = TaskPartners.model_validate(valid_data())

        assert found.task_id == "K01"
        assert found.partners == ["K02", "K03"]

    def test_the_task_id_and_each_partner_are_stripped(self) -> None:
        found = TaskPartners(task_id=" K01\n", partners=[" K02 ", "K03\t"])

        assert found.task_id == "K01"
        assert found.partners == ["K02", "K03"]

    @pytest.mark.parametrize(
        ("field", "exception"),
        [("task_id", SETaskPartnersInvalidTaskId), ("partners", SETaskPartnersInvalidPartners)],
    )
    def test_none_becomes_the_default(self, field: str, exception: Type[Exception]) -> None:
        data = valid_data()
        data[field] = None

        with pytest.raises(exception):
            TaskPartners.model_validate(data)

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("task_id", "", SETaskPartnersInvalidTaskId),
            ("task_id", "   ", SETaskPartnersInvalidTaskId),
            ("task_id", 5, SETaskPartnersInvalidTaskId),
            ("task_id", True, SETaskPartnersInvalidTaskId),
            ("partners", [], SETaskPartnersInvalidPartners),
            ("partners", "K02", SETaskPartnersInvalidPartners),
            ("partners", 5, SETaskPartnersInvalidPartners),
            ("partners", True, SETaskPartnersInvalidPartners),
            ("partners", [""], SETaskPartnersInvalidPartners),
            ("partners", ["K02", "  "], SETaskPartnersInvalidPartners),
            ("partners", [5], SETaskPartnersInvalidPartners),
            ("partners", [None], SETaskPartnersInvalidPartners),
            ("partners", ["K03", "K02"], SETaskPartnersInvalidPartners),
            ("partners", ["K02", "K02"], SETaskPartnersInvalidPartners),
            ("partners", ["K02", " K02 "], SETaskPartnersInvalidPartners),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        data = valid_data()
        data[field] = value

        with pytest.raises(exception):
            TaskPartners.model_validate(data)

    @pytest.mark.parametrize("task_id", ["K02", " K03 "])
    def test_a_task_that_is_its_own_partner_is_refused(self, task_id: str) -> None:
        with pytest.raises(SETaskPartnersSelfPartner):
            TaskPartners(task_id=task_id, partners=["K02", "K03"])

    @pytest.mark.parametrize(
        "exception", [SETaskPartnersInvalidPartners, SETaskPartnersInvalidTaskId, SETaskPartnersSelfPartner]
    )
    def test_every_exception_is_an_invalid_model_exception(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidTaskPartnersException)
        assert issubclass(SEInvalidTaskPartnersException, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        data = valid_data()
        data["wave"] = 1

        with pytest.raises(ValidationError):
            TaskPartners.model_validate(data)

    def test_the_model_is_frozen(self) -> None:
        found = TaskPartners.model_validate(valid_data())

        with pytest.raises(ValidationError):
            found.task_id = "K09"

    def test_round_trip(self) -> None:
        found = TaskPartners.model_validate(valid_data())

        assert TaskPartners.model_validate(found.model_dump(mode="json")) == found
