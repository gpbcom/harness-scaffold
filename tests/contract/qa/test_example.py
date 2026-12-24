from __future__ import annotations

# Standard library imports
import json
from pathlib import Path
from typing import Dict, List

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

    def _raw(self, name: ContractName) -> Dict[str, JsonValue]:
        return json.loads(self._file(name).read_text(encoding="utf-8"))

    @pytest.mark.parametrize("name", list(ContractName))
    def test_the_example_has_no_problem_against_its_schema(self, name: ContractName) -> None:
        schema = json.loads(FleetContract(name).schema())

        assert SchemaChecker(schema).problems(self._raw(name)) == []

    @pytest.mark.parametrize("name", list(ContractName))
    def test_the_example_loads_into_its_model(self, name: ContractName) -> None:
        contract = FleetContract(name)

        assert isinstance(contract.example(), contract.model)

    @pytest.mark.parametrize("name", list(ContractName))
    def test_the_loaded_model_written_back_equals_the_example(self, name: ContractName) -> None:
        loaded = FleetContract(name).example()

        assert loaded.model_dump(mode="json", exclude_unset=True) == self._raw(name)

    @pytest.mark.parametrize("name", list(ContractName))
    def test_no_path_of_the_example_holds_a_backslash(self, name: ContractName) -> None:
        strings = self._strings(self._raw(name))

        assert [text for text in strings if "\\" in text] == []

    @pytest.mark.parametrize("name", list(ContractName))
    def test_the_example_file_ends_with_one_newline(self, name: ContractName) -> None:
        text = self._file(name).read_bytes().decode("utf-8")

        assert text.endswith("\n")
        assert not text.endswith("\n\n")

    @pytest.mark.parametrize("name", list(ContractName))
    def test_the_example_file_is_utf_8(self, name: ContractName) -> None:
        self._file(name).read_bytes().decode("utf-8")
