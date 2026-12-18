from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import List

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.model.module.qa.enums import ContractName
from hscaffold.module.qa.contract.contract import FleetContract
from tests.contract.qa.checker import SchemaChecker


class TestExample:
    def _file(self, name: ContractName) -> Path:
        folder = Path(__file__).resolve().parents[3] / "src" / "hscaffold" / "module" / "qa" / "contract" / "example"
        return folder / f"{name.value}.json"

    def _strings(self, value: JsonValue) -> List[str]:
        if isinstance(value, str):
            return [value]
        if isinstance(value, list):
            return [text for item in value for text in self._strings(item)]
        if isinstance(value, dict):
            return [text for key, item in value.items() for text in [key, *self._strings(item)]]
        return []

    @pytest.mark.parametrize("name", list(ContractName))
    def test_the_example_has_no_problem_against_its_schema(self, name: ContractName) -> None:
        contract = FleetContract(name)

        assert SchemaChecker(contract.schema()).problems(contract.example()) == []

    @pytest.mark.parametrize("name", list(ContractName))
    def test_the_example_loads_into_its_model(self, name: ContractName) -> None:
        contract = FleetContract(name)

        loaded = contract.load(contract.example(), f"{name.value} example")

        assert isinstance(loaded, contract.model)

    @pytest.mark.parametrize("name", list(ContractName))
    def test_the_loaded_model_written_back_equals_the_example(self, name: ContractName) -> None:
        contract = FleetContract(name)
        example = contract.example()

        loaded = contract.load(example, f"{name.value} example")

        assert loaded.model_dump(mode="json", exclude_unset=True) == example

    @pytest.mark.parametrize("name", list(ContractName))
    def test_no_path_of_the_example_holds_a_backslash(self, name: ContractName) -> None:
        strings = self._strings(FleetContract(name).example())

        assert [text for text in strings if "\\" in text] == []

    @pytest.mark.parametrize("name", list(ContractName))
    def test_the_example_file_ends_with_one_newline(self, name: ContractName) -> None:
        text = self._file(name).read_bytes().decode("utf-8")

        assert text.endswith("\n")
        assert not text.endswith("\n\n")

    @pytest.mark.parametrize("name", list(ContractName))
    def test_the_example_file_is_utf_8(self, name: ContractName) -> None:
        self._file(name).read_bytes().decode("utf-8")
