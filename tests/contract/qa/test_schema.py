from __future__ import annotations

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.module.qa.enums import ContractName
from hscaffold.module.qa.contract.contract import FleetContract
from tests.contract.qa.checker import SchemaChecker


class TestSchema:
    @pytest.mark.parametrize("name", list(ContractName))
    def test_the_schema_declares_draft_2020_12(self, name: ContractName) -> None:
        schema = FleetContract(name).schema()

        assert schema["$schema"] == "https://json-schema.org/draft/2020-12/schema"

    @pytest.mark.parametrize("name", list(ContractName))
    def test_the_schema_has_a_title_and_a_description(self, name: ContractName) -> None:
        schema = FleetContract(name).schema()

        assert isinstance(schema.get("title"), str)
        assert schema["title"]
        assert isinstance(schema.get("description"), str)
        assert schema["description"]

    @pytest.mark.parametrize("name", list(ContractName))
    def test_the_schema_describes_an_object_that_forbids_additional_properties(self, name: ContractName) -> None:
        schema = FleetContract(name).schema()

        assert schema["type"] == "object"
        assert schema["additionalProperties"] is False

    @pytest.mark.parametrize("name", list(ContractName))
    def test_the_schema_uses_supported_keywords_only(self, name: ContractName) -> None:
        schema = FleetContract(name).schema()

        assert SchemaChecker(schema).unsupported() == []

    @pytest.mark.parametrize("name", list(ContractName))
    def test_every_property_has_a_description(self, name: ContractName) -> None:
        properties = FleetContract(name).schema()["properties"]

        assert isinstance(properties, dict)
        for key, sub in properties.items():
            assert isinstance(sub, dict), key
            assert isinstance(sub.get("description"), str), key
            assert sub["description"], key

    @pytest.mark.parametrize("name", list(ContractName))
    def test_the_properties_are_the_kebab_case_aliases_of_the_model_fields(self, name: ContractName) -> None:
        contract = FleetContract(name)
        aliases = {field.alias or key.replace("_", "-") for key, field in contract.model.model_fields.items()}

        assert set(contract.schema()["properties"]) == aliases  # type: ignore[arg-type]
        assert all("_" not in alias and alias == alias.lower() for alias in aliases)

    @pytest.mark.parametrize("name", list(ContractName))
    def test_the_required_list_is_exactly_the_required_fields_of_the_model(self, name: ContractName) -> None:
        contract = FleetContract(name)
        required = {
            field.alias or key.replace("_", "-")
            for key, field in contract.model.model_fields.items()
            if field.is_required()
        }

        assert set(contract.schema()["required"]) == required  # type: ignore[arg-type]
