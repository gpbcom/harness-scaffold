from __future__ import annotations

# Standard library imports
import json
import sys
from pathlib import Path
from typing import Dict, List, Optional, Tuple

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.extension.adapter.ai.hook import HookMapping
from hscaffold.model.extension.adapter.ai.enums import AdapterCapability
from hscaffold.model.extension.adapter.ai.lack.lack import Lack
from tests.contract.hook.contract import HookContract
from tests.contract.hook.failure.stand_in import GuardStandIn

FAILURES = pytest.mark.parametrize(
    ("arguments", "timeout_s"),
    [
        (["hscaffold-guard-that-does-not-exist"], 30.0),
        ([sys.executable, "-c", "raise SystemExit(1)"], 30.0),
        ([sys.executable, "-c", "import time; time.sleep(5)"], 0.5),
    ],
    ids=["missing", "crashing", "slow"],
)


class TestGuardFailure:
    def _guards(self, mapping: HookMapping, contract: HookContract) -> List[Dict[str, JsonValue]]:
        entries = [
            entry
            for path in contract.template_paths(mapping)
            for _, entry in contract.guard_entries(json.loads(path.read_text(encoding="utf-8")))
        ]
        assert entries
        return entries

    @pytest.mark.parametrize(
        ("tool", "fail_closed"),
        [
            ("claude-code", ("onFailure", "block")),
            ("cursor", ("failClosed", True)),
            ("codex", None),
            ("gemini", None),
        ],
    )
    def test_each_tool_declares_its_own_fail_closed_form(
        self, tool: str, fail_closed: Optional[Tuple[str, JsonValue]], contract: HookContract
    ) -> None:
        assert fail_closed == contract.discover()[tool].FAIL_CLOSED

    @FAILURES
    def test_a_failing_guard_refuses_the_action(
        self, arguments: List[str], timeout_s: float, mapping: HookMapping, contract: HookContract
    ) -> None:
        if mapping.FAIL_CLOSED is None:
            pytest.skip("The tool has no fail-closed form.")
        stand_in = GuardStandIn(mapping.FAIL_CLOSED)

        for entry in self._guards(mapping, contract):
            assert not stand_in.goes_on(entry, arguments, timeout_s), entry

    @FAILURES
    def test_a_failing_guard_without_the_setting_lets_the_action_go_on(
        self, arguments: List[str], timeout_s: float, mapping: HookMapping, contract: HookContract
    ) -> None:
        if mapping.FAIL_CLOSED is None:
            pytest.skip("The tool has no fail-closed form.")
        stand_in = GuardStandIn(mapping.FAIL_CLOSED)
        key = mapping.FAIL_CLOSED[0]

        for entry in self._guards(mapping, contract):
            stripped = {name: value for name, value in entry.items() if name != key}

            assert stand_in.goes_on(stripped, arguments, timeout_s), entry

    def test_a_template_that_loses_the_setting_fails_the_suite(
        self, mapping: HookMapping, contract: HookContract, tmp_path: Path
    ) -> None:
        if mapping.FAIL_CLOSED is None:
            pytest.skip("The tool has no fail-closed form.")
        key = mapping.FAIL_CLOSED[0]
        copy = tmp_path / "template.json"

        for path in contract.template_paths(mapping):
            text = path.read_text(encoding="utf-8")
            copy.write_text(text, encoding="utf-8")
            contract.check_fail_closed(mapping, [copy])
            for index in range(len(contract.guard_entries(json.loads(text)))):
                data = json.loads(text)
                name, entry = contract.guard_entries(data)[index]
                del entry[key]
                copy.write_text(json.dumps(data), encoding="utf-8")

                with pytest.raises(AssertionError, match=name.value):
                    contract.check_fail_closed(mapping, [copy])

    def test_a_tool_without_a_fail_closed_form_reports_the_lack(self, mapping: HookMapping) -> None:
        if mapping.FAIL_CLOSED is not None:
            pytest.skip("The tool has a fail-closed form.")

        lack = mapping.fail_closed_lack()

        assert isinstance(lack, Lack)
        assert lack.capability == AdapterCapability.HOOKS
        assert (lack.replacement, lack.message) == mapping.FAIL_CLOSED_LACK

    def test_a_tool_with_a_fail_closed_form_reports_no_lack(self, mapping: HookMapping) -> None:
        if mapping.FAIL_CLOSED is None:
            pytest.skip("The tool has no fail-closed form.")

        assert mapping.fail_closed_lack() is None
