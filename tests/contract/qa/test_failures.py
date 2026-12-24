from __future__ import annotations

# Standard library imports
import json
from typing import Dict, List

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.model.module.qa.enums import ContractName
from hscaffold.module.qa.contract.contract import FleetContract
from hscaffold.module.qa.exception import SEQaContractInvalid
from tests.contract.qa.checker import SchemaChecker


class TestSchemaFailures:
    def _example(self, name: ContractName) -> Dict[str, JsonValue]:
        return FleetContract(name).example().model_dump(mode="json", exclude_unset=True)

    def _schema(self, name: ContractName) -> Dict[str, JsonValue]:
        return json.loads(FleetContract(name).schema())

    def _broken(self, name: ContractName, **changes: JsonValue) -> Dict[str, JsonValue]:
        data = self._example(name)
        for key, value in changes.items():
            data[key.replace("_", "-")] = value
        return data

    def _without(self, name: ContractName, *keys: str) -> Dict[str, JsonValue]:
        data = self._example(name)
        for key in keys:
            data.pop(key, None)
        return data

    def _problems(self, name: ContractName, data: Dict[str, JsonValue]) -> List[str]:
        return SchemaChecker(self._schema(name)).problems(data)

    def _assert_broken(self, name: ContractName, data: Dict[str, JsonValue], place: str) -> None:
        problems = self._problems(name, data)

        assert any(place in problem for problem in problems), problems
        with pytest.raises(SEQaContractInvalid):
            FleetContract(name).load(data, "broken copy")

    @pytest.mark.parametrize("name", list(ContractName))
    def test_an_unknown_key_is_a_problem_and_the_model_refuses_it(self, name: ContractName) -> None:
        data = self._broken(name, unknown_key="x")

        self._assert_broken(name, data, "unknown-key")

    @pytest.mark.parametrize("name", list(ContractName))
    def test_every_missing_required_key_is_a_problem_and_the_model_refuses_it(self, name: ContractName) -> None:
        required = self._schema(name)["required"]

        assert isinstance(required, list)
        assert required
        for key in required:
            assert isinstance(key, str)
            self._assert_broken(name, self._without(name, key), key)

    def test_a_persona_with_an_empty_spec_refs_is_refused(self) -> None:
        data = self._broken(ContractName.PERSONA, spec_refs=[])

        self._assert_broken(ContractName.PERSONA, data, "spec-refs")

    def test_a_judge_oracle_outside_a_ux_scenario_is_refused(self) -> None:
        data = self._broken(ContractName.SCENARIO, kind="rule", oracle="judge")

        self._assert_broken(ContractName.SCENARIO, data, "oracle")

    def test_a_then_line_with_no_citation_is_refused(self) -> None:
        data = self._broken(ContractName.SCENARIO, then=["The order is refused"])

        self._assert_broken(ContractName.SCENARIO, data, "then")

    def test_a_degraded_verdict_cannot_pass(self) -> None:
        data = self._broken(ContractName.VERDICT, degraded=True, release_status="pass")

        self._assert_broken(ContractName.VERDICT, data, "release-status")

    @pytest.mark.parametrize("key", ["spec-refs", "quote", "script"])
    def test_a_bug_without_its_citation_or_script_is_refused(self, key: str) -> None:
        data = self._broken(ContractName.BUG_REPORT, kind="bug", severity="S1")
        del data[key]

        self._assert_broken(ContractName.BUG_REPORT, data, key)

    def test_a_quote_of_26_words_is_refused(self) -> None:
        quote = " ".join(f"word{index}" for index in range(26))
        data = self._broken(ContractName.BUG_REPORT, kind="bug", severity="S1", quote=quote)

        self._assert_broken(ContractName.BUG_REPORT, data, "quote")

    def test_a_manifest_that_delivers_nothing_is_refused(self) -> None:
        data = self._broken(ContractName.RELEASE_MANIFEST, delivers=[])

        self._assert_broken(ContractName.RELEASE_MANIFEST, data, "delivers")
