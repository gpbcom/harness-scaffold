from __future__ import annotations

import json
from typing import Dict, List, Type, Union

import pytest
from pydantic import ValidationError

from hscaffold.core.exception import SEInvalidModelException
from hscaffold.engine.orchestrator.pack.file.file import WorkflowPackFile
from hscaffold.model.core.entry.text.text import TextEntry
from hscaffold.model.engine.orchestrator.pack.pack import WorkflowPack
from hscaffold.model.module.lifecycle.workflow.resolved.exception import (
    SEInvalidResolvedWorkflowPackException,
    SEResolvedWorkflowPackInvalidChain,
    SEResolvedWorkflowPackInvalidOrigins,
)
from hscaffold.model.module.lifecycle.workflow.resolved.resolved import ResolvedWorkflowPack

Values = Dict[str, Union[WorkflowPack, List[str], Dict[str, str]]]
BadValue = Union[str, int, None, List[str], List[int], Dict[str, str]]


class TestResolvedWorkflowPack:
    @pytest.fixture(scope="class")
    def pack(self) -> WorkflowPack:
        return WorkflowPackFile().read("default")

    @pytest.fixture
    def values(self, pack: WorkflowPack) -> Values:
        origins = {step.name: "default" for step in pack.steps}
        return {"pack": pack, "chain": [f"default@{pack.version}"], "origins": origins}

    def test_defaults(self) -> None:
        required = {name for name, field in ResolvedWorkflowPack.model_fields.items() if field.is_required()}
        assert required == {"pack", "chain", "origins"}

    def test_full_valid_construction(self, pack: WorkflowPack, values: Values) -> None:
        chain = ["base@1.0.0", f"default@{pack.version}"]
        origins = {step.name: "default" for step in pack.steps}
        origins[pack.steps[0].name] = "base"
        resolved = ResolvedWorkflowPack.model_validate({**values, "chain": chain, "origins": origins})
        assert resolved.pack == pack
        assert resolved.chain == chain
        assert resolved.origins == [TextEntry(key=step, value=name) for step, name in origins.items()]

    @pytest.mark.parametrize(
        ("field", "exception"),
        [
            ("pack", ValidationError),
            ("chain", SEResolvedWorkflowPackInvalidChain),
            ("origins", SEResolvedWorkflowPackInvalidOrigins),
        ],
    )
    def test_none_becomes_the_default(self, values: Values, field: str, exception: Type[Exception]) -> None:
        with pytest.raises(exception):
            ResolvedWorkflowPack.model_validate({**values, field: None})

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("chain", [], SEResolvedWorkflowPackInvalidChain),
            ("chain", "default@1.0.0", SEResolvedWorkflowPackInvalidChain),
            ("chain", 7, SEResolvedWorkflowPackInvalidChain),
            ("chain", [7], SEResolvedWorkflowPackInvalidChain),
            ("chain", [""], SEResolvedWorkflowPackInvalidChain),
            ("chain", ["default"], SEResolvedWorkflowPackInvalidChain),
            ("chain", ["default@"], SEResolvedWorkflowPackInvalidChain),
            ("chain", ["@1.0.0"], SEResolvedWorkflowPackInvalidChain),
            ("chain", ["base@1.0.0", "default"], SEResolvedWorkflowPackInvalidChain),
            ("origins", "default", SEResolvedWorkflowPackInvalidOrigins),
            ("origins", 7, SEResolvedWorkflowPackInvalidOrigins),
            ("origins", ["default"], SEResolvedWorkflowPackInvalidOrigins),
        ],
    )
    def test_rejects_bad_values(
        self,
        values: Values,
        field: str,
        value: BadValue,
        exception: Type[SEInvalidResolvedWorkflowPackException],
    ) -> None:
        with pytest.raises(exception) as caught:
            ResolvedWorkflowPack.model_validate({**values, field: value})
        assert caught.value.cause == f"Invalid {field}: {value!r}."
        assert caught.value.action.startswith("Must")

    def test_origins_that_miss_a_step_are_refused(self, pack: WorkflowPack, values: Values) -> None:
        origins = {step.name: "default" for step in pack.steps[1:]}
        with pytest.raises(SEResolvedWorkflowPackInvalidOrigins):
            ResolvedWorkflowPack.model_validate({**values, "origins": origins})

    def test_origins_that_name_an_unknown_step_are_refused(self, pack: WorkflowPack, values: Values) -> None:
        origins = {step.name: "default" for step in pack.steps}
        origins["no-such-step"] = "default"
        with pytest.raises(SEResolvedWorkflowPackInvalidOrigins):
            ResolvedWorkflowPack.model_validate({**values, "origins": origins})

    @pytest.mark.parametrize(
        ("chain", "expected"),
        [(["default@1.0.0"], True), (["base@1.0.0", "default@1.0.0"], False)],
    )
    def test_a_pack_with_a_chain_of_one_extends_nothing(self, values: Values, chain: List[str], expected: bool) -> None:
        resolved = ResolvedWorkflowPack.model_validate({**values, "chain": chain})
        assert resolved.extends_nothing is expected

    def test_rejects_unknown_keys(self, values: Values) -> None:
        with pytest.raises(ValidationError):
            ResolvedWorkflowPack.model_validate({**values, "colour": "red"})

    def test_round_trip(self, values: Values) -> None:
        resolved = ResolvedWorkflowPack.model_validate(values)
        assert ResolvedWorkflowPack.model_validate(resolved.model_dump()) == resolved
        assert ResolvedWorkflowPack.model_validate_json(resolved.model_dump_json()) == resolved

    def test_origins_are_written_as_the_mapping_in_their_order(self, pack: WorkflowPack, values: Values) -> None:
        origins = {step.name: "default" for step in reversed(pack.steps)}
        resolved = ResolvedWorkflowPack.model_validate({**values, "origins": origins})

        dumped = resolved.model_dump(mode="json", by_alias=True)

        assert list(dumped["origins"].items()) == list(origins.items())
        assert list(resolved.model_dump()["origins"].items()) == list(origins.items())
        assert f'"origins":{json.dumps(origins, separators=(",", ":"))}' in resolved.model_dump_json()

    def test_the_pack_names_of_a_mapping_are_stripped(self, pack: WorkflowPack, values: Values) -> None:
        origins = {step.name: "  default\n" for step in pack.steps}
        resolved = ResolvedWorkflowPack.model_validate({**values, "origins": origins})
        assert resolved.origins == [TextEntry(key=step.name, value="default") for step in pack.steps]

    @pytest.mark.parametrize("as_mappings", [False, True])
    def test_origins_are_read_from_entries_and_stripped(
        self, pack: WorkflowPack, values: Values, as_mappings: bool
    ) -> None:
        entries = [TextEntry(key=step.name, value=" default ") for step in pack.steps]
        origins = [entry.model_dump() for entry in entries] if as_mappings else entries
        resolved = ResolvedWorkflowPack.model_validate({**values, "origins": origins})
        assert resolved.origins == [TextEntry(key=step.name, value="default") for step in pack.steps]

    @pytest.mark.parametrize("name", ["", "   "])
    def test_an_empty_pack_name_is_refused(self, pack: WorkflowPack, values: Values, name: str) -> None:
        mapping = {step.name: name for step in pack.steps}
        entries = [TextEntry(key=step.name, value=name) for step in pack.steps]
        for origins in (mapping, entries):
            with pytest.raises(SEResolvedWorkflowPackInvalidOrigins):
                ResolvedWorkflowPack.model_validate({**values, "origins": origins})

    def test_a_step_given_twice_is_refused(self, pack: WorkflowPack, values: Values) -> None:
        origins = [TextEntry(key=step.name, value="default") for step in pack.steps]
        with pytest.raises(SEResolvedWorkflowPackInvalidOrigins):
            ResolvedWorkflowPack.model_validate({**values, "origins": [*origins, origins[0]]})

    def test_the_model_is_frozen(self, values: Values) -> None:
        resolved = ResolvedWorkflowPack.model_validate(values)
        with pytest.raises(ValidationError):
            resolved.chain = []

    @pytest.mark.parametrize(
        "exception",
        [SEResolvedWorkflowPackInvalidChain, SEResolvedWorkflowPackInvalidOrigins],
    )
    def test_every_exception_belongs_to_the_invalid_model_family(
        self, exception: Type[SEInvalidResolvedWorkflowPackException]
    ) -> None:
        assert issubclass(exception, SEInvalidResolvedWorkflowPackException)
        assert issubclass(exception, SEInvalidModelException)
