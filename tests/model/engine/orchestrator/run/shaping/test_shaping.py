from __future__ import annotations

# Standard library imports
from typing import Dict, List, Type, Union

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.core.entry.count.count import CountEntry
from hscaffold.model.engine.orchestrator.run.shaping.enums import ShapingInputKind
from hscaffold.model.engine.orchestrator.run.shaping.exception import (
    SEInvalidStepShapingException,
    SEStepShapingInvalidCompanySource,
    SEStepShapingInvalidCompanyVersion,
    SEStepShapingInvalidInputs,
    SEStepShapingInvalidRefusals,
    SEStepShapingInvalidToolCalls,
)
from hscaffold.model.engine.orchestrator.run.shaping.input.input import ShapingInput
from hscaffold.model.engine.orchestrator.run.shaping.shaping import StepShaping
from hscaffold.model.extension.adapter.ai.run.enums import AgentTool
from hscaffold.model.extension.adapter.ai.run.refusal.refusal import HookRefusal

HASH = "sha256:" + "0123456789abcdef" * 4
VARIANT_PATH = "home/someone/variants/implementer.md"
OVERRIDE_PATH = ".harness/overrides/reviewer.md"
COMPANY_SOURCE = "git@example.invalid:company/config.git"
EXCEPTIONS: Dict[str, Type[SEInvalidStepShapingException]] = {
    "inputs": SEStepShapingInvalidInputs,
    "company-source": SEStepShapingInvalidCompanySource,
    "company-version": SEStepShapingInvalidCompanyVersion,
    "tool-calls": SEStepShapingInvalidToolCalls,
    "refusals": SEStepShapingInvalidRefusals,
}


def some_inputs() -> List[JsonValue]:
    return [
        {"kind": "workflow-pack", "name": "ticket", "version": "1.0.0", "hash": HASH, "path": "packs/ticket"},
        {"kind": "override", "hash": HASH, "path": OVERRIDE_PATH},
        {"kind": "personal-variant", "hash": HASH, "path": VARIANT_PATH},
        {"kind": "agent-pack", "name": "core", "version": "2.1.0", "hash": HASH},
        {"kind": "override", "hash": None, "path": "second.md"},
    ]


def a_data(**changes: JsonValue) -> Dict[str, JsonValue]:
    data: Dict[str, JsonValue] = {
        "inputs": some_inputs(),
        "company-source": COMPANY_SOURCE,
        "company-version": "3.4.0",
        "tool-calls": {"read": 4, "shell": 0},
        "refusals": [{"hook": "guard-role", "tool": "shell"}],
    }
    data.update(changes)
    return data


