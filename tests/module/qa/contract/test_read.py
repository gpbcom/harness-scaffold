from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path

import pytest

from hscaffold.model.module.qa.enums import ContractName
from hscaffold.model.module.qa.persona.persona import QaPersona
from hscaffold.model.module.qa.release.manifest.manifest import ReleaseManifest
from hscaffold.model.module.qa.scenario.scenario import QaScenario
from hscaffold.module.qa.contract.contract import FleetContract
from hscaffold.module.qa.exception import SEQaContractInvalid, SEQaContractUnreadable


class TestFleetContractRead:
    PERSONA = (
        "id: field-technician\n"
        "spec-name: Field technician\n"
        "spec-refs: [U03]\n"
        "kind: direct\n"
        "surfaces: [gui]\n"
        "skill: intermediate\n"
        "status: approved\n"
    )
    SCENARIO = (
        "id: SC-1.4-TECH-0042\n"
        "title: A closed order refuses new lines\n"
        "kind: rule\n"
        "persona: field-technician\n"
        "release: '1.4'\n"
        "spec-refs: [UC-A1-04]\n"
        "rule-refs: [R-A1-07]\n"
        "fixtures: [company-small]\n"
        "clock: 2027-03-02T09:30:00+01:00\n"
        "surface: gui\n"
        "given: [The technician is signed in]\n"
        "when: [The technician adds a line to a closed order]\n"
        "then: ['The order is refused (UC-A1-04)']\n"
        "oracle: state\n"
        "severity-if-failed: S1\n"
        "status: candidate\n"
    )
    MANIFEST = {
        "release": "1.4",
        "build": "build-42",
        "spec-checksum": "0123456789abcdef" * 4,
        "delivers": ["UC-A1-04", "U03"],
    }

    @staticmethod
    def _write(path: Path, content: str) -> Path:
        path.write_text(content, encoding="utf-8")
        return path

    def test_a_persona_written_as_yaml_loads(self, tmp_path: Path) -> None:
        path = self._write(tmp_path / "field-technician.yaml", self.PERSONA)

        persona = FleetContract(ContractName("persona"), tmp_path).read(path)

        assert isinstance(persona, QaPersona)
        assert persona.id == "field-technician"

    def test_a_release_manifest_written_as_json_loads(self, tmp_path: Path) -> None:
        path = self._write(tmp_path / "manifest.json", json.dumps(self.MANIFEST))

        manifest = FleetContract(ContractName("release-manifest"), tmp_path).read(path)

        assert isinstance(manifest, ReleaseManifest)
        assert manifest.delivers == ["UC-A1-04", "U03"]

    def test_non_ascii_text_survives(self, tmp_path: Path) -> None:
        path = self._write(
            tmp_path / "field-technician.yaml",
            self.PERSONA.replace("Field technician", "Technicien d'intervention à Zürich, naïve café"),
        )

        persona = FleetContract(ContractName("persona"), tmp_path).read(path)

        assert isinstance(persona, QaPersona)
        assert persona.spec_name == "Technicien d'intervention à Zürich, naïve café"

    def test_a_scenario_clock_written_unquoted_in_yaml_loads(self, tmp_path: Path) -> None:
        path = self._write(tmp_path / "scenario.yaml", self.SCENARIO)

        scenario = FleetContract(ContractName("scenario"), tmp_path).read(path)

        assert isinstance(scenario, QaScenario)
        assert isinstance(scenario.clock, datetime)
        assert scenario.clock.utcoffset() is not None

    def test_a_missing_file_is_unreadable_and_named(self, tmp_path: Path) -> None:
        contract = FleetContract(ContractName("persona"), tmp_path)

        with pytest.raises(SEQaContractUnreadable) as caught:
            contract.read(tmp_path / "absent.yaml")

        assert "absent.yaml" in caught.value.message

    def test_a_broken_yaml_is_unreadable_and_named(self, tmp_path: Path) -> None:
        path = self._write(tmp_path / "broken.yaml", "id: [unclosed\nskill: : :\n")

        with pytest.raises(SEQaContractUnreadable) as caught:
            FleetContract(ContractName("persona"), tmp_path).read(path)

        assert "broken.yaml" in caught.value.message

    def test_a_broken_json_is_unreadable_and_named(self, tmp_path: Path) -> None:
        path = self._write(tmp_path / "broken.json", '{"release": ')

        with pytest.raises(SEQaContractUnreadable) as caught:
            FleetContract(ContractName("release-manifest"), tmp_path).read(path)

        assert "broken.json" in caught.value.message

    def test_a_file_the_model_refuses_is_invalid_and_named(self, tmp_path: Path) -> None:
        path = self._write(tmp_path / "field-technician.yaml", self.PERSONA.replace("skill: intermediate\n", ""))

        with pytest.raises(SEQaContractInvalid) as caught:
            FleetContract(ContractName("persona"), tmp_path).read(path)

        assert "field-technician.yaml" in caught.value.message
        assert "skill" in caught.value.message

    def test_known_ids_refuses_a_persona_citing_an_id_outside_the_list(self, tmp_path: Path) -> None:
        path = self._write(tmp_path / "field-technician.yaml", self.PERSONA.replace("[U03]", "[U03, UC-A1-04]"))

        with pytest.raises(SEQaContractInvalid) as caught:
            FleetContract(ContractName("persona"), tmp_path).read(path, known_ids=["U03"])

        assert "UC-A1-04" in caught.value.message

    def test_known_ids_accepts_a_persona_citing_only_listed_ids(self, tmp_path: Path) -> None:
        path = self._write(tmp_path / "field-technician.yaml", self.PERSONA)

        persona = FleetContract(ContractName("persona"), tmp_path).read(path, known_ids=["U03"])

        assert isinstance(persona, QaPersona)
