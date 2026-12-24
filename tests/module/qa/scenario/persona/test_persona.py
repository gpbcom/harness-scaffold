from __future__ import annotations

from pathlib import Path
from typing import Dict, List

import pytest
import yaml
from pydantic import JsonValue

from hscaffold.model.module.qa.enums import ContractName
from hscaffold.model.module.qa.persona.persona import QaPersona
from hscaffold.module.qa.contract.contract import FleetContract
from hscaffold.module.qa.exception import SEQaContractInvalid
from hscaffold.module.qa.scenario.exception import SEScenarioPersonaMissing
from hscaffold.module.qa.scenario.persona.persona import ScenarioPersonas


class TestScenarioPersonas:
    def _persona(self, folder: Path, name: str, refs: List[str]) -> None:
        data: Dict[str, JsonValue] = dict(
            FleetContract(ContractName.PERSONA).example().model_dump(mode="json", exclude_unset=True)
        )
        data["id"] = name
        data["spec-refs"] = list(refs)
        folder.mkdir(parents=True, exist_ok=True)
        (folder / f"{name}.yaml").write_text(yaml.safe_dump(data), encoding="utf-8")

    def _fleet(self, folder: Path) -> Path:
        self._persona(folder, "zoe", ["UC-F1-04"])
        self._persona(folder, "alice", ["UC-F1-04", "BR-F1-02"])
        self._persona(folder, "mia", ["BR-F1-02"])
        (folder / "index.yaml").write_text("personas: [zoe, alice, mia]\n", encoding="utf-8")
        return folder

    def _ids(self, personas: List[QaPersona]) -> List[str]:
        return [persona.id for persona in personas]

    def test_read_returns_the_personas_sorted_by_id_and_skips_the_index(self, tmp_path: Path) -> None:
        personas = ScenarioPersonas(self._fleet(tmp_path)).read()
        assert self._ids(personas) == ["alice", "mia", "zoe"]

    def test_read_does_not_look_into_sub_folders(self, tmp_path: Path) -> None:
        folder = self._fleet(tmp_path)
        self._persona(folder / "sub", "deep", ["UC-F1-04"])
        assert self._ids(ScenarioPersonas(folder).read()) == ["alice", "mia", "zoe"]

    def test_a_missing_folder_has_no_persona(self, tmp_path: Path) -> None:
        with pytest.raises(SEScenarioPersonaMissing):
            ScenarioPersonas(tmp_path / "nowhere").read()

    def test_a_folder_with_only_the_index_has_no_persona(self, tmp_path: Path) -> None:
        (tmp_path / "index.yaml").write_text("personas: []\n", encoding="utf-8")
        with pytest.raises(SEScenarioPersonaMissing):
            ScenarioPersonas(tmp_path).read()

    def test_a_persona_citing_an_unknown_id_is_refused(self, tmp_path: Path) -> None:
        folder = self._fleet(tmp_path)
        with pytest.raises(SEQaContractInvalid):
            ScenarioPersonas(folder).read(["UC-F1-04"])

    def test_the_ids_are_not_checked_when_none_are_given(self, tmp_path: Path) -> None:
        assert len(ScenarioPersonas(self._fleet(tmp_path)).read(None)) == 3

    def test_for_item_returns_the_personas_that_cite_the_item_sorted_by_id(self, tmp_path: Path) -> None:
        reader = ScenarioPersonas(self._fleet(tmp_path))
        personas = reader.read()
        assert self._ids(reader.for_item(personas, "UC-F1-04")) == ["alice", "zoe"]
        assert self._ids(reader.for_item(personas, "BR-F1-02")) == ["alice", "mia"]

    def test_for_item_returns_every_persona_when_none_cites_the_item(self, tmp_path: Path) -> None:
        reader = ScenarioPersonas(self._fleet(tmp_path))
        personas = reader.read()
        assert self._ids(reader.for_item(list(reversed(personas)), "UC-F9-99")) == ["alice", "mia", "zoe"]
