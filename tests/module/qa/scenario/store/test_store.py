from __future__ import annotations

import os
from copy import deepcopy
from pathlib import Path
from typing import Dict, Optional

import pytest
import yaml
from pydantic import JsonValue

from hscaffold.model.module.qa.enums import ContractName
from hscaffold.model.module.qa.scenario.scenario import QaScenario
from hscaffold.module.qa.contract.contract import FleetContract
from hscaffold.module.qa.exception import SEQaContractInvalid
from hscaffold.module.qa.scenario.exception import SEScenarioUnwritable
from hscaffold.module.qa.scenario.store.store import ScenarioStore


class TestScenarioStore:
    @staticmethod
    def scenario(changes: Optional[Dict[str, JsonValue]] = None) -> QaScenario:
        data = deepcopy(FleetContract(ContractName.SCENARIO).example().model_dump(mode="json", exclude_unset=True))
        data.update(changes or {})
        loaded = QaScenario.model_validate(data)
        return loaded

    def test_the_path_of_a_scenario_is_its_release_folder_and_its_id(self, tmp_path: Path) -> None:
        store = ScenarioStore(tmp_path)
        assert store.path_of("1.4", "SC-1.4-TECH-0042") == tmp_path / "1.4" / "SC-1.4-TECH-0042.yaml"

    def test_a_dump_is_utf8_bytes_with_unix_line_ends(self, tmp_path: Path) -> None:
        dumped = ScenarioStore(tmp_path).dump(self.scenario({"title": "Une commande fermée"}))
        assert isinstance(dumped, bytes)
        assert b"\r" not in dumped
        assert dumped.endswith(b"\n")
        assert "Une commande fermée".encode() in dumped

    def test_a_dump_has_sorted_kebab_case_keys_and_no_null_key(self, tmp_path: Path) -> None:
        dumped = ScenarioStore(tmp_path).dump(self.scenario())
        keys = list(yaml.safe_load(dumped))
        assert keys == sorted(keys)
        assert "spec-refs" in keys
        assert "severity-if-failed" in keys
        assert all("_" not in key for key in keys)
        assert "ambiguity" not in keys

    def test_the_reference_lists_are_sorted_and_the_steps_keep_their_order(self, tmp_path: Path) -> None:
        scenario = self.scenario(
            {
                "spec-refs": ["UC-A1-09", "UC-A1-04"],
                "rule-refs": ["R-A1-09", "R-A1-07"],
                "fixtures": ["company-small", "company-large"],
                "given": ["Zeta", "Alpha"],
                "when": ["Second", "First"],
                "then": ["Z (UC-A1-04)", "A (UC-A1-04)"],
            }
        )
        data = yaml.safe_load(ScenarioStore(tmp_path).dump(scenario))
        assert data["spec-refs"] == ["UC-A1-04", "UC-A1-09"]
        assert data["rule-refs"] == ["R-A1-07", "R-A1-09"]
        assert data["fixtures"] == ["company-large", "company-small"]
        assert data["given"] == ["Zeta", "Alpha"]
        assert data["when"] == ["Second", "First"]
        assert data["then"] == ["Z (UC-A1-04)", "A (UC-A1-04)"]

    def test_two_scenarios_equal_but_for_the_order_of_spec_refs_dump_to_the_same_bytes(self, tmp_path: Path) -> None:
        store = ScenarioStore(tmp_path)
        first = self.scenario({"spec-refs": ["UC-A1-04", "UC-A1-09"]})
        second = self.scenario({"spec-refs": ["UC-A1-09", "UC-A1-04"]})
        assert store.dump(first) == store.dump(second)

    def test_a_written_scenario_is_read_back_equal(self, tmp_path: Path) -> None:
        store = ScenarioStore(tmp_path)
        scenario = self.scenario()
        written = store.write(scenario)
        assert written == store.path_of(scenario.release, scenario.id)
        assert written.read_bytes() == store.dump(scenario)
        assert store.read(scenario.release) == [scenario]

    def test_writing_the_same_scenario_twice_leaves_the_bytes_and_the_time_unchanged(self, tmp_path: Path) -> None:
        store = ScenarioStore(tmp_path)
        scenario = self.scenario()
        path = store.write(scenario)
        os.utime(path, ns=(1_000_000_000, 1_000_000_000))
        before = path.read_bytes()
        store.write(scenario)
        assert path.read_bytes() == before
        assert path.stat().st_mtime_ns == 1_000_000_000

    def test_a_missing_release_folder_reads_as_no_scenario(self, tmp_path: Path) -> None:
        assert ScenarioStore(tmp_path).read("9.9") == []

    def test_the_scenarios_of_a_release_are_returned_sorted_by_id(self, tmp_path: Path) -> None:
        store = ScenarioStore(tmp_path)
        for scenario_id in ("SC-1.4-TECH-0003", "SC-1.4-TECH-0001", "SC-1.4-TECH-0002"):
            store.write(self.scenario({"id": scenario_id}))
        assert [item.id for item in store.read("1.4")] == [
            "SC-1.4-TECH-0001",
            "SC-1.4-TECH-0002",
            "SC-1.4-TECH-0003",
        ]

    def test_a_stored_citation_outside_the_known_ids_is_refused_on_read(self, tmp_path: Path) -> None:
        store = ScenarioStore(tmp_path)
        store.write(self.scenario())
        with pytest.raises(SEQaContractInvalid):
            store.read("1.4", ["UC-OTHER-01"])

    def test_a_root_that_cannot_be_written_is_refused(self, tmp_path: Path) -> None:
        blocker = tmp_path / "root"
        blocker.write_text("a file, not a folder", encoding="utf-8")
        with pytest.raises(SEScenarioUnwritable):
            ScenarioStore(blocker).write(self.scenario())
