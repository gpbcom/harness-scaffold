from __future__ import annotations

from typing import Dict, List

import pytest
from pydantic import JsonValue

from hscaffold.engine.managed.layer.base import PackLayering
from hscaffold.engine.managed.layer.exception import SEPackLayerChangeError, SEPackLayerControlError
from hscaffold.engine.managed.layer.workflow.workflow import WorkflowPackLayering
from hscaffold.engine.orchestrator.pack.file.file import WorkflowPackFile
from hscaffold.model.engine.managed.layer.base.base import PackBase
from hscaffold.model.engine.managed.layer.change.change import LayerChange
from hscaffold.model.engine.managed.layer.enums import LayerOperation
from hscaffold.model.engine.managed.layer.extension.extension import PackExtension
from hscaffold.model.engine.orchestrator.pack.enums import StepKind
from hscaffold.model.engine.orchestrator.pack.exception import SEWorkflowPackRemovesControl
from hscaffold.model.engine.orchestrator.pack.pack import WorkflowPack

CONTROL_STEPS = ["plan-approval", "start-gate", "done-check", "code-review", "finish"]


class TestWorkflowPackLayering:
    def _default(self) -> WorkflowPack:
        return WorkflowPackFile().read("default")

    def _extension(self, *changes: LayerChange, name: str = "team") -> PackExtension:
        extends = PackBase.model_validate("default@>=1,<2")
        return PackExtension(name=name, version="2", engine=">=0.1", extends=extends, changes=list(changes))

    def _change(self, key: str, fields: Dict[str, JsonValue]) -> LayerChange:
        return LayerChange.model_validate({"operation": LayerOperation.CHANGE, "key": key, "fields": fields})

    def _apply(self, *changes: LayerChange) -> WorkflowPack:
        return WorkflowPackLayering().apply(self._default(), "default", [self._extension(*changes)])

    def _names(self, pack: WorkflowPack) -> List[str]:
        return [step.name for step in pack.steps]

    def _fields(self, pack: WorkflowPack, name: str) -> Dict[str, JsonValue]:
        step = next(step for step in pack.steps if step.name == name)
        return step.model_dump(mode="json", by_alias=True, exclude_none=True)

    def test_it_is_a_pack_layering_with_the_operations_settings_and_controls_of_a_workflow(self) -> None:
        assert issubclass(WorkflowPackLayering, PackLayering)
        assert WorkflowPackLayering.OPERATIONS == (
            LayerOperation.ADD,
            LayerOperation.REPLACE,
            LayerOperation.CHANGE,
            LayerOperation.REMOVE,
        )
        assert WorkflowPackLayering.SETTINGS == (
            "agent-kind",
            "tier",
            "reasoning",
            "max-turns",
            "max-agents",
            "timeout-s",
            "lenses",
            "rounds",
        )
        assert WorkflowPackLayering.CONTROL_KINDS == (
            StepKind.STOP_FOR_PERSON,
            StepKind.RUN_GATE,
            StepKind.COMMIT_AND_PUBLISH,
        )

    def test_the_items_of_a_pack_are_its_steps_by_name_in_order(self) -> None:
        pack = self._default()

        items = WorkflowPackLayering().items(pack, "default")

        assert [item.key for item in items] == self._names(pack)
        assert [item.serialize_fields(item.fields) for item in items] == [
            self._fields(pack, step.name) for step in pack.steps
        ]
        assert {item.origin for item in items} == {"default"}

    def test_the_policy_protects_the_stops_the_gates_and_the_commit(self) -> None:
        layering = WorkflowPackLayering()

        policy = layering.policy(layering.items(self._default(), "default"))

        assert policy.operations == list(WorkflowPackLayering.OPERATIONS)
        assert policy.settings == list(WorkflowPackLayering.SETTINGS)
        assert policy.appendable == []
        assert policy.protected == CONTROL_STEPS

    def test_the_items_without_a_change_give_the_base_steps_back(self) -> None:
        layering = WorkflowPackLayering()
        base = self._default()

        pack = layering.pack(self._extension(), layering.items(base, "default"))

        assert (pack.name, pack.version, pack.engine) == ("team", "2", ">=0.1")
        assert pack.steps == base.steps

    def test_a_step_is_added_after_another(self) -> None:
        fields: Dict[str, JsonValue] = {
            "name": "security-review",
            "kind": "run-agent",
            "agent-kind": "reviewer",
            "tier": "strong",
            "lenses": ["security"],
        }
        added = LayerChange.model_validate(
            {"operation": LayerOperation.ADD, "key": "security-review", "after": "review", "fields": fields}
        )

        names = self._names(self._apply(added))

        assert names[names.index("review") + 1] == "security-review"
        assert len(names) == len(self._default().steps) + 1

    def test_a_step_is_replaced_by_its_name(self) -> None:
        fields: Dict[str, JsonValue] = {"name": "explain", "kind": "run-agent", "agent-kind": "explainer"}
        replaced = LayerChange.model_validate({"operation": LayerOperation.REPLACE, "key": "explain", "fields": fields})

        pack = self._apply(replaced)

        assert self._names(pack) == self._names(self._default())
        assert "tier" not in self._fields(pack, "explain")

    @pytest.mark.parametrize(
        ("step", "setting", "value"),
        [
            ("waves", "agent-kind", "implementer"),
            ("review", "tier", "mid"),
            ("review", "reasoning", "low"),
            ("review", "max-turns", 12),
            ("waves", "max-agents", 3),
            ("review", "timeout-s", 600),
            ("review", "lenses", ["specifications", "security"]),
            ("review", "rounds", 3),
            ("done-check", "rounds", 4),
        ],
    )
    def test_a_setting_of_a_step_is_changed(self, step: str, setting: str, value: JsonValue) -> None:
        pack = self._apply(self._change(step, {setting: value}))

        assert self._fields(pack, step)[setting] == value
        assert self._names(pack) == self._names(self._default())

    def test_a_step_that_is_no_control_is_removed(self) -> None:
        pack = self._apply(LayerChange(operation=LayerOperation.REMOVE, key="explain"))

        assert self._names(pack) == [name for name in self._names(self._default()) if name != "explain"]

    @pytest.mark.parametrize(
        ("setting", "value"),
        [("tools", ["read"]), ("kind", "run-command"), ("tests-first", False), ("capabilities", [])],
    )
    def test_a_change_of_what_is_no_setting_is_refused(self, setting: str, value: JsonValue) -> None:
        with pytest.raises(SEPackLayerChangeError):
            self._apply(self._change("waves", {setting: value}))

    @pytest.mark.parametrize("step", CONTROL_STEPS)
    def test_the_removal_of_a_control_step_is_refused(self, step: str) -> None:
        with pytest.raises(SEPackLayerControlError):
            self._apply(LayerChange(operation=LayerOperation.REMOVE, key=step))

    @pytest.mark.parametrize("step", CONTROL_STEPS)
    def test_the_replacement_of_a_control_step_is_refused(self, step: str) -> None:
        fields: Dict[str, JsonValue] = {"name": step, "kind": "run-command"}

        with pytest.raises(SEPackLayerControlError):
            self._apply(
                LayerChange.model_validate({"operation": LayerOperation.REPLACE, "key": step, "fields": fields})
            )

    @pytest.mark.parametrize(("agent_kind", "after"), [("implementer", "plan"), ("planner", "plan-approval")])
    def test_a_pack_that_loses_the_plans_approval_through_moved_steps_is_refused(
        self, agent_kind: str, after: str
    ) -> None:
        fields: Dict[str, JsonValue] = {"name": "extra", "kind": "run-agent", "agent-kind": agent_kind}
        added = LayerChange.model_validate(
            {"operation": LayerOperation.ADD, "key": "extra", "after": after, "fields": fields}
        )

        with pytest.raises(SEPackLayerControlError) as refusal:
            self._apply(added)

        assert isinstance(refusal.value.__cause__, SEWorkflowPackRemovesControl)

    @pytest.mark.parametrize("fields", [{"tier": "huge"}, {"max-turns": 0}])
    def test_a_resolved_pack_with_an_invalid_setting_is_refused(self, fields: Dict[str, JsonValue]) -> None:
        with pytest.raises(SEPackLayerChangeError):
            self._apply(self._change("review", fields))

    def test_a_resolved_pack_with_a_key_the_schema_lacks_is_refused(self) -> None:
        fields: Dict[str, JsonValue] = {"name": "approve", "kind": "run-command", "person": False}
        added = LayerChange.model_validate(
            {"operation": LayerOperation.ADD, "key": "approve", "after": "review", "fields": fields}
        )

        with pytest.raises(SEPackLayerChangeError):
            self._apply(added)

    def test_the_origin_of_each_step_names_the_pack_that_set_it(self) -> None:
        layering = WorkflowPackLayering()
        company = self._extension(
            self._change("review", {"rounds": 3}), self._change("explain", {"tier": "strong"}), name="company"
        )
        team = self._extension(self._change("explain", {"tier": "light"}))

        items = layering.layered(layering.items(self._default(), "default"), [company, team])

        origins = {item.key: item.origin for item in items}
        assert origins.pop("review") == "company"
        assert origins.pop("explain") == "team"
        assert set(origins.values()) == {"default"}