class TestStepShaping:
    def test_defaults(self) -> None:
        shaping = StepShaping.model_validate({})
        assert shaping.inputs == []
        assert shaping.company_source is None
        assert shaping.company_version is None
        assert shaping.tool_calls is None
        assert shaping.refusals is None

    def test_full_valid_construction(self) -> None:
        shaping = StepShaping.model_validate(a_data())
        assert [item.kind.value for item in shaping.inputs] == [
            "workflow-pack",
            "override",
            "personal-variant",
            "agent-pack",
            "override",
        ]
        assert shaping.company_source == COMPANY_SOURCE
        assert shaping.company_version == "3.4.0"
        assert shaping.tool_calls == [CountEntry(key="read", count=4), CountEntry(key="shell", count=0)]
        assert shaping.refusals == [HookRefusal.model_validate({"hook": "guard-role", "tool": "shell"})]

    def test_models_are_taken_as_they_are(self) -> None:
        shaping_input = ShapingInput.model_validate({"kind": "override", "hash": HASH})
        refusal = HookRefusal.model_validate({"hook": "guard-role", "tool": AgentTool.WRITE})
        shaping = StepShaping.model_validate({"inputs": [shaping_input], "refusals": [refusal]})
        assert shaping.inputs == [shaping_input]
        assert shaping.refusals == [refusal]

    @pytest.mark.parametrize(
        ("key", "expected"),
        [
            ("inputs", []),
            ("company-source", None),
            ("company-version", None),
            ("tool-calls", None),
            ("refusals", None),
        ],
    )
    def test_none_becomes_the_default(self, key: str, expected: JsonValue) -> None:
        shaping = StepShaping.model_validate(a_data(**{key: None}))
        assert getattr(shaping, key.replace("-", "_")) == expected

    def test_no_tool_call_and_no_refusal_differ_from_not_known(self) -> None:
        shaping = StepShaping.model_validate({"tool-calls": {}, "refusals": []})
        assert shaping.tool_calls == []
        assert shaping.refusals == []
        assert shaping.model_dump(mode="json", by_alias=True)["tool-calls"] == {}

    @pytest.mark.parametrize(
        "value",
        [
            {"shell": 0, "read": 4},
            [{"key": "shell", "count": 0}, {"key": "read", "count": 4}],
            [CountEntry(key="shell", count=0), CountEntry(key="read", count=4)],
        ],
        ids=["mapping", "entry-mappings", "entries"],
    )
    def test_the_tool_calls_are_one_entry_per_tool_in_the_order_read(
        self, value: Union[Dict[str, int], List[Dict[str, JsonValue]], List[CountEntry]]
    ) -> None:
        shaping = StepShaping.model_validate({"tool-calls": value})
        assert shaping.tool_calls == [CountEntry(key="shell", count=0), CountEntry(key="read", count=4)]

    def test_the_tool_calls_are_written_back_as_the_mapping_in_their_order(self) -> None:
        shaping = StepShaping.model_validate({"tool-calls": {"shell": 0, "read": 4}})
        for dumped in (shaping.model_dump(), shaping.model_dump(mode="json", by_alias=True)):
            assert list(dumped["tool-calls"].items()) == [("shell", 0), ("read", 4)]
        assert '"tool-calls":{"shell":0,"read":4}' in shaping.model_dump_json()

    def test_tool_calls_not_known_are_written_as_null(self) -> None:
        assert StepShaping.model_validate({}).model_dump(mode="json", by_alias=True)["tool-calls"] is None

    def test_a_tool_given_twice_in_entries_is_refused(self) -> None:
        entries = [CountEntry(key="read", count=1), CountEntry(key="read", count=2)]
        with pytest.raises(SEStepShapingInvalidToolCalls):
            StepShaping.model_validate({"tool-calls": entries})

    @pytest.mark.parametrize("key", ["company-source", "company-version"])
    def test_a_value_is_stripped(self, key: str) -> None:
        shaping = StepShaping.model_validate(a_data(**{key: "  value  "}))
        assert getattr(shaping, key.replace("-", "_")) == "value"

    @pytest.mark.parametrize(
        ("key", "bad"),
        [
            ("inputs", "core"),
            ("inputs", [3]),
            ("inputs", [{"colour": "red"}]),
            ("inputs", [{"kind": "override", "hash": "abc"}]),
            ("company-source", 3),
            ("company-source", ""),
            ("company-source", "   "),
            ("company-version", True),
            ("company-version", ""),
            ("company-version", "   "),
            ("tool-calls", ["read"]),
            ("tool-calls", {"browse": 1}),
            ("tool-calls", {"read": -1}),
            ("tool-calls", {"read": True}),
            ("tool-calls", {"read": "1"}),
            ("tool-calls", {"read": 1.5}),
            ("tool-calls", {" read ": 1}),
            ("tool-calls", "read"),
            ("tool-calls", 3),
            ("tool-calls", [3]),
            ("tool-calls", [{"key": "read"}]),
            ("tool-calls", [{"key": "browse", "count": 1}]),
            ("tool-calls", [{"key": "read", "count": -1}]),
            ("tool-calls", [{"key": "read", "count": True}]),
            ("tool-calls", [{"key": "read", "count": 1, "colour": "red"}]),
            ("tool-calls", [{"key": "read", "count": 1}, {"key": "read", "count": 2}]),
            ("refusals", "guard-role"),
            ("refusals", [3]),
            ("refusals", [{"hook": "guard-role"}]),
            ("refusals", [{"hook": "guard-role", "tool": "browse"}]),
        ],
    )
    def test_rejects_bad_values(self, key: str, bad: JsonValue) -> None:
        with pytest.raises(EXCEPTIONS[key]):
            StepShaping.model_validate(a_data(**{key: bad}))

    @pytest.mark.parametrize("key", ["colour", "company_source"])
    def test_rejects_unknown_keys(self, key: str) -> None:
        with pytest.raises(ValidationError):
            StepShaping.model_validate(a_data(**{key: "red"}))

    def test_the_model_is_frozen(self) -> None:
        with pytest.raises(ValidationError):
            StepShaping.model_validate(a_data()).company_version = "other"

    @pytest.mark.parametrize(
        ("kind", "paths"),
        [
            (ShapingInputKind.OVERRIDE, [OVERRIDE_PATH, "second.md"]),
            (ShapingInputKind.PERSONAL_VARIANT, [VARIANT_PATH]),
            (ShapingInputKind.CATALOGUE, []),
        ],
    )
    def test_the_inputs_of_a_kind_come_in_record_order(self, kind: ShapingInputKind, paths: List[str]) -> None:
        shaping = StepShaping.model_validate(a_data())
        assert [item.path for item in shaping.inputs_of(kind)] == paths

    def test_telemetry_keeps_the_kinds_names_versions_and_hashes(self) -> None:
        shaping = StepShaping.model_validate(a_data())
        sent = shaping.telemetry()
        assert [(item.kind, item.name, item.version, item.hash) for item in sent.inputs] == [
            (item.kind, item.name, item.version, item.hash) for item in shaping.inputs
        ]
        assert sent.company_version == "3.4.0"
        assert sent.tool_calls == shaping.tool_calls
        assert sent.refusals == shaping.refusals

    def test_telemetry_drops_every_path_and_the_company_source(self) -> None:
        sent = StepShaping.model_validate(a_data()).telemetry()
        assert all(item.path is None for item in sent.inputs)
        assert sent.company_source is None

    def test_telemetry_never_sends_the_path_of_a_personal_variant(self) -> None:
        dumped = StepShaping.model_validate(a_data()).telemetry().model_dump_json()
        assert VARIANT_PATH not in dumped
        assert OVERRIDE_PATH not in dumped
        assert COMPANY_SOURCE not in dumped

    def test_telemetry_leaves_the_record_unchanged(self) -> None:
        shaping = StepShaping.model_validate(a_data())
        shaping.telemetry()
        assert shaping == StepShaping.model_validate(a_data())

    def test_telemetry_of_an_empty_record_stays_not_known(self) -> None:
        assert StepShaping.model_validate({}).telemetry() == StepShaping.model_validate({})

    @pytest.mark.parametrize("exception", list(EXCEPTIONS.values()))
    def test_each_exception_derives_from_the_model_base(self, exception: type) -> None:
        assert issubclass(exception, SEInvalidStepShapingException)
        assert issubclass(SEInvalidStepShapingException, SEInvalidModelException)

    def test_round_trip(self) -> None:
        shaping = StepShaping.model_validate(a_data())
        dumped = shaping.model_dump(mode="json")
        assert set(dumped) == set(EXCEPTIONS)
        assert dumped["tool-calls"] == {"read": 4, "shell": 0}
        assert StepShaping.model_validate(dumped) == shaping
