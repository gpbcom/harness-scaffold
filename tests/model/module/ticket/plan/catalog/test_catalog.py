from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.ticket.plan.catalog.catalog import PlanQuestionCatalog
from hscaffold.model.module.ticket.plan.catalog.exception import (
    SEInvalidPlanQuestionCatalogException,
    SEPlanQuestionCatalogInvalidPatterns,
    SEPlanQuestionCatalogInvalidRequirements,
)

PATTERN_FIELDS = ("compose", "data-model", "image", "storage")


def valid_data() -> Dict[str, JsonValue]:
    return {
        "compose": ["compose*.yaml"],
        "data-model": ["docs/specs/*/data/*.md"],
        "image": ["Dockerfile", "charts/*"],
        "requirements": ["REQ"],
        "storage": ["migrations/*"],
    }


class TestPlanQuestionCatalog:
    def test_defaults(self) -> None:
        for name in ("compose", "data_model", "image", "requirements", "storage"):
            assert PlanQuestionCatalog.model_fields[name].is_required(), name

    def test_full_valid_construction(self) -> None:
        catalog = PlanQuestionCatalog(
            compose=[" compose.yaml ", "b.yaml"],
            data_model=[" a.md "],
            image=[" Dockerfile "],
            requirements=[" REQ ", "NFR"],
            storage=[" migrations/* ", "models/*"],
        )

        assert catalog.compose == ["compose.yaml", "b.yaml"]
        assert catalog.data_model == ["a.md"]
        assert catalog.image == ["Dockerfile"]
        assert catalog.requirements == ["REQ", "NFR"]
        assert catalog.storage == ["migrations/*", "models/*"]

    @pytest.mark.parametrize(
        ("field", "exception"),
        [
            ("compose", SEPlanQuestionCatalogInvalidPatterns),
            ("data-model", SEPlanQuestionCatalogInvalidPatterns),
            ("image", SEPlanQuestionCatalogInvalidPatterns),
            ("storage", SEPlanQuestionCatalogInvalidPatterns),
            ("requirements", SEPlanQuestionCatalogInvalidRequirements),
        ],
    )
    def test_none_becomes_the_default(self, field: str, exception: Type[Exception]) -> None:
        data = valid_data()
        data[field] = None

        with pytest.raises(exception):
            PlanQuestionCatalog.model_validate(data)

    @pytest.mark.parametrize("field", PATTERN_FIELDS)
    @pytest.mark.parametrize("value", [[], "a", [""], ["  "], ["a", "a"], [1], ["a", 2]])
    def test_rejects_bad_values(self, field: str, value: JsonValue) -> None:
        data = valid_data()
        data[field] = value

        with pytest.raises(SEPlanQuestionCatalogInvalidPatterns):
            PlanQuestionCatalog.model_validate(data)

    @pytest.mark.parametrize(
        "value",
        [[], "REQ", [""], ["  "], ["REQ", "REQ"], [1], ["req"], ["REQ1"], ["R-Q"], ["R Q"], ["REQ", "Nfr"]],
    )
    def test_rejects_bad_requirements(self, value: JsonValue) -> None:
        data = valid_data()
        data["requirements"] = value

        with pytest.raises(SEPlanQuestionCatalogInvalidRequirements):
            PlanQuestionCatalog.model_validate(data)

    def test_rejects_unknown_keys(self) -> None:
        data = valid_data()
        data["colour"] = "red"

        with pytest.raises(ValidationError):
            PlanQuestionCatalog.model_validate(data)

    def test_round_trip(self) -> None:
        catalog = PlanQuestionCatalog.model_validate(valid_data())

        assert PlanQuestionCatalog.model_validate(catalog.model_dump()) == catalog
        assert PlanQuestionCatalog.model_validate_json(catalog.model_dump_json()) == catalog

    @pytest.mark.parametrize(
        "exception",
        [SEPlanQuestionCatalogInvalidPatterns, SEPlanQuestionCatalogInvalidRequirements],
    )
    def test_every_field_exception_is_an_invalid_model_exception(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidPlanQuestionCatalogException)
        assert issubclass(SEInvalidPlanQuestionCatalogException, SEInvalidModelException)

    def test_the_model_is_frozen(self) -> None:
        catalog = PlanQuestionCatalog.model_validate(valid_data())

        with pytest.raises(ValidationError):
            catalog.compose = ["other"]

    def test_the_dump_writes_the_data_model_key_in_kebab_case(self) -> None:
        dumped = PlanQuestionCatalog.model_validate(valid_data()).model_dump()

        assert "data-model" in dumped
        assert "data_model" not in dumped

    def test_both_the_kebab_and_the_snake_case_keys_are_accepted(self) -> None:
        kebab = PlanQuestionCatalog.model_validate(valid_data())
        data = valid_data()
        data["data_model"] = data.pop("data-model")

        assert PlanQuestionCatalog.model_validate(data) == kebab
