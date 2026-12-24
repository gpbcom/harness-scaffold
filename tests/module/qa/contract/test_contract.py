from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, List, Type

import pytest
from pydantic import JsonValue, ValidationError

from hscaffold.model.module.qa.bug.bug import BugReport
from hscaffold.model.module.qa.enums import ContractName
from hscaffold.model.module.qa.model import QaModel
from hscaffold.model.module.qa.persona.persona import QaPersona
from hscaffold.model.module.qa.release.event.event import ReleaseEvent
from hscaffold.model.module.qa.release.manifest.manifest import ReleaseManifest
from hscaffold.model.module.qa.release.verdict.verdict import ReleaseVerdict
from hscaffold.model.module.qa.scenario.scenario import QaScenario
from hscaffold.model.module.qa.verdict.verdict import RunVerdict
from hscaffold.module.qa.contract.contract import FleetContract
from hscaffold.module.qa.exception import SEQaContractInvalid, SEQaContractUnreadable


class TestFleetContract:
    @staticmethod
    def _persona() -> Dict[str, JsonValue]:
        return {
            "id": "field-technician",
            "spec-name": "Field technician",
            "spec-refs": ["U03"],
            "kind": "direct",
            "surfaces": ["gui"],
            "skill": "intermediate",
            "status": "approved",
        }

    @staticmethod
    def _write(path: Path, content: str) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")

    @pytest.mark.parametrize(
        ("name", "model"),
        [
            ("persona", QaPersona),
            ("scenario", QaScenario),
            ("verdict", RunVerdict),
            ("bug-report", BugReport),
            ("release-manifest", ReleaseManifest),
            ("release-event", ReleaseEvent),
            ("release-verdict", ReleaseVerdict),
        ],
    )
    def test_each_contract_name_gives_its_model(self, tmp_path: Path, name: str, model: Type[QaModel]) -> None:
        contract = FleetContract(ContractName(name), tmp_path)

        assert contract.model is model

    def test_the_schema_is_the_json_object_of_the_schema_file(self, tmp_path: Path) -> None:
        self._write(tmp_path / "schema" / "persona.json", json.dumps({"title": "Persona"}))

        schema = FleetContract(ContractName("persona"), tmp_path).schema()

        assert json.loads(schema) == {"title": "Persona"}

    def test_the_example_is_the_example_file_read_into_the_model(self, tmp_path: Path) -> None:
        self._write(tmp_path / "example" / "persona.json", json.dumps(self._persona()))

        example = FleetContract(ContractName("persona"), tmp_path).example()

        assert isinstance(example, QaPersona)
        assert example.model_dump(mode="json", exclude_unset=True) == self._persona()

    def test_an_example_the_model_refuses_is_invalid_and_names_the_contract(self, tmp_path: Path) -> None:
        data = self._persona()
        del data["skill"]
        self._write(tmp_path / "example" / "persona.json", json.dumps(data))

        with pytest.raises(SEQaContractInvalid) as caught:
            FleetContract(ContractName("persona"), tmp_path).example()

        assert "persona example" in caught.value.message
        assert "skill" in caught.value.message

    def test_the_file_of_a_contract_is_named_after_the_contract(self, tmp_path: Path) -> None:
        self._write(tmp_path / "schema" / "release-manifest.json", json.dumps({"title": "Manifest"}))

        schema = FleetContract(ContractName("release-manifest"), tmp_path).schema()

        assert json.loads(schema) == {"title": "Manifest"}

    @pytest.mark.parametrize("kind", ["schema", "example"])
    def test_a_missing_file_is_unreadable_and_named(self, tmp_path: Path, kind: str) -> None:
        contract = FleetContract(ContractName("persona"), tmp_path)

        with pytest.raises(SEQaContractUnreadable) as caught:
            getattr(contract, kind)()

        assert "persona.json" in caught.value.message

    @pytest.mark.parametrize("kind", ["schema", "example"])
    def test_a_file_that_is_no_json_is_unreadable_and_named(self, tmp_path: Path, kind: str) -> None:
        self._write(tmp_path / kind / "persona.json", "{not json")
        contract = FleetContract(ContractName("persona"), tmp_path)

        with pytest.raises(SEQaContractUnreadable) as caught:
            getattr(contract, kind)()

        assert "persona.json" in caught.value.message

    @pytest.mark.parametrize("kind", ["schema", "example"])
    @pytest.mark.parametrize("content", ["[1, 2]", '"text"', "3", "null"])
    def test_a_file_that_is_no_object_is_unreadable_and_named(self, tmp_path: Path, kind: str, content: str) -> None:
        self._write(tmp_path / kind / "persona.json", content)
        contract = FleetContract(ContractName("persona"), tmp_path)

        with pytest.raises(SEQaContractUnreadable) as caught:
            getattr(contract, kind)()

        assert "persona.json" in caught.value.message

    def test_load_gives_an_instance_of_the_model(self, tmp_path: Path) -> None:
        persona = FleetContract(ContractName("persona"), tmp_path).load(self._persona(), "persona.yaml")

        assert isinstance(persona, QaPersona)
        assert persona.id == "field-technician"

    def test_load_accepts_the_ids_it_is_given_when_they_exist(self, tmp_path: Path) -> None:
        persona = FleetContract(ContractName("persona"), tmp_path).load(self._persona(), "persona.yaml", ["U03"])

        assert isinstance(persona, QaPersona)

    def test_load_refuses_an_id_outside_the_known_ones(self, tmp_path: Path) -> None:
        contract = FleetContract(ContractName("persona"), tmp_path)

        with pytest.raises(SEQaContractInvalid) as caught:
            contract.load({**self._persona(), "spec-refs": ["UC-A1-04"]}, "persona.yaml", ["U03"])

        assert "UC-A1-04" in caught.value.message

    def test_a_refusal_by_a_model_exception_names_the_source_and_the_field(self, tmp_path: Path) -> None:
        contract = FleetContract(ContractName("persona"), tmp_path)

        with pytest.raises(SEQaContractInvalid) as caught:
            contract.load({**self._persona(), "spec-refs": []}, "personas/field-technician.yaml")

        assert "personas/field-technician.yaml" in caught.value.message
        assert "spec-refs" in caught.value.message
        assert caught.value.__cause__ is not None

    def test_a_missing_key_is_refused_with_its_name_and_the_cause_kept(self, tmp_path: Path) -> None:
        data = self._persona()
        del data["skill"]
        contract = FleetContract(ContractName("persona"), tmp_path)

        with pytest.raises(SEQaContractInvalid) as caught:
            contract.load(data, "persona.yaml")

        assert "persona.yaml" in caught.value.message
        assert "skill" in caught.value.message
        assert isinstance(caught.value.__cause__, ValidationError)

    def test_an_unknown_key_is_refused_with_its_name_and_the_cause_kept(self, tmp_path: Path) -> None:
        contract = FleetContract(ContractName("persona"), tmp_path)

        with pytest.raises(SEQaContractInvalid) as caught:
            contract.load({**self._persona(), "colour": "blue"}, "persona.yaml")

        assert "persona.yaml" in caught.value.message
        assert "colour" in caught.value.message
        assert isinstance(caught.value.__cause__, ValidationError)

    def test_every_refused_field_is_named(self, tmp_path: Path) -> None:
        data = self._persona()
        del data["skill"]
        del data["status"]
        contract = FleetContract(ContractName("persona"), tmp_path)

        with pytest.raises(SEQaContractInvalid) as caught:
            contract.load(data, "persona.yaml")

        assert "skill" in caught.value.message
        assert "status" in caught.value.message

    def test_a_value_that_looks_like_a_token_never_appears_in_the_message(self, tmp_path: Path) -> None:
        token = "".join(["gh", "p_", "Abcdef0123456789", "Abcdef0123456789"])
        contract = FleetContract(ContractName("persona"), tmp_path)

        with pytest.raises(SEQaContractInvalid) as caught:
            contract.load({**self._persona(), "note": token}, "persona.yaml")

        assert token not in caught.value.message
        assert token not in str(caught.value)

    def test_the_errors_of_a_contract_are_engine_errors_with_a_cause_and_an_action(self, tmp_path: Path) -> None:
        errors: List[SEQaContractInvalid] = []
        contract = FleetContract(ContractName("persona"), tmp_path)

        try:
            contract.load({}, "persona.yaml")
        except SEQaContractInvalid as error:
            errors.append(error)

        assert len(errors) == 1
        assert errors[0].cause
        assert errors[0].action
